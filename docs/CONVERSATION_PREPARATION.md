# Pre-visit questions v1.0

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
