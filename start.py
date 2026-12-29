"""Run from Windows with Python 3.12 and Node.js installed."""

import argparse
import os
import shutil
import subprocess
import sys
import time
import venv
from pathlib import Path


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm or sys.version_info[:2] != (3, 12) or not Path(".env").is_file():
        sys.exit("Requires Python 3.12, npm and a private .env. See README.md.")
    if not 1024 <= args.port <= 65535:
        sys.exit("Choose port 1024 to 65535.")
    python = Path(".venv") / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(".venv", with_pip=True)
        args.install = True

    def run(*cmd):
        subprocess.run(cmd, check=True)

    run(python, "-c", "import sys; sys.exit(sys.version_info[:2] != (3,12))")
    files = [
        Path("backend") / f
        for f in ("requirements.txt", "constraints.txt", "runtime.txt")
    ]
    marker = Path(".venv/retailtrace-dependencies")
    fingerprint = b"\n".join(f.read_bytes() for f in files)
    if args.install or not marker.exists() or marker.read_bytes() != fingerprint:
        run(
            python,
            "-m",
            "pip",
            "install",
            "-r",
            files[0],
            "-c",
            files[1],
            "--disable-pip-version-check",
        )
        marker.write_bytes(fingerprint)
    lock = Path("frontend/package-lock.json")
    installed = Path("frontend/node_modules/.retailtrace-lock")
    if (
        args.install
        or not installed.exists()
        or installed.read_bytes() != lock.read_bytes()
    ):
        run(npm, "--prefix", "frontend", "ci", "--no-audit", "--no-fund")
        installed.write_bytes(lock.read_bytes())
    os.environ["VITE_API_BASE"] = "/api/v1"
    run(npm, "--prefix", "frontend", "run", "build")
    run(
        python,
        "-m",
        "scripts.launch",
        str(args.port),
        *(["--smoke"] if args.smoke else []),
    )
    if args.smoke:
        print(f"Total {time.monotonic() - start:.1f} seconds")


if __name__ == "__main__":
    main()
