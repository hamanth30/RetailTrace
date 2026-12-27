# Guided visits

## Field workflow

1. Choose your BDM and week. Select **Start or resume visit** from a saved stop, outlet profile or directory. Save or discard pending schedule edits first. Confirm ambiguous responsibility. The API checks candidate territory. The BDM selector offers no authentication.
2. Check the outlet, territory and scheduled date, then explicitly select field or demonstration. **Start and save visit** creates one active session. Another start for this BDM is blocked until completion or abandonment.
3. Capture [evidence](VISIT_VERIFICATION.md) only when required. A save submits all current form fields, including a pending code. The manual code itself is discarded. Record a reason if evidence is incomplete or conflicting.
4. Answer each of the [five questions](CONVERSATION_PREPARATION.md). A blank answer remains missing. Explicit Not discussed, Unknown and Not applicable are allowed. For a substantive discussion, include notes. The collection question also accepts No update. Never derive balances from billing or record payment credentials. Record requirements as reported text without promising stock or placing an order.
5. Add optional [follow-ups](FOLLOWUPS.md). Review evidence, answers and commitments. Back keeps the local draft. Save and continue persists it. After refresh, resume on evidence and revisit saved responses. Only saved fields survive reload. Avoid browser Back with unsaved work.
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
