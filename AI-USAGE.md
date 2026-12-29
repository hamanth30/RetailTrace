# AI assistance log

I used OpenAI Codex as my AI coding agent for planning, implementation, testing and documentation. The bullets below summarize AI-assisted work. I describe my manual changes in Phase 6.

## Phase 0 · 2026-12-24

- Checked CSV headers and counted records.
- Initialized Git and drafted project documentation and ignore rules.

## Phase 0 follow-up · Assessment review

- Mapped the assessment brief to milestones and submission checks.
- Moved database setup and ingestion to Phase 2 after reviewing the planned scope.

## Phase 1 · 2026-12-25

- Profiled the four CSVs using Pandas and drafted a data dictionary.
- Defined billing comparisons and tested how missing months affect results.
- Caught an impossible count of 782 continuous billers among 492 outlets with billing records. Fixed the calculation to count only observed positive months and independently verified 223 continuous billers using Python’s CSV reader.

## Phase 2 · 2026-12-25

- Built the PostgreSQL schema and CSV importer.
- Added read-only FastAPI endpoints, the React application shell and setup instructions.

## Checkpoint C command correction

- Replaced a synthetic database test with a read-only comparison against the original records.

## Phase 3 · 25 December 2026

- Implemented deterministic outlet ranking and explanations for each priority.
- Added the recommendations API and replayed rankings to check consistency.

## Phase 4

- Built the BDM dashboard, outlet filters and weekly planner.
- Added schedule validation, review and confirmation before saving.

## Phase 5 — Outlet profile

- Combined billing comparisons, visit history and discussion prompts in the outlet profile.
- Fixed an empty week incorrectly labelled as a saved schedule during browser checks.

## Phase 6

- Built the guided visit workflow, contextual checklists and follow-up tracking.
- Added validation and automated tests for visit evidence and completion.

### What I caught and changed manually

- **Weekly plan restriction.** The initial AI-generated flow required a weekly plan and limited visits to outlets on that plan. When I reviewed what would happen if a BDM changed routes or spotted another nearby outlet, I found there was no way to start that visit. I updated Field Visits so BDMs can follow their schedule or select another outlet and start an unplanned visit, even without a weekly plan.
- **GPS ambiguity.** The initial approach relied on GPS alone. I checked it against the brief’s example of adjacent shops and realized the same coordinates could match several counters. I added optional text fields for the specific shop location and a nearby landmark. These BDM-reported details help reviewers distinguish shops but cannot prove a conversation took place.

### Phase 6 navigation and saved schedules

- Added navigation for scheduled visits, active visits and visit history.
- Checked the workflow at five browser widths and confirmed all 8,878 original records matched the source data.

### Phase 7 · Management Overview

- Built filters and drill-downs for reviewing visit evidence, discussions and resulting actions.
- Fixed clipped filter text found during mobile browser checks.

## Phase 7.1

- Separated BDM and management access.
- Fixed an immediate logout caused by the browser tab receiving its own logout message.

## Hybrid assessment revision

- Updated role selection and temporary sessions.
- Fixed an automatic switch to manager login when BDM profiles were unavailable and tested empty and failed responses.

## Phase 9

- Prepared Docker configuration, a Python launcher and evaluator instructions.
- Ran a local startup check with cached dependencies. Clean-checkout timing remained unverified.
- Tested direct BDM entry and management access with simulated hosting settings. The offline suite passed 145 tests and skipped one live database check.
