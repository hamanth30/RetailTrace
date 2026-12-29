# RetailTrace architecture

## Phase 9 deployed shape

```mermaid
flowchart TD
  B[Local BDM selector] --> U[React BDM workspace]
  M[Manager sign-in] --> V[React manager workspace]
  U --> F[FastAPI static files and REST]
  V --> F
  F --> A[Session and role checks]
  A --> R[Historical recommendations]
  A --> I[Outlet intelligence]
  A --> P[Visit planning]
  A --> G[Guided visits and verification]
  A --> H[Follow-up management]
  A --> T[Read-only management analytics]
  R & I & P & G & H & T --> S[SQLAlchemy Core and Psycopg]
  A --> S
  S --> N[(Neon PostgreSQL)]
  C[Private original CSVs] --> D[Approved import and validation]
  D --> N
```

## Business workflow

```mermaid
flowchart LR
  A[Select profile] --> B[Review recovery or coverage reasons]
  B --> C[Compare outlet billing and history]
  C --> D[Confirm weekly plan]
  D --> E[Start or resume visit]
  C -->|Unplanned| E
  E --> F[Record available evidence and limitations]
  F --> G[Answer up to five questions]
  G --> H[Review actions and complete]
  H --> I[Track follow-ups]
  H --> J[Management review]
  I --> J
```

The assessment service uses one worker with temporary BDM tokens. Manager sessions persist separately. FastAPI serves the compiled UI and explicitly registered workspace URLs. Unknown API paths return an error. Health checks are independent of source readiness.


~~~mermaid
flowchart LR
  UI[React directory] --> API[FastAPI on loopback]
  Client[OpenAPI client] --> API
  API --> Routes[Recommendation routes]
  Routes --> Service[Priority service]
  Service --> Repo[Snapshot repository]
  API --> Directory[Shared territory query]
  Repo --> Directory
  Directory --> DB[(Neon PostgreSQL 18.7)]
  Repo --> DB
  Service --> Domain[Pure Decimal calculations and ranking]
  CSV[Four original CSVs] --> Import[Authorized Phase 2 importer]
  Import --> DB
  CSV --> Replay[Local calibration]
  Replay --> Domain
~~~

The Vite development server runs at 127.0.0.1:5173 and Uvicorn at 127.0.0.1:8000. The React workspace now integrates recommendations and weekly planning. See the Phase 4 flow below. The optional Dockerfile bundles static assets with app/serve.py. Compose and clean startup remain unverified. No public deployment.

## Request path

- backend/app/main.py creates the app, sets CORS and sanitized errors and keeps the original routes. params.py shares identifier and paging validation. db.py owns settings, pooling and session cleanup.
- directory.py exposes shared SQLAlchemy Core territory and conflicting-visitor expressions. schema_v1.py remains frozen for Alembic 0001.
- recommendations.py validates filters, serializes Pydantic responses and handles unknown codes. priority_service.py groups periods and visit statistics and runs the calculator once per eligible outlet.
- priority_repository.py opens a repeatable-read, read-only transaction. It checks BDM existence for lists, selects directory identities, retrieves billing in one batch and groups count, most recent date and 30-day frequency in PostgreSQL. The visit conflict predicate uses the same historical cutoff.
- domain/priority.py owns input and output contracts, validated frozen policy, comparison, activity, explanations, normalization and ranking. It has no database, clock or network dependency. Pagination follows territory ranking and filters.
- Detail computes ranks across the snapshot to preserve peer context. Four SELECTs per BDM request and three per detail plus one transaction setting were measured. The correlated conflict predicate is part of one SQL statement. Detail processes all 820 outlets, which is reasonable for this extract. Revisit scope and query plans if volume grows. Recommendation scores are calculated without persistence or external inference.

~~~mermaid
erDiagram
  outlets ||--o{ monthly_billing : outlet_code
  outlets ||--o{ historical_visits : outlet_code
  bdms ||--o{ historical_visits : bdm_code
~~~

Outlet-month is a composite key and visit_id preserves repeats. No source-backed ownership relationship exists. No new business columns were added.

## Boundaries

The configured development target uses PostgreSQL 18.7 over client TLS. Local Compose still offers PostgreSQL 17. Browser code never receives credentials. Only expose loopback endpoints during development. No authentication exists. The BDM code is a filter. The local BDM selector includes staff display names. Responses omit owner, phone, coordinates and remarks. Live verification requires action-specific permission. CSV calibration and the service share the calculator, so matching outputs verify data retrieval and integration. Independent formula tests and baseline reconstruction provide additional checks.

## Phase 4 flow

~~~mermaid
flowchart LR
  App[App.tsx and demo identity] --> Client[api.ts queries]
  App --> Recs[Recommendations.tsx]
  App --> Planner[Planner.tsx in-memory draft]
  Recs --> Client
  Planner --> Confirm[Review dialog]
  Confirm --> Client
  Client --> Routes[FastAPI planning routes]
  Routes --> Service[Transaction service]
  Service --> Rules[Validation and transitions]
  Service --> Repo[Plan repository]
  Repo --> DB[(Neon PostgreSQL)]
~~~

main.tsx mounts the router. App.tsx owns workspace state, navigation, current week, pending edits and plan reloads. directory.ts contains directory contracts. api.ts holds network handling, date arithmetic and payload conversion. Recommendations.tsx contains territory-wide filters, paged cards and details. Planner.tsx contains the draft editor, capacity display and modal confirmation. Switching BDM remounts the workspace. Query results are keyed to path and retry, and obsolete requests are aborted. Only rt.bdm is stored locally.

The existing read routes still use the source tables. The planning package separates schemas, validation, repository, transaction coordination and routes. Only PUT writes. Keep the unauthenticated deployment on loopback. CORS and origin checks do not authenticate the caller. Server settings define today in IST and default capacity. No scheduler or background mutation.

## Phase 5

React Router in App.tsx matches /outlets/:outletCode. OutletLink carries week and origin. Profile.tsx loads Recharts on demand and composes the existing plan state with the profile GET. FastAPI recommendations.py calls intelligence.py for Pydantic assembly. priority_repository.py batches town evidence and the selected timeline. priority_service.calculate and domain/priority.py own scoring. domain/preparation.py owns the versioned questions. See [query details](GUIDED_VISITS.md#outlet-intelligence). No schema changes.

## Phase 6

App.tsx routes /visits/{outletCode}, /visits/{uuid} and /followups to VisitLinks.tsx and Guided.tsx. visitApi.ts handles single-shot geolocation and JSON submissions. FastAPI registers visits/routes.py, with input models, application service, pure evidence rules, SQLAlchemy repository and frozen schema under backend/app/visits. The service reuses the existing candidate snapshot and Phase 5 preparation definitions. Plan reads join only completed sessions. See [guided visits](GUIDED_VISITS.md).

## Field Visits workspace

FieldVisits.tsx composes existing recommendation, plan and application history types. schedule.ts handles date grouping and denominators. The client reads successive API pages to cover the selected territory and all persisted weeks before filtering, then displays six priority cards or saved weeks at a time. This suits the current territory sizes. For large archives, move filters and summary aggregation to the server. Active evidence progress needs a single detail request because only one session may be active. VisitLinks.tsx delegates all submissions to the existing session endpoints. No schema or policy changes.

## Phase 7 management reporting
The lazy React management workspace reads a FastAPI GET route. Pydantic validates query filters. The repository opens the same read-only repeatable snapshot used by policy 3.0 and batches historical visitor counts, staff, plans, stops, sessions and actions. The reporting service scopes and aggregates those records before paging. Weekly stops are grouped by both BDM and week. No new persistent objects, background jobs or external services. See [management metrics](BUSINESS_RULES.md#management-metrics).

## Phase 7.1
The login gate restores an HTTP-only cookie session. Vite proxies /api. Business routers require account scope. See AUTHENTICATION.md and AUTHENTICATION.md#rbac.

## Hybrid assessment revision
Hybrid access uses a bounded single-worker registry for local BDM sessions. Manager sessions remain in PostgreSQL. See AUTHENTICATION.md. No schema change.
