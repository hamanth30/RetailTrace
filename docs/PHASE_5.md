# Phase 5 report · Outlet intelligence and preparation

## Outcome

The profile is implemented and available for local review. Read-only Neon verification passed after explicit Phase 5 approval. Supervisor review remains pending. Phase 6 has not begun.

## Implementation and file map

| Area | New | Changed |
|---|---|---|
| backend/app | intelligence.py, domain/preparation.py | priority_repository.py, recommendations.py, domain/priority.py, serve.py |
| backend/tests | test_intelligence.py | test_foundation.py |
| frontend/src | Profile.tsx, profile.css, OutletLink.tsx | App.tsx, Planner.tsx, Recommendations.tsx, api.ts |
| scripts | profile_smoke.py | planner_smoke.py |
| docs | PHASE_5.md, OUTLET_INTELLIGENCE.md, CONVERSATION_PREPARATION.md, screens/profile-{375,1280}.png | SYSTEM_ARCHITECTURE.md, API_REFERENCE.md, BUSINESS_RULES.md, DEMO_SCENARIOS.md, UI_DESIGN_SYSTEM.md |
| root | — | PROJECT_PLAN.md, DECISIONS.md, AI-USAGE.md |

[Architecture](SYSTEM_ARCHITECTURE.md) and [profile flow](OUTLET_INTELLIGENCE.md) cover the route, lazy-loaded chart, historical snapshot, batching, privacy and plan integration. The [API reference](API_REFERENCE.md) includes a partial JSON example. The [question catalog](CONVERSATION_PREPARATION.md) lists all 20 prompts and response metadata for four channels.

## Source demonstration

Select BDM009, choose 28 December 2026, and open OA0595 from recovery. Trichy’s Mobile Specialist shows June 2,212,000 on 28 units and July 806,000 on 13 units. The change is −1,406,000 or −63.56%. Review February through July in amount and unit views. Currency and July closure remain unconfirmed. Missing months break the line, explicit zero stays visible, and unsupported percentages stay unavailable.

Two records appear, 5 June and 1 May. The latest was 56 days before 31 July. Visit ID keeps same-day entries separate. Remarks are optional. Historical GPS evidence is unavailable. Expand the explanation for recovery rank 1 and 81.78 points from decline 31.78, recency 30 and potential 20. Policy 3.0 retains recovery weights 50/30/20 and coverage 80/20. No cross-category rank is calculated.

Read the five prompts, then inspect Weekly beat and return via Open beat plan. The Phase 4 baseline expects OA0595 planned for 29 December and OA0361 moved then cancelled, revision 3 with one of ten slots used. Offline checks verify an empty plan and a local draft using the real outlet. The approved live check verified the revision, dates, reschedule and cancellation history and navigation from the saved planner.

[Additional examples](DEMO_SCENARIOS.md) came from the original files. OA0808 also exercises a long name. No synthetic business data or alternate database was used.

## Verification

- [x] Original files match scripts/snapshot.sha256. Local validation found 12 managers, 820 outlets, 2,142 monthly records and 5,904 visits, totaling 8,878.
- [x] Profile entry from dashboard, directory and planner draft, back navigation, refresh, API failure and retry, invalid code and missing records passed in local Edge with CSV-backed responses.
- [x] Playwright checked chart resizing, six calendar positions and page width at 375, 390, 768, 1280 and 1440 px. [Mobile](screens/profile-375.png) and [desktop](screens/profile-1280.png) are masked Edge captures using the live Neon API. The mobile full-page capture hides fixed navigation to avoid covering content.
- [x] The production build includes TypeScript checking. Ruff checked the backend and both browser scripts.
- [x] All ten Neon responses matched CSV-backed profiles including ordered timelines. SQLAlchemy measured one transaction setting plus four SELECTs for a valid outlet, excluding the separately loaded plan and connection setup. Legacy outlet, priority, billing, visits and BDM directory GETs passed a separate TestClient cross-check. Invalid and unknown codes returned 422 and 404.
- [x] Approved private configuration access, TLS and read-only PostgreSQL verification passed. All 8,878 records matched the CSVs before and after browser checks. Six application tables plus Alembic metadata, revision 0002, both demo stops and all plan rows were unchanged. No migration or write was executed.
- [x] Pytest passed 83 offline with one opt-in skip, then all 84 with Neon, including 16 new tests. One Starlette warning concerns the TestClient HTTPX dependency. Live browser checks at all five widths passed, including the planned date and cancellation workflow in read-only view.
- [ ] Human review and original assessment email reconciliation. TASK.md is a reconstruction.

### Commands used from the repository root

```powershell
.\.venv\Scripts\ruff.exe check backend scripts/profile_smoke.py scripts/planner_smoke.py
.\.venv\Scripts\python.exe -m pytest -q --tb=short -p no:cacheprovider tests backend/tests
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m scripts.profile_smoke
$env:PGOPTIONS='-c default_transaction_read_only=on'
$env:VERIFY_ORIGINAL_PG='yes'
.\.venv\Scripts\python.exe -m pytest -q --tb=short -p no:cacheprovider tests backend/tests
.\.venv\Scripts\python.exe -m scripts.profile_smoke --live
git diff --check
```

The user approved read-only verification for this run. Future live checks require applicable approval. Stop on any difference. No permission for imports, plan edits, migrations, commits or publication is implied.

## Corrections and boundary

Screenshot review caught inconsistent number grouping and an empty plan labelled saved. Both were fixed. The browser locator was corrected to account for the planner count. See [AI usage](../AI-USAGE.md). The BDM selector is a demo convenience. No authentication, guided visit, location capture, evidence verification, stored responses, completion or management reporting was added. Version 1.0 prompts are reusable after approval of the next phase.
