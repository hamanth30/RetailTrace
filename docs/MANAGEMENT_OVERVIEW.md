# Management Overview

Start the local API and Vite using [local setup](LOCAL_SETUP.md). Select a demo BDM and open **Management Overview** (Manage on mobile) at `/management`. The header selector remains the BDM workspace context. Reporting starts across all territories. This is a trusted local demonstration without authentication. Keep the API on loopback.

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

See [metric definitions](MANAGEMENT_METRICS.md), [API](API_REFERENCE.md) and [verification](PHASE_7.md).