# Local read-only API

GET under /api/v1. OpenAPI at /openapi.json and Swagger UI at /docs. No authentication or authorization. Selecting a code only filters records. Keep local. Responses use no-store. Directory and history lists are arrays ordered by code or newest date first. limit defaults to 25 and accepts 1–100. offset defaults to 0 and accepts 0–1000000.

|Path|Result|
|---|---|
|/health|Process status|
|/ready|Can select from all four tables, independent of import completeness|
|/bdms|Staff codes, display names and territories for local demo selection|
|/bdms/{bdm_code}|One manager|
|/bdms/{bdm_code}/outlets|Unique town candidate including conflicting visit evidence|
|/outlets|Directory, optional exact town filter on reporting_town|
|/outlets/{outlet_code}|Code, nullable store label, channel, reporting town, candidate and assignment|
|/outlets/{outlet_code}/billing|Month, units and exact decimal value as a string|
|/outlets/{outlet_code}/visits|Visit ID, manager code, date, optional time, minutes and purpose|

Identifiers follow BDM plus three digits or OA plus four digits. Invalid inputs return 422 when dependencies are available. Missing records return 404. Unavailable service returns 503. Responses exclude owner names, phones, GPS and remarks. No public use or production access controls.

Observed locally with the database disabled, GET /health returned 200 {"status":"ok"} and GET /bdms returned 503 {"detail":"Service unavailable"}. With Neon configured, GET /ready returned 200 {"status":"ready"} and all nine endpoints passed scripts.smoke --live.

## Historical recommendations

The three GET routes below share /api/v1. For an individual result read reference_date and policy_version on the item. Use summary for metadata on empty results.

|Path|Result|
|---|---|
|/bdms/{bdm_code}/recommendations|Paged array of candidates, recovery first, then coverage|
|/bdms/{bdm_code}/recommendations/summary|Unpaged counts by category and band, including ambiguous count|
|/outlets/{outlet_code}/priority|One recommendation including its original category rank|

List and summary accept optional category (recovery or coverage), priority (High, Medium, Low or Review), town and outlet_type. Text filters are exact and case-sensitive, 1 to 80 characters. List uses standard limit and offset. Rank is computed within territory and category before filtering. Sort by descending score, no recorded visit first on ties, longest gap then code ascending. Review follows scored rows. No rank without a candidate or score. Empty lists return 200. Unknown identifiers return 404 and malformed filters return 422.

Example GET /api/v1/bdms/BDM009/recommendations?category=recovery&priority=High&limit=1 returns OA0595. Monetary values, averages, percentages and points serialize as decimal strings. Null periods indicate unavailable rows. Compare the evidence_present count to evidence_total separately from the score. assignment and candidate describe territory evidence only.

Observed GET /api/v1/bdms/BDM009/recommendations/summary

~~~json
{"reference_date":"2026-07-31","policy_version":"3.0","total":73,"ambiguous":3,"categories":{"recovery":{"High":1,"Medium":7,"Low":4,"Review":0},"coverage":{"High":1,"Medium":7,"Low":53,"Review":0}}}
~~~

## Weekly planning

GET /planning-settings returns today (IST), week_start (Monday = 0) and capacity. The existing recommendations list and summary accept q (case-insensitive name or code substring up to 100 characters) and assignment (Inferred, Ambiguous or Unassigned). Search precedes pagination.

GET /bdms/{bdm_code}/beat-plans/{week} takes an ISO start date. A known BDM with no plan receives a virtual revision 0, an empty list and the default capacity. This never inserts data.

PUT on the same path replaces the active schedule transactionally. Submit revision, capacity, confirm=true, optional acknowledge_ambiguous and allow_overflow booleans and all items in desired within-day order. Each item has outlet_code, day, source, optional note, cancel flag and reason. Do not omit saved items. The server owns status and history. A reason is required for saved date changes and cancellations. Both GET and PUT return bdm_code, week, capacity, revision, updated_at, planned, remaining and ordered items with status and history. HTTP 200 on success, 403 on untrusted browser origin, 404 unknown BDM, 409 conflicting save, 422 invalid inputs or rules, 503 unavailable service.

Example request shape using supplied identifiers. Sending it would create a demo plan and requires approval.

~~~json
{"revision":0,"capacity":10,"confirm":true,"items":[{"outlet_code":"OA0595","day":"2026-12-29","source":"recovery","note":""}]}
~~~

## Outlet intelligence

`GET /api/v1/outlets/{outlet_code}/intelligence` requires OA followed by four digits. Returns 422 for invalid format, 404 for a missing outlet and 503 for unavailable storage. The Profile schema includes town, status, credit_days, registered_location, recommendation, six months, timeline, preparation and gaps. Numeric amounts serialize as decimal strings. Missing observations have null value and units. Treat remarks as private.

Selected fields for OA0595 from the original CSV calculation

```json
{"recommendation":{"outlet_code":"OA0595","category":"recovery","rank":1,"score":"81.78","reference_date":"2026-07-31","billing":{"percent":"-63.56"},"visits":{"days":56}},"preparation":{"version":"1.0","outlet_type":"Mobile Specialist"}}
```

Week and BDM belong to the existing `GET /api/v1/bdms/{bdm_code}/beat-plans/{week}`. The profile reuses this state and sends no PUT.

## Phase 6 · Guided visits

Use JSON under /api/v1. New write requests require application/json and a Content-Length up to 65,536 bytes. The demo selector does not authenticate a caller. Keep the service local.

| Method and path | Contract |
|---|---|
| POST /visits | bdm_code, outlet_code, demo boolean, optional week and acknowledge. Returns 201 and the versioned session |
| GET /visits/{key}?bdm_code=BDM009 | UUID lookup including evidence summary, landmark details, answers and follow-ups. Raw latitude and longitude are withheld |
| PUT /visits/{key} | Full draft, bdm_code, revision and action save, complete or abandon. Optional location, code, landmark_text and location_description. Returns updated session |
| GET /bdms/{bdm_code}/visits | Optional outlet query. Newest first, then UUID |
| GET /bdms/{bdm_code}/followups | Tasks ordered by due date, creation time and ID |
| PATCH /followups/{key} | bdm_code and status completed or cancelled. Returns status |

Example draft request for a demonstration. Fields omitted from the full draft or the two landmark values are cleared. Omitted location or code preserves existing evidence.

```json
{"bdm_code":"BDM009","revision":1,"action":"save","location":{"outcome":"simulated"},"landmark_text":"Demo landmark","location_description":"Demo entrance","draft":{"answers":{"performance":{"outcome":"Not discussed","notes":"Demo only"}},"tasks":[],"reason":""}}
```

Selected response fields after that save

```json
{"status":"active","revision":2,"demo":true,"classification":"Demonstration incomplete","landmark_text":"Demo landmark","location_description":"Demo entrance"}
```

Field location requires outcome device, latitude, longitude, positive accuracy in metres and timezone-aware captured_at. Error outcomes denied, unavailable, timeout, unsupported and insecure omit coordinates. Only demonstration accepts simulated. Complete requires all five question IDs and any necessary reason. Save evidence before completion. See [limits and formulas](GUIDED_VISITS.md#visit-verification).

The plan GET adds nullable completion (demo or field). Errors include 403 for a rejected origin, 404 for absent or out-of-scope resources, 409 for concurrent state changes, 413 for unsupported size, 415 for unsupported content type, 422 for invalid data and 503 for unavailable storage.

## Saved schedule collection

GET /api/v1/bdms/{bdm_code}/beat-plans accepts limit (1–100, default 25) and offset (default 0). The response is a newest-first array of the existing Plan shape. Unsaved weeks never appear. An empty page returns an empty array. Invalid pagination returns 422 and an unknown BDM returns 404. The read-only repeatable-read transaction checks the manager, pages persisted headers and fetches the corresponding ordered items and completion flags in one batched join. An empty page skips the join. Single-week GET and confirmed PUT remain unchanged.

## Management report
GET `/api/v1/management/overview` returns a snapshot for the trusted local demonstration. No management mutations exist.

| Query | Values and effects |
|---|---|
| view | overview (default), activity, evidence, insights, followups |
| bdm, territory, kind | BDM code, exact territory and outlet type |
| start, end | Inclusive ISO visit start dates in IST, start must precede or equal end |
| week | ISO configured first day of planning week |
| mode, status, linkage | field (default) or demo, active/completed/abandoned, planned/unplanned |
| evidence | review or an exact stored classification for the selected mode |
| category, band, coverage | recovery/coverage, High/Medium/Low/Review, scheduled/completed/unaddressed |
| session, outlet | UUID or OA code for individual session drill-downs |
| topic, outcome | performance/blockers/support/collections/order and a stored answer label. Outcome requires topic |
| task, due | open/overdue/completed/cancelled and exact ISO due date |
| offset, limit | 0 through 1000000 and 1 through 100, defaults 0 and 10 |

The envelope includes reference, today, types, weeks, history, months, breakdown, activity, managers, priorities, outcomes, total and records. Total counts matching details before pagination. Overview records sort by category, candidate, rank and outlet. Activity returns weekly plans with metrics newest week first then BDM. Evidence and insights return projected sessions newest start first then ID. Insights excludes unfinished sessions. Follow-ups sort by due, creation and ID. Unknown parameters or invalid ranges return 422. Unavailable database returns 503.

Example GET `/api/v1/management/overview?view=activity&bdm=BDM009&week=2026-12-28`. Observed record metrics excerpt follows.

```json
{"scheduled":2,"active":1,"remaining":9,"completed":1,"demos":1,"pending":0,"cancelled":1,"rescheduled":0}
```

See [management guide](BUSINESS_RULES.md#management-overview) for filter scopes.

## Phase 7.1
Earlier business examples require sign-in. JSON POST auth/login accepts username and password. GET auth/me returns user_id, username, display_name, role, bdm_code and territory. POST auth/logout accepts an empty JSON object. Use X-RetailTrace with value 1 on mutations. Throttling returns 429. See AUTHENTICATION.md#rbac.

## Hybrid assessment revision
GET /api/v1/auth/profiles returns the source directory limited to bdm_code, name and territory or [] when disabled. POST /api/v1/auth/demo accepts only bdm_code with the existing JSON and CSRF requirements. Unknown code returns 404, disabled mode 403, extra role input 422. Use auth/me and auth/logout for both modes.
