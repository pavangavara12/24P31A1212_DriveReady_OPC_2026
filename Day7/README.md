# Day 7 – Packers and Movers AI Agent

## Project Overview

This project demonstrates a Packers and Movers AI Agent built using Python, LangChain, Groq, and LangGraph.

The agent collects customer moving details, requests owner approval, and processes approved bookings.

## Technologies Used

- Python
- LangChain
- Groq LLM
- LangGraph
- Pydantic
- CSV for booking storage

## Agent Workflow

### 1. Sales Agent
- Receives customer messages.
- Extracts customer and moving details.
- Structures the information using Pydantic.

### 2. Owner Approval
- Displays booking details to the owner.
- Uses LangGraph `interrupt()` to pause the workflow.
- Waits for approval or rejection.

### 3. Operations Agent
- Saves approved bookings into a CSV file.

### 4. Rejection Agent
- Handles rejected bookings.
- Ensures rejected bookings are not saved.

## Project Structure

```text
Day7/
├── graph.py
├── tools.py
├── requirements.txt
└── README.md
```

## Key Concepts Learned

- Pydantic structured output
- LangGraph StateGraph
- Graph nodes and conditional edges
- Human-in-the-loop approval
- Interrupt and resume
- Memory checkpointing
- Duplicate side effects during interrupted-node replay

## How to Run

1. Install the required packages:

   `pip install -r requirements.txt`

2. Configure your Groq API key in the project's `.env` file.

3. Run the application:

   `python graph.py`

## Learning Outcome

Built a human-approved booking workflow that demonstrates how AI agents can collect customer information, route decisions, and process moving bookings.