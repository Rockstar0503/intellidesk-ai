from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi.responses import RedirectResponse

from app.api import articles, attachments, auth, history, lookups, notifications, password, stats, tickets, users
from app.core.database import Base, engine

Base.metadata.create_all(engine)  # Alembic replaces this later

app = FastAPI(title="IntelliDesk AI")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(users.router)
app.include_router(articles.router)
app.include_router(stats.router)
app.include_router(history.router)
app.include_router(notifications.router)
app.include_router(attachments.router)
app.include_router(password.router)
app.include_router(lookups.router)


@app.get("/")
def home():
    return RedirectResponse("/docs")
