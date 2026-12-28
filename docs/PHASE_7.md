# Phase 7 · Management Overview and Business Intelligence

## Executive summary

Implemented a local read-only reporting workspace under Management Overview. It brings the owner's questions about outlet selection, visit evidence, discussion and resulting actions into five linked reports. The application currently contains one active field session and one completed demonstration. No completed field conversation supports a business conclusion yet. No new activity was created to populate reports.

## Verification of the Phase 6 baseline

- Neon PostgreSQL was accessed only after explicit Phase 7 approval. TLS, read-only mode, Alembic 0003 and both visit table column sets were checked. The application stores evidence and checklist responses on visit_sessions and issued actions in followups.
- The existing BDM009 visit for OA0595 is an active unplanned field session. Five draft answers and a timestamped landmark persist. The saved location result is uncertain and the identity result is unprovisioned. The report displays incomplete evidence and requires review. No extra completion approval was requested because this session is in field mode. It remains untouched.
- A separate completed OA0595 demonstration links to the week starting 28 December. The existing five responses explicitly say Not discussed. One linked action is now completed. The saved plan and follow-up both open that session. No fresh completion or write was attempted.
- Reviewed the server's Haversine calculation, reported accuracy, overlap handling, mode separation, static code validation, landmark normalization, revision checks and transaction boundaries. Session completion, linked plan revision and follow-up inserts share a transaction. Completed records are protected. These paths have regression coverage and prior demonstration evidence. No fresh live rollback, concurrent writer or physical-device GPS experiment was performed.
- Source checks confirm OA0099/OA0818 and OA0169/OA0812 share registered coordinates within each pair. That cannot establish physical adjacency or resolve outlet identity. Landmarks give context only. Identity provisioning, trusted devices and proof of conversation remain outside the demo.

## Local Git safety review

Started on main tracking origin/main, clean at 353e297 dated 27 December 2026. Inspected tracked filenames, names across all three local commits, ignored paths, common secret patterns and screenshot masking. Actual .env and raw outlet CSV are ignored. No tracked original CSV, dump, real environment file or private key was detected. URL pattern hits were confined to the example template and connection-check test. Local text matching against source names and phone fields and Windows OCR screening of 27 existing screenshots found no confirmed sensitive match. A numeric OCR flag in a new dashboard capture was reviewed against the billing table. These are limited local checks. OCR can miss text, and GitHub visibility, remote history, forks and access settings were not inspected. No repository changes were published.

## Architecture and files

| Area | Work |
|---|---|
| backend/app/management | New package with models, routes, repository and reporting service |
| backend/app | Updated main.py and serve.py for API and SPA routing, planning/repository.py for grouping by BDM and week and visits/repository.py for batched action reads |
| frontend/src/management | New Management.tsx, Executive.tsx, Records.tsx, types.ts and management.css |
| frontend/src | App.tsx adds lazy route and primary navigation. field.css adapts narrow navigation |
| Checks | New backend/tests/test_management.py and scripts/management_smoke.py. Updated backend/tests/test_foundation.py and scripts/planner_smoke.py. Ruff-only import and expression cleanup in scripts/analyze_data.py and tests/test_analysis.py |
| Documentation | PROJECT_PLAN.md, DECISIONS.md, AI-USAGE.md, API_REFERENCE, SYSTEM_ARCHITECTURE, BUSINESS_RULES, UI_DESIGN_SYSTEM, DEMO_SCENARIOS, SECURITY_AND_APPROVALS, this report, [management guide](MANAGEMENT_OVERVIEW.md), [metrics](MANAGEMENT_METRICS.md) and ten masked captures |

React and Recharts use one query-driven report page with five views. FastAPI validates filters and reads a repeatable snapshot via request-scoped SQLAlchemy. Existing policy 3.0, weekly plan hydration, visit projection and action queries are reused. No new table, migration, external API or deployment.

## Observed results · 27 December 2026 IST

| Measure | Observed |
|---|---|
| Master data | 12 BDMs, 820 distinct outlets, 46 ambiguous assignments |
| February–July billing | 2,142 observations, 492 outlets ever positive, 328 without observed positive billing |
| June to July value | 311,511,000 to 332,743,000, increase of 21,232,000 in unspecified currency across changing samples |
| July units and observations | 3,696 units, 285 recorded outlets, 279 positive, 6 zero and 535 missing |
| May–July historical visits | 5,904 records across 819 distinct outlets |
| Business Recovery | 4 high, 59 medium, 73 low. One high candidate scheduled, three high unaddressed in field mode |
| Coverage and Discovery | 21 high, 67 medium, 596 low. All 21 high unaddressed in field mode |
| BDM009 | 73 candidates including 3 ambiguous. 491 historical visits to 78 outlets. One field session in progress |
| BDM009 week of 28 December | 2 scheduled including 1 cancellation. Target use 1/10, remaining 9. Linked completion 1/1 including 1 demo. No pending slot |
| Field mode | 1 unplanned start, 1 review flag, 0 completed, 0 issued actions |
| Demonstration mode | 1 completed planned session, 5 Not discussed answers, 1 completed follow-up |

See [metric definitions](MANAGEMENT_METRICS.md) for denominators, unique counts, filter boundaries and evidence limitations. Action categories are unavailable in the current schema. No demand, pricing, stock, collection or order claims are inferred.

## API and efficiency

GET `/api/v1/management/overview` supports overview, activity, evidence, insights and followups. See the [contract and sample record](API_REFERENCE.md). The default response's history excerpt was

```json
{"outlets":820,"positive":492,"without_positive":328,"ambiguous":46,"visits":5904,"unique":819}
```

Instrumented calls with the existing plans used one SET and nine SELECT statements per report. They read identities, billing, per-outlet historical activity, grouped BDM visits, staff, plan headers, joined items, sessions and actions. The final sampled overview took 1.34 s and the follow-up query 0.82 s through local TestClient against Neon. These are single observations, not load tests. Details are paged after in-memory aggregation. A larger deployment would need database-side filtering and paging, load tests and access controls.

## Checks and approval

Only the approved read-only verification used private configuration. The browser rejected non-GET requests. Before and after checks confirmed all 8,878 source records matched the original files, four pinned CSV hashes were unchanged and application snapshots were identical across 2 plans, 3 scheduled items, 2 visits and 1 follow-up. No live writes, GPS capture, schema changes, commits or pushes.

| Check | Result |
|---|---|
| Git status, log, ls-files, check-ignore, pattern and OCR review | Limited local checks completed |
| Python 3.12 pytest including opt-in read-only PostgreSQL regression | 131 passed including 120 existing tests, one Starlette TestClient deprecation warning |
| Ruff, TypeScript and Vite production build | Passed |
| Edge at 375, 390, 768, 1280 and 1440 px | All five views fit without document overflow. Navigation, priority selection, BDM filter, plan detail, linked completion, mode switch, outcome drill-down, follow-up link, reset and return to Field Visits passed |
| Independent human review, physical devices and exhaustive filter combinations | Pending or untested |

Commands used from the repository root included the following. Live commands require separate approval before reuse.

```powershell
git status -sb
git log -1 --format="%h %cs"
git ls-files
git diff --check
.\.venv\Scripts\ruff.exe check
npm.cmd --prefix frontend run build
$env:PGOPTIONS='-c default_transaction_read_only=on'
$env:VERIFY_ORIGINAL_PG='yes'
.\.venv\Scripts\python.exe -m pytest -q --tb=short -p no:cacheprovider tests backend/tests
.\.venv\Scripts\python.exe -u -m scripts.management_smoke --browser
```

## Masked captures

| View | Mobile | Desktop |
|---|---|---|
| Executive overview | [375 px](screens/management-overview-375.png) | [1280 px](screens/management-overview-1280.png) |
| BDM activity and weekly detail | [375 px](screens/management-activity-375.png) | [1280 px](screens/management-activity-1280.png) |
| Visit evidence | [375 px](screens/management-evidence-375.png) | [1280 px](screens/management-evidence-1280.png) |
| Business insights | [375 px](screens/management-insights-375.png) | [1280 px](screens/management-insights-1280.png) |
| Follow-up monitoring | [375 px](screens/management-followups-375.png) | [1280 px](screens/management-followups-1280.png) |

## Acceptance and outstanding work

- [x] Existing BDM navigation and automated regressions pass. New management navigation, historical billing, coverage, saved plans and manager filters work locally.
- [x] Evidence, landmarks, actual structured outcomes and linked actions can be reviewed. Field and demo modes remain separate. Whole-week metrics disclose demo completions.
- [x] Tested responsive layouts, drill-downs, API validation, original data integrity and read-only behavior. Updated documentation.
- [ ] Independent supervisor acceptance and comparison with the unavailable original assessment email.
- [ ] Production authentication and authorization, public access, new identity provisioning, physical-device verification and clean evaluator startup remain unverified or deferred.

The initial loading fallback failed type checking and the browser assertions needed encoding and visibility corrections. See [AI usage](../AI-USAGE.md). Ready for supervisor review. Phase 8 has not started.