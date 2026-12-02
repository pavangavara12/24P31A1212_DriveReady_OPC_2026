
import csv
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load API key from .env
load_dotenv()

# Connect to Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Save approved moving bookings
def save_booking(booking: dict, path="data/bookings.csv"):

    os.makedirs("data", exist_ok=True)

    is_new = not os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "name",
                "phone",
                "pickup",
                "drop",
                "move_date",
                "home_size",
                "items",
                "total"
            ]
        )

        if is_new:
            writer.writeheader()

        writer.writerow(booking)

    print("Booking saved successfully!")
