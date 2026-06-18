import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Weapon
from models.schemas import WeaponCreate, WeaponResponse, PaginatedResponse

router = APIRouter(prefix="/weapons", tags=["weapons"])


@router.get("", response_model=PaginatedResponse[WeaponResponse])
def list_weapons(
    name: Optional[str] = None,
    category: Optional[str] = None,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Weapon)
    if name:
        query = query.filter(Weapon.name.ilike(f"%{name}%"))
    if category:
        query = query.filter(Weapon.category == category)
    if min_weight is not None:
        query = query.filter(Weapon.weight >= min_weight)
    if max_weight is not None:
        query = query.filter(Weapon.weight <= max_weight)
    total = query.count()
    items = query.order_by(Weapon.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{weapon_id}", response_model=WeaponResponse)
def get_weapon(weapon_id: str, db: Session = Depends(get_db)):
    weapon = db.query(Weapon).filter(Weapon.id == weapon_id).first()
    if not weapon:
        raise HTTPException(status_code=404, detail=f"Weapon with id '{weapon_id}' not found")
    return weapon


@router.post("", response_model=WeaponResponse, status_code=201)
def create_weapon(data: WeaponCreate, db: Session = Depends(get_db)):
    weapon = Weapon(id=str(uuid.uuid4()), **data.model_dump())
    db.add(weapon)
    db.commit()
    db.refresh(weapon)
    return weapon


@router.put("/{weapon_id}", response_model=WeaponResponse)
def update_weapon(weapon_id: str, data: WeaponCreate, db: Session = Depends(get_db)):
    weapon = db.query(Weapon).filter(Weapon.id == weapon_id).first()
    if not weapon:
        raise HTTPException(status_code=404, detail=f"Weapon with id '{weapon_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(weapon, key, value)
    db.commit()
    db.refresh(weapon)
    return weapon


@router.delete("/{weapon_id}", status_code=204)
def delete_weapon(weapon_id: str, db: Session = Depends(get_db)):
    weapon = db.query(Weapon).filter(Weapon.id == weapon_id).first()
    if not weapon:
        raise HTTPException(status_code=404, detail=f"Weapon with id '{weapon_id}' not found")
    db.delete(weapon)
    db.commit()
