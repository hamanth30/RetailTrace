"""CSV-backed by default. --live requires specific Phase 5 approval."""

import argparse
import os
import threading
import traceback
from collections import Counter
from datetime import time
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

import uvicorn
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import event, inspect, select, text

from backend.app.db import Settings, engine_for
from backend.app.intelligence import Profile, assemble
from backend.app.main import create_app
from backend.app.planning.schema import items, plans
from scripts.analyze_data import fingerprint
from scripts.calibrate import local
from scripts.import_data import billing, load, outlets, sync, visits
from scripts.planner_smoke import FrontendHandler, mock_routes

BASE = "http://127.0.0.1:5173/"


def examples(rows, data):
    counts = Counter((v["outlet_code"], v["visit_date"]) for v in data[visits].values())

    def first(test):
        return next(k for k, r in rows.items() if test(r))

    return {
        "primary": "OA0595",
        "cancel": "OA0361",
        "zero": "OA0101",
        "missing": first(lambda r: not r.billing.observed_months),
        "name": first(lambda r: not r.outlet_name),
        "coordinates": first(
            lambda r: data[outlets][r.outlet_code,]["latitude"] is None
        ),
        "ambiguous": first(lambda r: r.assignment == "Ambiguous"),
        "never": first(lambda r: not r.visits.count),
        "same": next(k for (k, _), n in counts.items() if n > 1),
        "long": max(rows, key=lambda k: len(rows[k].outlet_name or "")),
    }


def expected(data, rows, code):
    master = data[outlets][code,]
    events = sorted(
        (v for v in data[visits].values() if v["outlet_code"] == code),
        key=lambda v: (
            v["visit_date"],
            v["check_in"] is not None,
            v["check_in"] or time.min,
            v["visit_id"],
        ),
        reverse=True,
    )
    return assemble(
        {
            **master,
            "registered_location": all(
                master[k] is not None for k in ("latitude", "longitude")
            ),
        },
        rows[code],
        data[billing].values(),
        events,
    )


def state(settings, data):
    engine = engine_for(settings)
    with engine.begin() as conn:
        conn.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        assert set(inspect(conn).get_table_names(schema="public")) == {
            t.name for t in data
        } | {
            "beat_plans",
            "beat_plan_items",
            "alembic_version",
            "visit_sessions",
            "followups",
        }
        assert conn.scalar(text("select version_num from alembic_version")) == "0003"
        assert sync(conn, data, verify=True)["unchanged"] == 8878
        snapshot = [
            conn.execute(select(t).order_by(*t.primary_key.columns)).all()
            for t in (plans, items)
        ]
    engine.dispose()
    return snapshot


def api_checks(settings, data, rows, cases):
    app = create_app(settings)
    with TestClient(app) as client:
        calls = []
        event.listen(
            app.state.engine,
            "before_cursor_execute",
            lambda c, cur, sql, *args: calls.append(sql.split()[0]),
        )
        for code in set(cases.values()):
            calls.clear()
            resp = client.get("/api/v1/outlets/" + code + "/intelligence")
            assert resp.status_code == 200
            assert Profile.model_validate(resp.json()) == expected(data, rows, code)
            assert calls == ["SET"] + ["SELECT"] * 4
        plan = client.get("/api/v1/bdms/BDM009/beat-plans/2026-12-28").json()
        assert plan["revision"] in (3, 4) and plan["capacity"] == 10
        stops = {s["outlet_code"]: s for s in plan["items"]}
        assert set(stops) == {"OA0595", "OA0361"}
        assert (
            stops["OA0595"]["day"] == "2026-12-29"
            and stops["OA0595"]["status"] == "planned"
        )
        assert [h["action"] for h in stops["OA0361"]["history"]] == [
            "rescheduled",
            "cancelled",
        ]
        assert stops["OA0361"]["status"] == "cancelled"
        print(
            "Profiles match CSV including ordered timelines. SET + 4 SELECT each. Demo plan checked."
        )


def browser(page, live, data, rows, cases):
    page.set_default_timeout(18000)
    expect.set_options(timeout=18000)
    if not live:
        mock_routes(page)

        def respond(route):
            code = route.request.url.split("/")[-2]
            route.fulfill(
                json=expected(data, rows, code).model_dump(mode="json"),
                headers={"Access-Control-Allow-Origin": "*"},
            )

        page.route("**/intelligence", respond)
    page.route(
        "**/api/v1/**",
        lambda route: (
            route.fallback() if route.request.method == "GET" else route.abort()
        ),
    )
    page.goto(BASE)
    page.get_by_role("combobox").select_option("BDM009")
    page.get_by_role("button", name="Next week").click()
    if live:
        page.get_by_text("Saved", exact=True).wait_for()

    def outlet(code):
        page.get_by_role("link", name="Open outlet " + code).click()

    outlet("OA0595")
    loc = page.locator
    expect(loc(".periods")).to_contain_text("2,212,000")
    expect(loc(".periods")).to_contain_text("806,000")
    expect(loc(".change")).to_contain_text("-63.56%")
    expect(loc(".brief")).to_contain_text("56 days")
    expect(loc(".timeline article")).to_have_count(2)
    expect(loc(".profile .tag")).to_contain_text("81.78")
    expect(loc(".prepare li")).to_have_count(5)
    if live:
        expect(loc(".beat-context")).to_contain_text("29 Dec 2026")
    else:
        expect(loc(".beat-context")).to_contain_text("No Visits Scheduled")
    loc(".brief summary").click()
    expect(loc(".why")).to_contain_text("Rank 1")

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

    for width in [375, 390, 768, 1280, 1440]:
        page.set_viewport_size({"width": width, "height": 940})
        page.wait_for_function(
            "Math.abs(document.querySelector('.plot svg').getBoundingClientRect().width-document.querySelector('.plot').clientWidth)<2"
        )
        fits()
        expect(loc(".stripMonths span")).to_have_count(6)
        if width in (375, 1280):
            page.evaluate("scrollTo(0,0)")
            page.screenshot(
                path=f"docs/screens/profile-{width}.png",
                full_page=True,
                style="aside { visibility:hidden }" if width == 375 else "",
                mask=[
                    loc(".identity select,.private:visible,.timeline article p:visible")
                ],
                mask_color="#cbd5e1",
            )
        print(width, "passed", flush=True)
    page.get_by_role("button", name="Units", exact=True).click()
    page.get_by_text("Back to Dashboard").click()
    outlet("OA0595")
    page.reload()
    loc(".beat-context a").click()
    if live:
        outlet("OA0361")
        expect(loc(".beat-context")).to_contain_text("Moved from")
        expect(loc(".beat-context")).to_contain_text("Cancelled")
    else:
        page.get_by_role("link", name="Dashboard", exact=True).click()
        page.get_by_role("button", name="Schedule Visit").first.click()
        page.get_by_label("Visit date", exact=True).select_option(index=1)
        page.get_by_role("button", name="Add to draft").click()
        page.get_by_role("link", name="Outlet Visit Planner").click()
        outlet("OA0595")
        expect(loc(".beat-context")).to_contain_text("Unsaved draft")
        expect(loc(".beat-context")).to_contain_text("29 Dec 2026")
        loc(".beat-context a").click()
        page.get_by_role("button", name="Remove", exact=True).click()
    page.get_by_role("link", name="Outlets", exact=True).click()
    page.get_by_placeholder("Search name or code").fill("OA0595")
    outlet("OA0595")
    loc(".profile").wait_for()
    page.set_viewport_size({"width": 375, "height": 860})
    for kind, code in cases.items():
        page.goto(BASE + "outlets/" + code)
        loc(".profile").wait_for()
        fits()
        if kind == "name":
            expect(loc(".profile h1")).to_have_text(code)
        if kind == "never":
            expect(loc(".timeline article")).to_have_count(0)
        if kind == "missing":
            expect(loc(".stripMonths .gap")).to_have_count(6)
        if kind == "zero":
            loc(".stripMonths .zero").first.wait_for()
    page.route("**/intelligence", lambda route: route.abort(), times=1)
    page.goto(BASE + "outlets/OA0595")
    page.get_by_role("button", name="Retry").click()
    loc(".profile").wait_for()
    page.goto(BASE + "outlets/bad")
    page.get_by_text("Outlet unavailable").wait_for()
    print("Navigation, refresh, empty states and invalid code passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    live = parser.parse_args().live
    hashes = fingerprint()
    assert all(
        f"{k}.csv {v}" in Path("scripts/snapshot.sha256").read_text()
        for k, v in hashes.items()
    )
    data = load()
    rows = {r.outlet_code: r for r in local()}
    cases = examples(rows, data)
    print(cases, flush=True)
    if live:
        os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on"
        settings = Settings(_env_file=".env")
        before = state(settings, data)
        api_checks(settings, data, rows, cases)
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(settings), host="127.0.0.1", port=8000, access_log=False
            )
        )
        threading.Thread(target=server.run, daemon=True).start()
    with ThreadingHTTPServer(
        ("127.0.0.1", 5173), partial(FrontendHandler, directory="frontend/dist")
    ) as ui:
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                edge = p.chromium.launch(channel="msedge", headless=True)
                browser(
                    edge.new_page(viewport={"width": 375, "height": 940}),
                    live,
                    data,
                    rows,
                    cases,
                )
                edge.close()
        finally:
            ui.shutdown()
            if live:
                server.should_exit = True
                assert before == state(settings, data)
                print("8878 unchanged, schema 0003 and all plans identical")
            assert fingerprint() == hashes


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        lines = [
            f.lineno
            for f in traceback.extract_tb(exc.__traceback__)
            if f.filename == __file__
        ]
        raise SystemExit(f"Check failed at {lines} ({type(exc).__name__})") from None
