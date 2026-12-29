# Guided visits

## Field workflow

1. Choose your BDM and week. Select **Start or resume visit** from a saved stop, outlet profile or directory. Save or discard pending schedule edits first. Confirm ambiguous responsibility. The API checks candidate territory. The BDM selector offers no authentication.
2. Check the outlet, territory and scheduled date, then explicitly select field or demonstration. **Start and save visit** creates one active session. Another start for this BDM is blocked until completion or abandonment.
3. Capture [evidence](GUIDED_VISITS.md#visit-verification) only when required. A save submits all current form fields, including a pending code. The manual code itself is discarded. Record a reason if evidence is incomplete or conflicting.
4. Answer each of the [five questions](GUIDED_VISITS.md#conversation-preparation). A blank answer remains missing. Explicit Not discussed, Unknown and Not applicable are allowed. For a substantive discussion, include notes. The collection question also accepts No update. Never derive balances from billing or record payment credentials. Record requirements as reported text without promising stock or placing an order.
5. Add optional [follow-ups](GUIDED_VISITS.md#followups). Review evidence, answers and commitments. Back keeps the local draft. Save and continue persists it. After refresh, resume on evidence and revisit saved responses. Only saved fields survive reload. Avoid browser Back with unsaved work.
6. Confirm completion to lock the session. Open the outlet's separate App visits area to see this BDM's history and the completed summary. Recover an active visit from any workspace page. Explicit abandonment retains the last saved draft without issuing tasks.

## State and consistency

```mermaid
stateDiagram-v2
    [*] --> active: start
    active --> active: save with current revision
    active --> completed: confirm and commit
    active --> abandoned: confirm abandonment
```

Start snapshots versioned prompts using the historical policy and a repeatable-read transaction. The partial unique indexes guard parallel starts and linked duplicates. Each change locks the session row and checks owner, active state and revision. A stale client must reload. Each save is a separate transaction. A failed completion leaves the last committed draft available.

Completion validates all five stable IDs, locks and checks any linked schedule, advances its header revision, inserts actions and finalizes answers, evidence and end time in one PostgreSQL transaction. No completion or edit is allowed after either terminal state. A cancelled linked stop cannot complete. Abandon a blocked session before starting another. No destructive correction workflow exists.

PostgreSQL timestamps drive duration in elapsed whole seconds. Display uses Asia/Kolkata. Early and late starts use actual time, including demonstrations. Completion belongs to the original scheduled week via its composite key. The source visit log and historical scoring policy stay frozen. A later, versioned policy could consider completed field visits after reviewing evidence and excluding demonstrations.

## Entering from Field Visits

Open /field-visits to start from either recommendation queue or a saved schedule. An active session can be resumed through Active Visits. The start form searches every persisted week for pending dates. Explicitly select one weekly item or Unplanned visit. If there is no pending date, the session starts unplanned. A demonstration is an independent mode. Dates earlier than today's IST date indicate a late visit and future dates indicate an early visit. Only the confirmed week is submitted. Draft scheduling changes remain separate. Completion refreshes saved progress and links to the summary from Visit History.

## Outlet Intelligence

Open a linked outlet name from the dashboard, directory or weekly planner. The code substitutes for a missing name. The route `/outlets/OA0595?week=2026-12-28` also works on refresh. Choose a BDM if the browser has no selection. This is an internal demo selector, with no access controls. A candidate mismatch or conflicting visit history requires territory confirmation.

## How a profile is built

1. FastAPI validates the code and opens a request-scoped session. The historical cutoff comes from the application configuration.
2. The repository starts a repeatable-read, read-only transaction. The first SELECT uses a scalar subquery to identify the reporting town and joins the same territory and visit evidence used by the directory. Each BDM in the supplied data covers one reporting town. Ranking all peers in that town keeps category ranks comparable. Revisit this restriction if territories ever span several towns.
3. One billing query and one grouped historical visit query feed the shared Phase 3 calculator. The fourth SELECT returns the selected outlet's visits through the cutoff. Statement count stays constant with visit count. The full timeline is appropriate for this extract. Add pagination before using large longitudinal histories.
4. The service emits six chronological months, source details, data gaps, the scored recommendation, timeline and [preparation](GUIDED_VISITS.md#conversation-preparation). The web client reuses the current weekly plan and unsaved edits, with independent loading and retry. No plan write is triggered.

## Reading the evidence

The February–July 2026 chart toggles amounts and units. Gaps represent missing records. A labelled zero has an observed row. Tooltips and the exact table give values without a currency assumption. The prior average uses available earlier months. Potential is the policy contribution in points. July closure is provisional.

Visit ID preserves separate calls on one date. Sort by descending date, descending time with unknown times last, then descending ID. Recency uses 31 July 2026. Missing details stay unavailable. Historical visits have no GPS evidence. Planning history describes intended work only.

The API omits phone, owner and precise coordinates. Location availability requires both coordinates. Historical remarks are returned to the internal client and collapsed by default. Keep access local and mask free text and names in captures. Authentication and authorization require separate work before publication.

The BDM, category, draft and selected week survive in-app navigation. Directory filters and page reset on remount. Reloading does not persist edits. A failed profile can be retried independently of a failed plan.

## Guided visits

The profile now links eligible outlets to the guided visit flow. App visits lists this BDM's active and completed sessions separately from imported timeline records. Follow a completed record for evidence including optional landmark and shop details, responses and follow-ups. Historical policy 3.0 remains unchanged.

## Conversation Preparation

The pure function `backend/app/domain/preparation.py::prepare` accepts a Phase 3 recommendation. The stable key for future use combines definition version, outlet type and question ID. No responses are collected. Evidence for performance contains comparison status and cutoff. The other prompts draw on outlet type alone and may need follow-up.

| ID | Purpose | Suggested response |
|---|---|---|
| performance | Compare adjacent calendar months | observation |
| blockers | Identify obstacles | category |
| support | Agree support | request |
| collections | Discuss collections | discussion |
| order | Clarify next order | order_intent |

The opening statement uses supported change, flat billing, a recorded zero, incomplete records or an adjustment warning. With more than 30 days since the last recorded visit at the snapshot, ask what has changed. Missing records call for clarification. No balance, stock position or outcome is implied.

## General Trade

1. How did local walk-in demand change in July versus June?
2. What gets in the way of a walk-in purchase?
3. Would stock support or counter materials help?
4. Are there any collection timing concerns?
5. Which models and quantities would you order, and when?

## Mobile Specialist

1. How did demand by variant change in July versus June?
2. Are any storage or colour options limiting orders?
3. Which variant allocations would help?
4. Is there any invoice issue to discuss for collections?
5. Which variants and quantities can you confirm or request, and by when?

## Premium Reseller

1. How did premium model demand change in July versus June?
2. What makes it harder to turn a demo into a sale?
3. Would demo support or staff training help?
4. Do payment approvals affect collection timing?
5. What premium mix, quantities and delivery dates do you need?

## Multi-Yard

1. How did demand across sales points change in July versus June?
2. Are there allocation or transfer issues between locations?
3. Where would distributor support help most?
4. Who coordinates settlement across locations, and when?
5. What quantities and delivery splits do you need for the next order?

## Visit Verification

## Separate signals

| Signal | Source and use |
|---|---|
| Coordinates, accuracy and capture time | Browser Geolocation API, on explicit request in field mode |
| Distance, overlap and classification | Server calculation using unchanged registered coordinates |
| Receipt, landmark recording, start and end | PostgreSQL clock, displayed in IST |
| Landmark and shop details | Optional BDM statements available regardless of location outcome |
| Manual outlet code | Server comparison with the selected outlet's configured value |
| Demonstration | Persisted mode with separate simulated results and no coordinate substitution |

Use HTTPS or trusted localhost. A single high-accuracy request uses maximum age zero and a 12-second timeout. Denied permission, unavailable position, timeout, unsupported browser and insecure context each remain visible. Raw coordinates are kept in the private evidence snapshot and omitted from responses. No map service, geocoding, AI call or continuous tracking is used.

## Distance and uncertainty

Use radians. For Haversine, h = sin²(Δlatitude/2) + cos(latitude1) cos(latitude2) sin²(Δlongitude/2). Distance d = 2 × 6,371,000 × asin(√min(1,h)) metres.

Default radius R = 50 m and accuracy ceiling A = 30 m are configurable with VISIT_RADIUS and VISIT_ACCURACY. They are evaluation assumptions. Classify before rounding.

- If the registered pair is absent, report missing registered coordinates.
- If reported accuracy a exceeds A, classify as uncertain.
- Otherwise d + a ≤ R is within, d − a > R is outside and boundary overlap is uncertain.
- Flag potential overlap if another registered point lies within 2R of the selected pin or within R + a of the device. This conservative screen cannot identify the counter. OA0099/OA0818 and OA0169/OA0812 each share a registered point in the original CSV. Physical adjacency remains unknown.

## Counter identity

Manual entry works without camera or scanner dependencies. During an active demonstration only, the app shows a deterministic public training label derived from the outlet identifier using UUIDv5. A different outlet's label fails. The app stores only the latest result and receipt time. Simulated location has no raw coordinates. Demo sessions reject device evidence and field sessions reject simulated location.

Field mode supports a privately provisioned OUTLET_TOKENS environment mapping from outlet IDs to distinct 16–100 character alphanumeric or hyphenated secrets. DEMO- is reserved. Compare using constant-time comparison. No credentials are bundled or provisioned. Without an entry the result is unprovisioned. Provisioning requires separate approval and secure distribution. Static codes are copyable. Browser location and device times can be spoofed. Camera scanning is deferred.

## Additional location details

Nearby landmark accepts up to 250 characters. Specific shop location accepts up to 500, such as a floor, shop number or entrance. Omit personal data. Blank fields normalize to null. Saving a changed nonempty pair records server time. Clearing both clears that timestamp. A later unrelated save preserves it. React escapes text. The completed summary exposes both values and their timestamp to the scoped visit reader for future review.

Landmarks never enter the distance or identity calculation. Matching reports do not establish identity. A field mismatch or outside reading is conflicting. Within plus a matching code produces multiple signals. Other field cases remain incomplete. Demo results are separately labelled signals, incomplete or conflict. Only multiple signals or both demo signals permit completion without a limitation reason. No confidence percentage, fraud verdict or proof of conversation is inferred. A retry replaces the latest reading or code result. This is a snapshot, without a full attempt audit trail.

## Followups

Enter up to ten optional actions in the guided visit before review. Each requires a trimmed description of 1–500 characters and a due date. The visit's BDM is responsible. The session link also supplies outlet and demonstration status. The application makes no automatic commitment.

Pending actions live inside the draft. Completing the visit inserts open actions in the same transaction. Abandonment issues none. Open **My follow-ups** to view the selected BDM's actions ordered by due date, creation time and ID. Follow the outlet link to its originating summary.

Confirm Complete action or Cancel action to save a terminal state. The database accepts only an open action belonging to the submitted BDM and records server closure time. Closed actions stay visible. No reopening, automatic escalation, external reminders, payment processing or order submission is included.
