from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Ticket, User
from app.schemas import TicketCreate, TicketOut

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketOut, status_code=201)
def create(data: TicketCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = Ticket(**data.model_dump(), created_by=user.id)
    db.add(ticket)
    db.commit()
    return ticket


@router.get("", response_model=list[TicketOut])
def list_tickets(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Ticket).order_by(Ticket.id.desc())
    if user.role == "employee":
        query = query.where(Ticket.created_by == user.id)
    return db.scalars(query).all()
