import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Incantation
from models.schemas import IncantationCreate, IncantationResponse, PaginatedResponse

router = APIRouter(prefix="/incantations", tags=["incantations"])


@router.get("", response_model=PaginatedResponse[IncantationResponse])
def list_incantations(
    name: Optional[str] = None,
    type_: Optional[str] = Query(None, alias="type"),
    min_cost: Optional[int] = None,
    max_cost: Optional[int] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Incantation)
    if name:
        query = query.filter(Incantation.name.ilike(f"%{name}%"))
    if type_:
        query = query.filter(Incantation.type == type_)
    if min_cost is not None:
        query = query.filter(Incantation.cost >= min_cost)
    if max_cost is not None:
        query = query.filter(Incantation.cost <= max_cost)
    total = query.count()
    items = query.order_by(Incantation.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{incantation_id}", response_model=IncantationResponse)
def get_incantation(incantation_id: str, db: Session = Depends(get_db)):
    incantation = db.query(Incantation).filter(Incantation.id == incantation_id).first()
    if not incantation:
        raise HTTPException(status_code=404, detail=f"Incantation with id '{incantation_id}' not found")
    return incantation


@router.post("", response_model=IncantationResponse, status_code=201)
def create_incantation(data: IncantationCreate, db: Session = Depends(get_db)):
    incantation = Incantation(id=str(uuid.uuid4()), **data.model_dump())
    db.add(incantation)
    db.commit()
    db.refresh(incantation)
    return incantation


@router.put("/{incantation_id}", response_model=IncantationResponse)
def update_incantation(incantation_id: str, data: IncantationCreate, db: Session = Depends(get_db)):
    incantation = db.query(Incantation).filter(Incantation.id == incantation_id).first()
    if not incantation:
        raise HTTPException(status_code=404, detail=f"Incantation with id '{incantation_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(incantation, key, value)
    db.commit()
    db.refresh(incantation)
    return incantation


@router.delete("/{incantation_id}", status_code=204)
def delete_incantation(incantation_id: str, db: Session = Depends(get_db)):
    incantation = db.query(Incantation).filter(Incantation.id == incantation_id).first()
    if not incantation:
        raise HTTPException(status_code=404, detail=f"Incantation with id '{incantation_id}' not found")
    db.delete(incantation)
    db.commit()
