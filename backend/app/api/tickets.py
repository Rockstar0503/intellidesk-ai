from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Comment, Ticket, User
from app.schemas import CommentCreate, StatusUpdate, TicketCreate, TicketOut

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


STAFF_MOVES = {("New", "In Progress"), ("In Progress", "Resolved")}
OWNER_MOVES = {("Resolved", "Closed"), ("Resolved", "In Progress")}


def visible_ticket(ticket_id: int, user: User, db: Session) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if not ticket or (user.role == "employee" and ticket.created_by != user.id):
        raise HTTPException(404, "Ticket not found")
    return ticket


@router.patch("/{ticket_id}/status", response_model=TicketOut)
def change_status(ticket_id: int, data: StatusUpdate,
                  user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = visible_ticket(ticket_id, user, db)
    move = (ticket.status, data.status)
    allowed = (user.role == "engineer" and move in STAFF_MOVES) or (
        ticket.created_by == user.id and move in OWNER_MOVES)
    if not allowed:
        raise HTTPException(403, "You cannot make this status change")
    ticket.status = data.status
    db.commit()
    return ticket


@router.post("/{ticket_id}/comments", response_model=TicketOut, status_code=201)
def add_comment(ticket_id: int, data: CommentCreate,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = visible_ticket(ticket_id, user, db)
    if ticket.status == "Closed":
        raise HTTPException(409, "This ticket is closed")
    ticket.comments.append(Comment(text=data.text, user_id=user.id))
    db.commit()
    return ticket
