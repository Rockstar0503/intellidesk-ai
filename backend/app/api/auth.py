import os
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import security
from app.core.database import get_db
from app.models import User
from app.schemas import Login, Register

router = APIRouter(prefix="/auth", tags=["auth"])


def find_user(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email.lower()))


@router.post("/register", status_code=201)
def register(data: Register, db: Session = Depends(get_db)):
    if data.role == "engineer":
        code = os.getenv("ENGINEER_CODE", "")
        # No code configured means nobody can sign up as an engineer
        if not code or not secrets.compare_digest(data.staff_code.encode(), code.encode()):
            raise HTTPException(403, "Wrong staff code")
    if find_user(db, data.email):
        raise HTTPException(409, "Email is already registered")
    user = User(name=data.name, email=data.email.lower(),
                password_hash=security.hash_password(data.password),
                role=data.role)
    db.add(user)
    db.commit()
    return {"message": "Account created"}


@router.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = find_user(db, data.email)
    if not user or not security.verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"token": security.create_token(user.id, security.session_version(db, user.id)), "name": user.name, "role": user.role}
