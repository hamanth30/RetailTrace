"""Approved read-only Phase 7 verification. Never print raw records."""

import os
import sys
import traceback
from pathlib import Path
from time import perf_counter

from fastapi.testclient import TestClient
from sqlalchemy import event

from backend.app.db import Settings
from backend.app.main import create_app
from scripts.analyze_data import fingerprint
from scripts.field_smoke import inspect_state
from scripts.import_data import load, outlets


def browser_check(client):
    import threading
    from functools import partial
    from http.server import ThreadingHTTPServer
    from urllib.parse import urlsplit

    from playwright.sync_api import sync_playwright

    from scripts.planner_smoke import FrontendHandler

    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(FrontendHandler, directory="frontend/dist")
        ) as ui,
        sync_playwright() as p,
    ):
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        page.set_default_timeout(30000)
        page.add_init_script("localStorage.setItem('rt.bdm','BDM009')")
        errors = []
        page.on("pageerror", lambda exc: errors.append(exc.name))

        def handle(route):
            req = route.request
            url = urlsplit(req.url)
            if req.method != "GET":
                errors.append("write")
                return route.abort()
            if url.path.startswith("/api/v1/"):
                result = client.get(url.path + "?" + url.query)
                assert result.status_code == 200
                return route.fulfill(
                    json=result.json(), headers={"Access-Control-Allow-Origin": "*"}
                )
            return route.continue_() if url.port == ui.server_port else route.abort()

        page.route("**/*", handle)

        def click(text):
            print("Opening", text, flush=True)
            page.get_by_role("button", name=text).first.click()

        def show(text):
            page.get_by_text(text, exact=False).filter(visible=True).first.wait_for()

        def capture(name):
            for width in (375, 390, 768, 1280, 1440):
                page.set_viewport_size({"width": width, "height": 950})
                toggle = page.get_by_role("button", name="Report filters")
                if (toggle.get_attribute("aria-expanded") == "true") != (width >= 700):
                    toggle.click()
                page.evaluate("scrollTo(0,0)")
                page.wait_for_timeout(220)
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if width in (375, 1280):
                    page.screenshot(
                        path=f"docs/screens/management-{name}-{width}.png",
                        full_page=width == 1280,
                        mask=[
                            page.locator(
                                ".private:visible,.identity select,.mg article small:has-text('Session ')"
                            )
                        ],
                        mask_color="#cbd5e1",
                    )
            print(name, "passed five widths", flush=True)

        try:
            page.goto(f"http://127.0.0.1:{ui.server_port}/management")
            show("Historical performance")
            capture("overview")
            click("High · 4")
            page.get_by_role("heading", name="High \u00b7 recovery (4)").wait_for()
            click("BDM Activity")
            show("Saved weekly plans")
            page.get_by_role("combobox", name="BDM", exact=True).select_option("BDM009")
            show("BDM activity · 1 manager")
            page.get_by_text("View saved plan").first.click()
            capture("activity")
            click("Review completion")
            page.locator(".mg article strong").filter(
                has_text="Demonstration signals"
            ).wait_for()
            click("Reset filters")
            page.locator(".mg article strong").filter(
                has_text="Incomplete evidence"
            ).wait_for()
            click("BDM Activity")
            show("Saved weekly plans")
            page.get_by_role("combobox", name="BDM", exact=True).select_option("BDM009")
            show("BDM activity \u00b7 1 manager")
            click("Visit records")
            show("BDM-reported location")
            capture("evidence")
            click("Business Insights")
            show("No completed responses")
            page.get_by_label("Session mode").select_option("demo")
            show("Not discussed · 1")
            click("Not discussed · 1")
            show("Billing discussion · Not discussed")
            capture("insights")
            click("Follow-up Monitoring")
            show("Review linked visit")
            capture("followups")
            click("Review linked visit")
            page.locator(".mg article strong").filter(
                has_text="Demonstration signals"
            ).wait_for()
            assert page.evaluate(
                "document.querySelector('.mg article').innerText.includes(new URLSearchParams(location.search).get('session'))"
            )
            click("Reset filters")
            page.locator(".mg article strong").filter(
                has_text="Incomplete evidence"
            ).wait_for()
            page.get_by_role("link", name="Field Visits", exact=True).click()
            show("Priority Outlets")
            page.get_by_role("link", name="Management Overview", exact=True).click()
            show("Historical performance")
            assert not errors
            browser.close()
        finally:
            ui.shutdown()


def verify():
    os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on"
    settings = Settings(_env_file=".env")
    data = load()
    hashes = fingerprint()
    assert all(
        f"{k}.csv {v}" in Path("scripts/snapshot.sha256").read_text()
        for k, v in hashes.items()
    )
    pins = {
        r["outlet_code"]: (r["latitude"], r["longitude"])
        for r in data[outlets].values()
    }
    for a, b in [("OA0099", "OA0818"), ("OA0169", "OA0812")]:
        assert pins[a] == pins[b] and None not in pins[a]
    before = inspect_state(settings, data)
    app = create_app(settings)
    with TestClient(app) as client:
        calls = []
        event.listen(
            app.state.engine,
            "before_cursor_execute",
            lambda c, cur, sql, *args: calls.append(sql.split()[0]),
        )

        def read(query):
            calls.clear()
            start = perf_counter()
            res = client.get("/api/v1/management/overview?" + query)
            print(
                res.status_code,
                len(calls),
                round(perf_counter() - start, 2),
                flush=True,
            )
            assert res.status_code == 200 and calls == ["SET"] + ["SELECT"] * 9
            return res.json()

        from sqlalchemy import inspect

        from backend.app.visits.schema import actions, sessions

        inspector = inspect(app.state.engine)
        for table in (sessions, actions):
            assert {c["name"] for c in inspector.get_columns(table.name)} == set(
                table.c.keys()
            )
        print("Visit and follow-up columns match")
        main = read("")
        print(
            main["history"],
            main["activity"],
            len(main["managers"]),
            main["priorities"],
            main["months"],
        )
        assert (
            len(main["managers"]) == 12
            and main["history"]["visits"] == 5904
            and main["total"] == 820
        )
        team = read("view=activity&bdm=BDM009&week=2026-12-28")
        print(team["records"][0]["metrics"])
        assert team["records"][0]["metrics"]["demos"] == 1
        assert main["history"]["positive"] == 492 and main["months"][-1]["zero"] == 6
        assert main["history"]["unique"] == 819 and main["history"]["ambiguous"] == 46
        assert len(main["months"]) == 6
        assert read("view=overview&category=recovery&band=High")["total"] == 4
        assert read("view=overview&category=coverage&band=High")["total"] == 21
        field = read("view=evidence&bdm=BDM009&status=active")["records"]
        assert (
            len(field) == 1
            and field[0]["outlet_code"] == "OA0595"
            and not field[0]["demo"]
            and not field[0]["week"]
        )
        for row in field:
            assert "latitude" not in str(row.get("location")) and "demo_code" not in row
            print(
                row["outlet_code"],
                row["classification"],
                bool(row["landmark_recorded_at"]),
                len(row["draft"]["answers"]),
                bool(row["week"]),
            )
        demo = read("view=insights&mode=demo&bdm=BDM009")
        print(demo["activity"], demo["outcomes"])
        assert (
            demo["records"][0]["landmark_recorded_at"]
            and demo["records"][0]["week"] == "2026-12-28"
        )
        tasks = read("view=followups&mode=demo&bdm=BDM009")
        assert tasks["records"][0]["session_id"] == demo["records"][0]["id"]
        if "--browser" in sys.argv:
            browser_check(client)
    assert before == inspect_state(settings, data) and hashes == fingerprint()
    print("Unchanged")


if __name__ == "__main__":
    try:
        verify()
    except Exception as exc:  # noqa: BLE001 - keep live details out of logs
        print(
            type(exc).__name__,
            [
                f.lineno
                for f in traceback.extract_tb(exc.__traceback__)
                if f.filename == __file__
            ],
        )
        sys.exit(1)
