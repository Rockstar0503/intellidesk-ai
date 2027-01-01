import os
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import SessionVersion, User

# Without SECRET_KEY set, a restart logs everyone out.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
bearer = HTTPBearer()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode()[:72], hashed.encode())


def find_session(db: Session, user_id: int):
    return db.scalar(select(SessionVersion).where(SessionVersion.user_id == user_id))


def session_version(db: Session, user_id: int) -> int:
    row = find_session(db, user_id)
    return row.version if row else 0


def end_sessions(db: Session, user_id: int):
    row = find_session(db, user_id)
    if row:
        row.version += 1
    else:
        db.add(SessionVersion(user_id=user_id, version=1))


def create_token(user_id: int, version: int = 0) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode({"sub": str(user_id), "ver": version, "exp": expires}, SECRET_KEY, "HS256")


def current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    try:
        data = jwt.decode(creds.credentials, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(401, "User not found")
    if data.get("ver", 0) != session_version(db, user.id):
        raise HTTPException(401, "You have logged out. Please log in again.")
    return user
