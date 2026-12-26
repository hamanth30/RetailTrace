# Phase 4 review · dashboard and weekly beat

**Implemented and verified on Neon.** The application now supports recommendation review and weekly planning. Policy 3.0 and the four imported tables are unchanged. The user approved read-only access, schema revision 0002 and one narrowly scoped demo separately. A simulated browser save cannot establish PostgreSQL persistence.

## Files and design

|Location|Changes|
|---|---|
|backend/app/planning/|New models.py, rules.py, repository.py, service.py, routes.py and schema.py|
|backend/app/|serve.py serves direct SPA paths. main.py registers plan routes, exposes manager display names and enables PUT. db.py adds week defaults. directory.py projects BDM name. recommendations.py adds territory-wide q and assignment filters.|
|backend/alembic/versions/|New 0002_beats.py, forward-only after 0001|
|backend/tests/|New test_planning.py and updated OpenAPI count in test_foundation.py|
|frontend/src/|main.tsx mounts App.tsx. api.ts and directory.ts contain client state and contracts. Recommendations.tsx and Planner.tsx own cards and planning controls. style.css defines the responsive shell.|
|scripts/|check_saved_week.py checks the saved mobile flow. verify_beat.py validates the demonstration state. verify_schema.py checks the new revision and composite keys. planner_smoke.py exercises browser scenarios. smoke.py adapts directory checks to new markup.|
|docs/|New BEAT_PLANNER.md, UI_DESIGN_SYSTEM.md and this report. Updated SYSTEM_ARCHITECTURE.md, DATABASE_DESIGN.md, BUSINESS_RULES.md, API_REFERENCE.md and DEMO_SCENARIOS.md.|
|Root|AGENTS.md, PROJECT_PLAN.md, DECISIONS.md and AI-USAGE.md. TASK.md unchanged.|

See [architecture](SYSTEM_ARCHITECTURE.md), [planner rules](BEAT_PLANNER.md), [database design](DATABASE_DESIGN.md), [endpoint contracts](API_REFERENCE.md) and [visual system](UI_DESIGN_SYSTEM.md).

## Product behavior

Dashboard metrics use candidate and ambiguous counts and independent High counts from the selected BDM summary. The week counter uses active returned or draft items. Week controls use the business timezone independently of the provisional July history. Manager selection persists only the code. The dashboard has independent recovery and coverage tabs. Outlets allows manual selection. Search and filters apply before paging and preserve the original category ranks. Expand an explanation for billing amounts, units, last visit, evidence gaps and point contributions.

BDM009's previously verified summary has 73 candidates, three ambiguous, one High recovery and one High coverage. OA0595 is first in recovery with 81.78 and a 63.56% decline. OA0057 in BDM003 demonstrates coverage without comparable billing. The six explicit current zeros remain in recovery. High recovery is still concentrated in Mobile Specialists. No assumptions about currency, definitive ownership, conversation evidence or confirmed July closure were added.

A plan uses editable capacity, manual day order, review, explicit save, cancellation and within-week moves. Assignments require review when ambiguous. The complete plan is submitted through one PUT. Stale revisions conflict. Saved items cannot be removed by omission. Cancelled stops release capacity and retain history. One outlet per week excludes repeat stops. No completion simulation.

## Verification and approvals

Local commands from the project root included the following.

~~~powershell
git status --short
.\.venv\Scripts\alembic.exe -c backend/alembic.ini upgrade 0001:0002 --sql
.\.venv\Scripts\python.exe -m scripts.import_data --dry-run
$env:VERIFY_ORIGINAL_PG='no'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --tb=short tests backend/tests
.\.venv\Scripts\ruff.exe check backend scripts/verify_schema.py scripts/planner_smoke.py scripts/smoke.py
.\.venv\Scripts\ruff.exe format --check backend/app backend/tests scripts/verify_schema.py scripts/planner_smoke.py scripts/smoke.py
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m scripts.planner_smoke
git diff --cached --name-only
~~~

TypeScript, Vite and formatting checks passed. 67 pytest tests passed offline with one live skip. The subsequent full run passed all 68 tests, including the original Neon comparison. The Starlette HTTPX deprecation warning remains. Mocked transaction tests check exception propagation through the transaction context. They cannot verify real PostgreSQL rollback, deferred ordering constraints or concurrent commits.

The browser replay uses the supplied CSVs through the production calculator and intercepted local responses. It holds the draft and mock saved revision only in memory. This mode creates no historical data. The migration was applied after approval. All six table primary keys, foreign keys and revision 0002 were verified. Previously verified Phase 3 values above are historical evidence only.

## Acceptance

- [x] Responsive shell, dashboard, recommendation details and multi-filter search implemented.
- [x] Draft editing, capacity checks, explicit confirmation and transactional persistence code implemented.
- [x] Offline SQL inspected. No source changes in the proposed migration.
- [x] Live migration 0002 applied to the configured Neon PostgreSQL 18.7 database after a successful TLS and identity check.
- [x] Live API and browser checks passed. BDM009 saved two stops, reloaded, moved one, then cancelled it and reloaded revision 3.
- [ ] Original assessment email and clean Docker startup remain open from previous phases.

Hold Phase 5 for supervisor review. No deployment, commits or pushes.

## Authorized Neon verification · 25 December

The user separately approved read-only checks, schema migration and one BDM009 application demonstration. The original database was accessed privately with TLS. No new infrastructure, deletion, cleanup or historical imports. Representative commands from the repository root follow. These are execution records. Do not replay writes. Further access requires separate approval.

~~~powershell
$py='.\.venv\Scripts\python.exe'
& $py -m dotenv -f .env run -- $py -m scripts.check_db
& $py -m dotenv -f .env run -- $py -m alembic -c backend/alembic.ini upgrade 0002
& $py -m dotenv -f .env run -- $py -m scripts.verify_schema
& $py -m scripts.verify_beat --empty
& $py -m scripts.planner_smoke --approved-demo-write
& $py -m scripts.verify_beat
~~~

The full suite ran separately with VERIFY_ORIGINAL_PG=yes and PGOPTIONS=-c default_transaction_read_only=on. The migration left the four source tables intact. Introspection verified the two new primary keys, composite item-to-plan FK, BDM and outlet references, columns, check counts and unique sequence. Preflight found an empty week. The first live browser assertion timed out before saving. The corrected run rechecked the empty state, submitted three explicitly confirmed revisions and reloaded twice.

Observed GET /api/v1/bdms/BDM009/beat-plans/2026-12-28 after final confirmation, selected fields only

~~~json
{
  "bdm_code":"BDM009","week":"2026-12-28","capacity":10,"revision":3,"planned":1,"remaining":9,
  "items":[
    {"outlet_code":"OA0595","day":"2026-12-29","source":"recovery","status":"planned"},
    {"outlet_code":"OA0361","day":"2026-12-31","source":"coverage","status":"cancelled"}
  ]
}
~~~

The recorded coverage date moved from 30 to 31 December before cancellation. The JSONB history retains both actions. Neither row represents an actual completed visit. The database retains the demo plan by design. The live positive path does not establish database rejection behavior for malformed writes or simultaneous editors. Those remain covered by rule and mocked failure tests only.

## Screen evidence

Playwright verified dashboard widths 375, 390, 768, 1280 and 1440 and planner widths 375 and 1280. It checked BDM switching, actual summary counts, recovery and coverage, explanations, priority filtering, name/code search by code, manual and recommended selections, discarding unsaved changes by warning, removal, date choice, manual ordering, target override warning and confirmation. An intercepted 503 tested save error handling without changing Neon. Masks omit names and notes.

|Screen|Mobile|Desktop|
|---|---|---|
|Dashboard|[375 px](screens/dashboard-375.png)|[1280 px](screens/dashboard-1280.png)|
|Draft before confirmation|[375 px](screens/planner-375.png)|[1280 px](screens/planner-1280.png)|

See AI-USAGE.md for browser fixes, including a direct reload failure and an assertion timeout. No public deployment was attempted. Docker packaging and full accessibility testing remain unverified.

Final read-only verification with python -m scripts.check_saved_week matched all 8,878 original records after the three revisions and confirmed source hashes unchanged. At 375 px the selected OA0595 action was disabled as In plan. Mobile Beat Plan navigation displayed two retained rows and one active visit. [Saved mobile plan](screens/saved-375.png). The browser also requested a missing favicon, with no effect on functionality.
