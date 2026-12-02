
import logging
import re

from langgraph.types import interrupt

from tools import llm, save_booking

log = logging.getLogger("team")

REQUIRED_FIELDS = [
    "name",
    "phone",
    "pickup",
    "drop",
    "move_date",
    "home_size",
    "items"
]

FIELD_PATTERNS = {
    "name": r"Name\s*:\s*(.+)",
    "phone": r"Phone(?:\s+number)?\s*:\s*(.+)",
    "pickup": r"Pickup(?:\s+location)?\s*:\s*(.+)",
    "drop": r"Drop(?:\s+location)?\s*:\s*(.+)",
    "move_date": r"Moving\s+date\s*:\s*(.+)",
    "home_size": r"Home\s+size\s*:\s*(.+)",
    "items": r"Items\s*:\s*(.+)"
}


def extract_booking(message, previous_booking=None):

    booking = dict(previous_booking or {})

    for key, pattern in FIELD_PATTERNS.items():

        match = re.search(
            pattern,
            message,
            re.IGNORECASE
        )

        if match:
            booking[key] = match.group(1).strip()

    return booking if booking else None


# SALES AGENT
def sales(state: dict) -> dict:

    message = state.get("message", "")

    booking = extract_booking(
        message,
        state.get("booking")
    )

    missing = [
        field for field in REQUIRED_FIELDS
        if not booking or not booking.get(field)
    ]

    if missing:

        reply = (
            "Welcome to DriveReady! I have recorded "
            "the details you provided.\n\n"
            "Please send the remaining details "
            "in this format:\n"
            "Name: Your name\n"
            "Phone: Your phone number\n"
            "Pickup: Pickup location\n"
            "Drop: Delivery location\n"
            "Moving date: Preferred date\n"
            "Home size: 1BHK / 2BHK / 3BHK\n"
            "Items: List of items\n\n"
            "Still needed: "
            + ", ".join(
                field.replace("_", " ")
                for field in missing
            )
        )

    else:

        booking["total"] = "Pending owner quotation"

        reply = (
            "Thank you! All required moving details "
            "have been collected. I am sending your "
            "booking to the owner for approval."
        )

    update = {
        "reply": reply,
        "done": state.get("done", []) + ["sales"]
    }

    if booking:
        update["booking"] = booking

    log.info("Sales agent completed.")

    return update


# MARKETING AGENT
def marketing(state: dict) -> dict:

    response = llm.invoke([
        (
            "system",
            """
            You are DriveReady's marketing assistant.

            DriveReady is a Packers and Movers company.

            Create useful social media promotional drafts.

            Do not invent prices, discounts,
            guarantees or services.

            Prepare drafts only.
            Never publish anything.
            """
        ),
        (
            "human",
            state.get("message", "")
        )
    ])

    post = str(response.content)

    log.info("Marketing draft created.")

    return {
        "post": post,
        "reply": (
            "Marketing draft for owner review:\n\n"
            + post
        ),
        "done": state.get("done", []) + ["marketing"]
    }


# OWNER APPROVAL
def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Do you approve this booking?",
        "booking": state.get("booking", {})
    })

    approved = (
        str(decision).strip().lower()
        in {"yes", "y"}
    )

    log.info("Owner approval: %s", approved)

    return {"approved": approved}


# OPERATIONS AGENT
def operations(state: dict) -> dict:

    booking = state["booking"]

    save_booking(booking)

    invoice = (
        "DRIVEREADY - BOOKING INVOICE\n"
        f"Customer: {booking.get('name', '')}\n"
        f"Phone: {booking.get('phone', '')}\n"
        f"Pickup: {booking.get('pickup', '')}\n"
        f"Drop: {booking.get('drop', '')}\n"
        f"Moving date: {booking.get('move_date', '')}\n"
        f"Home size: {booking.get('home_size', '')}\n"
        f"Items: {booking.get('items', '')}\n"
        f"Total: {booking.get('total', 'Pending owner quotation')}"
    )

    log.info("Approved booking saved.")

    return {
        "invoice": invoice,
        "reply": (
            "Your booking has been approved and recorded.\n\n"
            + invoice
        ),
        "done": state.get("done", []) + ["operations"]
    }


# DECLINE AGENT
def decline(state: dict) -> dict:

    log.info("Owner declined the booking.")

    return {
        "reply": (
            "The owner has not approved this booking, "
            "so it has not been saved. DriveReady's "
            "team may contact you."
        )
    }
