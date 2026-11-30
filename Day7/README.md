# Day 7 – Agent Workflow with Human Approval

## Overview

This project implements a multi-step agent workflow using **LangGraph**, with a human approval step before an order is saved.

The workflow is based on the **Sweet Crumbs Home Bakery** case study. The Sales & Support step prepares an order, the owner reviews and approves or declines it, and Operations saves the order only after approval.

## Workflow

```text
START
  |
Sales & Support
  |
Owner Approval
  |
  ├── Yes → Operations → Save Order → END
  |
  └── No  → Decline Order → END
```

## Key Concepts

- **Agent Hand-off:** One step passes its output to the next through shared graph state.
- **Shared State:** Carries the customer message, order details, approval status, and reply.
- **Checkpoints:** Save workflow state so execution can resume.
- **Human-in-the-Loop:** The owner reviews an order before it is saved.
- **LangGraph Interrupts:** `interrupt()` pauses execution for approval.
- **Resume Execution:** `Command(resume=...)` continues the paused workflow.

## Project Structure

```text
project/
│
├── app.py
├── graph.py
├── tools.py
├── requirements.txt
├── data/
│   └── orders.csv
└── README.md
```

## Technologies Used

- Python
- LangGraph
- LangChain
- Pydantic
- CSV

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows:**

```bash
.venv\Scripts\activate
```

**Mac/Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root and add the required API key:

```env
OPENAI_API_KEY=your_api_key_here
```

Do not upload your `.env` file or API keys to GitHub.

## Run the Project

```bash
python app.py
```

## Approval Behaviour

- **If approved:** The workflow proceeds to Operations and saves the order in `data/orders.csv`.
- **If declined:** The workflow follows the decline path and does not save the order.

## Learning Outcome

By completing this project, I learned how to:

- Organize an AI agent project in VS Code.
- Separate responsibilities across workflow steps.
- Pass structured information through shared state.
- Implement human approval using LangGraph interrupts.
- Resume paused workflows using `Command(resume=...)`.
- Control when an order can be saved.

---

**Project:** Day 7 – Agent Workflow  
**Focus:** LangGraph, Agent Hand-offs, Checkpoints and Human Approval
