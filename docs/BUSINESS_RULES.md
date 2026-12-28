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

Policy 3.0 uses separate recovery and coverage queues. See PRIORITY_ENGINE.md for formulas and SCORING_VALIDATION.md for the full historical replay. Missing billing cannot establish loss. Confirm ambiguous assignments independently of score.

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

See BEAT_PLANNER.md. The selected week runs independently from the historical reference date. One explicit confirmation saves a full revision. One outlet per week, manual order, no required coordinates. Grouping uses normalized reporting town filters. Hold status checks and later visit outcomes are outside the current planner. Policy 3.0 remains unchanged. All six explicit current zeros with positive history are already within the 136 recovery cases. All four High recovery candidates are Mobile Specialists, a calibration concern for review.

## Phase 5

Use policy 3.0 unchanged. A missing month breaks the chart line. Zero remains observed. A zero baseline suppresses percentages. Recency and preparation use the July 31 historical anchor. A gap over 30 days adds a discussion cue without changing priority. [Five prompts per channel](CONVERSATION_PREPARATION.md) guide the conversation. Plans and historical logs remain separate.

## Phase 6

A visit represents a BDM report. Completion requires explicit discussion outcomes and a reason for incomplete or conflicting evidence. Location, identity and landmark statements are distinct. Demonstrations stay labelled at every stage. See [evidence classification](VISIT_VERIFICATION.md) and [follow-up rules](FOLLOWUPS.md).

## Management visibility
Use [management metrics](MANAGEMENT_METRICS.md). Keep historical billing, candidate priorities and recorded historical visits independent from application sessions. Use completed structured responses for outcomes. Show evidence limitations and saved drafts separately. Exclude cancellations from scheduled completion denominators. No manager action changes the source records.
