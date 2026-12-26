# Phase 2 review · 25 December 2026

**Database integration verified.** Local foundation and source validation passed. Neon integration verified. The user replaced isolated testing with read-only checks on the original database. No Phase 3 work started.

## Implementation and files

- Updated AGENTS.md, PROJECT_PLAN.md, DECISIONS.md, AI-USAGE.md and .gitignore. Added .env.example and docs/SECURITY_AND_APPROVALS.md. TASK.md unchanged.
- Added backend/app/{db,main,schema_v1,serve}.py, backend/requirements.txt and constraints.txt, backend/alembic.ini, backend/alembic/env.py and versions/0001_sources.py. FastAPI uses Pydantic settings and synchronous pooled SQLAlchemy Core sessions with Psycopg 3. Closing a read session rolls back its transaction. No startup writes.
- Added scripts/{check_db,verify_schema,import_data,smoke}.py and scripts/snapshot.sha256. Updated scripts/analyze_data.py to keep docs/DATA_DICTIONARY.md reproducible. Updated docs/DATABASE_DESIGN.md. Added docs/DATA_INGESTION.md, API_REFERENCE.md and LOCAL_SETUP.md.
- Added backend/tests/test_foundation.py and test_postgres.py, frontend package and lock files, Vite and TypeScript configs, index.html and src/{main.tsx,style.css}. React Router directory uses Tailwind, local Inter and Lucide. Recharts installed, no metrics or charts built.
- Added Dockerfile, .dockerignore and compose.yaml. Optional PostgreSQL storage and multi-stage packaging await Docker testing.

## Automated evidence

Windows Python 3.12.10, pip 25.0.1, Pandas 3.1.2, Node 26.15.1, npm 11.21.3 and Git 2.56.1. Project dependencies installed. No Docker or psql found on PATH. Commands below summarize actual checks from the root, with frontend commands run under frontend.

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.import_data --dry-run
.\.venv\Scripts\alembic.exe -c backend/alembic.ini upgrade head --sql
.\.venv\Scripts\python.exe -m pytest -q --tb=short tests backend/tests/test_foundation.py
.\.venv\Scripts\python.exe -m pytest -q backend/tests/test_postgres.py --collect-only
.\.venv\Scripts\ruff.exe check backend scripts/check_db.py scripts/import_data.py scripts/smoke.py scripts/verify_schema.py
.\.venv\Scripts\python.exe -m scripts.smoke
git status --short -uall
git diff --cached --name-only
~~~

npm.cmd install with the packages listed in package.json installed the frontend dependencies. Prettier formatted the frontend. npm.cmd run build passed TypeScript and Vite, including an additional build with a same-origin API base. Ruff and pip check passed. 22 pytest checks passed with one Starlette HTTPX deprecation warning. The revised PostgreSQL test passed separately. Edge Playwright received the expected 503, displayed the setup state and retried at 375 and 1280 pixels. The test used the built UI and a database-disabled Uvicorn instance. An incidental favicon request returned 404. See AI-USAGE.md for corrections.

|Source and database table|CSV rows|Headers|PostgreSQL rows|
|---|---:|---:|---|
|bdms.csv → bdms|12|5|12|
|outlets.csv → outlets|820|11|820|
|billing-monthly.csv → monthly_billing|2,142|4|2,142|
|visit-log.csv → historical_visits|5,904|10|5,904|

All 8,878 records and 30 headers validated with zero rejections. All four SHA-256 digests matched Phase 1 and remained unchanged. The dictionary maps every header. Only reporting_town is added for normalized matching. Alembic also tracks version_num. SQL generation succeeded offline. The approved Neon import inserted 8,878 rows. Replay inserted zero and matched 8,878 unchanged. Read-only verification confirmed every typed field, including NULL and zero values. No rejections or conflicts. SQL reproduced the 492, 328, 223 and 108 coverage statistics below.

With the database disabled, GET /api/v1/health returned 200 {"status":"ok"}. GET /api/v1/bdms returned 503 {"detail":"Service unavailable"}. No authentication. The BDM selector is a demo filter. Checkpoint D used the authorized environment file. Checkpoint E transferred the four datasets to the approved Neon database only. No commit, push or deployment. No sensitive filenames staged. The working tree began untracked, so Git has no tracked baseline for diffs.

## Acceptance and remaining decisions

- [x] Approval policy, local FastAPI and React shell, API error path, local automated checks, unchanged source hashes and setup guide.
- [x] A-C completed by user. User-run check confirmed Neon PostgreSQL 18.7, matching database and non-superuser role, client TLS and public schema USAGE and CREATE. No migration authorization implied.
- [x] D applied on Neon PostgreSQL 18.7 with TLS. Verified revision 0001 and all four primary and foreign key definitions, including outlet-month uniqueness.
- [x] E approved and verified. All nine API routes passed. The directory returned 820 distinct outlet codes, 774 inferred and 46 ambiguous. Checked OA0595, OA0099, OA0818, OA0169, OA0812, BDM009 and V05591, including June and July units and exact values for OA0595. Edge displayed all 73 BDM009 candidates across four pages at both 375 and 1280 px.
- [x] Revised F passed. All 8,878 typed rows matched under a read-only repeatable-read transaction. Zero duplicate keys or orphaned references. 41 explicit zero billing rows, 14 missing check-in times and 811 missing durations. Invalid write rejection was deliberately untested.
- [ ] Verify original email and clean startup, including private evaluator access. No assessment compliance claim.

Phase 1 reported 492 outlets with billing, 328 without, 223 continuously positive, 108 lacking coordinates, 46 ambiguous and 820 without authoritative ownership. No historical GPS. June versus July uses the 31 July 2026 snapshot. Currency, July closure and Asia/Kolkata business convention need confirmation. Prototype high/medium/low/review counts remain 0/45/234/541. Calibration, recovery and coverage review are deferred. No production priority engine. Phase 3 is on hold pending verification and supervisor review.
