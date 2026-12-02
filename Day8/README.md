# Day 8 – DriveReady AI Workforce

## Project Overview

DriveReady AI Workforce is a multi-agent AI system designed for a Packers and Movers company. It uses specialized AI agents to manage customer enquiries, collect moving details, create marketing content, and process bookings with owner approval.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- CSV
- Python-dotenv

## AI Agents

### 1. Supervisor Agent
- Receives incoming requests.
- Routes booking enquiries to the Sales Agent.
- Routes promotional requests to the Marketing Agent.

### 2. Sales Agent
- Interacts with customers.
- Collects customer and moving details.
- Identifies missing booking information.

### 3. Marketing Agent
- Creates promotional content.
- Generates social media drafts.
- Does not publish content automatically.

### 4. Owner Approval Agent
- Requests owner approval before confirming a booking.
- Handles approval and rejection decisions.

### 5. Operations Agent
- Saves approved bookings in a CSV file.
- Generates booking invoices.

## Project Structure

```text
Day8/
│
├── app.py
├── team.py
├── agents.py
├── tools.py
├── role_cards.md
├── requirements.txt
├── README.md
├── .env
└── data/
    └── bookings.csv
```

## Setup Instructions

1. Install Python.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file and add your Groq API key:

```text
GROQ_API_KEY=your_groq_api_key
```

4. Run the application:

```bash
python app.py
```

## Features

- Multi-agent workflow
- Customer interaction
- Booking detail collection
- Marketing content generation
- Human-in-the-loop owner approval
- CSV booking storage
- Invoice generation

## Learning Outcomes

- Understanding multi-agent AI systems.
- Building workflows using LangGraph.
- Connecting Groq LLMs with Python.
- Implementing human approval using interrupts.
- Coordinating specialized AI agents.

## Note

This project is an educational prototype. Booking prices and availability require additional business integrations before real-world deployment.