from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)


class Register(Login):
    name: str = Field(min_length=2, max_length=100)
    role: Literal["employee", "engineer"] = "employee"
    staff_code: str = ""


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10, max_length=5000)


class TicketNew(TicketCreate):
    category_id: int | None = None


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class CommentOut(CommentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    author_name: str


class StatusUpdate(BaseModel):
    status: str


class TicketOut(TicketCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime
    comments: list[CommentOut] = []
    priority: str
    category: str | None
    assignee_id: int | None
    assignee_name: str | None


class SuggestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    category: str
    priority: str
    team: str
    steps: str
    source: str


class AssignmentUpdate(BaseModel):
    engineer_id: int | None = None
    priority: Literal["Low", "Medium", "High", "Critical"]


class EngineerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
