import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Talisman
from models.schemas import TalismanCreate, TalismanResponse, PaginatedResponse

router = APIRouter(prefix="/talismans", tags=["talismans"])


@router.get("", response_model=PaginatedResponse[TalismanResponse])
def list_talismans(
    name: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Talisman)
    if name:
        query = query.filter(Talisman.name.ilike(f"%{name}%"))
    total = query.count()
    items = query.order_by(Talisman.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{talisman_id}", response_model=TalismanResponse)
def get_talisman(talisman_id: str, db: Session = Depends(get_db)):
    talisman = db.query(Talisman).filter(Talisman.id == talisman_id).first()
    if not talisman:
        raise HTTPException(status_code=404, detail=f"Talisman with id '{talisman_id}' not found")
    return talisman


@router.post("", response_model=TalismanResponse, status_code=201)
def create_talisman(data: TalismanCreate, db: Session = Depends(get_db)):
    talisman = Talisman(id=str(uuid.uuid4()), **data.model_dump())
    db.add(talisman)
    db.commit()
    db.refresh(talisman)
    return talisman


@router.put("/{talisman_id}", response_model=TalismanResponse)
def update_talisman(talisman_id: str, data: TalismanCreate, db: Session = Depends(get_db)):
    talisman = db.query(Talisman).filter(Talisman.id == talisman_id).first()
    if not talisman:
        raise HTTPException(status_code=404, detail=f"Talisman with id '{talisman_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(talisman, key, value)
    db.commit()
    db.refresh(talisman)
    return talisman


@router.delete("/{talisman_id}", status_code=204)
def delete_talisman(talisman_id: str, db: Session = Depends(get_db)):
    talisman = db.query(Talisman).filter(Talisman.id == talisman_id).first()
    if not talisman:
        raise HTTPException(status_code=404, detail=f"Talisman with id '{talisman_id}' not found")
    db.delete(talisman)
    db.commit()
