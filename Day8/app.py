
import logging
import uuid

from langgraph.types import Command
from team import graph


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler("team.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def display_booking(booking):
    print("\n========== BOOKING DETAILS ==========")

    for key, value in booking.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("=====================================")


def main():
    configure_logging()

    print("\n====================================")
    print("       DRIVEREADY AI WORKFORCE")
    print("====================================")
    print("Enter a booking request, or ask for a marketing draft.")
    print("Type 'exit' to stop.\n")

    config = {
        "configurable": {
            "thread_id": uuid.uuid4().hex
        }
    }

    while True:
        message = input("You: ").strip()

        if message.lower() in {"exit", "quit"}:
            print("DriveReady AI Workforce stopped.")
            break

        if not message:
            print("Please enter a message.")
            continue

        try:
            result = graph.invoke(
                {
                    "message": message,
                    "done": []
                },
                config=config
            )

            while result.get("__interrupt__"):
                booking = result.get("booking", {})
                display_booking(booking)

                answer = input(
                    "Owner approval (yes/no): "
                ).strip().lower()

                while answer not in {"yes", "y", "no", "n"}:
                    answer = input(
                        "Please enter yes or no: "
                    ).strip().lower()

                result = graph.invoke(
                    Command(resume=answer),
                    config=config
                )

            print("\n========== AI RESPONSE ==========")
            print(result.get("reply", "No response generated."))

            if result.get("invoice"):
                print("\n========== INVOICE ==========")
                print(result["invoice"])

            print("================================\n")

            if "approved" in result:
                print("Booking process completed.")
                break

        except Exception as exc:
            logging.exception("Application error")
            print(f"\nSomething went wrong: {exc}")


if __name__ == "__main__":
    main()
