# Weekly beat planning

## One week at a time

Select a demo BDM, then use the arrows or date picker to choose a week. The service returns today's date in Asia/Kolkata. WEEK_START defaults to 0 (Monday, through Sunday) and WEEKLY_CAPACITY defaults to 10. Both are demonstration settings. Keep the start day consistent across clients and deployments to avoid shifting existing weekly keys. Historical scores use the separate 31 July 2026 anchor. Currency and closure of July remain unconfirmed.

Choose one queue, inspect reasons, add a date and optional note, or browse all eligible outlets. Filters are exact for normalized town, type, priority and assignment. The server applies case-insensitive name or code search to the whole territory before paging. The directory combines queues in category blocks using the existing ranks. A town match is only a suggestion. Ambiguous visits require explicit review before save. No coordinate check is required. The original extract has 108 incomplete locations and no historical GPS. Planning groups dates, shows towns and provides manual ordering without road routing.

## Lifecycle

~~~mermaid
flowchart TD
  Read[Load BDM and week] --> Draft[Edit in memory]
  Draft --> Review[Review dates and capacity]
  Review --> Draft
  Review --> Confirm[Explicit save confirmation]
  Confirm --> Transaction[Validate and save entire week]
  Transaction --> Saved[Confirmed revision]
  Transaction --> Conflict[Reject stale or invalid edits]
  Conflict --> Draft
  Saved --> Draft
~~~

Revision zero denotes an unsaved week. There is no draft table. Switching identity, week or closing the page prompts if dirty. Navigation within the workspace retains the draft. No outlet data, notes or drafts are saved in browser storage. Only the selected manager code persists. The BDM selector is a filter without authentication. Do not expose the application publicly.

A saved plan remains editable. One outlet per BDM-week is the current business assumption. A second planned stop in that week is unsupported, including after cancellation. Schedule another week or move the original before cancelling. Revisit this rule if intentional repeat visits become a requirement. Unsaved rows can be removed. Persisted rows must be retained. An active item may be rescheduled within its week or cancelled with a reason. Cancelled items are terminal, remain visible and release capacity. Reordering is independent of dates and uses buttons. No planning transition creates a completed visit.

Capacity counts planned and rescheduled items only. Negative remaining means the target is exceeded. It requires explicit override and never autofills. An above-target acknowledgment and ambiguous-territory acknowledgment apply to the current submission only. Neither changes the underlying business data.

## Persistence

The composite key (bdm_code, week) prevents duplicate headers. One PUT includes all items. Each save compares the client's revision with the current revision. A stale retry returns 409 rather than appending items. Concurrent creates have the same primary key. Updates compare the expected revision in the UPDATE predicate. The header and item operations share one repeatable-read transaction. Database uniqueness and serialization conflicts return 409. Exceptions trigger transaction rollback. Reordering uses a deferred unique position constraint so a swap may pass through a temporary collision.

On an uncertain save result reload before retrying. A network timeout may occur after a commit. Discard and reload abandons local changes, so copy necessary notes privately first. A failed save keeps edits in memory. Status changes record prior and new dates, reason and UTC event time in JSONB. The selection source is the user's entry path. View current historical rationale from the API. We do not freeze scores or copy full explanations. A changed scoring policy can therefore change the retrospective explanation.

Schema execution and demonstration writes require separate approvals. No automatic migration, background saving, deletion or test database creation.

## Linked visits

Opening a planned or rescheduled stop can start a guided visit. The composite relationship preserves the original date and selection history. Completion increments the header revision and supplies a derived field or demo completion label. Capacity still counts the scheduled slot. Started, abandoned and cancelled stops never acquire completion through starting. Completed dates, notes and cancellation are locked. See [guided visits](GUIDED_VISITS.md).

## User terminology and weekly totals

**Visit Planner** is the user-facing name for the industry-standard **Beat Planning** functionality. The navigation label is Outlet Visit Planner. Technical identifiers, including /beat, beat_plans and beat_plan_items, remain stable.

Saved Visit Plans uses /beat/saved. The period filter compares the inclusive seven-day range with today's IST date. The date filter accepts any day within the week. Only committed headers appear. Scheduled Visits counts all rows. Active excludes cancellations. Pending equals active minus completed. Rescheduled is a subset of active rows with rescheduled status. Each item counts once. Remaining target slots equal target minus active, with excess shown separately. Weekly Visit Target measures active divided by target. Visit Progress measures completed divided by active and shows an empty state when there are no active slots. Demo completions are labelled.
