"""Password reset (email is mocked: the code is printed in the backend log) and logout."""
import hashlib
import logging
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app import mailer
from app.core import security
from app.core.database import get_db
from app.models import PasswordReset, User

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger("uvicorn.error")


class Forgot(BaseModel):
    email: EmailStr


class Reset(BaseModel):
    code: str
    password: str = Field(min_length=8, max_length=64)


def digest(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()  # only the hash is stored


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@router.post("/forgot")
def forgot(data: Forgot, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user:
        raise HTTPException(404, "No account found with this email")
    code = secrets.token_urlsafe(16)
    db.execute(delete(PasswordReset).where(PasswordReset.user_id == user.id))
    db.add(PasswordReset(user_id=user.id, code_hash=digest(code),
                         expires_at=utc_now() + timedelta(minutes=30)))
    db.commit()
    try:
        mailer.send_reset_code(user.email, code)
    except Exception as error:
        logger.error("Email failed: %r", error)
        raise HTTPException(502, "The email could not be sent. Try again later.")
    return {"message": "Reset code sent. Enter it below."}


@router.post("/reset")
def reset(data: Reset, db: Session = Depends(get_db)):
    item = db.scalar(select(PasswordReset).where(PasswordReset.code_hash == digest(data.code.strip())))
    if not item or item.expires_at < utc_now():
        raise HTTPException(400, "The code is wrong or has expired")
    db.get(User, item.user_id).password_hash = security.hash_password(data.password)
    security.end_sessions(db, item.user_id)
    db.delete(item)  # a code works only once
    db.commit()
    return {"message": "Password changed. You can log in now."}


@router.post("/logout", status_code=204)
def logout(user: User = Depends(security.current_user), db: Session = Depends(get_db)):
    security.end_sessions(db, user.id)
    db.commit()
