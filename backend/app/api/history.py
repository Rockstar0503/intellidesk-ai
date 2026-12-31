"""Ticket timeline (everyone who can see the ticket) and internal notes (engineers only)."""
from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.tickets import require_engineer, visible_ticket
from app.core.database import get_db
from app.core.security import current_user
from app.models import InternalNote, TicketHistory, User

router = APIRouter(prefix="/tickets", tags=["history"])


class Entry(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    author_name: str
    created_at: datetime


class NoteIn(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


def entries(model, ticket_id: int, db: Session):
    return db.scalars(select(model).where(model.ticket_id == ticket_id).order_by(model.id)).all()


@router.get("/{ticket_id}/history", response_model=list[Entry])
def history(ticket_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    visible_ticket(ticket_id, user, db)
    return entries(TicketHistory, ticket_id, db)


@router.get("/{ticket_id}/notes", response_model=list[Entry])
def notes(ticket_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_engineer(user)
    visible_ticket(ticket_id, user, db)
    return entries(InternalNote, ticket_id, db)


@router.post("/{ticket_id}/notes", status_code=201)
def add_note(ticket_id: int, data: NoteIn,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_engineer(user)
    visible_ticket(ticket_id, user, db)
    db.add(InternalNote(ticket_id=ticket_id, user_id=user.id, text=data.text))
    db.commit()
    return {"message": "Note saved"}
