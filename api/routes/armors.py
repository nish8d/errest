import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Armor
from models.schemas import ArmorCreate, ArmorResponse, PaginatedResponse

router = APIRouter(prefix="/armors", tags=["armors"])


@router.get("", response_model=PaginatedResponse[ArmorResponse])
def list_armors(
    name: Optional[str] = None,
    category: Optional[str] = None,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Armor)
    if name:
        query = query.filter(Armor.name.ilike(f"%{name}%"))
    if category:
        query = query.filter(Armor.category == category)
    if min_weight is not None:
        query = query.filter(Armor.weight >= min_weight)
    if max_weight is not None:
        query = query.filter(Armor.weight <= max_weight)
    total = query.count()
    items = query.order_by(Armor.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{armor_id}", response_model=ArmorResponse)
def get_armor(armor_id: str, db: Session = Depends(get_db)):
    armor = db.query(Armor).filter(Armor.id == armor_id).first()
    if not armor:
        raise HTTPException(status_code=404, detail=f"Armor with id '{armor_id}' not found")
    return armor


@router.post("", response_model=ArmorResponse, status_code=201)
def create_armor(data: ArmorCreate, db: Session = Depends(get_db)):
    armor = Armor(id=str(uuid.uuid4()), **data.model_dump())
    db.add(armor)
    db.commit()
    db.refresh(armor)
    return armor


@router.put("/{armor_id}", response_model=ArmorResponse)
def update_armor(armor_id: str, data: ArmorCreate, db: Session = Depends(get_db)):
    armor = db.query(Armor).filter(Armor.id == armor_id).first()
    if not armor:
        raise HTTPException(status_code=404, detail=f"Armor with id '{armor_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(armor, key, value)
    db.commit()
    db.refresh(armor)
    return armor


@router.delete("/{armor_id}", status_code=204)
def delete_armor(armor_id: str, db: Session = Depends(get_db)):
    armor = db.query(Armor).filter(Armor.id == armor_id).first()
    if not armor:
        raise HTTPException(status_code=404, detail=f"Armor with id '{armor_id}' not found")
    db.delete(armor)
    db.commit()
