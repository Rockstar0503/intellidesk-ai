import sys

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import User

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == sys.argv[1].lower()))
    if not user:
        sys.exit("No account with that email")
    user.role = "engineer"
    db.commit()
    print(f"{user.name} is now an engineer")
