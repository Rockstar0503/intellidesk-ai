from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.models import Department, SupportTeam, TicketAssignment, User, UserProfile

router = APIRouter(prefix="/users", tags=["admin"])


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    department_id: int | None
    team_id: int | None


class RoleUpdate(BaseModel):
    role: Literal["employee", "engineer", "team_lead"]


def require_admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Only admins can do this")
    return user


@router.get("", response_model=list[UserOut])
def list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.name)).all()


@router.patch("/{user_id}/role", response_model=UserOut)
def change_role(user_id: int, data: RoleUpdate,
                admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    if user.role == "admin":
        raise HTTPException(409, "An admin's role cannot be changed here")
    user.role = data.role
    if data.role == "employee":  # their tickets need a new engineer
        db.execute(update(TicketAssignment)
                   .where(TicketAssignment.engineer_id == user.id)
                   .values(engineer_id=None))
    db.commit()
    return user


class Membership(BaseModel):
    department_id: int | None = None
    team_id: int | None = None


@router.patch("/{user_id}/membership", response_model=UserOut)
def change_membership(user_id: int, data: Membership,
                      admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    for model, item_id in ((Department, data.department_id), (SupportTeam, data.team_id)):
        if item_id is not None and not db.get(model, item_id):
            raise HTTPException(422, "Choose a valid department and team")
    if not user.profile:
        user.profile = UserProfile()
    user.profile.department_id = data.department_id
    user.profile.team_id = data.team_id
    db.commit()
    return user
