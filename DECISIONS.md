# RetailTrace decisions

TASK.md §§1–5 define the business problem and §§6–8 define handoff. Its footer requires checking the original email before implementation. Architecture below follows the project brief. Intersect does not prescribe the stack in TASK.md.

## Architecture

- Plan one FastAPI application serving the compiled Vite frontend and API. A single origin simplifies startup and deployment. Use a Node build stage and Python 3.12 runtime with Uvicorn.
- Use Pandas for source inspection and ingestion. Keep source history separate from app-created plans and visits in PostgreSQL 17. The user replaced SQLite, adequate for this data volume, for centralized access control, concurrent visit writes, transactional updates and reporting. This adds server setup, credentials, migrations and operational overhead. The user relaxed the internal eight-hour cap for reliability and testing through Dec 28 night. Preserve the assessment estimate pending email verification.
- Derive management views from saved visit outcomes. Preserve evidence type and simulation status. Treat order intent as a discussion outcome, separate from actual billing.

## Open business questions

- Outlet headers contain no explicit BDM code. Historical visits link BDMs and outlets but cannot establish current ownership. Check the assessment and profile coverage before selecting an assignment rule.
- Billing headers show units and value. Credit days alone cannot establish outstanding balances. Keep unavailable financial data unknown.
- Provisional defaults and limitations are documented in docs/BUSINESS_RULES.md. Document any assumptions and test their effects before adoption.

## Local handling

Keep raw files out of new commits by default because the headers include contact and location fields. Review assessment packaging rules before submission. Use the existing Python 3.12 environment because system Python differs from the target.
## Evaluator setup plan

The repository alone will lack the four inputs. Evaluators should use their original Intersect assessment bundle. If unavailable, arrange an authorized private transfer through the assessment owner. Confirm access before handoff. Do not publish a data link or embed records in source, images, fixtures or logs.

1. Clone the repository and create data/raw/ at the root. Copy bdms.csv, outlets.csv, billing-monthly.csv and visit-log.csv there unchanged.
2. For local startup, plan to create a Python 3.12 virtual environment, install pinned backend dependencies, install frontend dependencies from the lockfile, build the Vite app, configure PostgreSQL and migrate with Alembic, run the Phase 2 import and start Uvicorn. The planned alternative uses Compose with read-only CSV mounts and a separate persistent PostgreSQL volume. Exclude raw inputs from Docker build context.
3. Before delivery, publish exact commands in the project README and test from a fresh checkout without the developer's environment or database. Verify missing-file diagnostics, repeat import and a visit visible after restart. Record which paths were actually tested.

These are planned steps. No runnable application exists in Phase 0. Docker is optional for local development. TASK.md §6 permits a verified non-Docker command. Wrap the entire local sequence above in one command. A manual multi-step guide alone would fall short. Test the full process within 15 minutes or provide an authorized live URL.

## Candidate single clarification round (unsent)

1. Is there an authoritative territory roster? Can town aliases guide suggestions and who handles the 46 multiple-visitor cases?
2. Are absent outlet-months unknown or no billing, and is July closed? What weekly capacity and priority goals apply?
3. Which type-specific prompts and non-location identity evidence are expected? How should unavailable evidence be handled?
4. Should collections capture discussion only, and should an obtained order be recorded as an outcome or require an order transaction?
5. Will evaluators have the original CSV bundle? Is placing it in data/raw before one-command startup acceptable, and what private delivery method is approved if needed?

No answers assumed. A clean clone lacks the inputs. If manual placement is unacceptable, resolve approved private provisioning or authorized hosted access before delivery. Never infer zero sales from an absent row without evidence. Treat historical logs as reported activity only.

## Planned runtime

Local PostgreSQL 17 on 5432 needs a database, dedicated restricted app role, migration privileges for the migrator and a separate test database. Use pydantic-settings with DATABASE_URL (postgresql+psycopg scheme), synchronous pooled SQLAlchemy 2.x sessions scoped to each request and Psycopg 3. FastAPI uses 8000 and Vite 5173. Target docker compose up --build with database health check, migrations, idempotent import then one FastAPI origin serving compiled React. Managed PostgreSQL is optional with authorization. Neither startup path verified.


## Phase 1 technical choices

Use the July 31 snapshot, explicit date formats, reversible town normalization and code joins. Review missing pairs separately. At proposed weights and thresholds the highest score is 72.25. Keep this visible rather than lowering the cutoff to manufacture a High example. Validate scoring and weekly capacity with users. Retain the original email check. Review rights for sharing even derived reports and demo excerpts before publishing.

Reproduce on Python 3.12 with pandas 3.1.2 and numpy 2.5.5. The generated per-outlet CSV is private and ignored. Keep generated reports local pending review. No PostgreSQL server is needed for analysis.

## Phase 2 · 2026-12-25

User explicitly authorized local foundation work while email verification remains open. Neon is preferred subject to approval. No location, version availability or billing entitlement assumed. One direct URL per process and small SQLAlchemy pools suit the initial local workflow. No local server port assumed. The API uses SQLAlchemy Core with request-scoped synchronous sessions. The importer uses csv and Decimal for exact conversion and reuses Phase 1 formats and aliases. The audited snapshot is small enough for full in-memory comparison. New snapshots require explicit review. No derived data dependency.

For privacy the directory identifies BDMs by territory and code. The application exposes outlet display names only within the local demo. No scoring or ownership inference for access control. Recharts is installed for future charts. Docker packaging is preparatory. Clean startup remains a later delivery check.
The user-provisioned Neon development target reports PostgreSQL 18.7. Retain PostgreSQL 17 as the local preference and verify compatibility separately. Connectivity alone does not validate migrations.
User identifies the four CSVs as dummy data and permits project use. Obtain the specific Checkpoint E authorization for external processing. Public redistribution remains separate.
Checkpoint E authorization covered Neon development import, replay, read-back and local API and UI verification. Separate test database provisioning and redistribution remain outside this approval.
User revised F to use only original data and the existing Neon database. Test data consistency in a read-only transaction. Do not probe invalid writes or create test resources.

## Phase 3 · 25 December 2026

The user confirmed supervisor approval for Phase 3 and separately authorized read-only Neon verification. The original assessment email remains unverified. Keep policy 3.0 in code with validated weights. Retain 45/75 as provisional independent cutoffs and report category ranks. Merge the 35 and 15 weights into one loss signal. Coverage uses a longer gap horizon and no missing-billing penalty. See docs/PRIORITY_ENGINE.md for assumptions, including recency-only normalization when historical potential is unavailable. Keep detail ranking consistent with territory requests by computing all peers at this scale. No scores, new tables or migrations.

## Phase 4

Supervisor approval reported by the user. Use a full-week PUT and optimistic revision guard. The stored header implies confirmed state. Retain cancellation and rescheduling history. The one-stop-per-outlet constraint intentionally excludes same-week repeat visits until required. Selection source preserves entry path only. BDM display names are now included solely for local identity selection. No policy 3.0 change. Provisioning, developer writes and read access each require separate approval.

## Phase 5 — Read-only outlet preparation

Reuse the historical recommendation service over one town to preserve candidate and category ranks. Load the selected visit timeline in the same transaction. Keep the changing weekly plan in the shared React workspace to preserve draft changes. Version preparation separately from scoring and record no answers. One timeline response avoids pagination complexity at this dataset size. Reassess with longer histories.

## Phase 6

Store latest evidence and the bounded response snapshot on the session. Keep independent follow-ups relational. Derive completed beat state through a join and bump the schedule revision on completion so stale planners cannot overwrite the change. Use the server clock and preserve early or late timing. Use manual entry because the field label infrastructure has not been provisioned and a camera would add device and permission dependencies. Demo labels are deliberately public. Reports of landmarks never upgrade identity, location or confidence.

## Phase 6 navigation enhancement

Field execution remains independent of schedule creation. A weekly link needs an explicit choice whenever pending dates exist. Unplanned visits leave all schedule rows alone. The overview counts saved scheduled work across weeks and labels demo completions. Unplanned activity belongs in Visit History. A batched GET collection avoids looking up every calendar week separately. The separate priority queues retain policy 3.0 ranks.

### Management reporting · Phase 7
Use one filtered, read-only report with view-specific detail pages. Reuse the recommendation snapshot, batched schedule completion projection and issued follow-ups. This keeps aggregates and records consistent within a request at the supplied scale. It loads the full reporting population before slicing details. Revisit database-side aggregation and pagination as activity grows. Keep field and demonstration sessions mutually exclusive in activity reports. Monitor complete saved schedules across both modes with explicit demo counts. Retain inferred candidate labels, overlap flags and actual response codes. No inferred business causes, employee scores, write controls or schema changes.

## Phase 7.1
Use revocable opaque sessions with separate account lookup transactions. Candidate territory access is provisional. Private activity uses BDM ownership.

## Hybrid assessment revision
Use in-memory BDM demo sessions behind a local environment flag because auth_sessions requires a real account. This avoids dummy credentials and migration changes. Single-worker restart invalidation is acceptable for this demo.
## Phase 9
Use one same-origin FastAPI service with the existing Neon database. Native loopback keeps assessment selection available. Keep the peer check intact across container and hosting boundaries. Docker bridge clients use manager login only. Do not forward untrusted proxy headers. A public deployment cannot deliver the controlled assessment workflow.
The owner chose public passwordless BDM selection for the dummy-data hackathon. Enable explicitly on the Render hostname. Anyone with access may create persistent activity. Manager routes retain authentication.
