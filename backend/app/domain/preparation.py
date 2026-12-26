"""Versioned pre-visit questions. No answers or write operations."""

from pydantic import BaseModel

from .priority import Recommendation

VERSION = "1.0"
# Performance subject, blocker, support, collections, next order
CHANNELS = {
    "General Trade": (
        "local walk-in demand",
        "What gets in the way of a walk-in purchase?",
        "Would stock support or counter materials help?",
        "Are there any collection timing concerns?",
        "Which models and quantities would you order, and when?",
    ),
    "Mobile Specialist": (
        "demand by variant",
        "Are any storage or colour options limiting orders?",
        "Which variant allocations would help?",
        "Is there any invoice issue to discuss for collections?",
        "Which variants and quantities can you confirm or request, and by when?",
    ),
    "Premium Reseller": (
        "premium model demand",
        "What makes it harder to turn a demo into a sale?",
        "Would demo support or staff training help?",
        "Do payment approvals affect collection timing?",
        "What premium mix, quantities and delivery dates do you need?",
    ),
    "Multi-Yard": (
        "demand across sales points",
        "Are there allocation or transfer issues between locations?",
        "Where would distributor support help most?",
        "Who coordinates settlement across locations, and when?",
        "What quantities and delivery splits do you need for the next order?",
    ),
}
TOPICS = (
    ("performance", "Compare billing", "observation"),
    ("blockers", "Identify obstacles", "category"),
    ("support", "Agree support", "request"),
    ("collections", "Discuss collections", "discussion"),
    ("order", "Clarify next order", "order_intent"),
)


class Question(BaseModel):
    id: str
    text: str
    purpose: str
    response_type: str
    evidence: str
    may_need_follow_up: bool


class Preparation(BaseModel):
    version: str = VERSION
    outlet_type: str
    questions: list[Question]


def prepare(r: Recommendation) -> Preparation:
    b = r.billing
    subject, *others = CHANNELS[r.type]
    months = f"{b.month:%B} versus {b.previous_month:%B}"
    if b.status == "unsupported":
        context = "Check the billing adjustments before comparing months."
    elif b.current is not None and b.current.value == 0:
        context = f"{b.month:%B} billing was recorded as zero."
        if not b.previous:
            context += f" {b.previous_month:%B} is unavailable."
    elif not b.current or not b.previous:
        context = "Billing records are incomplete. Clarify recent activity."
    elif b.status == "decline":
        context = f"Billing fell {abs(b.percent)}%."
    elif b.status == "zero_baseline":
        context = f"{b.previous_month:%B} billing was recorded as zero."
    elif b.status == "flat":
        context = "Recorded billing was unchanged."
    else:
        context = f"Billing rose {b.percent}%."
    if r.visits.days is not None and r.visits.days > 30:
        context += " Check what has changed since the last recorded visit."
    first = f"{context} How did {subject} change in {months}?"
    return Preparation(
        outlet_type=r.type,
        questions=[
            Question(
                id=key,
                text=prompt,
                purpose=purpose,
                response_type=kind,
                evidence=f"{b.status} · {r.reference_date}"
                if key == "performance"
                else r.type,
                may_need_follow_up=key != "performance",
            )
            for (key, purpose, kind), prompt in zip(
                TOPICS, [first, *others], strict=True
            )
        ],
    )
