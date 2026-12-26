"""Local smoke check. Only --live loads the approved backend configuration."""

import argparse
import threading
from datetime import date
from decimal import Decimal
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import uvicorn
from playwright.sync_api import sync_playwright

from backend.app.db import Settings
from backend.app.main import create_app


def live_check(page, settings):
    from scripts.import_data import billing, load, outlets

    source = load()

    def get(path, expected=200):
        response = page.request.get(
            "http://127.0.0.1:8000" + settings.api_prefix + path
        )
        if response.status != expected:
            raise SystemExit(f"Unexpected status {response.status} for {path}")
        return response.json()

    assert get("/health") == {"status": "ok"}
    assert get("/ready") == {"status": "ready"}
    assert len(get("/bdms")) == 12
    assert get("/bdms/BDM009")["bdm_code"] == "BDM009"
    rows = [
        r
        for offset in range(0, 820, 100)
        for r in get(f"/outlets?limit=100&offset={offset}")
    ]
    assert len(rows) == 820 and {(r["outlet_code"],) for r in rows} == set(
        source[outlets]
    )
    assert sum(r["assignment"] == "Ambiguous" for r in rows) == 46
    assert sum(r["assignment"] == "Inferred" for r in rows) == 774
    for code in ("OA0595", "OA0099", "OA0818", "OA0169", "OA0812"):
        record = get("/outlets/" + code)
        assert record["outlet_name"] == source[outlets][code,]["outlet_name"]
        assert record["outlet_code"] == code
    bills = get("/outlets/OA0595/billing")
    for month in (6, 7):
        day = date(2026, month, 1)
        row = next(r for r in bills if r["month"] == str(day))
        original = source[billing]["OA0595", day]
        assert (
            Decimal(row["value"]) == original["value"]
            and row["units"] == original["units"]
        )
    assert any(
        v["visit_id"] == "V05591" and v["bdm_code"] == "BDM009"
        for v in get("/outlets/OA0595/visits")
    )
    get("/bdms/invalid", 422)
    get("/outlets/invalid", 422)
    get("/outlets?limit=101", 422)
    get("/outlets/OA9999", 404)
    candidates = get("/bdms/BDM009/outlets?limit=100")
    assert len(candidates) == 73
    print(
        "All nine endpoints passed. 820 outlets, 774 inferred, 46 ambiguous. Demo records and billing verified."
    )
    for width in (375, 1280):
        page.set_viewport_size({"width": width, "height": 812})
        page.goto("http://127.0.0.1:5173/")
        if not page.evaluate("localStorage.getItem('rt.bdm')"):
            page.get_by_role("combobox").select_option("BDM009")
        page.get_by_role("link", name="Outlets").click()
        listed = set()
        for offset in range(0, len(candidates), 6):
            if offset:
                page.get_by_role("button", name="Next", exact=True).click()
            page.get_by_text(f"Page {offset // 6 + 1} of 13", exact=True).wait_for()
            listed.update(
                page.locator(
                    ".cards article > div:first-child > small"
                ).all_text_contents()
            )
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
        assert listed == {r["outlet_code"] for r in candidates}
        print("Directory passed at", width, "px, all 73 records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    live = parser.parse_args().live
    settings = Settings(_env_file=".env") if live else Settings(database_url=None)
    if live and (not settings.database_url or not __debug__):
        raise SystemExit("Live check requires configuration and enabled assertions")
    api = uvicorn.Server(
        uvicorn.Config(
            create_app(settings),
            host="127.0.0.1",
            port=8000,
            access_log=False,
        )
    )
    with ThreadingHTTPServer(
        ("127.0.0.1", 5173),
        partial(SimpleHTTPRequestHandler, directory="frontend/dist"),
    ) as ui:
        threading.Thread(target=api.run, daemon=True).start()
        threading.Thread(target=ui.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(channel="msedge", headless=True)
                page = browser.new_page(viewport={"width": 375, "height": 812})
                if live:
                    live_check(page, settings)
                    browser.close()
                    return
                for width in [375, 1280]:
                    page.set_viewport_size({"width": width, "height": 812})
                    with page.expect_response(
                        lambda r: "/api/v1/bdms" in r.url, timeout=6000
                    ) as response:
                        page.goto("http://127.0.0.1:5173/")
                    assert response.value.status == 503
                    page.get_by_text("Directory unavailable").wait_for(timeout=5000)
                    assert page.evaluate("document.body.scrollWidth <= innerWidth")
                    with page.expect_response(
                        lambda r: "/api/v1/bdms" in r.url, timeout=6000
                    ) as retry:
                        page.get_by_role("button", name="Retry").click()
                    assert retry.value.status == 503
                    page.get_by_text("Directory unavailable").wait_for(timeout=5000)
                browser.close()
                print("Setup state passed at both widths")
        finally:
            api.should_exit = True
            ui.shutdown()


if __name__ == "__main__":
    main()
