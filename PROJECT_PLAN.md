# RetailTrace delivery plan

TASK.md §4 estimates eight hours. The user allows more time for reliability and UX through Dec 28 night, 2026. Dates are flexible milestones.

| Phase | December | Status | Acceptance |
|---|---|---|---|
|0 Readiness|24|Reviewed, email pending|Workspace, stack, requirements and submission gaps recorded|
|1 Profiling and rules|24–25|Complete|Reproduce CSV profiles, joins, evidence gaps, scoring and demo cases with unchanged hashes and tests|
|2 Full-stack foundation|25|A-E verified, revised F passed|FastAPI and React start, settings and .env.example documented, PostgreSQL migrations and repeat import preserve app data, initial APIs validate inputs and errors|
|3 Prioritization|25|Implemented and verified, review pending|Evaluate recovery versus discovery and coverage, missing-data handling, weighted denominator and threshold calibration. Test configurable factors, missing evidence, explanations and ties|
|4 BDM dashboard and beats|26|Verified, supervisor review pending|Select demo identity, filter territory and town, search, save weekly plan and track completion|
|5 Outlet profile|26|Pending|Show monthly charts, history, reasons, previous outcomes and pending actions|
|6 Guided visits|27|Pending|Capture server times, GPS accuracy, counter code, simulation and five contextual answers. Commit outcomes and actions atomically once|
|7 Management|27|Pending|Reconcile plans, coverage, priority, evidence, blockers, support, orders and overdue work with saved visits|
|8 Testing and refinement|28|Pending|Unit, API, PostgreSQL and Playwright tests plus security, accessibility, mobile, integrity, errors and performance review|
|9 Deployment and documentation|28|Pending|Verify clean startup, persistence and production build. Prepare authorized data access, README, API and architecture docs, AI log and GitHub handoff|
|10 Demo and submission|28–29|Pending|Prepare script and video showing source, BDM flow, owner view, architecture, exclusions and future improvements. Verify and submit with approval|
## Phase 1 acceptance · completed Dec 25

- [x] All four sources audited and hashes unchanged. See docs/DATA_ANALYSIS.md and docs/DATA_DICTIONARY.md.
- [x] Review assignment conflicts, missing months, adjacent outlets, temporal assumptions, checklists and evidence limitations in docs/BUSINESS_RULES.md.
- [x] Conceptual PostgreSQL model and two scenarios in docs/DATABASE_DESIGN.md and docs/DEMO_SCENARIOS.md.
- [x] Five tests passed including snapshot and scoring verification. Reproduction commands in AI-USAGE.md.
- [x] Phase 2 accepted by supervisor per user. Phase 3 authorized and implemented. See docs/PHASE_3.md. Original email remains outstanding. Supervisor approved Phase 4 per the user. User reports Phase 4 approved for progression. Phase 5 profile and preparation implemented and verified read-only on Neon. All 84 tests and five browser widths passed. See docs/PHASE_5.md for verification status. User reports Phase 5 approved for progression. Phase 6 guided visits, location details, evidence, answers and follow-ups implemented. Neon migration 0003, 118 tests and one linked demo verified. See docs/PHASE_6.md for approval and verification status. Stop before Phase 7 for supervisor review.

## Phase 0 progress

- [x] Inspect workspace, check CSV headers and record counts, inventory tooling and initialize Git.
- [x] Create project instructions, plan, decision and AI logs, and ignore rules.
- [x] Read all eight sections of TASK.md and map requirements below.
- [ ] Before implementation, verify the reconstructed summary against the original assessment email as directed by its footer.

Docker unavailable locally at inspection. Required for the planned Compose test only. No feature work started.


## Assessment coverage and proposed acceptance tests

The first column describes TASK.md. The implementation choices and tests in the second column are RetailTrace proposals. The business context describes current work. It does not prescribe screens or scoring formulas.

| Assessment need | Phase and proposed check |
|---|---|
| §§1, 5 · Tamil Nadu iPhone distribution, roughly 800 outlets, about 290 billing monthly, 12 territory BDMs planning weekly beats. Use supplied data. | 1–2 · Check outlets.csv, bdms.csv, six months of billing-monthly.csv and three months of visit-log.csv against observed coverage. Explain differences from approximate figures. |
| §§3–4 · Make daily BDM work easier. Let the owner assess prioritization. Deliver one working flow in about eight hours. | 3–4, 7 · Select BDM, rank outlets with reasons and save a weekly beat. Compare priorities and planned outlets with completed visits, including missed priorities. |
| §2 · Compare outlet performance with the previous month. | 1, 5 · Show units and value for explicitly dated consecutive months. Flag missing months and undefined percentage changes. |
| §2 · Vary checklists by outlet type, maximum five items each. | 6 · Test distinct type-specific wording. Cover performance, blockers, distributor support and agreed action, collections, and next order obtained or requirements within five prompts total. |
| §3 · Assess whether visits occurred and identify the counter even for neighboring outlets. Location alone is insufficient. | 6–7 · Test adjacent counters, mismatched identity, denied location and simulated evidence. Show evidence limits and unresolved identity to the owner. |
| §3 · Show what was discussed and what actions resulted. | 6–7 · Trace a saved conversation and follow-up actions to the outlet, visit and BDM without duplicate reporting. |
 
## Phase 10 submission checklist (TASK.md §§6–8)

- [ ] Prepare GitHub source repository link. Obtain approval before pushing, publishing or sending anything.
- [ ] Provide a live URL OR one-command clean startup. Time evaluator access within 15 minutes, including data preparation. Prefer one local command that handles dependencies, build, import and launch. Test on a clean machine without existing dependencies beyond documented prerequisites. Record command, prerequisites, elapsed time and result. Resolve private dataset access before claiming success.
- [ ] README.md covers run instructions, significant assumptions, deliberate exclusions and what comes next with more time.
- [ ] Approximately five-minute video shows the working app, at least one actual supplied row, how it affects the app and one deliberate exclusion with reasoning. Prefer a billing row with no personal contact fields. Share only through approved channels.
- [ ] AI-USAGE.md names tools, delegated tasks, at least one actual specific mistake, detection and correction.
- [ ] One clarification round is permitted at fde@agentmail.to. Consolidate questions before requesting authorization to send.
- [ ] Submit to fde@agentmail.to by 29 December 2026, 6:30 PM IST after authorization. Confirm details against original email first.

### Phase 6 navigation and schedule review
- Field Visits now opens on category-specific priorities. Scheduled and active work, outlet intelligence, guided sessions, visit history and follow-ups share the selected BDM.
- Outlet Visit Planner separates drafting from persisted weekly schedules. Keep the existing confirmation and revision safeguards.
- See [Phase 6 results](docs/PHASE_6.md) for verification and limitations. Management Overview remains deferred. The original assessment email still needs independent review before submission.

### Phase 7 · management review
Implemented local read-only reporting at /management. See [Phase 7 verification](docs/PHASE_7.md). Supervisor review is pending. Keep the original assessment email check, clean startup timing, README, demo recording and authorized submission as separate delivery tasks. Do not start Phase 8 automatically.

## Phase 7.1
Role separation is a project choice. See docs/PHASE_7_1.md. Hold Phase 8 for review.

## Hybrid assessment revision
Hybrid selection supersedes BDM provisioning. Keep the assessment private and stop at Phase 7.1.
## Phase 9
The user reported manual UI testing. Freeze features and use the local assessment launcher for review. See docs/PHASE_9.md and docs/SUBMISSION_CHECKLIST.md. Deadline 29 December 2026 at 18:30 IST. Hold submission for supervisor review.
Hosted assessment revision prepared for manual push. Check direct BDM selection and manager role separation before submission.
