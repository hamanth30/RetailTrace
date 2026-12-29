# PostgreSQL design

The verified development database runs Neon PostgreSQL 18.7. The optional local Compose profile targets 17. Phase 3 reads the existing four tables at revision 0001 through read-only snapshots. No persisted scores or schema changes.

## Phase 1 proposal

The following is the Phase 1 proposal. See the Phase 2 implementation below. Source joins below use exact codes. No direct territory foreign key exists. Town and type describe many outlets per label. A billing row appears monthly, a visit ID identifies one reported event.

~~~mermaid
erDiagram
    OUTLET ||--o{ BILLING : "Outlet Code"
    OUTLET ||--o{ HISTORY : "Outlet Code"
    BDM ||--o{ HISTORY : "BDM Code"
    TERRITORY_LABEL ||--|| BDM : "observed only"
    TOWN_LABEL ||--o{ OUTLET : Town
    TYPE_LABEL ||--o{ OUTLET : Type
~~~

## Proposed storage

Default id is UUID primary key for new entities so sessions can carry stable retry identifiers. Source codes and visit IDs remain TEXT keys. FK fields named after the parent use its key type. Other fields are TEXT unless marked. ? means nullable. U denotes unique. PK and U imply indexes. Index referencing keys when not covered by a leading index column. Use NUMERIC and Python Decimal for amounts. Historical calendar dates and local times remain separate. Live events use TIMESTAMPTZ with Asia/Kolkata display.

|Entity and purpose|Keys and fields|Extra constraints and indexes|
|---|---|---|
|BDM staff|code PK, name, territory, phone?, joined DATE|territory index, no permanent uniqueness assumption|
|Outlet master|code PK, name?, type, town_raw, town, owner, phone?, onboarded DATE, credit_raw?, credit_days INTEGER?, lat? and lon? DOUBLE PRECISION, status?|town/type index, paired coordinates with range checks, nonnegative days|
|Assignment candidate or approved history|id, outlet FK, bdm FK?, state, basis, valid_from DATE, valid_until DATE?|U one open decision per outlet, index bdm/state, allow unresolved, prevent overlapping confirmed periods|
|Billing reported month|outlet FK + month DATE composite PK, units INTEGER, value NUMERIC|first day, month index, review adjustments before ingest|
|History imported visit|visit_id PK, bdm FK, outlet FK, bdm_label, outlet_label?, day DATE, check_in TIME?, minutes INTEGER?, purpose?, remarks?|outlet/day and bdm/day indexes, no unique day constraint|
|Plan weekly header|id, bdm FK, week DATE, capacity INTEGER, demo BOOLEAN|U bdm/week/demo, positive capacity|
|Item planned stop|id, plan FK, outlet FK, original_day DATE, day DATE, state, reason?, recommended BOOLEAN, score NUMERIC?, rule_version|U active plan/outlet/day, day/state index, score 0–100|
|Snapshot eligible outlets for metrics|plan FK + outlet FK PK, band, score NUMERIC?, version|plan/band index, include review rows|
|Session actual visit|id, bdm FK, outlet FK, item FK?, template FK, started TIMESTAMPTZ, ended TIMESTAMPTZ?, state, demo BOOLEAN|U completed item when linked, bdm/started and outlet/started indexes, end ≥ start, enforce matching plan context|
|Evidence observation|id, session FK, kind, captured TIMESTAMPTZ, lat?, lon?, accuracy_m?, distance_m? DOUBLE PRECISION, matched BOOLEAN?, status, reason?|session/kind index, nonnegative metres, no reusable raw code|
|Template versioned checklist|id, type, version INTEGER|U type/version, immutable once used|
|Prompt checklist item|id, template FK, position SMALLINT, question, response_kind, required BOOLEAN|U template/position, position 1–5|
|Response discussion|session FK + prompt FK PK, category, detail JSONB?|prompt/category index, validate payload and session template|
|Action agreed work|id, session FK, outlet FK, bdm FK responsible, kind, description, due DATE, state, done TIMESTAMPTZ?, cancellation_reason?|bdm/state/due index, enforce session/outlet match and completion state|

~~~mermaid
erDiagram
    BDM o|--o{ Assignment : candidate
    Outlet ||--o{ Assignment : has
    Outlet ||--o{ Billing : bills
    Outlet ||--o{ History : reports
    BDM ||--o{ History : logs
    BDM ||--o{ Plan : owns
    Plan ||--o{ Snapshot : freezes
    Outlet ||--o{ Snapshot : ranked
    Plan ||--o{ Item : schedules
    Outlet ||--o{ Item : target
    Item o|--o{ Session : attempts
    BDM ||--o{ Session : starts
    Outlet ||--o{ Session : receives
    Session ||--o{ Evidence : collects
    Template ||--o{ Session : guides
    Template ||--|{ Prompt : contains
    Prompt ||--o{ Response : answers
    Session ||--o{ Response : records
    Session ||--o{ Action : generates
    BDM ||--o{ Action : responsible
    Outlet ||--o{ Action : concerns
~~~

## Import and write boundaries

Apply Alembic first. Stage the four private inputs with hashes and row numbers. Validate against DATA_DICTIONARY and reject conflicting keys or orphans before merge. Preserve raw spellings and originals privately. Load masters before facts in a transaction. Identical key and content is a no-op. Review changed payloads explicitly before updating imported attributes. Never truncate, cascade-delete, overwrite assignments or touch live sessions on reimport. Compare counts and rerun with an existing live visit in an isolated PostgreSQL database. Restrict access to contacts, GPS and remarks.

Use synchronous pooled SQLAlchemy sessions per request with bound parameters. Atomically lock active session, validate template responses and evidence, save commitments, close session and update linked item. Repeated completion returns the same result. Roll back on failure.

## Phase 2 implementation

Revision 0001 freezes SQLAlchemy Core metadata in backend/app/schema_v1.py. A fresh schema gains four tables and Alembic's alembic_version.version_num for revision tracking. No destructive downgrade. No existing records are removed. See DATA_ANALYSIS.md#data-dictionary for every column. The earlier 14-entity model remains a proposal.

- bdms uses bdm_code as primary key with a territory index.
- outlets uses outlet_code as primary key. Indexed reporting_town is the only additional business-table column. It applies Phase 1 casing and aliases to support territory comparisons while retaining town. Coordinates are exact NUMERIC with range checks. Credit terms remain raw text.
- monthly_billing uses the outlet FK and month DATE as its composite primary key. A check requires day one. Units are integers and value is NUMERIC.
- historical_visits uses visit_id as primary key with indexed manager FK and composite outlet FK/date index. Nullable TIME is distinct from Visit Date. No timestamps or GPS inferred.

A unique normalized town match supplies an inferred candidate. A different historical visitor or multiple territory candidates means ambiguous. No territory match means unassigned. No ownership or score stored. Use TIMESTAMPTZ for future application events.

## Applied migration 0002 · weekly planning

The SQL targets the configured development schema after 0001. It creates only the following objects and advances alembic_version. No source column or row changes. No destructive downgrade.

|Table|Column group|Purpose|
|---|---|---|
|beat_plans|bdm_code, week|Composite primary key for one header per BDM and DATE week start. BDM FK.|
|beat_plans|capacity, revision|Positive integer target and optimistic edit guard.|
|beat_plans|created_at, updated_at|Server TIMESTAMPTZ creation and latest confirmation times.|
|beat_plan_items|bdm_code, week, outlet_code|Composite PK prevents duplicate selections. Composite parent FK and indexed outlet FK.|
|beat_plan_items|day, position|DATE in the seven-day range and positive order unique per plan, deferred for swaps.|
|beat_plan_items|status, source|Constrained planned/rescheduled/cancelled and manual/recovery/coverage.|
|beat_plan_items|note, history|Planning note up to 500 characters and JSONB array of dated change reasons. No historical discussion implied.|

Confirmed state is represented by an existing header. Draft state lives in browser memory. No separate plan ID, item ID or recommendation snapshot is required for this scope. Never interpret these records as completed visits.

## Revision 0003 · Guided visits

The Alembic upgrade from 0002 creates two tables in one transaction. Offline SQL contains two CREATE TABLE statements, four explicit CREATE INDEX statements and one version update. No original table, beat constraint or historical record is changed by the migration.

| visit_sessions column | Type and purpose |
|---|---|
| id | UUID PK for session lookup |
| bdm_code, outlet_code | Required text FKs to original master keys for scope and ownership |
| week | Optional DATE. Composite FK with BDM and outlet references beat_plan_items. Null for unplanned work |
| demo | Required boolean provenance, immutable via API |
| status, revision | Restricted lifecycle text and positive integer for stale-update rejection |
| started_at, ended_at | TIMESTAMPTZ start and nullable terminal time. Enforces end-state consistency and ordering |
| checklist | JSONB version, outlet type and one to five question snapshots |
| draft | JSONB answer map, reason and proposed tasks. Finalized in place for an immutable session |
| location, identity | Nullable JSONB latest readings or explicit errors and server receipt times. Identity stores result only |
| landmark_text, location_description | Optional VARCHAR(250) and VARCHAR(500) for nearby landmark and specific counter location |
| landmark_recorded_at | Nullable TIMESTAMPTZ present when either description exists |
| classification | Required summary text derived from separate signals |

Outlet lookup index plus two partial unique indexes enforce one active visit per BDM and one non-abandoned visit per linked stop. An abandoned link can be retried. A single evidence snapshot and bounded five-question set fit the parent lifecycle without separate history or template tables.

| followups column | Type and purpose |
|---|---|
| id, session_id | UUID PK and indexed FK to visit_sessions, deriving BDM, outlet and demo provenance |
| description, due | Nonempty VARCHAR(500) and required DATE for a specific task |
| status | Open, completed or cancelled text for independent progress |
| created_at, closed_at | TIMESTAMPTZ events with null closure only for open actions |

Follow-ups have their own table because they can change after the visit locks. See [transaction rules](GUIDED_VISITS.md) and [location semantics](GUIDED_VISITS.md#visit-verification).

## Phase 7.1
0004 adds app_users with UUID primary key, unique normalized username, Argon2id hash, active flag, role and timestamps. BDM accounts require a unique bdms foreign key. Managers require a null mapping. auth_sessions has a digest primary key, indexed user FK, creation, indexed expiry after creation and optional revocation timestamps.
