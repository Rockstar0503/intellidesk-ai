# IntelliDesk AI

An IT helpdesk web app. Employees report technical problems, support staff resolve them, and AI suggests troubleshooting steps from help articles.

## Features
- Register, log in and log out, with password reset (Gmail or a logged mock code)
- Roles: employee, engineer, team lead and admin
- Tickets with status flow, assignment, priority, categories, comments, internal notes and history
- Screenshot and PDF attachments, in-app notifications
- AI suggestions with the source article
- Admin pages for users, departments, teams, categories and help articles
- Dashboard charts for staff

## Tech stack
React, JavaScript, CSS, Axios, Python, FastAPI, SQLAlchemy, PostgreSQL, JWT, Groq API (RAG with semantic search using FastEmbed), Pytest, Docker, Nginx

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
![Tickets](screenshots/dashboard.png)
![AI suggestion](screenshots/ai-suggestion.png)
![Dashboard charts](screenshots/admin.png)
![Admin users](screenshots/admin-2.png)

## Run it
You need Docker Desktop and a Groq API key. Create `backend/.env`:

    GROQ_API_KEY=your_key
    ENGINEER_CODE=your_secret_word
    # optional, to send real reset emails
    SMTP_EMAIL=your_gmail_address
    SMTP_APP_PASSWORD=your_app_password

Then run in the project folder:

    docker compose up --build

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

To create an admin, register an account, then run:

    docker compose exec backend python make_admin.py you@example.com

## Tests
In `backend`, with the virtual environment active: `pip install -r requirements.txt` then `python -m pytest`

## Planned improvements
pgvector, LangChain, refresh tokens, article uploads, database migrations, frontend tests and cloud deployment.
