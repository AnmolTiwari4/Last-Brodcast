from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Collection

router = APIRouter(tags=["collections"])


class CollectionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slug: str
    title: str
    description: str


@router.get("/collections", response_model=list[CollectionSummary])
def list_collections(db: Session = Depends(get_db)) -> list[Collection]:
    return list(db.scalars(select(Collection).order_by(Collection.title)))


@router.get("/collections/{slug}", response_model=CollectionSummary)
def get_collection(slug: str, db: Session = Depends(get_db)) -> Collection:
    item = db.scalar(select(Collection).where(Collection.slug == slug))
    if item is None:
        raise HTTPException(status_code=404, detail="Collection not found")
    return item
