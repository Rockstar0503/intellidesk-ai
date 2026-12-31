# IntelliDesk AI

An IT helpdesk web app. Employees report technical problems, engineers resolve them, and AI suggests troubleshooting steps based on help articles.

## Features
- Register and log in (hashed passwords, JWT)
- Employee, engineer and admin roles (a staff code protects engineer sign-up)
- Tickets with status flow, comments, assignment and priority
- AI suggestions with the source article
- Admin management of user roles and help articles
- Dashboard charts for staff

## Tech stack
React, JavaScript, CSS, Axios, Python, FastAPI, SQLAlchemy, PostgreSQL, Groq API (RAG with keyword search), Pytest, Docker, Nginx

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
![Admin page](screenshots/admin.png)
![Admin users](screenshots/admin-2.png)

## Run it
You need Docker Desktop and a Groq API key. Create `backend/.env`:

    GROQ_API_KEY=your_key
    ENGINEER_CODE=your_secret_word

Then run in the project folder:

    docker compose up --build

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

To create an admin, register an account in the app, then run:

    docker compose exec backend python make_admin.py you@example.com

## Planned improvements
Notifications, file uploads, password reset, ticket history, database migrations and semantic search with pgvector.
