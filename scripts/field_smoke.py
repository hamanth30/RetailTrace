"""Read-only Field Visits verification and in-memory scheduling replay."""

import argparse
import os
import threading
import traceback
from datetime import date
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import event, select, text

from backend.app.db import Settings, engine_for
from backend.app.main import create_app
from backend.app.planning.models import Plan, Save
from backend.app.planning.rules import prepare
from backend.app.planning.schema import items, plans
from backend.app.visits.schema import actions, sessions
from scripts.analyze_data import fingerprint
from scripts.calibrate import local
from scripts.check_db import client_tls
from scripts.import_data import load, sync
from scripts.planner_smoke import FrontendHandler
from scripts.visit_smoke import offline


def inspect_state(settings, data, revision="0003"):
    engine = engine_for(settings)
    with engine.begin() as db:
        db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        assert client_tls(db, engine.url.host)
        assert db.scalar(text("select version_num from alembic_version")) == revision
        assert sync(db, data, verify=True)["unchanged"] == 8878
        result = [
            db.execute(select(t).order_by(*t.primary_key.columns)).all()
            for t in (plans, items, sessions, actions)
        ]
    engine.dispose()
    print(
        "All 8878 rows match. Plan, item, session and task counts",
        list(map(len, result)),
        flush=True,
    )
    return result


def test_page(page, base, client, rows):
    page.on("pageerror", lambda err: print("Browser error", err.name, flush=True))
    page.set_default_timeout(60000)
    expect.set_options(timeout=90000)
    page.add_init_script("localStorage.setItem('rt.bdm','BDM009')")
    if client:

        def handle(route):
            if route.request.method != "GET":
                return route.abort()
            result = client.get(route.request.url.split(":8000")[1])
            assert result.status_code == 200
            route.fulfill(
                json=result.json(), headers={"Access-Control-Allow-Origin": "*"}
            )

        page.route("**/api/v1/**", handle)
    else:
        offline(page, rows, {})

    def link(name):
        print("Opening", name, flush=True)
        page.get_by_role("link", name=name, exact=True).first.click()

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def check(stage):
        for width in [375, 390, 768, 1280, 1440]:
            page.set_viewport_size({"width": width, "height": 920})
            page.evaluate("scrollTo(0,0)")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if width in (375, 1280):
                page.screenshot(
                    path=f"docs/screens/field-{stage}-{width}.png",
                    full_page=stage in ("saved", "detail", "scheduled")
                    and width == 1280,
                    mask=[
                        page.locator(
                            ".private:visible,.identity select,input[type=password],textarea"
                        )
                    ],
                    mask_color="#cbd5e1",
                )
        print(stage, "five widths passed", flush=True)

    page.goto(base + "/field-visits")
    cards = page.locator(".priority-card")
    expect(cards.first).to_contain_text("OA0595")
    if client:
        check("priority")
        button("Coverage and Discovery").click()
        coverage = [
            r
            for r in rows.values()
            if r.candidate == "BDM009" and r.category == "coverage"
        ]
        expect(cards.first).to_contain_text(coverage[0].outlet_code)
        page.get_by_role("searchbox").fill(coverage[-1].outlet_code)
        expect(cards).to_have_count(1)
        button("Filters").click()
        page.get_by_role("combobox", name="Schedule").select_option("Unscheduled")
        expect(cards.first).to_contain_text(coverage[-1].outlet_code)
        if page.get_by_role("link", name="Resume Visit", exact=True).count():
            link("Active Visits")
            page.get_by_text("answers saved", exact=False).wait_for()
            check("active")
            link("Resume Visit")
            page.get_by_text("Visit evidence", exact=True).wait_for()
        else:
            link("Start New Visit")
            page.get_by_role("searchbox").fill("OA0595")
            link("Start Field Visit")
            page.get_by_label("Visit mode").wait_for()
        page.locator("nav").get_by_role("link", name="Field Visits").click()
        link("Scheduled Visits")
        page.get_by_text("Demo completed", exact=False).first.wait_for()
        check("scheduled")
        link("Outlet Visit Planner")
        link("Saved Visit Plans")
        page.locator(".saved-plan").wait_for()
        page.reload()
        expect(page.locator(".saved-plan")).to_contain_text("9 remaining")
        expect(page.locator(".saved-plan")).to_contain_text("100% complete")
        check("saved")
        link("View Full Plan")
        page.get_by_text("View completed visit").wait_for()
        check("detail")
        link("View completed visit")
        page.get_by_text("Visit completed", exact=True).wait_for()
        link("Visit History")
        page.get_by_text("View visit summary", exact=False).first.click()
        page.get_by_text("Visit completed", exact=True).wait_for()
        link("Follow-ups")
        page.get_by_text("Demo: review support needs").wait_for()
        return
    # Use the actual previously scheduled date in an isolated planner replay.
    week = date(2026, 12, 28)
    body = Save(
        capacity=10,
        revision=0,
        confirm=True,
        items=[{"outlet_code": "OA0595", "day": "2026-12-29", "source": "recovery"}],
    )
    plan = prepare(
        Plan(bdm_code="BDM009", week=week, revision=0, capacity=10, items=[]),
        body,
        {"OA0595": "Inferred"},
    )
    page.route(
        "**/beat-plans?**",
        lambda route: route.fulfill(json=[plan.model_dump(mode="json")]),
    )
    page.reload()
    expect(cards.first).to_contain_text("Scheduled")
    link("Scheduled Visits")
    page.get_by_role("link", name="Start Field Visit").first.wait_for()
    check("mock-scheduled")
    link("Start Field Visit")
    page.get_by_label("Visit mode").select_option("demo")
    expect(button("Start and save visit")).to_be_disabled()
    page.get_by_label("Link to 29 Dec 2026").check()
    page.get_by_text("Early", exact=False).first.wait_for()
    page.route(
        "**/planning-settings",
        lambda r: r.fulfill(
            json={"today": "2026-12-30", "week_start": 0, "capacity": 10}
        ),
    )
    page.reload()
    page.get_by_label("Link to 29 Dec 2026").check()
    page.get_by_text("Late", exact=False).first.wait_for()
    page.get_by_label("Visit mode").select_option("demo")
    button("Start and save visit").click()
    page.get_by_text("Linked week", exact=False).first.wait_for()
    link("Field Visits")
    link("Active Visits")
    page.get_by_text("answers saved", exact=False).wait_for()
    check("replay")
    page.reload()
    link("Resume Visit")
    page.get_by_text("Visit evidence", exact=True).wait_for()
    page.once("dialog", lambda dialog: dialog.accept())
    button("Abandon visit").click()
    page.get_by_role("heading", name="Visit abandoned", exact=True).wait_for()
    link("Field Visits")
    link("Start New Visit")
    page.get_by_role("searchbox").fill("OA0595")
    link("Start Field Visit")
    page.get_by_label("Unplanned visit").check()
    page.get_by_label("Visit mode").select_option("demo")
    button("Start and save visit").click()
    page.get_by_text("Visit evidence", exact=True).wait_for()
    page.get_by_text("Unplanned", exact=False).first.wait_for()
    print(
        "Explicit linking, early and late timing, active recovery and unplanned start passed"
    )


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--live", action="store_true")
    live = args.parse_args().live
    data = load()
    original = fingerprint()
    assert all(
        f"{k}.csv {v}" in Path("scripts/snapshot.sha256").read_text()
        for k, v in original.items()
    )
    rows = {r.outlet_code: r for r in local()}
    if live:
        os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on"
        settings = Settings(_env_file=".env")
        before = inspect_state(settings, data)
    else:
        settings = Settings(database_url=None)
    app = create_app(settings)
    with (
        TestClient(app) as client,
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(FrontendHandler, directory="frontend/dist")
        ) as ui,
    ):
        if live:
            calls = []
            event.listen(
                app.state.engine,
                "before_cursor_execute",
                lambda c, cur, sql, *args: calls.append(sql.split()[0]),
            )
            root = "/api/v1/bdms/BDM009/beat-plans"
            saved = client.get(root + "?limit=100").json()
            assert calls == ["SET", "SELECT", "SELECT", "SELECT"]
            assert saved == [client.get(root + "/2026-12-28").json()]
            assert client.get(root + "?offset=1").json() == []
            print("Saved page matches single-week API. Three SELECTs.", flush=True)
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                test_page(
                    browser.new_page(),
                    f"http://127.0.0.1:{ui.server_port}",
                    client if live else None,
                    rows,
                )
                browser.close()
        finally:
            ui.shutdown()
    if live:
        assert before == inspect_state(settings, data)
    assert original == fingerprint()
    print("Field verification passed")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(
            [
                f.lineno
                for f in traceback.extract_tb(exc.__traceback__)
                if f.filename == __file__
            ]
        )
        raise SystemExit(type(exc).__name__) from None
