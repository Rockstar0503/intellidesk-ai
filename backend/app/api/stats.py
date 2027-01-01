from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Suggestion, Ticket, User

router = APIRouter(prefix="/stats", tags=["dashboard"])


@router.get("")
def stats(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.role not in ("engineer", "team_lead", "admin"):
        raise HTTPException(403, "Only staff can see the dashboard")
    tickets = db.scalars(select(Ticket)).all()
    open_tickets = [t for t in tickets if t.status not in ("Resolved", "Closed")]
    return {
        "Tickets by status": Counter(t.status for t in tickets),
        "Tickets by priority": Counter(t.priority for t in tickets),
        "Open tickets per engineer": Counter(t.assignee_name or "Not assigned" for t in open_tickets),
        "AI suggested categories": Counter(db.scalars(select(Suggestion.category)).all()),
    }
