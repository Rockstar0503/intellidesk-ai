# IntelliDesk AI

An IT helpdesk web app. Employees report technical problems, engineers resolve them, and AI suggests troubleshooting steps based on help articles.

## Features
- Register and log in (hashed passwords, JWT)
- Employee and engineer roles
- Create, search and track tickets
- Status flow: New → In Progress → Resolved → Closed (with reopen)
- Comments on tickets
- AI suggestion of category, priority, team and steps, with the source article

## Tech stack
React, JavaScript, CSS, Axios, Python, FastAPI, SQLAlchemy, PostgreSQL (SQLite without Docker), Groq API (RAG), Pytest, Docker, Nginx

## How it works
```mermaid
flowchart LR
    A[React] --> B[FastAPI]
    B --> C[(PostgreSQL)]
    B --> D[Find best help article]
    D --> E[Groq API]
    E --> B
```

## Screenshots
![Login](screenshots/login.png)
![Employee dashboard](screenshots/dashboard.png)
![AI suggestion](screenshots/ai-suggestion.png)

## Run with Docker
You need Docker Desktop and a Groq API key. Create `backend/.env` containing `GROQ_API_KEY=your_key`, then run in the project folder:

    docker compose up --build

Open http://localhost:5173. To make a registered account an engineer:

    docker compose exec backend python make_engineer.py you@example.com

## Run without Docker (Windows)
You need Python, Node.js and a Groq API key.

Backend:

    git clone https://github.com/Rockstar0503/intellidesk-ai.git
    cd intellidesk-ai\backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Create `backend/.env` containing `GROQ_API_KEY=your_key`, then:

    uvicorn app.main:app --reload

Frontend (second terminal):

    cd intellidesk-ai\frontend
    npm install
    npm run dev

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

To make an account an engineer (in `backend`):

    python make_engineer.py you@example.com

Tests: `python -m pytest`

## Planned improvements
pgvector for semantic search, an admin role and knowledge base management.

## Engineer sign-up
Add ENGINEER_CODE=your_secret_word to backend/.env. Engineers enter this code when they create an account.
