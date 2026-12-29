# AI assistance log

## Phase 0 · 2026-12-24

Codex inspected the workspace, checked tool versions and CSV headers, counted records with PowerShell Import-Csv, initialized Git and drafted the project documentation and ignore rules from the user brief.

| File under data/raw | Parsed records excluding header |
|---|---:|
| bdms.csv | 12 |
| billing-monthly.csv | 2,142 |
| outlets.csv | 820 |
| visit-log.csv | 5,904 |

Counts do not establish uniqueness or data quality. TASK.md was absent during inspection. Docker CLI was unavailable. No application tests or human verification recorded.

For future entries record the request, AI contribution, observed mistakes and fixes if any, checks performed, results and remaining uncertainties. Attribute human review only when confirmed.

## Phase 0 follow-up · Assessment review

Codex read the saved TASK.md after an initial empty-file check, compared all four guidance documents, mapped business needs and submission checks, revised phase boundaries and documented private evaluator setup. Git check-ignore matched all four CSV paths. The original email was unavailable for independent verification.

Specific planning mistake: Codex initially scheduled SQLite ingestion in Phase 1. The user clarified the boundary, and comparison with the previous plan confirmed that its Phase 1 acceptance criteria included importing twice. Codex moved schema work and import checks to Phase 2 and limited Phase 1 to profiling and business rules. This is a project sequencing correction. TASK.md does not prescribe phase numbers.

No application startup, timing test, human review or submission is claimed.
The user chose PostgreSQL 17 and extended development through December 28 night. Codex revised the engineering standards and restored phases 0 through 10.

## Phase 1 · 2026-12-25

Codex profiled CSVs with Pandas, generated the dictionary and analysis, drafted the business rules, sample scenarios and conceptual relational model, and wrote five unittest checks. The rules are proposals. No original email verification or human sign-off recorded.

The first prototype incorrectly counted 782 continuous positive billers. Only 492 outlets had any billing rows. Nullable Boolean reductions skipped missing cells. Codex changed the positive-presence mask to count only observed positive months, retaining null amounts for billing comparisons. A separate csv.DictReader count verified 223 continuous billers. The revised score also sends missing prior months to review.

Commands run from the workspace in PowerShell:

~~~powershell
Get-FileHash data/raw/*.csv
.\.venv\Scripts\python.exe -m pip install pandas --retries 1
.\.venv\Scripts\python.exe -m pip install pandas
.\.venv\Scripts\python.exe scripts/analyze_data.py --write
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Get-FileHash data/raw/*.csv
~~~

The sandbox denied the first network request. The approved retry installed pandas 3.1.2 and dependencies in the existing environment. After correcting the initial output and a datetime rounding warning, the report rerun succeeded. Five tests passed. Both PowerShell and the script confirmed unchanged SHA-256 for the four inputs. No application, migration, PostgreSQL or deployment tests performed.

## Phase 2 · 2026-12-25

Codex implemented local schema, importer, read-only API, React shell, tests, setup guides and packaging. See docs/PHASE_2.md for commands and automated results. No human acceptance inferred.

I initially referenced a nonexistent Inter latin.css export. Vite failed and inspection showed index.css, which built successfully. My first middleware ordering omitted CORS headers on sanitized failures. Playwright saw a failed request while FastAPI logged 503. Moving CORS outside error handling fixed browser access. A regression test checks the header. A later smoke assertion waiting for response completion stalled, so I replaced it with bounded status and rendered-state checks. Both widths passed. Ruff also caught a malformed exception handler introduced while adding a comment. I restored its body and reran checks.

Package downloads and Windows asyncio socket creation were restricted in the sandbox. Project installs and local tests succeeded on approved retries. Eight tests passed. The separate PostgreSQL test was collected only. No database, email verification or supervisor review performed.

## Checkpoint C command correction

My original dotenv command left the child Python interpreter to PATH resolution. The user reported a SQLAlchemy import failure. I pinned both Python invocations to the workspace interpreter in LOCAL_SETUP.md and verified scripts.check_db imports with the placeholder template and SQLAlchemy 2.1.10. No live credentials or connection used.

The user reported a generic connection failure. Codex replaced the overly broad message with fixed diagnostic categories. Six local diagnostic tests passed using synthetic errors, with a pytest cache permission warning. No live database check or secret file access by Codex. Checkpoint C remains open.
The user reported local URL validation failure. Codex split the generic diagnostic into specific fixed messages for scheme, syntax, host, login, database, query overrides and TLS. Fourteen targeted tests passed with one Starlette deprecation warning. No live connection attempted by Codex.
Checkpoint C reached role validation on the user run but reported Remote TLS unconfirmed. My server-side pg_stat_ssl check measured the proxy-to-compute connection on Neon. After checking Neon documentation I switched to Psycopg pgconn.ssl_in_use on the client connection. Fourteen diagnostic tests passed including mocked remote TLS on/off and loopback. Live client TLS confirmation pending.
User supplied successful Checkpoint C output. Codex rechecked Alembic upgrade head --sql offline. No live migration or credential access by Codex.
Checkpoint D approved. Initial sandbox connection denied. With network access Codex ran scripts.check_db, Alembic upgrade 0001 and scripts.verify_schema using the authorized dotenv configuration. TLS, matching identity, revision and all PK/FK definitions passed. Local dry run reconfirmed 8878 rows and unchanged hashes. No upload.
Checkpoint E approved. Codex used scripts.check_db, scripts.import_data --import twice and --verify against Neon, then rebuilt the UI and added and ran scripts.smoke --live. Inserted 8,878, replay inserted zero. Exact read-back and hashes passed. All nine API routes and four pages for BDM009 passed at two widths. Database-disabled smoke and 22 pytest checks passed with one HTTPX deprecation warning. Isolated PostgreSQL tests remain pending.
Codex replaced the synthetic PostgreSQL test with the user-requested read-only comparison. CSV baseline dry run and opt-in PostgreSQL test passed. No writes or test database. Invalid-write rejection remains untested.

## Phase 3 · 25 December 2026

Codex reproduced the prototype, built the policy, API, batching, local replay, tests and reports, and extracted the frontend directory client. The user approved read-only verification on the existing Neon target. No new database or writes.

The first full suite had 55 passes and one failure. The no-visit test reused a Recommendation as an Identity. My unrestricted model dump copied reference_date twice. Limiting serialization to Identity fields fixed it. Inspection also showed that a first-of-month key alone could admit a full aggregate before month end. Added a cutoff and regression assertion. The final 56 tests passed with one Starlette HTTPX deprecation warning. The production build, linting, both browser modes and live comparison passed. See docs/PHASE_3.md for commands. Supervisor review remains pending.

## Phase 4

Codex implemented the dashboard, filtering, schedule and review UI, plan validation, transactional persistence, schema 0002, and automated checks. The initial browser selector for the priority filter failed to match the control, so I selected the filter group directly. A quoting error prevented my first selector edit from running and was corrected in the script. A real /beat reload then returned 404 from the static server. I added explicit SPA routes for /beat and /outlets to the browser harness and container entry point. The in-memory save, reload, rescheduling and cancellation path then passed. Fixed singular visit wording after reviewing the mobile capture. Local pytest passed 67 with one live skip and one Starlette warning. The user authorized separate verification, migration and demonstration scopes. Codex verified target, TLS, applied migration 0002 and checked keys on all six tables. No approval for cleanup.

The first connected Playwright assertion timed out waiting for the explanation before any save. The failure included page text in local test output. Codex suppressed page contents on subsequent failures, aligned assertion and locator timeouts and added a retry for the explanation. The live run verified BDM switching, dashboard and both queues, confirmed two stops on a previously empty week, reloaded, rescheduled OA0361, cancelled it and reloaded again. Independent verification found revision 3, two retained rows, one active and both history events. The approved regression suite passed all 68 tests with one deprecation warning. No negative database writes were attempted.
The post-save read-only check matched all original data and verified the duplicate guard and persisted weekly view in mobile Edge. Screenshots are masked. No cleanup performed.

## Phase 5 — Outlet profile

Codex implemented the read-only endpoint, domain prompts, routed UI, tests and documentation. In reviewing the local Edge screenshot, Codex spotted an empty week labelled “Saved schedule” and inconsistent thousands separators. The label now checks revision and the expanded explanation uses the chart's grouping. A draft test timed out because the planner link acquired a numeric badge. The locator now accepts the count. After explicit approval, Codex ran read-only Neon checks, compared ten profiles and all source and plan rows, and checked five browser widths. All 84 tests passed. See docs/PHASE_5.md for masked captures and details. Human acceptance remains separate.

## Phase 6

Codex implemented the migration proposal, guided workflow, separate evidence classification, landmark fields, activity history, follow-ups and tests. The first Pydantic landmark declaration inherited a 500-character limit. A 251-character test failed and prompted a dedicated 250-character validator. Code inspection caught a SQLAlchemy column collection used as a join target. The actual table now supplies the join and three projection tests compile the query. Edge retained denied permission in the first test. Explicit permission granting followed by reload allowed emulated GPS to run. A port collision during live reads was corrected with a dedicated loopback API socket. Browser simulation and mocked rollback do not establish real-world GPS performance or live database rollback. The user authorized the Neon migration, read checks, demo writes and linked completion separately. All 118 tests passed. The original demo process stalled after completing the visit. Independent read-only checks confirmed the saved demo and task, unchanged source and beat item rows, and the shared completion transaction. Codex stopped the stalled process without repeating any writes. See docs/PHASE_6.md for verification status.

### Phase 6 navigation and saved schedules
AI assistance covered the Field Visits and history screens, planner labels, schedule selection, batched plan retrieval, documentation and automated checks. The initial build rejected a JSX expression in the visit start screen. It was corrected and the production build passed. A single-plan assumption in an older audit failed against the current database. The new check snapshots all four activity tables and compares them before and after GET requests. The first tab replay produced a blank screenshot. Changing the scroll effect to return no cleanup value and waiting for the scheduled action produced a working replay. The abandonment test matched the heading and feedback together, so it now targets the heading.

Automated verification included 120 passing tests with a Starlette TestClient deprecation warning, Ruff, TypeScript, Vite and read-only Edge navigation at five widths. The original 8,878 records matched. The existing active visit was opened read-only. No live capture, write or migration was performed for the enhancement. Masked screenshots received AI visual inspection. Independent human review remains pending.

### Phase 7 · Management Overview
Codex inspected the existing implementation and local Git metadata, implemented reporting, filters, drill-downs and tests, and ran the approved read-only checks. TypeScript caught a missing retry property on the lazy loading fallback. It now uses a status paragraph. An initial Playwright label was corrupted in the PowerShell text transfer. After correcting its encoding the follow-up test still timed out because the first text match was a hidden filter option. The check now targets the evidence card and compares its session identifier with the selected link. The first mobile capture also showed clipped mode text. Shortened the label and made filters collapsible.

Automated verification passed 131 tests, Ruff, the production build, five-width Edge navigation and before/after comparisons. Codex inspected masked captures. No independent human review, production authorization review or submission occurred. The original assessment email remains unavailable.

## Phase 7.1
Codex implemented and tested role separation. TypeScript caught a duplicated shell fragment and pytest caught an invalid SQLAlchemy table reference. Both were corrected. Edge showed an immediate logout after login because the tab received its own broadcast from a second channel. Reusing the listening channel fixed the offline flow. Human and live review remain pending.

## Hybrid assessment revision
Codex revised the selector, role gates, temporary sessions, tests and docs. The first harness edit referenced an undefined file writer. Reapplied it with Path.write_text and reran checks. Live login writes remain excluded.

The initial login implementation opened manager credentials automatically when profiles were unavailable. After the user reported this, the assistant removed both automatic transitions, added a project introduction and tested the selector and manager switch in Edge. Offline checks covered empty and failed profile responses. Human review is pending.
## Phase 9
The user reported manual UI testing and authorized local configuration and read-only Neon verification. Codex reviewed packaging, updated Docker files, created the Python launcher and smoke checks and drafted evaluator documentation. The first PowerShell launcher failed because script execution was disabled. Codex replaced it with Python to preserve the Windows policy. Automated pytest passed 144 tests including the original snapshot comparison. Docker and live manager login remain unverified. No deployment or repository publication was performed.
The replacement Python launcher passed the approved single-service smoke run in 402.8 seconds with existing Python dependencies and npm cache. It stopped automatically. No clean checkout timing was measured.
Phase 9 Render follow-up. Codex added a shared site password, exact assigned hostname checks, hosted BDM access and secure cookies. Two sandbox test runs stalled. The offline rerun outside the sandbox passed 145 with one opt-in Neon check skipped and a TestClient deprecation warning. A separate production bundle test passed with simulated Render settings. No live Render or database operations.
The owner clarified that the shared browser prompt conflicted with direct BDM entry. Codex removed the prompt and password setting, retained management guards and tested public selection under simulated Render settings. Offline pytest passed 145 with one live database check skipped. Local Edge exercised both roles at five widths with mocked APIs.
