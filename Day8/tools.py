
import csv
import os

from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError(
        "GROQ_API_KEY was not found. "
        "Check your .env file."
    )


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3,
    api_key=api_key
)


def save_booking(
    booking: dict,
    path="data/bookings.csv"
):

    file_path = Path(path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "name",
        "phone",
        "pickup",
        "drop",
        "move_date",
        "home_size",
        "items",
        "total"
    ]

    file_exists = (
        file_path.exists()
        and file_path.stat().st_size > 0
    )

    with file_path.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            key: str(booking.get(key, ""))
            for key in fieldnames
        })

    print("Booking saved successfully!")
