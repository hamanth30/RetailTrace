# RetailTrace

**Every outlet. Every visit. Every insight.**

A distributor needs to understand which retailers need attention and what happened at each counter. Three adjacent shops can share the same GPS reading. RetailTrace combines billing trends, visit history, counter evidence and recorded conversations in a single field workflow. Managers can review the resulting actions without a second reporting form.

## Hosted evaluator access

Open the HTTPS link and select a BDM directly. Only Manager Login requires credentials. Anyone who discovers the URL can access any BDM profile and make persistent changes. See [Render setup](docs/PHASE_9.md#render-assessment).

## Quick start on Windows

Use Python 3.12, Node.js 26 with npm, internet access for dependencies and an authorized, populated PostgreSQL database at Alembic revision 0004. Start in the repository root. Stop other servers using port 8000 first.

1. Obtain private setup authorization. If starting fresh, copy `.env.example` to `.env` and configure DATABASE_URL privately. Keep an existing configured file. Set APP_ENV=development and ASSESSMENT_DEMO=true only on a controlled local machine.
2. Run one command in PowerShell.

~~~powershell
python start.py
~~~

3. Open [RetailTrace](http://127.0.0.1:8000/login). Select a BDM or use Manager Login. Stop with Ctrl+C. Use `python start.py --port 8100` for a different port.

The launcher creates or reuses .venv, installs dependencies on first run or lock changes, builds the UI and starts one loopback FastAPI process. Use --install to repair dependencies. Startup performs no migrations, import or account provisioning. A checkout alone has no business data. See [deployment and verification](docs/PHASE_9.md) for timing and access limits.

### Docker Compose

With Docker Desktop running and DATABASE_URL privately configured, run `docker compose up --build`. Open the same local URL. Stop with `docker compose down`. React and FastAPI share one container and use existing Neon. No Vite or new database is needed. The optional local PostgreSQL profile is separate.

**Use the Python command for the complete BDM demo.** Compose uses bridge networking and disables passwordless selection. Its local HTTP configuration supports manager access only. Docker is unverified. Never expose the local configuration through a tunnel or public proxy.

## A walkthrough

| BDM | Manager |
|---|---|
| Select a profile and compare recovery and coverage queues. Inspect the reasons for a priority. | Sign in separately and open Management Overview. |
| Review an outlet's billing, visits and conversation prompts. Review and confirm a weekly schedule. | Filter by territory and compare historical opportunities with live plan and visit activity. |
| Start or resume a field visit, record evidence and answer up to five contextual questions. | Inspect evidence limitations, outcomes and outstanding actions. |
| Review and complete the visit. Track follow-ups through closure. | Business records are read-only for managers. |

[Mobile entry](docs/screens/auth-login-375.png) · [BDM workspace](docs/screens/auth-bdm-1280.png) · [Manager workspace](docs/screens/auth-manager-1280.png). These are masked browser test captures with mocked authentication.

![RetailTrace sign-in](docs/screens/auth-login-375.png)

## Architecture and configuration

React, Vite, TypeScript, Tailwind, Lucide and Recharts build into frontend/dist. FastAPI and Uvicorn serve those files, known React routes and same-origin /api/v1 requests. SQLAlchemy Core and Psycopg connect to Neon PostgreSQL. Alembic manages schema versions.

| Path | Responsibility |
|---|---|
| frontend/src | Role-specific workspaces and API clients |
| backend/app | HTTP guards, domain rules, queries and transactions |
| backend/alembic | Database revisions |
| scripts | Private source validation, provisioning and verification |
| tests and backend/tests | Regression and authorization checks |
| docs | [Architecture diagrams](docs/SYSTEM_ARCHITECTURE.md), [API](docs/API_REFERENCE.md) and delivery records |

Use [.env.example](.env.example) for the supported settings. Keep API_PREFIX=/api/v1. Remote DATABASE_URL requires the postgresql+psycopg scheme and TLS. CORS_ORIGINS is a JSON list of exact origins. Use [] locally for same-origin serving. BUSINESS_TIMEZONE is Asia/Kolkata. WEEK_START=0 means Monday and WEEKLY_CAPACITY defaults to 10. HISTORICAL_REFERENCE_DATE pins the analysis to July 31, 2026. VISIT_RADIUS and VISIT_ACCURACY default to 50 and 30 metres. OUTLET_TOKENS is a private JSON map of distinct counter codes, empty by default.

Local demo selection grants real scoped write access to anyone on the machine. Tokens live in one worker and disappear on restart. Production selection requires the explicit Render assessment configuration. Managers use Argon2id password checks and revocable database sessions. Cookies are HTTP-only, SameSite strict and secure in production. Eight-hour session lifetimes are in code. No signing key setting is required. See [access rules](docs/RBAC.md).

## Private data and first-time setup

Prefer a supervised, authorized local demonstration. Never give evaluators the owner's Neon credentials. For an independent installation, obtain permission and supply the originals privately under data/raw or use evaluator-provided originals. An authorized administrator must provision a dedicated database role. Follow [local setup](docs/LOCAL_SETUP.md) and [ingestion](docs/DATA_INGESTION.md) for approved Alembic upgrade head, dry run, import and verification. Provision a manager separately via [account setup](docs/ACCOUNT_PROVISIONING.md). Never rerun provisioning on the existing installation. Share temporary access individually through an approved secure channel and revoke it after review.

| Private source | Rows | Use |
|---|---:|---|
| bdms.csv | 12 | Candidate territories |
| outlets.csv | 820 | Retailer profiles |
| billing-monthly.csv | 2,142 | Monthly value and units |
| visit-log.csv | 5,904 | Historical visits |

## Interpretation and limits

Town and visit history suggest territory ownership. Ambiguity is retained. Recovery ranks observed declines and coverage ranks contact opportunities separately within territory. Compare July with June where both observations exist. Missing billing is unknown. Historical scores stay separate from current activity. See [scoring policy](docs/PRIORITY_ENGINE.md).

The device reports a single location and accuracy. The server timestamps evidence and calculates proximity. A BDM-reported landmark supplies context. Counter-specific codes help distinguish shops but can be shared. Neither proximity nor a matching code proves a conversation. Simulated evidence is labelled. Collections discussions and order intent record outcomes without settling payments or fulfilling orders. See [verification](docs/VISIT_VERIFICATION.md).

## Scope and next steps

The controlled demo omits individual production BDM authentication and complex hierarchies pending authoritative staff assignments. One-time GPS avoids continuous tracking. Manual scheduling keeps priorities visible without route optimization. ERP integration, payments and fulfillment require transaction controls outside this workflow. Deterministic rules avoid sending records to external language models. Next priorities are individual authentication, verified territory ownership, managed counter credentials and timed clean installation testing.

## Verification

The Phase 9 suite passed 144 tests including the approved original database comparison. Run `python -m pytest -q` in the activated environment with private inputs. The database test requires separate opt-in. Run `ruff check`, `python -m pip check` and `npm.cmd --prefix frontend run build` for lint, dependency, TypeScript and production checks. See [Phase 9](docs/PHASE_9.md), [submission checklist](docs/SUBMISSION_CHECKLIST.md) and [AI usage](AI-USAGE.md).
