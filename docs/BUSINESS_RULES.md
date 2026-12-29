# BDM workflow rules · proposals for validation

TASK.md supplies the five conversation goals, limit of five, type variation and need for evidence beyond location. Parameters, labels and actions below are design choices.

## Time and billing

Use REFERENCE in scripts/analyze_data.py for the frozen extract, 31 July 2026, the last visit and end of the latest billing period. Freeze the inputs and anchor together. Reject future events when changing snapshots. July has 285 rows versus 286 in June and no close flag. Label it provisional. Never substitute today's date for this replay. Live mode uses current Asia/Kolkata business dates and server TIMESTAMPTZ events stored as instants. Use the latest eligible historical or completed live event for live recency, keeping demo and real records separate. Show billing as of the extract, flag stale periods and refresh before applying historical scores to live decisions.

Use consecutive calendar months, June and July here. Report units separately. For amount P then C show C − P and 100 × (C − P) / P when supported. Use Decimal in production. Currency is unconfirmed.

|Condition|Display and example|
|---|---|
|Both positive|Growth, flat or decline. OA0595 2,212,000 → 806,000, down 1,406,000 or 63.56%. OA0030 unchanged at 4,902,000.|
|P zero|Zero baseline, delta only. OA0570 0 → 258,000. Both zero means unchanged zero with no percentage.|
|P positive and C zero|Explicit zero, −100%. OA0101 down 1,292,000.|
|P missing|Prior unavailable, OA0103 has July 136,000.|
|C missing|Current unavailable, OA0175 has June 790,000.|
|Both missing|No comparison, OA0057.|
|Negative or conflicting key|Review adjustment or duplicate. Withhold comparison until semantics confirmed. No examples observed.|

Withhold both changes for missing inputs. Never sum repeated aggregates by default. Missing records could mean inactivity or incomplete reporting. Even a reported zero cannot establish permanent dormancy.

## Territory

Prefer an effective dated explicit assignment. None supplied. Propose a unique normalized town to Territory match using the seven provisional aliases in DATA_ANALYSIS. If any visitor disagrees, queue as ambiguous (46, all with two visitors). Otherwise inferred (774, including 773 corroborated and one lower confidence with no visits). Zero explicit and zero unmapped after aliasing. All 820 lack confirmed ownership. Without a town match, keep unassigned, allow historical suggestions for review only. Show provenance, never use latest visitor or this inference for permissions.

## Implemented recommendations

Policy 3.0 uses separate recovery and coverage queues. See PRIORITY_ENGINE.md for formulas and PRIORITY_ENGINE.md#scoring-validation for the full historical replay. Missing billing cannot establish loss. Confirm ambiguous assignments independently of score.

## Phase 1 prototype retained for comparison

For the reference month use billing Value, prior observed monthly history and last Visit Date. Normalize to 0–1. Configurable weights below. Show each input with the score.

|Factor|Weight|Rule and explanation|
|---|---:|---|
|Decline D|35|max(0,1−C/P) for positive pair. “Billing down X%”. Omit for zero baseline or explicit current zero.|
|Recency R|30|min(days since visit / 30,1). “Last recorded visit N days ago”. Calendar days, same day zero.|
|Potential H|20|min(prior observed mean / 2,108,080,1). Cap is positive-mean P90 across outlets for Feb–Jun, including explicit zeros in individual means. Show mean and months observed.|
|Possible inactivity Z|15|For positive historical mean use 1 if C explicitly zero, else 0. “Zero recorded this month, check reason”. No positive history means unavailable.|

Round 100 × sum(weight × factor) / sum(available weights) to two decimals. Require both monthly records, recency, usable potential and D or Z. Negative values or future visits require review. Only reweight structurally undefined factors. An explicit zero activates Z and excludes D so the same drop earns points once. Missing records receive a separate review queue with last known billing and date. No automatic low score. Present zero-baseline scores with reduced comparability. Higher historical volume raises attention for otherwise equal declines. Recency is reported activity, not proof.

Sort by score descending, days descending, then outlet code ascending. High ≥75, Medium ≥45 and below 75, Low below 45. No High observed. Keep thresholds configurable and validate with BDM feedback before recalibration. These are triage rules, not predictive probabilities. Only 279/820 scored, so show review alongside ranked outlets. Among positive pairs Z is zero and maximum theoretical points are 85. Sparse data and missing history limit prioritization.

|Outlet|D, R, H, Z|Points and reason|
|---|---|---|
|OA0595|.6356, 1, 1, 0|72.25 Medium, largest score, high potential and 56 days since visit|
|OA0207|.6861, .3, .5530, 0|44.07 Low despite a larger percentage decline, visited nine days ago|
|OA0101|omitted, .3, .5643, 1|54.29 Medium, possible inactivity, denominator 65|
|OA0057|missing, 1, .2059, missing|Review, no June or July row despite 87 days since last visit|

## Weekly beat

Monday through Sunday IST. Start with BDM-confirmed territory, keep ambiguous outlets visible for resolution. Surface overdue and due actions first, then ranked suggestions and separate missing-data candidates. Hold and inactive labels prompt confirmation. Deduct current bookings from user capacity (demo suggestion 10 visits/week, editable, no daily minimum). Group selected stops by town then nearby pins when available, preserve rank as fallback. No road routing claim. Show recent visits and warn on duplicate bookings. BDM can add manually, remove or reorder before saving. Only saved items are planned. Reschedule retains previous date and reason. Cancellation retains reason and frees capacity. Completion requires linked finalized session. Walk-ins stay separate from planned completions.

## Five prompts per channel

Each numbered column inherits the corresponding response contract below. Substitute dated actual units and value changes in prompt 1, or explain the gap and ask for context. These are conversation suggestions, not assumptions about how each outlet operates.

|Type|1|2|3|4|5|
|---|---|---|---|---|---|
|General Trade|What changed in local demand versus last month?|What stops walk-ins buying?|Would stock or counter material help?|Any collection timing concerns?|Which models and quantities should we replenish and when?|
|Mobile Specialist|Which variants explain the change?|Any storage or colour gaps?|Which variant allocation would help?|Any invoice dispute delaying payment?|Which variants are committed or requested and by when?|
|Premium Reseller|How did premium model demand change?|What limits demo conversion?|Would demo support or training help?|Any payment approval delay?|What premium mix and delivery dates are needed?|
|Multi-Yard|Which sales points explain the change, if applicable?|Any allocation or transfer issues?|Where would distribution support help?|Who coordinates settlement and when?|What consolidated quantities or split deliveries are needed?|

|Item|Purpose|Required response|Optional detail and resulting action|
|---|---|---|---|
|1|Explain performance|Trend acknowledgement or unknown|Context, review missing data|
|2|Identify blocker|Category, none or unknown|Notes, investigate blocker|
|3|Agree support|Request, declined or none|Description, assign support|
|4|Discuss collections|Reported status or not discussed with reason|Concerns and commitment date, schedule collection check|
|5|Capture demand|Obtained, requirements only, no order or deferred|Model, quantity, date, arrange order follow-up|

No inferred receivables, automatic ERP bookings or fabricated commitments. Require owner, description and due date when a commitment is made.

## Evidence and actions

Record server start and finish, device position, reported accuracy and time, nearest relevant outlet distance and selected outlet code match separately. Proposed radius 50 m. Use Haversine against valid registered coordinates. If distance + accuracy ≤ radius, location available. If distance − accuracy > radius flag location discrepancy. Otherwise mark uncertain. Missing accuracy, permissions or pins allow completion with a reason and incomplete evidence. Offer retry or outlet code. Require review on mismatch, conflicting signals or an unresolved counter. Indoor drift, spoofing and shared or replayed static codes limit confidence. For adjacent pins show candidate names and codes and request a matching outlet-specific QR or manual code. Retain structured answers independently.

Show location available, identity available or multiple evidence types available as applicable. Flag incomplete when a layer is missing. Review overrides positive summaries. Simulation always displays demonstration only and never contributes to real evidence counts. No signal proves presence or conversation.

Create linked blocker, support, collection, order or revisit actions when agreed. Open → done with server completion time, or cancelled with reason. Overdue means open past local due date. Keep original visit and responsible BDM.

## Owner metrics

Scope to selected week and BDM. Freeze plan and eligible priority list at planning time. Count distinct saved noncancelled items, linked completions, all completed sessions and separate walk-ins. Coverage is distinct completed outlets / eligible territory outlets. High coverage uses distinct completed high outlets / eligible high outlets. Priority adherence is completed ranked recommendations / planned recommended items using item IDs. Show unavailable for empty denominators. Report unresolved assignments separately. Count completed sessions by evidence status, review flags, blocker category and order outcome. Count open support and overdue actions by action ID. Exclude simulations and historical logs from live plan, evidence and response metrics.

## Implemented Phase 4 planning rules

See BUSINESS_RULES.md#beat-planner. The selected week runs independently from the historical reference date. One explicit confirmation saves a full revision. One outlet per week, manual order, no required coordinates. Grouping uses normalized reporting town filters. Hold status checks and later visit outcomes are outside the current planner. Policy 3.0 remains unchanged. All six explicit current zeros with positive history are already within the 136 recovery cases. All four High recovery candidates are Mobile Specialists, a calibration concern for review.

## Phase 5

Use policy 3.0 unchanged. A missing month breaks the chart line. Zero remains observed. A zero baseline suppresses percentages. Recency and preparation use the July 31 historical anchor. A gap over 30 days adds a discussion cue without changing priority. [Five prompts per channel](GUIDED_VISITS.md#conversation-preparation) guide the conversation. Plans and historical logs remain separate.

## Phase 6

A visit represents a BDM report. Completion requires explicit discussion outcomes and a reason for incomplete or conflicting evidence. Location, identity and landmark statements are distinct. Demonstrations stay labelled at every stage. See [evidence classification](GUIDED_VISITS.md#visit-verification) and [follow-up rules](GUIDED_VISITS.md#followups).

## Management visibility
Use [management metrics](BUSINESS_RULES.md#management-metrics). Keep historical billing, candidate priorities and recorded historical visits independent from application sessions. Use completed structured responses for outcomes. Show evidence limitations and saved drafts separately. Exclude cancellations from scheduled completion denominators. No manager action changes the source records.

## Beat Planner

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

## Management Overview

Sign in as manager at /login. The manager shell opens /management. Use report filters for BDM scope. Keep the assessment service private.

## Reviewing a week

1. In **Executive Overview**, compare historical billing observations with the previous month. Read the missing count alongside the value. Expand the territory and outlet type breakdown for the latest historical month.
2. Choose a recovery or coverage priority band and choose unaddressed to find candidates without a qualifying scheduled slot or matching completion. Each rank is local to its territory and category.
3. In **BDM Activity**, inspect a manager. Expand **View saved plan** for weekly detail. Select **Review completion** to open the linked visit in its actual mode. This clears visit dates, evidence and type constraints to show that specific scheduled completion. Use browser Back to restore the previous report. Management cannot edit the schedule.
4. In **Visit Evidence**, compare server times, accuracy, distance, potential overlap, reported landmarks, identity result and any limitations. Expand the conversation for the saved responses. Active drafts are labelled and excluded from outcome totals.
5. In **Business Insights**, choose a reported outcome to see the supporting completed sessions. Open the conversation to inspect notes. There is no automated interpretation of free text.
6. In **Follow-up Monitoring**, choose status and due date. Review the originating session. The action description is available, but the visit workflow collects no separate action category. Only the BDM workflow can close an action.

## Filter behavior

Report filters collapse on narrow screens. Choose field or demo explicitly. BDM and territory intersect. Outlet type applies to outlets, historical event counts and sessions. Planning week scopes full plans and linked sessions. Start dates are inclusive in Asia/Kolkata. Live status, linkage and evidence filters also scope associated actions. Due date and task status narrow action rows while header counts describe all actions for matching visits. Band, priority coverage and topic filters narrow supporting records. The historical baseline stays fixed regardless of session filters. Full weekly plan cards always show both modes, including the number of demo completions.

Reset filters restores field mode on the current tab. Empty states reflect the active filters. A failed request offers Retry. No new plans, visits or tasks are created by opening these reports.

See [metric definitions](BUSINESS_RULES.md#management-metrics), [API](API_REFERENCE.md) and [verification](../AI-USAGE.md).

## Management Metrics

## Source snapshot

The historical reference is 31 July 2026. The original master contains 12 BDMs and 820 distinct outlet codes. A unique normalized reporting town proposes a candidate BDM. Conflicting visit history can make that assignment ambiguous. These labels convey uncertainty and grant no permissions. Count distinct codes for organization totals. Within a BDM filter, candidates and billing use the inferred territory. Imported visits use the actual recorded visitor, including cross-territory visits. Unique counts by manager can overlap.

Billing covers February through July 2026. Recorded counts unique outlet-month observations. Positive and zero test the observed value separately. Missing equals scoped candidates less recorded observations. Without positive includes missing observations. Sum recorded units and values only. Show unavailable totals for empty monthly samples. The latest comparison subtracts the previous month's observed total, without assuming equal panels or a closed month. Territory and type breakdowns use the latest historical month. Currency, collections, profit and receivables are unknown.

Historical visits cover May through July 2026. Count source rows and distinct visited codes separately. The historical snapshot feeds unchanged policy 3.0. Recovery and coverage bands are counted separately. Rank remains local to candidate BDM and category. Assignment flags remain visible. Scheduled coverage is the set of outlets with a non-cancelled item in scope. Completed coverage is the set with a completed session matching mode and visit filters. Unaddressed excludes their union. These two coverage counts can overlap. High-priority coverage per BDM counts completed high candidates over all high candidates.

## Application activity

- Started counts matching sessions including active, abandoned and completed. Status counts partition starts. A week link means planned. Separate unplanned and demo flags have independent meanings. Start dates use server timestamps converted to IST. End minus start yields elapsed seconds when available.
- A review flag means incomplete or conflicting evidence or possible location overlap. It preserves the saved classification. A demo with simulated signals stays simulated. No GPS reading, identity label or landmark proves a conversation. [Evidence limitations](GUIDED_VISITS.md#visit-verification) apply.
- Each completed session contributes one outcome per saved topic. Not discussed, unknown and not applicable keep their original meaning. Active and abandoned drafts contribute none. Topics are performance, blockers, support, collections and order. No pricing, stock or demand counts are derived from prose.
- A follow-up is an issued action linked to its session. Count open, completed and cancelled separately. Overdue is the subset of open actions with due date strictly before today in IST. Today is still on time.
- Scheduled counts all persisted items. Active slots exclude cancelled items. Each rescheduled slot counts once in its current state. Target use equals active slots divided by capacity. Remaining equals capacity minus active, with excess shown separately. Completed slots require a completed session matching BDM, outlet and week. Demos are included and counted explicitly. Pending equals active minus completed. Completion rate equals completed divided by active. With no active slots the rate is unavailable. No unplanned session changes that rate.

Reports use one read-only repeatable-read snapshot per request. A refresh can reflect later changes. See [Phase 7 results](../AI-USAGE.md) for the implementation summary.
