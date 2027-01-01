"""Departments, support teams and ticket categories, managed by the admin."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.users import require_admin
from app.core.database import get_db
from app.core.security import current_user
from app.models import Category, Department, SupportTeam, User

router = APIRouter(prefix="/lookups", tags=["lookups"])
MODELS = {"departments": Department, "teams": SupportTeam, "categories": Category}
Kind = Literal["departments", "teams", "categories"]


class ItemIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)


class ItemOut(ItemIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@router.get("/{kind}", response_model=list[ItemOut])
def list_items(kind: Kind, user: User = Depends(current_user), db: Session = Depends(get_db)):
    model = MODELS[kind]
    return db.scalars(select(model).where(model.is_active).order_by(model.name)).all()


@router.post("/{kind}", response_model=ItemOut, status_code=201)
def add_item(kind: Kind, data: ItemIn,
             admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    model, name = MODELS[kind], data.name.strip()
    item = db.scalar(select(model).where(func.lower(model.name) == name.lower()))
    if item and item.is_active:
        raise HTTPException(409, "That name already exists")
    if not item:
        item = model(name=name)
        db.add(item)
    item.is_active = True
    db.commit()
    return item


@router.delete("/{kind}/{item_id}", status_code=204)
def remove_item(kind: Kind, item_id: int,
                admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    item = db.get(MODELS[kind], item_id)
    if not item:
        raise HTTPException(404, "Not found")
    item.is_active = False  # kept, so old tickets still show the name
    db.commit()
