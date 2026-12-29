"""Single local service. Smoke mode requires approval for database reads."""

import argparse
import os
import re
import socket
import threading
import time

import httpx
import uvicorn
from dotenv import load_dotenv
from sqlalchemy import event
from sqlalchemy.engine import Engine


def check(url):
    with httpx.Client(
        base_url=url, trust_env=False, timeout=40, headers={"X-RetailTrace": "1"}
    ) as client:

        def get(path, status=200):
            response = client.get(path)
            if response.status_code != status:
                raise SystemExit(f"{path} returned {response.status_code}")
            return response

        get("/api/v1/health")
        print("Health OK", flush=True)
        page = get("/").text
        assets = re.findall(r'"/assets/([^"]+)"', page)
        if not assets:
            raise SystemExit("Missing frontend assets")
        for asset in assets:
            get("/assets/" + asset)
        for path in (
            "login",
            "management",
            "outlets/OA0595",
            "beat",
            "beat/saved",
            "field-visits",
            "visits/OA0595",
            "visit-history",
            "followups",
        ):
            if get("/" + path).text != page:
                raise SystemExit("SPA mismatch")
        get("/api/v1/unknown", 404)
        get("/api/v1/management/overview", 401)
        get("/api/v1/ready")
        if len(get("/api/v1/auth/profiles").json()) != 12:
            raise SystemExit("Expected 12 local demo profiles")
        client.post("/api/v1/auth/demo", json={"bdm_code": "BDM009"}).raise_for_status()
        get("/api/v1/management/overview", 403)
        get("/api/v1/outlets/OA0595/intelligence")
        for path in ("recommendations/summary", "beat-plans", "visits", "followups"):
            get("/api/v1/bdms/BDM009/" + path)
        client.post("/api/v1/auth/logout", json={}).raise_for_status()
        get("/api/v1/auth/me", 401)
        print("Assets, SPA, BDM reads, manager denial and logout passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("port", type=int)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    load_dotenv(".env", override=True)
    if not os.getenv("DATABASE_URL"):
        raise SystemExit("DATABASE_URL required")
    from backend.app.serve import app

    if app.state.settings.api_prefix != "/api/v1":
        raise SystemExit("Use API_PREFIX=/api/v1")
    url = f"http://127.0.0.1:{args.port}"
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=args.port,
        access_log=False,
        proxy_headers=False,
        log_level="warning",
    )
    server = uvicorn.Server(config)
    if not args.smoke:
        print(url, flush=True)
        server.run()
        return

    @event.listens_for(Engine, "begin")
    def readonly(conn):
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", args.port))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]})
        thread.start()
        try:
            while not server.started:
                if not thread.is_alive():
                    raise SystemExit("Server failed")
                time.sleep(0.05)
            check(url)
        finally:
            server.should_exit = True
            thread.join()


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - redact configuration errors
        raise SystemExit(
            "Check local configuration, port and database connectivity."
        ) from None
