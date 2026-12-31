# IntelliDesk AI
IT helpdesk built with FastAPI and React. Done: register, login, create and list tickets.

## Run the backend (Windows)
    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

API docs: http://localhost:8000/docs . Tests: python -m pytest

## Run the frontend (second terminal, from the project folder)
    npm create vite@latest frontend -- --template react
    Copy-Item frontend-src\* frontend\src\ -Force
    cd frontend
    npm install
    npm install axios
    npm run dev

Open http://localhost:5173
If the create command starts the app by itself, press Ctrl+C and run the remaining lines.
In main.jsx, remove the line that imports index.css.
