"""Browser regression. Default uses CSV-backed responses and an in-memory plan only."""

import argparse
import threading
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

from backend.app.planning.models import Plan, Save
from backend.app.planning.rules import prepare
from scripts.calibrate import local
from scripts.import_data import bdms, load


def mock_routes(page):
    rows = local()
    staff = load()[bdms].values()
    plans = {}

    def handle(route):
        request = route.request
        parsed = urlsplit(request.url)
        parts = parsed.path.split("/api/v1/")[1].split("/")
        query = {k: v[0] for k, v in parse_qs(parsed.query).items()}

        def respond(data):
            route.fulfill(json=data, headers={"Access-Control-Allow-Origin": "*"})

        if parts == ["planning-settings"]:
            return respond({"today": "2026-12-25", "week_start": 0, "capacity": 10})
        if parts == ["bdms"]:
            return respond(
                [{k: r[k] for k in ("bdm_code", "territory", "name")} for r in staff]
            )
        if parts[-1] in ("visits", "followups"):
            return respond([])
        code = parts[1]
        if parts[0] == "outlets":
            return respond(
                next(r.model_dump(mode="json") for r in rows if r.outlet_code == code)
            )
        group = [r for r in rows if r.candidate == code]
        if parts[2] == "beat-plans":
            if len(parts) == 3:
                return respond(
                    [
                        p.model_dump(mode="json")
                        for (k, _), p in plans.items()
                        if k == code
                    ]
                )
            week = parts[3]
            plan = plans.get(
                (code, week),
                Plan(week=week, bdm_code=code, capacity=10, revision=0, items=[]),
            )
            if request.method == "PUT":
                plan = prepare(
                    plan,
                    Save.model_validate(request.post_data_json),
                    {r.outlet_code: r.assignment for r in group},
                )
                plans[code, week] = plan
            return respond(plan.model_dump(mode="json"))
        for key, field in [
            ("category", "category"),
            ("priority", "priority"),
            ("town", "reporting_town"),
            ("outlet_type", "type"),
            ("assignment", "assignment"),
        ]:
            if key in query:
                group = [r for r in group if getattr(r, field) == query[key]]
        if "q" in query:
            group = [
                r
                for r in group
                if query["q"].lower()
                in (r.outlet_code + " " + (r.outlet_name or "")).lower()
            ]
        if parts[-1] == "summary":
            return respond(
                {
                    "total": len(group),
                    "ambiguous": sum(r.assignment == "Ambiguous" for r in group),
                    "reference_date": "2026-07-31",
                    "categories": {
                        cat: dict(
                            Counter(r.priority for r in group if r.category == cat)
                        )
                        for cat in ("recovery", "coverage")
                    },
                }
            )
        offset = int(query.get("offset", 0))
        return respond(
            [
                r.model_dump(mode="json")
                for r in group[offset : offset + int(query.get("limit", 25))]
            ]
        )

    page.route("**/api/v1/**", handle)


def run(page, offline, write):
    page.set_default_timeout(45000)
    expect.set_options(timeout=45000)
    base = "http://127.0.0.1:5173/"

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def text(value):
        return page.get_by_text(value, exact=True).first

    def link(name):
        page.get_by_role("link", name=name).click()

    def screen(name):
        page.screenshot(
            path=str(Path("docs/screens") / (name + ".png")),
            mask=[page.locator(".identity select,.card h3, textarea, .day input")],
            mask_color="#cbd5e1",
        )

    page.goto(base)
    page.get_by_role("combobox").select_option("BDM009")
    page.locator(".metrics").wait_for()
    expect(page.locator(".metrics strong").first).to_have_text("73")
    expect(page.locator(".metrics strong").nth(1)).to_have_text("1")
    text("OA0595").wait_for()
    page.locator(".capacity").first.wait_for()
    for width in [375, 390, 768, 1440, 1280]:
        page.set_viewport_size({"width": width, "height": 950})
        if not page.evaluate("document.documentElement.scrollWidth<=innerWidth"):
            raise SystemExit(f"Overflow at {width}")
        if width in (375, 1280):
            screen(f"dashboard-{width}")
    button("Why this outlet").first.click()
    page.locator(".why").get_by_text("Retry").or_(
        page.locator(".why b")
    ).first.wait_for()
    if page.locator(".why").get_by_text("Retry").count():
        page.locator(".why").get_by_text("Retry").click()
    expect(page.locator(".why")).to_contain_text("63.56%")
    expect(page.locator(".why")).to_contain_text("31.78")
    button("Coverage & discovery").click()
    page.locator(".card").first.wait_for()
    expect(page.locator(".card").first).to_contain_text("coverage")
    button("Filters").click()
    page.locator(".filtergrid select").first.select_option("High")
    expect(page.locator(".cards .card")).to_have_count(1)
    button("Reset filters").click()
    page.get_by_label("Switch demo BDM").select_option("BDM003")
    button("Coverage & discovery").click()
    page.get_by_role("searchbox").fill("OA0057")
    text("OA0057").wait_for()
    page.get_by_label("Switch demo BDM").select_option("BDM009")
    text("OA0595").wait_for()
    button("Next week").click()
    page.locator(".capacity").first.wait_for()
    if "28 Dec" not in page.locator(".week").inner_text():
        raise SystemExit("Unexpected demonstration week")
    if "Not saved" not in page.locator(".preview").inner_text():
        raise SystemExit("Week already saved, stopping")

    def add(index):
        button("Schedule Visit").first.click()
        page.get_by_label("Visit date", exact=True).select_option(index=index)
        button("Add to draft").click()

    add(1)
    page.once("dialog", lambda d: d.dismiss())
    button("Next week").click()
    expect(page.locator(".week")).to_contain_text("28 Dec")
    link("Outlet Visit Planner")
    button("Remove").click()
    text("No Visits Scheduled").wait_for()
    link("Outlets")
    page.get_by_role("searchbox").fill("OA0595")
    text("OA0595").wait_for()
    add(0)
    link("Outlet Visit Planner")
    button("Remove").click()
    link("Dashboard")
    text("OA0595").wait_for()
    add(1)
    button("Coverage & discovery").click()
    page.locator(".card").first.wait_for()
    add(1)
    link("Outlet Visit Planner")
    button("Move down").first.click()
    page.get_by_label("Weekly Visit Target").fill("1")
    text("1 over target").wait_for()
    page.get_by_label("Weekly Visit Target").fill("10")
    page.get_by_label("Visit date", exact=True).first.select_option(index=2)
    for width in [375, 1280]:
        page.set_viewport_size({"width": width, "height": 950})
        page.evaluate("scrollTo(0,0)")
        if not page.evaluate("document.documentElement.scrollWidth<=innerWidth"):
            raise SystemExit("Planner overflow")
        screen(f"planner-{width}")
    button("Review & save").click()
    button("Confirm Schedule").wait_for()
    if not (offline or write):
        button("Close").click()
        print("Draft browser checks passed. No write attempted.")
        return

    def confirm(revision):
        if write:
            expect(page.get_by_role("dialog")).to_contain_text("BDM009")
            expect(page.get_by_role("dialog")).to_contain_text("28 Dec 2026")
            expect(page.get_by_role("dialog")).to_contain_text("OA0595")
        for checkbox in page.get_by_role("checkbox").all():
            checkbox.check()
        button("Confirm Schedule").click()
        text("Week saved · revision " + str(revision)).wait_for()

    if offline:
        page.route(
            "**/beat-plans/*",
            lambda r: r.fulfill(status=503, json={"detail": "Service unavailable"}),
            times=1,
        )
        button("Confirm Schedule").click()
        page.get_by_role("alert").wait_for()
    confirm(1)
    page.reload()
    button("Next week").click()
    expect(page.locator(".day article")).to_have_count(2)
    expect(page.locator(".day article").filter(has_text="OA0595")).to_have_count(1)
    coverage = page.locator(".day article").filter(has_not_text="OA0595")
    coverage.get_by_label("Visit date", exact=True).select_option(index=3)
    page.get_by_label("Reason (required)").fill("Demo reschedule")
    button("Review & save").click()
    confirm(2)
    coverage.get_by_text("Cancel visit").click()
    page.get_by_label("Reason (required)").fill("Demo cancellation")
    button("Review & save").click()
    confirm(3)
    text("Cancelled").wait_for()
    page.reload()
    button("Next week").click()
    text("Cancelled").wait_for()
    expect(page.locator(".capacity")).to_contain_text("1 / 10")
    print(
        "Save, reload, move and cancellation passed",
        "in memory" if offline else "on Neon",
    )


class FrontendHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if urlsplit(self.path).path.startswith(("/outlets/", "/visits/")) or urlsplit(
            self.path
        ).path in (
            "/beat",
            "/outlets",
            "/followups",
            "/login",
            "/management",
            "/field-visits",
            "/visit-history",
            "/beat/saved",
        ):
            self.path = "/index.html"
        super().do_GET()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--approved-demo-write", action="store_true")
    args = parser.parse_args()
    if args.live and args.approved_demo_write:
        raise SystemExit("Use one mode")
    offline = not (args.live or args.approved_demo_write)
    if not offline:
        import uvicorn

        from backend.app.db import Settings
        from backend.app.main import create_app

        api = uvicorn.Server(
            uvicorn.Config(
                create_app(Settings(_env_file=".env")),
                host="127.0.0.1",
                port=8000,
                access_log=False,
            )
        )
        threading.Thread(target=api.run, daemon=True).start()
    with ThreadingHTTPServer(
        ("127.0.0.1", 5173),
        partial(FrontendHandler, directory="frontend/dist"),
    ) as ui:
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                page = browser.new_page(viewport={"width": 1280, "height": 950})
                if offline:
                    mock_routes(page)
                run(page, offline, args.approved_demo_write)
                browser.close()
        finally:
            if not offline:
                api.should_exit = True
            ui.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 - Playwright exceptions include private page content
        import traceback

        lines = [
            frame.lineno
            for frame in traceback.extract_tb(error.__traceback__)
            if frame.filename == __file__
        ]
        raise SystemExit(
            f"Planner check stopped: {type(error).__name__} at script lines {lines}"
        ) from None
