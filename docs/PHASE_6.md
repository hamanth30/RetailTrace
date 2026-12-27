# Phase 6 · Guided visits, evidence and follow-ups

## Executive summary

Implemented through Phase 6 including the landmark addendum. Read the [guided workflow](GUIDED_VISITS.md), [evidence rules](VISIT_VERIFICATION.md) and [follow-up lifecycle](FOLLOWUPS.md). The acceptance record below separates browser simulation from PostgreSQL results. Stop before Phase 7 for supervisor review.

## Architecture and changes

| Area | Created | Modified |
|---|---|---|
| Backend | backend/app/visits with __init__, schema, models, repository, service, evidence and routes modules | app/db.py, main.py, serve.py, priority_repository.py, planning/models.py, repository.py and rules.py |
| Database and tests | backend/alembic/versions/0003_visits.py, backend/tests/test_visits.py | backend/tests/test_foundation.py |
| Frontend | frontend/src/Guided.tsx, VisitLinks.tsx, visitApi.ts and visit.css | App.tsx, Planner.tsx, Profile.tsx, Recommendations.tsx and api.ts |
| Verification | scripts/visit_smoke.py, six masked captures in docs/screens | planner_smoke.py, profile_smoke.py and verify_schema.py |
| Documentation | GUIDED_VISITS.md, VISIT_VERIFICATION.md, FOLLOWUPS.md, PHASE_6.md | PROJECT_PLAN.md, DECISIONS.md, AI-USAGE.md, SYSTEM_ARCHITECTURE.md, DATABASE_DESIGN.md, BUSINESS_RULES.md, API_REFERENCE.md, BEAT_PLANNER.md, OUTLET_INTELLIGENCE.md, DEMO_SCENARIOS.md and SECURITY_AND_APPROVALS.md |

The [architecture](SYSTEM_ARCHITECTURE.md) preserves the modular monolith. [Database design](DATABASE_DESIGN.md) lists exact fields, keys, checks and reasons for both tables. The [API reference](API_REFERENCE.md) covers five new paths and six operations with request and response examples. No new dependencies, historical policy changes or management features.

## Lifecycle and integrity

- Starting snapshots the Phase 5 checklist. Active sessions save full drafts with a revision. One active session per BDM is allowed. Completion and abandonment are terminal.
- The five prompts differ by outlet type. The API distinguishes a missing response from an explicit outcome such as `{"outcome":"Not discussed","notes":"Demo only"}`. All answers remain BDM reports. No collection balance, payment or order is generated.
- A completion transaction locks the session, checks the linked stop if present, advances its week revision, inserts reviewed open actions and locks the finalized response and evidence snapshot. A failure leaves the prior save intact. Mocked repository failure exercised transaction exit. No forced failure or destructive test was performed on Neon.
- The composite beat relationship supports early or late visits using actual server times. A cancelled stop cannot complete. The schedule, source and history remain intact. Linked completion comes from the joined visit and distinguishes demonstration activity.
- A separate app history and completed summary carry the BDM, outlet, mode, timestamps, duration, location result, manual code result, reported landmark details, discussion and actions. Historical recommendations still use the July snapshot.

## Evidence results

The Haversine calculation uses a 6,371 km Earth radius. For acceptable accuracy a ≤ 30 m, d + a ≤ 50 m is within and d − a > 50 m is outside. Intersecting boundaries and poor accuracy are uncertain. Both thresholds are settings. Device and registration failures retain explicit states.

Both OA0099/OA0818 and OA0169/OA0812 share registered points in the original CSV. Tests measured zero distance, flagged overlap, rejected the other label and confirmed distinct reported landmarks do not upgrade evidence. Identical points do not establish physical adjacency. See [classification details](VISIT_VERIFICATION.md).

The BDM can save a 250-character landmark and 500-character shop description with no location fix. Both are optional, independently validated and timestamped as a pair. No external geocoding or AI service receives these fields. Manual counter entry is supported. Real codes require separate secure provisioning. Static codes, location and self-reported details cannot prove a visit or conversation.

## Approval and migration record

Offline generation from 0002 to 0003 produced two table definitions, four indexes and one Alembic version update inside a transaction. The new build expects 0003 for existing plan joins and guided visits. The user separately approved read-only checks, migration, one persistent demo and linked completion. The preflight verified TLS, revision 0002 and 8,878 original rows. The reviewed SQL ran on the configured Neon PostgreSQL 18.7 in a transaction. Revision 0003, new columns, check counts, indexes and all eight tables' primary and foreign keys were verified. No commit, push, external deployment or cleanup is included.

## Verification and acceptance

- [x] Local four-file fingerprints match scripts/snapshot.sha256. Validated 12 BDM, 820 outlet, 2,142 billing and 5,904 historical visit rows, totaling 8,878.
- [x] Offline Pytest passed 117 tests including 34 new checks. The PostgreSQL check was skipped in offline mode. All 118 passed with the authorized PostgreSQL check enabled. The Phase 5 offline browser regression passed all five widths. Starlette issued a TestClient dependency deprecation warning.
- [x] TypeScript, production build and Ruff passed. The OpenAPI inventory has 20 paths.
- [x] Local Edge used original CSV-backed responses and in-memory session changes. Denied geolocation allowed saving a landmark. An explicitly emulated device position returned outside. Abandonment, mismatch, simulation, saved details, refresh, back navigation, five explicit demo outcomes, an action, review, confirmed completion and reload passed. The completion control disappeared after success. Stale and duplicate requests were tested in service tests.
- [x] Evidence, review and summary fit 375, 390, 768, 1280 and 1440 px without page overflow. Browser emulation provides no real field evidence. Physical device GPS, camera scanning and production authentication are unverified or deferred.
- [x] Neon revision 0003 verified. Read-only Edge verification passed with unchanged state before the demonstration. GET readback confirmed exactly one BDM009 session for OA0595 and one follow-up. The 28 December 2026 week advanced from revision 3 to 4. The historical timeline still held two records and the historical score remained 81.78.
- [x] The automated demonstration ran on 26 December 2026 from 14:18:07 through 14:18:21 IST, 14 whole seconds in the summary. This was an early demonstration for the 29 December stop. Session revision 13 contained five Not discussed outcomes with demo notes, a simulated location, a matching demonstration label, Demo landmark and Demo entrance. The open action to review support needs is due 30 December. No field attendance or retailer discussion is claimed. No task closure or additional session was authorized.
- [x] Independent post-demo checks verified all four CSV hashes, all 8,878 original rows, the linked session fields, one approved open action, and the expected schedule and history. PostgreSQL row metadata showed both item versions predated migration 0003 and that the header, visit and action shared the final transaction. OA0361 remains cancelled. A fresh Edge session using GET-only FastAPI TestClient responses passed planner, profile history, completed summary, landmark and action list navigation.
- [ ] Supervisor review. Original assessment email unavailable for reconciliation with reconstructed TASK.md.

### Masked browser captures

| Screen | Mobile | Desktop |
|---|---|---|
| Evidence | [375](screens/visit-evidence-375.png) | [1280](screens/visit-evidence-1280.png) |
| Review | [375](screens/visit-review-375.png) | [1280](screens/visit-review-1280.png) |
| Summary | [375](screens/visit-summary-375.png) | [1280](screens/visit-summary-1280.png) |

Captures show the linked demonstration on Neon. All evidence is explicitly simulated. Masks cover identity selection, counter labels, inputs and private text. Fixed navigation is hidden in full-page mobile captures to avoid obscuring content.

### Commands

```powershell
.\.venv\Scripts\python.exe -m alembic -c backend/alembic.ini upgrade 0002:0003 --sql
.\.venv\Scripts\ruff.exe check backend scripts/visit_smoke.py scripts/planner_smoke.py scripts/profile_smoke.py scripts/verify_schema.py
.\.venv\Scripts\python.exe -m pytest -q --tb=short -p no:cacheprovider tests backend/tests
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m scripts.visit_smoke
git diff --check
```

The live sequence ran scripts.visit_smoke in audit and read modes, then once in demo mode after approval. The migration used Alembic offline SQL with a TLS, login and revision preflight in one transaction. scripts.verify_schema checked keys. The full suite used VERIFY_ORIGINAL_PG=yes and read-only PGOPTIONS. A separate FastAPI TestClient GET check verified visit detail, follow-ups, history, profile and linked week. Never replay demonstration writes as a regression check.

### Corrections and limits

A failing boundary test exposed a 500-character validator overriding the landmark limit. A dedicated constraint now enforces 250. A plan query inspection found an invalid SQLAlchemy join target. Projection tests now cover all three completion cases. The original live demo process stalled after capturing the completed summary. It was stopped after independent read-only verification. That combined command did not return a passing exit status. No demonstration writes were replayed. The first live browser check found port 8000 occupied. The harness now binds an ephemeral API port and rejects other API destinations. The first GPS simulation retained a denied permission. Explicit grant and reload fixed the test. See [AI usage](../AI-USAGE.md).

No independent retailer identity infrastructure or authentication is supplied. Latest evidence replaces earlier attempts. A real deployment requires authorization, privacy controls and an agreed audit policy. The app is for a trusted local demo. Phase 7 is deferred.

## Field Visits and Saved Visit Plans enhancement

Choose a BDM and open Field Visits on the sidebar or bottom bar. Priority Outlets defaults to Business Recovery. Coverage and Discovery has its own ranks. Search and filters apply before six-card pagination across the candidate territory. Ranking policy 3.0 and the historical reference date are unchanged. The live schedule uses IST.

Start New Visit opens the outlet selector. An active session replaces this shortcut with Resume Visit. Active Visits shows evidence and answer progress. The shared guided screen contains location, outlet code, landmark, conversation, follow-up and review steps. A schedule is optional. Confirm a specific date or choose unplanned when dates are available. Demonstration mode is a separate choice. Only successful linked completion updates the selected schedule through the existing transaction.

Outlet Visit Planner separates Create Visit Plan and Saved Visit Plans. The latter reads persisted weeks through the new paginated GET `/api/v1/bdms/{bdm_code}/beat-plans`. It loads a page with three SELECTs including BDM validation and batched items. Existing single-week and write contracts remain intact. Visit Planner is the user-facing name for industry-standard Beat Planning.

The week starting 28 December 2026 for BDM009 contains two entries. The cancelled entry consumes no capacity. One linked demo completion means 1 of 10 target slots used, 9 remaining and 1 of 1 active scheduled visits completed. The separate active unplanned session does not count toward that week. No migration or live write was needed for this enhancement.

### Enhancement verification
The production build and Ruff passed. The suite passed 120 tests with one Starlette TestClient deprecation warning. OpenAPI now contains 21 paths. The approved `python -m scripts.field_smoke --live` run compared the BDM009 collection with its single-week endpoint, checked offsets, followed priority search and filtering, resumed the existing visit read-only, reloaded saved plans and opened the completed summary, history and follow-ups. All 8,878 imported records matched. Both snapshots contained the same two plans, three items, two sessions and one follow-up. CSV fingerprints were unchanged.

Edge checked horizontal fit at 375, 390, 768, 1280 and 1440 pixels. Masked screenshots from that run are linked below.

| View | Mobile | Desktop |
|---|---|---|
| Priority Outlets | [375 px](screens/field-priority-375.png) | [1280 px](screens/field-priority-1280.png) |
| Scheduled Visits | [375 px](screens/field-scheduled-375.png) | [1280 px](screens/field-scheduled-1280.png) |
| Active Visits | [375 px](screens/field-active-375.png) | [1280 px](screens/field-active-1280.png) |
| Saved Visit Plans | [375 px](screens/field-saved-375.png) | [1280 px](screens/field-saved-1280.png) |
| Weekly details | [375 px](screens/field-detail-375.png) | [1280 px](screens/field-detail-1280.png) |

These are automated checks using Edge and FastAPI TestClient. No physical device, real location capture or additional live completion was tested. The live BDM009 data did not contain multiple pending weeks for one outlet. The original assessment email remains unavailable for comparison. Phase 7 has not started.

The separate `python -m scripts.field_smoke` replay used supplied outlet records and in-memory responses. It passed explicit schedule selection, early and late timing, scheduled start, reload and resume, abandonment and explicit unplanned start. The [scheduled start](screens/field-mock-scheduled-375.png) and [resumed demo](screens/field-replay-375.png) screenshots are from this offline replay.
