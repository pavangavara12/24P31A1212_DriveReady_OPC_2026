
from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt

from tools import llm, save_booking


# ==========================================
# 1. STRUCTURED BOOKING DATA
# ==========================================

class MovingOrder(BaseModel):

    name: str = Field(
        description="Customer name"
    )

    phone: str = Field(
        description="Customer phone number"
    )

    pickup: str = Field(
        description="Pickup address"
    )

    drop: str = Field(
        description="Delivery address"
    )

    move_date: str = Field(
        description="Moving date"
    )

    home_size: Literal[
        "1BHK", "2BHK", "3BHK", "Other"
    ]

    items: str = Field(
        description="List of items to be moved"
    )

    total: float | None = Field(
        default=None,
        description="Final quotation approved by owner"
    )


# ==========================================
# 2. SHARED GRAPH STATE
# ==========================================

class MovingState(TypedDict, total=False):

    message: str
    order: dict
    approved: bool
    reply: str


# ==========================================
# 3. SALES AGENT
# ==========================================

extractor = llm.with_structured_output(MovingOrder)


def sales(state: MovingState) -> dict:

    message = state["message"]

    order = extractor.invoke(
        "Extract the moving details from this customer message. "
        "Do not invent missing information. "
        "Extract only the information provided.\n\n"
        + message
    )

    order_data = order.model_dump()

    print("\nSales Agent: Booking details extracted.")

    return {
        "order": order_data
    }


# ==========================================
# 4. OWNER APPROVAL AGENT
# ==========================================

def owner_approval(state: MovingState) -> dict:

    order = state["order"]

    decision = interrupt({
        "message": "New moving booking requires approval",
        "booking_details": order,
        "question": "Do you approve this booking?"
    })

    return {
        "approved": decision["approved"]
    }


# ==========================================
# 5. OPERATIONS AGENT
# ==========================================

def operations(state: MovingState) -> dict:

    save_booking(state["order"])

    print("\nOperations Agent: Booking saved.")

    return {
        "reply": "Booking approved and saved successfully!"
    }

# ==========================================
# 6. REJECTION AGENT
# ==========================================

def rejection(state: MovingState) -> dict:

    print("\nRejection Agent: Booking rejected.")

    return {
        "reply": "Sorry, your moving booking was rejected by the owner."
    }


# ==========================================
# 7. APPROVAL ROUTER
# ==========================================

def approval_router(state: MovingState):

    if state["approved"]:
        return "operations"

    return "rejection"


# ==========================================
# 8. CREATE LANGGRAPH WORKFLOW
# ==========================================

builder = StateGraph(MovingState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("rejection", rejection)

builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")

builder.add_conditional_edges(
    "owner_approval",
    approval_router,
    {
        "operations": "operations",
        "rejection": "rejection"
    }
)

builder.add_edge("operations", END)
builder.add_edge("rejection", END)


# ==========================================
# 9. MEMORY CHECKPOINT
# ==========================================

checkpointer = InMemorySaver()

app = builder.compile(
    checkpointer=checkpointer
)


# ==========================================
# 10. TEST THE COMPLETE WORKFLOW
# ==========================================

if __name__ == "__main__":

    test_message = """
    My name is Rahul.
    My phone number is 9876543210.
    I want to move my 2BHK house.
    Pickup: Rajahmundry.
    Drop: Vijayawada.
    Moving date: 15 December 2026.
    Items: Sofa, bed, fridge and washing machine.
    """

    config = {
        "configurable": {
            "thread_id": "booking-duplicate-001"
        }
    }

    # Start workflow
    result = app.invoke(
        {"message": test_message},
        config=config
    )

    print("\nWorkflow result:")
    print(result)

    # Check whether workflow is waiting for approval
    if "__interrupt__" in result:

        print("\nOWNER APPROVAL REQUIRED")

        for interruption in result["__interrupt__"]:
            print(interruption.value)
        # Owner approves the booking
        result = app.invoke(
            Command(resume={"approved": True}),
            config=config
        )

        print("\nFINAL WORKFLOW RESULT:")
        print(result)