
import logging

from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    message: str
    reply: str
    booking: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str


def supervisor(state: TeamState) -> dict:

    message = state.get("message", "").lower()

    marketing_words = [
        "marketing",
        "social media",
        "caption",
        "promotion",
        "promotional",
        "advertisement",
        "instagram post",
        "facebook post"
    ]

    if any(word in message for word in marketing_words):
        next_agent = "marketing"
    else:
        next_agent = "sales"

    log.info("Supervisor selected: %s", next_agent)

    return {"next": next_agent}


def route_from_supervisor(state: TeamState) -> str:
    return state["next"]


def after_sales(state: TeamState) -> str:

    required = [
        "name",
        "phone",
        "pickup",
        "drop",
        "move_date",
        "home_size",
        "items"
    ]

    booking = state.get("booking", {})

    if booking and all(
        booking.get(field) for field in required
    ):
        return "owner_approval"

    return END


def after_owner_approval(state: TeamState) -> str:

    if state.get("approved") is True:
        return "operations"

    return "decline"


builder = StateGraph(TeamState)

builder.add_node("supervisor", supervisor)
builder.add_node("sales", sales)
builder.add_node("marketing", marketing)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route_from_supervisor,
    {
        "sales": "sales",
        "marketing": "marketing"
    }
)

builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "owner_approval": "owner_approval",
        END: END
    }
)

builder.add_conditional_edges(
    "owner_approval",
    after_owner_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("marketing", END)
builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
