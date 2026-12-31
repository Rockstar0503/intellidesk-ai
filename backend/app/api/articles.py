from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import BASE
from app.api.users import require_admin
from app.core.database import get_db
from app.core.security import current_user
from app.models import Article, User

router = APIRouter(prefix="/articles", tags=["knowledge base"])


class ArticleIn(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    content: str = Field(min_length=10, max_length=5000)


class ArticleOut(ArticleIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


def all_articles(db: Session):
    """Returns every article. An empty table is first filled from the knowledge folder."""
    query = select(Article).order_by(Article.title)
    if not db.scalars(query).first():
        for path in (BASE / "knowledge").glob("*.md"):
            title, _, content = path.read_text(encoding="utf-8").partition("\n")
            db.add(Article(title=title.lstrip("# ").strip(), content=content.strip()))
        db.commit()
    return db.scalars(query).all()


@router.get("", response_model=list[ArticleOut])
def list_articles(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return all_articles(db)


@router.post("", response_model=ArticleOut, status_code=201)
def create(data: ArticleIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    article = Article(**data.model_dump())
    db.add(article)
    db.commit()
    return article


def find(article_id: int, db: Session) -> Article:
    article = db.get(Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    return article


@router.put("/{article_id}", response_model=ArticleOut)
def edit(article_id: int, data: ArticleIn,
         admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    article = find(article_id, db)
    article.title, article.content = data.title, data.content
    db.commit()
    return article


@router.delete("/{article_id}", status_code=204)
def delete(article_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    db.delete(find(article_id, db))
    db.commit()
