import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import ai
from app.api.articles import all_articles

from app.core.database import get_db
from app.core.security import current_user
from app.models import Category, TicketCategory, Notification, Comment, Suggestion, Ticket, TicketAssignment, TicketHistory, User
from app.schemas import (TicketNew, AssignmentUpdate, EngineerOut, CommentCreate, StatusUpdate, SuggestionOut,
                         TicketCreate, TicketOut)

logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/tickets", tags=["tickets"])


def record(ticket, user, text: str, db: Session):
    db.add(TicketHistory(ticket_id=ticket.id, user_id=user.id, text=text))
    # Tell the requester and the assigned engineer, but not the person who did it
    for person in {ticket.created_by, ticket.assignee_id} - {user.id, None}:
        db.add(Notification(user_id=person, ticket_id=ticket.id,
                            text=f"Ticket #{ticket.id}: {text} (by {user.name})"[:300]))


@router.post("", response_model=TicketOut, status_code=201)
def create(data: TicketNew, user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = Ticket(**data.model_dump(exclude={"category_id"}), created_by=user.id)
    if data.category_id is not None:
        category = db.get(Category, data.category_id)
        if not category or not category.is_active:
            raise HTTPException(422, "Choose a valid category")
        ticket.category_link = TicketCategory(category_id=category.id)
    db.add(ticket)
    db.flush()  # gives the ticket its id
    record(ticket, user, "Created the ticket", db)
    db.commit()
    return ticket


@router.get("", response_model=list[TicketOut])
def list_tickets(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Ticket).order_by(Ticket.id.desc())
    if user.role == "employee":
        query = query.where(Ticket.created_by == user.id)
    return db.scalars(query).all()


STAFF_MOVES = {("New", "In Progress"), ("In Progress", "Resolved"),
               ("In Progress", "Waiting for User"), ("Waiting for User", "In Progress")}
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
    assignee = ticket.assignment.engineer if ticket.assignment else None
    leads_team = (user.role == "team_lead" and user.team_id is not None
                  and assignee is not None and assignee.team_id == user.team_id)
    allowed = (user.is_staff and move in STAFF_MOVES) or (
        leads_team and move == ("Resolved", "Closed")) or (
        ticket.created_by == user.id and move in OWNER_MOVES)
    if not allowed:
        raise HTTPException(403, "You cannot make this status change")
    record(ticket, user, f"Status: {ticket.status} to {data.status}", db)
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
    record(ticket, user, "Added a comment", db)
    if ticket.status == "Waiting for User" and ticket.created_by == user.id:
        record(ticket, user, "Replied, so work can continue", db)
        ticket.status = "In Progress"
    db.commit()
    return ticket


@router.post("/{ticket_id}/suggestion", response_model=SuggestionOut)
def suggest(ticket_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.is_staff:
        raise HTTPException(403, "Only engineers can see AI suggestions")
    ticket = visible_ticket(ticket_id, user, db)
    saved = db.scalar(select(Suggestion).where(Suggestion.ticket_id == ticket.id))
    if saved:
        return saved  # reuse it, so the free limit is not wasted
    text = f"{ticket.title}\n{ticket.description}"
    source, article = ai.find_article(text, all_articles(db))
    try:
        result = ai.ask_groq(text, article)
        saved = Suggestion(
            ticket_id=ticket.id, source=source, model=ai.MODEL,
            category=str(result["category"])[:30], priority=str(result["priority"])[:20],
            team=str(result["team"])[:30], steps="\n".join(map(str, result["steps"][:5])))
    except Exception as error:
        logger.error("AI suggestion failed: %r", error)
        raise HTTPException(502, "AI suggestion failed. Check the backend terminal.")
    db.add(saved)
    db.commit()
    return saved


def require_engineer(user: User):
    if not user.is_staff:
        raise HTTPException(403, "Only engineers can do this")


@router.get("/engineers", response_model=list[EngineerOut])
def engineers(user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_engineer(user)
    return db.scalars(select(User).where(User.role.in_(("engineer", "team_lead"))).order_by(User.name)).all()


@router.patch("/{ticket_id}/assignment", response_model=TicketOut)
def assign(ticket_id: int, data: AssignmentUpdate,
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_engineer(user)
    ticket = visible_ticket(ticket_id, user, db)
    if ticket.status == "Closed":
        raise HTTPException(409, "This ticket is closed")
    if data.engineer_id is not None:
        chosen = db.get(User, data.engineer_id)
        if not chosen or not chosen.is_staff:
            raise HTTPException(422, "Choose an engineer")
    if not ticket.assignment:
        ticket.assignment = TicketAssignment()
    ticket.assignment.engineer_id = data.engineer_id
    ticket.assignment.priority = data.priority
    who = db.get(User, data.engineer_id).name if data.engineer_id else "nobody"
    record(ticket, user, f"Priority {data.priority}, assigned to {who}", db)
    db.commit()
    db.refresh(ticket)
    return ticket
