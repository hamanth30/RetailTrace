"""Offline by default. Live modes require separate project approvals."""

import argparse
import os
import socket
import threading
import traceback
from datetime import UTC, date, datetime
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import uvicorn
from fastapi.encoders import jsonable_encoder
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import inspect, select, text

from backend.app.db import Settings, engine_for
from backend.app.domain.preparation import prepare
from backend.app.main import create_app
from backend.app.planning.schema import items, plans
from backend.app.visits.evidence import demo_code
from backend.app.visits.models import Change, Draft, Start
from backend.app.visits.schema import actions, sessions
from backend.app.visits.service import changes, eligible, public
from scripts.analyze_data import fingerprint
from scripts.calibrate import local
from scripts.check_db import client_tls
from scripts.import_data import load, outlets, sync
from scripts.planner_smoke import FrontendHandler, mock_routes

BASE = "http://127.0.0.1:5173"
WEEK = date(2026, 12, 28)


def inspect_state(settings, data):
    engine = engine_for(settings)
    with engine.begin() as db:
        db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        assert client_tls(db, engine.url.host)
        assert sync(db, data, verify=True)["unchanged"] == 8878
        revision = db.scalar(text("select version_num from alembic_version"))
        tables = [plans, items] + ([sessions, actions] if revision == "0003" else [])
        assert set(inspect(db).get_table_names(schema="public")) == {
            t.name for t in [*tables, *data]
        } | {"alembic_version"}
        result = [
            [
                dict(r)
                for r in db.execute(
                    select(t).order_by(*t.primary_key.columns)
                ).mappings()
            ]
            for t in tables
        ]
        assert len(result[0]) == 1 and len(result[1]) == 2
        header = result[0][0]
        assert (
            header["bdm_code"] == "BDM009"
            and header["week"] == WEEK
            and header["capacity"] == 10
        )
        assert {r["outlet_code"]: r["status"] for r in result[1]} == {
            "OA0595": "planned",
            "OA0361": "cancelled",
        }
        assert result[1][1]["day"] == date(2026, 12, 29)
        print("TLS, 8878 unchanged, matching plan, revision", revision, flush=True)
    engine.dispose()
    return result


def offline(page, rows, pins):
    mock_routes(page)
    memory = {}

    def respond(route):
        request = route.request
        parts = urlsplit(request.url).path.split("/api/v1/")[1].split("/")
        now = datetime.now(UTC)
        if parts[0] == "bdms":
            return route.fulfill(
                json=[
                    jsonable_encoder(public(v))
                    for v in memory.values()
                    if v["bdm_code"] == parts[1]
                ]
            )
        if request.method == "POST":
            body = Start.model_validate(request.post_data_json)
            rec = rows[body.outlet_code]
            eligible(rec, body)
            uid = str(uuid4())
            row = memory[uid] = {
                **body.model_dump(exclude={"acknowledge"}),
                "status": "active",
                "id": uid,
                "demo": body.demo,
                "revision": 1,
                "started_at": now,
                "checklist": prepare(rec).model_dump(),
                "draft": Draft().model_dump(),
                "landmark_text": None,
                "location_description": None,
                "landmark_recorded_at": None,
                "location": None,
                "identity": None,
                "classification": "Demonstration incomplete"
                if body.demo
                else "Incomplete evidence",
            }
        else:
            row = memory[parts[1]]
            if request.method == "PUT":
                update = Change.model_validate(request.post_data_json)
                row.update(changes(row, update, Settings(database_url=None), pins, now))
                if update.location:
                    print("Browser evidence", row["location"]["result"], flush=True)
        route.fulfill(json=jsonable_encoder(public(row)))

    page.route("**/api/v1/visits**", respond)
    page.route("**/bdms/*/visits**", respond)


def run(page, mode, rows, pins, port):
    live = mode != "offline"
    page.on(
        "response",
        lambda r: (
            print("HTTP", r.request.method, r.status, flush=True)
            if r.status >= 400
            else None
        ),
    )
    page.set_default_timeout(30000)
    expect.set_options(timeout=30000)
    if not live:
        offline(page, rows, pins)
    else:
        # Keep the user's local API untouched. Only this browser uses the test listener.
        page.add_init_script(
            r"""
        const request = window.fetch.bind(window);
        window.fetch = (url, options) => request(
          typeof url === 'string' ? url.replace(/^http:\/\/127[.]0[.]0[.]1:8000\/api\//, 'http://127.0.0.1:PORT/api/') : url,
          options);
        """.replace("PORT", str(port))
        )
        writes = []

        def protect(route):
            req = route.request
            if urlsplit(req.url).port != port:
                return route.abort()
            if req.method in ("GET", "OPTIONS"):
                return route.continue_()
            if mode == "demo":
                path = urlsplit(req.url).path
                body = req.post_data_json
                if (
                    not writes
                    and req.method == "POST"
                    and path == "/api/v1/visits"
                    and body
                    == {
                        "bdm_code": "BDM009",
                        "outlet_code": "OA0595",
                        "demo": True,
                        "week": "2026-12-28",
                        "acknowledge": False,
                    }
                ):
                    writes.append("start")
                    return route.continue_()
                if (
                    writes
                    and req.method == "PUT"
                    and path == "/api/v1" + urlsplit(page.url).path
                    and body["action"] in ("save", "complete")
                    and "complete" not in writes
                ):
                    writes.append(body["action"])
                    return route.continue_()
            return route.abort()

        page.route("**/api/v1/**", protect)
    page.add_init_script("localStorage.setItem('rt.bdm','BDM009')")

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def contains(value):
        page.get_by_text(value, exact=False).first.wait_for()

    def widths(stage):
        for width in (375, 390, 768, 1280, 1440):
            page.set_viewport_size({"width": width, "height": 930})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if width in (375, 1280) and (not live or mode == "demo"):
                page.screenshot(
                    path=f"docs/screens/visit-{stage}-{width}.png",
                    full_page=True,
                    style="aside{visibility:hidden}" if width == 375 else "",
                    mask=[
                        page.locator(
                            ".identity select,.private:visible,code,input:visible,textarea:visible"
                        )
                    ],
                    mask_color="#cbd5e1",
                )
        page.set_viewport_size({"width": 375, "height": 930})

    if live:
        page.goto(BASE + "/beat?week=2026-12-28")
        card = page.locator(".day article").filter(has_text="OA0595")
        card.wait_for()
        if mode == "read":
            if card.get_by_text("Start or resume visit").count():
                card.get_by_text("Start or resume visit").click()
                page.get_by_label("Visit mode").wait_for()
                contains("Link to 29 Dec 2026")
                page.go_back()
                card.wait_for()
            card.get_by_role("link", name="Open outlet OA0595").click()
            contains("81.78")
            contains("App visits")
            page.get_by_role("link", name="My follow-ups").click()
            page.locator(".guided h1").wait_for()
            return
        card.get_by_text("Start or resume visit").click()
    else:
        page.goto(BASE + "/visits/OA0595")
        page.get_by_label("Visit mode").select_option("field")
        button("Start and save visit").click()
        contains("Visit evidence")
        cdp = page.context.new_cdp_session(page)
        cdp.send(
            "Browser.setPermission",
            {
                "permission": {"name": "geolocation"},
                "setting": "denied",
                "origin": BASE,
            },
        )
        button("Capture and save location").click()
        contains("denied")
        page.get_by_label("Nearby landmark").fill("Demo landmark")
        button("Save location details").click()
        contains("BDM-reported landmark")
        contains("Incomplete evidence")
        lat, lon = pins["OA0099"]
        page.context.set_geolocation({"latitude": lat, "longitude": lon, "accuracy": 5})
        cdp.send(
            "Browser.setPermission",
            {
                "permission": {"name": "geolocation"},
                "setting": "granted",
                "origin": BASE,
            },
        )
        page.context.grant_permissions(["geolocation"], origin=BASE)
        page.reload()
        button("Capture and save location").click()
        contains("outside")
        page.once("dialog", lambda dialog: dialog.accept())
        button("Abandon visit").click()
        contains("Visit abandoned")
        page.goto(BASE + "/outlets")
        page.get_by_role("searchbox").fill("OA0595")
        page.locator(".card").filter(has_text="OA0595").get_by_text(
            "Start or resume visit"
        ).click()
    if live:
        page.get_by_label("Link to 29 Dec 2026").check()
    page.get_by_label("Visit mode").select_option("demo")
    button("Start and save visit").click()
    contains("Visit evidence")
    button("Save simulated location").click()
    contains("Draft saved")
    if not live:
        page.get_by_label("Counter code").fill(demo_code("OA0099"))
        button("Check and save code").click()
        contains("simulated mismatch")
    page.get_by_label("Counter code").fill(demo_code("OA0595"))
    button("Check and save code").click()
    contains("Demonstration signals")
    page.get_by_label("Nearby landmark").fill("Demo landmark")
    page.get_by_label("Specific shop location").fill("Demo entrance")
    button("Save location details").click()
    contains("BDM-reported landmark")
    page.reload()
    expect(page.get_by_label("Nearby landmark")).to_have_value("Demo landmark")
    expect(page.get_by_label("Specific shop location")).to_have_value("Demo entrance")
    widths("evidence")
    button("Save and continue").click()
    for i in range(1, 6):
        contains(f"Question {i} of 5")
        if i == 2:
            button("Back").click()
            expect(page.get_by_label("Reported outcome")).to_have_value("Not discussed")
            if not live:
                page.reload()
                button("Save and continue").click()
                expect(page.get_by_label("Reported outcome")).to_have_value(
                    "Not discussed"
                )
            button("Save and continue").click()
            contains("Question 2 of 5")
        page.get_by_label("Reported outcome").select_option("Not discussed")
        page.get_by_label("Discussion notes").fill("Demo only")
        button("Save and continue").click()
    button("Add follow-up").click()
    page.get_by_label("Action description").fill("Demo: review support needs")
    page.get_by_label("Due date").fill("2026-12-30")
    button("Save and review").click()
    contains("Review visit")
    widths("review")
    page.once("dialog", lambda dialog: dialog.accept())
    button("Complete visit").click()
    contains("Visit completed")
    expect(button("Complete visit")).to_have_count(0)
    page.reload()
    contains("Visit completed")
    contains("Demo entrance")
    widths("summary")
    if live:
        assert writes.count("complete") == 1
        contains("Demo stop completed")
        page.locator("nav").get_by_role("link",name="Outlet Visit Planner").click()
        contains("Demo completed")
        page.get_by_role("link", name="Open outlet OA0595").click()
        contains("Completed demo")
        page.get_by_role("link", name="My follow-ups").click()
        contains("Demo: review support needs")
    print(
        "Five widths, evidence, recovery, review, completion and summary passed", mode
    )


def main():
    if not __debug__:
        raise SystemExit("Checks require enabled assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode", choices=["offline", "read", "demo", "audit"], default="offline"
    )
    mode = parser.parse_args().mode
    hashes = fingerprint()
    assert all(
        f"{k}.csv {v}" in Path("scripts/snapshot.sha256").read_text()
        for k, v in hashes.items()
    )
    data = load()
    rows = {r.outlet_code: r for r in local()}
    pins = {
        k: (float(r["latitude"]), float(r["longitude"]))
        for (k,), r in data[outlets].items()
        if r["latitude"] is not None and r["longitude"] is not None
    }
    assert pins["OA0099"] == pins["OA0818"] and pins["OA0169"] == pins["OA0812"]
    port = None
    if mode != "offline":
        settings = Settings(_env_file=".env")
        if mode != "demo":
            os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on"
        before = inspect_state(settings, data)
        if mode == "audit":
            return
        assert len(before) == 4
        if mode == "demo":
            assert before[0][0]["revision"] == 3 and not before[2] and not before[3]
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        api = uvicorn.Server(
            uvicorn.Config(
                create_app(settings),
                host="127.0.0.1",
                port=port,
                access_log=False,
                log_level="warning",
            )
        )
        threading.Thread(
            target=api.run, kwargs={"sockets": [listener]}, daemon=True
        ).start()
    with ThreadingHTTPServer(
        ("127.0.0.1", 5173), partial(FrontendHandler, directory="frontend/dist")
    ) as ui:
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                run(
                    browser.new_page(viewport={"width": 375, "height": 930}),
                    mode,
                    rows,
                    pins,
                    port,
                )
                browser.close()
        finally:
            ui.shutdown()
            assert hashes == fingerprint()
            if mode != "offline":
                api.should_exit = True
                after = inspect_state(settings, data)
                if mode == "read":
                    assert before == after
                else:
                    assert before[1] == after[1]
                    print(
                        "Header",
                        after[0][0]["revision"],
                        "sessions",
                        len(after[2]),
                        "actions",
                        len(after[3]),
                    )
                    assert (
                        after[0][0]["revision"] == 4
                        and len(after[2]) == len(after[3]) == 1
                    )
                    v = after[2][0]
                    assert (
                        v["demo"]
                        and v["week"] == WEEK
                        and v["status"] == "completed"
                        and v["outlet_code"] == "OA0595"
                    )
                    assert (
                        after[3][0]["session_id"] == v["id"]
                        and after[3][0]["status"] == "open"
                    )
                    assert (
                        v["landmark_text"] == "Demo landmark"
                        and v["location_description"] == "Demo entrance"
                    )
                    assert (
                        len(v["draft"]["answers"]) == 5
                        and v["location"]["latitude"] is None
                    )
                    assert (
                        v["bdm_code"] == "BDM009"
                        and v["identity"]["result"] == "simulated match"
                    )
                    assert (
                        v["location"]["outcome"] == "simulated"
                        and v["location"]["longitude"] is None
                    )
                    assert (
                        v["landmark_recorded_at"] and v["ended_at"] >= v["started_at"]
                    )
                    assert all(
                        a == {"outcome": "Not discussed", "notes": "Demo only"}
                        for a in v["draft"]["answers"].values()
                    )
                    assert after[3][0][
                        "description"
                    ] == "Demo: review support needs" and after[3][0]["due"] == date(
                        2026, 12, 30
                    )
                    print("Verified single demo completion, both beat items unchanged.")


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
