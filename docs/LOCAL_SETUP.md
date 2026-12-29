# Current startup

Use [python start.py](../README.md) for the complete loopback assessment. Docker bridge access is manager-only. The following earlier development and database procedures are separate from normal startup. Use the current access requirements in [Phase 9](PHASE_9.md).

# Windows local setup

Use PowerShell from the repository root. Supply the original four CSVs privately in data/raw for source tests. Keep the project on loopback. No database is required for these commands in a fresh, unconfigured shell.

~~~powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt -c backend/constraints.txt
python -m scripts.import_data --dry-run
python -m alembic -c backend/alembic.ini upgrade head --sql
python -m pytest -q tests backend/tests/test_foundation.py
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python -m scripts.smoke
~~~

The smoke check expects installed Edge and free ports 8000 and 5173. It serves the build temporarily and forces database-disabled mode. If activation is unavailable use .\.venv\Scripts\python.exe directly. Start the development servers in separate terminals.

~~~powershell
python -m uvicorn backend.app.main:factory --factory --host 127.0.0.1 --port 8000 --no-access-log
npm.cmd --prefix frontend run dev
~~~

Open http://127.0.0.1:5173 locally. OpenAPI documentation routes are disabled. Keep VITE_API_BASE unset for the default. If API_PREFIX changes, set the matching public API base in the frontend process environment. Never prefix secrets with VITE_. Vite file-based environment loading is disabled.

## A · Manual provisioning

After approval, sign in or register directly with Neon. Review the plan, expiry, compute, storage, transfer, branch limits and billing behavior shown before creating anything. Prefer free access without paid overages. Stop if payment is required. Choose a RetailTrace project, PostgreSQL 17 if offered and a permitted region near users that meets data residency requirements. Create an empty retailtrace database and a dedicated non-superuser login. Provide schema USAGE and CREATE for migration, SELECT and INSERT for import and only USAGE and SELECT for normal API access. Separate migration and runtime logins where possible. Use one direct endpoint at a time with the appropriate authorized login. The app pool is limited to three connections per worker. Reassess provider pooling before increasing concurrency. No particular provider option is assumed available. Confirm readiness without sending credentials.

## B · Manual configuration

After separate approval, create .env in the root using your editor and .env.example as a template. Keep it outside synced storage if required by your data policy, especially in OneDrive. Prefer an unsynced private path and substitute that path in the commands. Copy the direct PostgreSQL URI from the provider privately. Use the postgresql+psycopg scheme, encoded username/password, actual host/database and provider parameters including TLS. Quote values as needed. Keep defaults for APP_ENV, API_PREFIX, CORS_ORIGINS (JSON list), BUSINESS_TIMEZONE and HISTORICAL_REFERENCE_DATE. Never share the file or use shell history for secret values. Confirm configuration before C. The backend reads process variables. The following commands explicitly load the file. Run each only after its own checkpoint and authorization for credential use.

~~~powershell
# C
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m scripts.check_db
# D
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m alembic -c backend/alembic.ini upgrade head
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m scripts.verify_schema
# E
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m scripts.import_data --import
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m scripts.import_data --import
.\.venv\Scripts\python.exe -m dotenv -f .env run -- .\.venv\Scripts\python.exe -m scripts.import_data --verify
# Approved API access with read-only login
python -m uvicorn backend.app.main:factory --factory --env-file .env --host 127.0.0.1 --port 8000 --no-access-log
~~~

Revised F uses the original Neon database in a read-only transaction over TLS. Run only with authorized access to root .env. This checks existing data without attempting invalid writes.

~~~powershell
$env:VERIFY_ORIGINAL_PG='yes'
try { .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -qs --tb=no backend/tests/test_postgres.py }
finally { Remove-Item Env:VERIFY_ORIGINAL_PG }
~~~

## Optional local fallback and Docker

A separately approved local PostgreSQL 17 database avoids external data transfer. Choose the actual loopback port. The optional Compose local profile requires DATABASE_URL during configuration and offers persistent storage on host port 55432. After authorization, privately set POSTGRES_PASSWORD for initialization and run docker compose --profile local up -d postgres. Have the local administrator provision a dedicated non-superuser role in retailtrace. Never use the bootstrap superuser as DATABASE_URL. Run C–E from the host with a local URL. For the optional app container use docker compose up --build app with a privately injected URL reachable from the container. For local Compose networking use host postgres on 5432 with TLS configured, or run the app directly on Windows using the published loopback port. Compose can implicitly load .env, so treat its use as credential access. The image excludes CSVs. Migrations and imports are explicit host commands. Docker and clean evaluator startup are unverified.

After authorized import and build, run the following from the root with free ports 8000 and 5173. This opt-in read-only check uses root .env through backend settings, runs the local API and built React UI temporarily, and requires Edge.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.smoke --live
~~~

## Data Ingestion

Use the commands in LOCAL_SETUP.md. The private originals in data/raw are the only inputs. scripts/snapshot.sha256 records the four Phase 1 digests. A mismatch requires review. Dictionary mapping covers all 30 headers. Dry run validates CSV structure, dates, decimal values, nullable fields, keys, relationships, counts and hashes without opening PostgreSQL. Blank fields become NULL. Nonblank labels retain original spaces. No missing months are generated.

One transaction compares all rows by source key, inserts only absent keys in BDM, outlet, billing, visit order and compares every typed value again before commit. This includes the five demonstration outlets, manager, visit and both June and July OA0595 values. Existing differences or unexpected keys abort the batch. Invalid rows report table and line only. Header or file failures stop the batch. Run one importer at a time. Repeat should report 8,878 unchanged and zero inserts. Verify mode uses a read-only transaction and checks full equality plus SQL counts for billing coverage, six positive months and missing coordinates. No staging tables, derived input, deletes, updates, private reject exports or automatic startup writes.

The audited snapshot contains 12 staff, 820 outlets, 2,142 outlet-months and 5,904 visits. The user approved the development Neon import. PostgreSQL counts and typed fields matched. Replay inserted zero rows.

## Account Provisioning

No BDM account provisioning is needed. Leave any existing accounts unchanged. Use [the local demo command](../README.md) to enable the profile selector.

The configured assessment database already has one manager. On an empty authorized installation only, after applying migration 0004 with separate approval, run `python -m scripts.auth_admin manager` in a private terminal. The helper accepts a username and hidden password, stores the Argon2id hash and refuses another manager. Choose a unique strong password. Never publish credentials. The previous bulk BDM provisioning command is obsolete for this assessment.
