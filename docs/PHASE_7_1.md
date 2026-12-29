# Phase 7.1 - Hybrid assessment access

## Final revision
[Local startup](../README.md) requires ASSESSMENT_DEMO=true for passwordless selection. Run one worker on loopback. Select any of the twelve source profiles. Exit Demo clears the workspace and revokes the temporary token. No profile selection proves identity. Real business writes remain possible. Public deployment is unsafe. Managers use separate password authentication. No scoring or visit evidence policy changed.

Approved read-only Neon check on 29 December confirmed revision 0004, one active manager and zero BDM accounts. All twelve profiles were returned. Temporary sessions switched from BDM001 to BDM009, restored with /auth/me, rejected management and cross-BDM reads, then signed out. OA0595 still had five saved responses and a landmark. All 8,878 records matched original CSVs and pinned hashes. Two plans, three items, two visits and one action compared equal before and after. No new schema, account, persistent session or business changes.

## Architecture and permissions
The hybrid access gate uses a server-provided profile, with no role selector or browser-storage credentials. Valid sessions restore on refresh. The Vite proxy and container use same-origin API paths. See [session security](AUTHENTICATION.md), [endpoint inventory](RBAC.md) and [private setup](ACCOUNT_PROVISIONING.md).

| Operation | BDM | Manager |
|---|---|---|
| Directory, recommendations, intelligence | Self and candidate territory | Organization reads |
| Plans, guided visits and actions | Own reads and writes | Read only |
| Management analytics | Denied | All managers and territories |
| Sign in, restore, sign out | Yes | Yes |

Server dependencies enforce roles, path and query identity, candidate scope and account status. Body identities must match the actor and are replaced with the account code before writes. Existing repository ownership predicates protect visit and action identifiers. The historical timeline belongs to the outlet. Candidate territories are provisional. Login is independent of field and demonstration evidence.

## Database and approvals
Checkpoint A was approved and applied to the existing Neon database after TLS, role and revision checks. Offline SQL review showed two tables, two additional session indexes and the Alembic update. Revision 0004 was verified with matching column sets and initially empty app_users and auth_sessions. No destructive downgrade.

The revision removes the need for BDM account provisioning. One active manager was inserted using Argon2id. No BDM accounts or local password vault were created. The user-selected assessment password matches the identifier and was shared in chat. It is weak. Keep this instance private and replace the credential before sharing access. No credentials are included here.

Checkpoint C was not authorized for live session creation. No authentication sessions were created. Before and after both approved operations, all 12 BDMs, 820 outlets, 2,142 billing rows and 5,904 historical visits matched the pinned original files. CSV fingerprints matched. Both plans, all three scheduled items, both visit records including JSON responses and evidence, and one follow-up compared equal. The active BDM009 visit and separate completed demonstration were preserved. Live recovery after sign-in remains unverified.

## Files and checks
- New backend/app/auth.py, auth_schema.py and backend/alembic/versions/0004_auth.py. Updated main, db, serve, visit routes, requirements and environment template.
- New frontend/src/Auth.tsx and auth.css. Updated App, API clients, management components and Vite proxy.
- New business_client.py and test_auth.py under backend/tests. Updated six existing route test modules, scripts/field_smoke.py and scripts/planner_smoke.py. Added scripts/auth_admin.py and scripts/auth_browser.py. Updated ignore rules, project records, architecture, database, API, security, UI, management and demonstration docs.
- The previous BDM password test was replaced by selection and configuration cases. Local suite passed 143 with one opt-in PostgreSQL test skipped and a Starlette TestClient deprecation warning. Existing business tests override access dependencies only in test clients. The separate security suite uses actual guards and mocked database results. Account status, expiry and revocation predicates were checked structurally. No real time expiry experiment.
- Ruff, TypeScript, production frontend build and Git whitespace checks passed. Offline Edge used mocked authentication and CSV-backed reports. Login, both dashboards, refresh, direct route redirects, logout and simulated missing session passed. Layout checks ran at 375, 390, 768, 1280 and 1440 pixels. No live or physical-device screenshots.
- TypeScript detected a duplicated shell fragment. Pytest detected an invalid SQLAlchemy table reference. Browser tests caught a tab receiving its own sign-in broadcast. Corrected all three and repeated checks. See AI-USAGE.md.

| Mocked Edge captures | Mobile | Desktop |
|---|---|---|
| Manager sign-in | [375](screens/auth-manager-login-375.png) | [1280](screens/auth-manager-login-1280.png) |
| Profile selection | [375](screens/auth-login-375.png) | [1280](screens/auth-login-1280.png) |
| BDM | [375](screens/auth-bdm-375.png) | [1280](screens/auth-bdm-1280.png) |
| Manager | [375](screens/auth-manager-375.png) | [1280](screens/auth-manager-1280.png) |

Commands included pip install argon2-cffi, alembic -c backend/alembic.ini upgrade 0003:0004 --sql, python -m scripts.auth_admin migrate, a single approved manager insert through create_manager, python -m pytest -q tests backend/tests, ruff check, npm run build in frontend, python -m scripts.auth_browser and git diff --check.

## Acceptance
The standalone approved read-only check complemented the offline suite. The opt-in PostgreSQL regression stayed skipped. One Starlette deprecation warning remains. Edge used mocked authentication and original source data at five widths. Manager credential verification used isolated tests only. No live manager login, physical-device, public deployment or clean evaluator installation test. Ready for local assessment review. Before any broader access replace the weak manager password and implement verified individual access and authoritative permissions. No commit, push, deployment or Phase 8.

Signed-out users start with BDM selection. Manager sign-in requires an explicit click. Local assessment mode was enabled with approval and requires a backend restart. The frontend build and offline Edge checks passed at five widths. Empty and unavailable profile responses kept the selector visible.
