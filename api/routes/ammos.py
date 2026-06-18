import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Ammo
from models.schemas import AmmoCreate, AmmoResponse, PaginatedResponse

router = APIRouter(prefix="/ammos", tags=["ammos"])


@router.get("", response_model=PaginatedResponse[AmmoResponse])
def list_ammos(
    name: Optional[str] = None,
    type_: Optional[str] = Query(None, alias="type"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Ammo)
    if name:
        query = query.filter(Ammo.name.ilike(f"%{name}%"))
    if type_:
        query = query.filter(Ammo.type == type_)
    total = query.count()
    items = query.order_by(Ammo.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{ammo_id}", response_model=AmmoResponse)
def get_ammo(ammo_id: str, db: Session = Depends(get_db)):
    ammo = db.query(Ammo).filter(Ammo.id == ammo_id).first()
    if not ammo:
        raise HTTPException(status_code=404, detail=f"Ammo with id '{ammo_id}' not found")
    return ammo


@router.post("", response_model=AmmoResponse, status_code=201)
def create_ammo(data: AmmoCreate, db: Session = Depends(get_db)):
    ammo = Ammo(id=str(uuid.uuid4()), **data.model_dump())
    db.add(ammo)
    db.commit()
    db.refresh(ammo)
    return ammo


@router.put("/{ammo_id}", response_model=AmmoResponse)
def update_ammo(ammo_id: str, data: AmmoCreate, db: Session = Depends(get_db)):
    ammo = db.query(Ammo).filter(Ammo.id == ammo_id).first()
    if not ammo:
        raise HTTPException(status_code=404, detail=f"Ammo with id '{ammo_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ammo, key, value)
    db.commit()
    db.refresh(ammo)
    return ammo


@router.delete("/{ammo_id}", status_code=204)
def delete_ammo(ammo_id: str, db: Session = Depends(get_db)):
    ammo = db.query(Ammo).filter(Ammo.id == ammo_id).first()
    if not ammo:
        raise HTTPException(status_code=404, detail=f"Ammo with id '{ammo_id}' not found")
    db.delete(ammo)
    db.commit()
