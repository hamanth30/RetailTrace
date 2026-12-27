"""Read-only post-save checks for the approved BDM009 demonstration, with name masks."""

import threading
from functools import partial
from http.server import ThreadingHTTPServer

import uvicorn
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import text

from backend.app.db import Settings, engine_for
from backend.app.main import create_app
from scripts.analyze_data import fingerprint
from scripts.import_data import load, sync
from scripts.planner_smoke import FrontendHandler


def main():
    settings = Settings(_env_file=".env")
    hashes = fingerprint()
    original = load()
    with engine_for(settings).begin() as conn:
        conn.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        report = sync(conn, original, verify=True)
        if report["unchanged"] != 8878 or fingerprint() != hashes:
            raise SystemExit("Source mismatch")
        print("8,878 records match all four originals after the plan changes.")
    api = uvicorn.Server(
        uvicorn.Config(
            create_app(settings), host="127.0.0.1", port=8000, access_log=False
        )
    )
    with ThreadingHTTPServer(
        ("127.0.0.1", 5173), partial(FrontendHandler, directory="frontend/dist")
    ) as ui:
        threading.Thread(target=api.run, daemon=True).start()
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                page = browser.new_page(viewport={"width": 375, "height": 950})
                page.set_default_timeout(45000)
                expect.set_options(timeout=45000)
                page.goto("http://127.0.0.1:5173/")
                page.get_by_role("combobox").select_option("BDM009")
                page.get_by_role("button", name="Next week").click()
                page.get_by_text("Saved", exact=True).wait_for()
                card = page.locator(".card").filter(has_text="OA0595")
                expect(card.get_by_role("button", name="In plan")).to_be_disabled()
                page.get_by_role("link", name="Outlet Visit Planner").click()
                page.get_by_text("Cancelled", exact=True).wait_for()
                expect(page.locator(".day article")).to_have_count(2)
                expect(page.locator(".capacity")).to_contain_text("1 / 10")
                page.evaluate("scrollTo(0,0)")
                page.screenshot(
                    path="docs/screens/saved-375.png",
                    full_page=True,
                    mask=[page.locator(".identity select,.card h3,.day input")],
                    mask_color="#cbd5e1",
                )
                print("Mobile navigation, duplicate guard and saved state verified.")
                browser.close()
        finally:
            api.should_exit = True
            ui.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 - never echo private browser output
        import traceback

        lines = [
            f.lineno
            for f in traceback.extract_tb(error.__traceback__)
            if f.filename == __file__
        ]
        raise SystemExit(
            f"Read-only check failed at {lines}: {type(error).__name__}"
        ) from None
