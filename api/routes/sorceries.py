import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Sorcery
from models.schemas import SorceryCreate, SorceryResponse, PaginatedResponse

router = APIRouter(prefix="/sorceries", tags=["sorceries"])


@router.get("", response_model=PaginatedResponse[SorceryResponse])
def list_sorceries(
    name: Optional[str] = None,
    type_: Optional[str] = Query(None, alias="type"),
    min_cost: Optional[int] = None,
    max_cost: Optional[int] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Sorcery)
    if name:
        query = query.filter(Sorcery.name.ilike(f"%{name}%"))
    if type_:
        query = query.filter(Sorcery.type == type_)
    if min_cost is not None:
        query = query.filter(Sorcery.cost >= min_cost)
    if max_cost is not None:
        query = query.filter(Sorcery.cost <= max_cost)
    total = query.count()
    items = query.order_by(Sorcery.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{sorcery_id}", response_model=SorceryResponse)
def get_sorcery(sorcery_id: str, db: Session = Depends(get_db)):
    sorcery = db.query(Sorcery).filter(Sorcery.id == sorcery_id).first()
    if not sorcery:
        raise HTTPException(status_code=404, detail=f"Sorcery with id '{sorcery_id}' not found")
    return sorcery


@router.post("", response_model=SorceryResponse, status_code=201)
def create_sorcery(data: SorceryCreate, db: Session = Depends(get_db)):
    sorcery = Sorcery(id=str(uuid.uuid4()), **data.model_dump())
    db.add(sorcery)
    db.commit()
    db.refresh(sorcery)
    return sorcery


@router.put("/{sorcery_id}", response_model=SorceryResponse)
def update_sorcery(sorcery_id: str, data: SorceryCreate, db: Session = Depends(get_db)):
    sorcery = db.query(Sorcery).filter(Sorcery.id == sorcery_id).first()
    if not sorcery:
        raise HTTPException(status_code=404, detail=f"Sorcery with id '{sorcery_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(sorcery, key, value)
    db.commit()
    db.refresh(sorcery)
    return sorcery


@router.delete("/{sorcery_id}", status_code=204)
def delete_sorcery(sorcery_id: str, db: Session = Depends(get_db)):
    sorcery = db.query(Sorcery).filter(Sorcery.id == sorcery_id).first()
    if not sorcery:
        raise HTTPException(status_code=404, detail=f"Sorcery with id '{sorcery_id}' not found")
    db.delete(sorcery)
    db.commit()
