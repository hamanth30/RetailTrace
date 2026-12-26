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
