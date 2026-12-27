# Outlet intelligence

Open a linked outlet name from the dashboard, directory or weekly planner. The code substitutes for a missing name. The route `/outlets/OA0595?week=2026-12-28` also works on refresh. Choose a BDM if the browser has no selection. This is an internal demo selector, with no access controls. A candidate mismatch or conflicting visit history requires territory confirmation.

## How a profile is built

1. FastAPI validates the code and opens a request-scoped session. The historical cutoff comes from the application configuration.
2. The repository starts a repeatable-read, read-only transaction. The first SELECT uses a scalar subquery to identify the reporting town and joins the same territory and visit evidence used by the directory. Each BDM in the supplied data covers one reporting town. Ranking all peers in that town keeps category ranks comparable. Revisit this restriction if territories ever span several towns.
3. One billing query and one grouped historical visit query feed the shared Phase 3 calculator. The fourth SELECT returns the selected outlet's visits through the cutoff. Statement count stays constant with visit count. The full timeline is appropriate for this extract. Add pagination before using large longitudinal histories.
4. The service emits six chronological months, source details, data gaps, the scored recommendation, timeline and [preparation](CONVERSATION_PREPARATION.md). The web client reuses the current weekly plan and unsaved edits, with independent loading and retry. No plan write is triggered.

## Reading the evidence

The February–July 2026 chart toggles amounts and units. Gaps represent missing records. A labelled zero has an observed row. Tooltips and the exact table give values without a currency assumption. The prior average uses available earlier months. Potential is the policy contribution in points. July closure is provisional.

Visit ID preserves separate calls on one date. Sort by descending date, descending time with unknown times last, then descending ID. Recency uses 31 July 2026. Missing details stay unavailable. Historical visits have no GPS evidence. Planning history describes intended work only.

The API omits phone, owner and precise coordinates. Location availability requires both coordinates. Historical remarks are returned to the internal client and collapsed by default. Keep access local and mask free text and names in captures. Authentication and authorization require separate work before publication.

The BDM, category, draft and selected week survive in-app navigation. Directory filters and page reset on remount. Reloading does not persist edits. A failed profile can be retried independently of a failed plan.

## Guided visits

The profile now links eligible outlets to the guided visit flow. App visits lists this BDM's active and completed sessions separately from imported timeline records. Follow a completed record for evidence including optional landmark and shop details, responses and follow-ups. Historical policy 3.0 remains unchanged.
