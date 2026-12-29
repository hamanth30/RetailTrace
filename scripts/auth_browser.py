"""Offline by default. --live requires separate authorization for two logins."""

import secrets
import subprocess
import sys
import threading
import traceback
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from backend.app.db import Settings
from backend.app.main import create_app
from scripts.analyze_data import fingerprint
from scripts.field_smoke import inspect_state
from scripts.import_data import load
from scripts.planner_smoke import FrontendHandler, mock_routes


def check(page, base, client=None):
    page.set_default_timeout(15000)
    page.on("pageerror", lambda e: print(e.name, flush=True))
    page.on(
        "framenavigated",
        lambda frame: print("route", urlsplit(frame.url).path, flush=True),
    )
    mode = None
    errors = []
    page.on("pageerror", lambda e: errors.append(e.name))
    if not client:
        from backend.tests.test_management import run, source

        data = source.__wrapped__()
        mock_routes(page)

        def management(route):
            from urllib.parse import parse_qsl

            route.fulfill(
                json=run(
                    data, **dict(parse_qsl(urlsplit(route.request.url).query))
                ).model_dump(mode="json")
            )

        page.route("**/management/overview**", management)

    def handle(route):
        nonlocal mode
        req = route.request
        url = urlsplit(req.url)
        if (
            url.path.startswith("/api/v1/")
            and req.method != "GET"
            and url.path
            not in ("/api/v1/auth/login", "/api/v1/auth/logout", "/api/v1/auth/demo")
        ):
            errors.append("unexpected mutation")
            return route.abort()
        if client and url.path.startswith("/api/v1/"):
            if (
                req.method == "GET"
                and req.url.endswith("/auth/me")
                and client.cookies.get("rt_session")
            ):
                assert "rt_session=" in req.all_headers().get("cookie", "")
            res = client.request(
                req.method,
                url.path + "?" + url.query,
                content=req.post_data,
                headers={
                    k: v
                    for k, v in req.headers.items()
                    if k in ("x-retailtrace", "content-type", "origin")
                },
            )
            return route.fulfill(
                status=res.status_code,
                json=res.json(),
                headers={"Set-Cookie": res.headers["set-cookie"]}
                if "set-cookie" in res.headers
                else {},
            )
        if url.path.startswith("/api/v1/auth/"):
            if url.path.endswith("/profiles"):
                return route.fulfill(json=data[3])
            if url.path.endswith("/demo"):
                mode = req.post_data_json["bdm_code"].lower()
            if url.path.endswith("/login"):
                mode = req.post_data_json["username"]
            if url.path.endswith("/logout"):
                mode = None
                return route.fulfill(json={})
            if not mode:
                return route.fulfill(status=401, json={})
            return route.fulfill(
                json={
                    "username": mode,
                    "user_id": mode,
                    "role": "manager" if mode == "manager" else "bdm",
                    "bdm_code": "BDM009",
                    "display_name": "BDM009",
                    "territory": "Trichy",
                }
            )
        return route.fallback() if url.port == urlsplit(base).port else route.abort()

    page.route("**/*", handle)

    def capture(name):
        for w in [375, 390, 768, 1280, 1440]:
            page.set_viewport_size({"width": w, "height": 920})
            page.wait_for_timeout(200)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if w in (375, 1280):
                page.screenshot(
                    path=f"docs/screens/auth-{name}-{w}.png",
                    mask=[
                        page.locator(
                            ".private,.card h3,.mg article small,.account span,.identity select"
                        )
                    ],
                    mask_color="#cbd5e1",
                )
        print(name, "five widths", flush=True)

    page.goto(base + "/management")
    page.locator("select[name=bdm_code]").wait_for()
    page.locator("select[name=bdm_code] option").nth(12).wait_for(state="attached")
    assert not page.locator("#pass").count()
    capture("login")
    page.get_by_text("Manager Login", exact=True).click()
    page.get_by_text("Back to BDM Login", exact=True).click()
    assert not page.locator("#pass").count()
    for name in ("bdm009", "manager"):
        if name == "bdm009":
            assert page.locator("select[name=bdm_code] option").count() == 13
            page.locator("select[name=bdm_code]").select_option("BDM009")
            page.get_by_text("Continue to Dashboard").click()
        else:
            page.get_by_text("Manager Login", exact=True).click()
            capture("manager-login")
            username = input("Manager ID: ") if client else name
            page.get_by_label("Username").fill(username)
            page.locator("#pass").fill(
                secrets.token_urlsafe() if not client else retrieve(name)
            )
            page.get_by_role("button", name="Sign In").click()
        manager = name == "manager"
        target = "/management" if manager else "/"
        page.wait_for_url(base + target)
        page.wait_for_timeout(1200)
        print(
            "Dashboard",
            page.locator("h1").count(),
            page.locator(".feedback").count(),
            flush=True,
        )
        page.get_by_text(
            "Historical performance" if manager else "Weekly Visit Plan", exact=False
        ).first.wait_for()
        capture("manager" if manager else "bdm")
        page.reload()
        page.get_by_text(
            "Logout" if manager else "Exit Demo", exact=True
        ).first.wait_for()
        page.get_by_text(
            "Historical performance" if manager else "Weekly Visit Plan", exact=False
        ).first.wait_for()
        page.goto(base + ("/field-visits" if manager else "/management"))
        page.wait_for_url(base + target)
        if not manager:
            assert not page.locator('nav a[href="/management"]').count()
            if client:
                for path in (
                    "management/overview",
                    "bdms/BDM001/visits",
                    "bdms/BDM001/beat-plans",
                    "bdms/BDM001/followups",
                ):
                    assert client.get("/api/v1/" + path).status_code == 403
                page.goto(base + "/beat/saved")
                page.locator(".saved-plan").wait_for()
                page.goto(base + "/field-visits")
                page.get_by_text("Resume Visit").first.click()
                page.get_by_text("Visit evidence", exact=True).wait_for()
        else:
            assert not page.locator('nav a[href="/field-visits"]').count()
            if client:
                assert (
                    client.post(
                        "/api/v1/visits", json={}, headers={"X-RetailTrace": "1"}
                    ).status_code
                    == 403
                )
                page.goto(base + "/management?view=evidence")
                page.get_by_text("BDM-reported location").first.wait_for()
        page.once("dialog", lambda d: d.accept())
        page.get_by_text("Logout" if manager else "Exit Demo", exact=True).first.click()
        page.locator("select[name=bdm_code]").wait_for()
        if client:
            assert client.get("/api/v1/auth/me").status_code == 401
    if not client:
        manager = False
        mode = "bdm009"
        page.goto(base + "/")
        page.get_by_text("Logout" if manager else "Exit Demo", exact=True).wait_for()
        mode = None
        page.reload()
        page.locator("select[name=bdm_code]").wait_for()
    assert not errors


def retrieve(name):
    if name == "manager":
        from getpass import getpass

        if not sys.stdin.isatty():
            raise RuntimeError
        return getpass("Manager password: ")
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            """
 $ErrorActionPreference='Stop'
 Add-Type -AssemblyName System.Security
 $blob=[Convert]::FromBase64String([IO.File]::ReadAllText('.private/accounts.dpapi'))
 $json=[Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect($blob,$null,'CurrentUser'))
 [Console]::Write(($json|ConvertFrom-Json)."""
            + name
            + ")",
        ],
        capture_output=True,
        check=True,
    ).stdout.decode()


def main():
    live = "--live" in sys.argv
    if live:
        settings = Settings(_env_file=".env")
        data = load()
        hashes = fingerprint()
        before = inspect_state(settings, data, "0004")
    with (
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(FrontendHandler, directory="frontend/dist")
        ) as ui,
        sync_playwright() as p,
    ):
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            browser = p.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page()
            base = f"http://127.0.0.1:{ui.server_port}"
            if live:
                with TestClient(
                    create_app(settings), base_url=base, client=("127.0.0.1", 50000)
                ) as client:
                    check(page, base, client)
            else:
                check(page, base)
            browser.close()
        finally:
            ui.shutdown()
    if live:
        assert (
            before == inspect_state(settings, data, "0004") and hashes == fingerprint()
        )
    print("Passed", "live" if live else "offline")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(
            type(exc).__name__,
            [
                f.lineno
                for f in traceback.extract_tb(exc.__traceback__)
                if f.filename == __file__
            ],
        )
        sys.exit(1)
