import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Shield
from models.schemas import ShieldCreate, ShieldResponse, PaginatedResponse

router = APIRouter(prefix="/shields", tags=["shields"])


@router.get("", response_model=PaginatedResponse[ShieldResponse])
def list_shields(
    name: Optional[str] = None,
    category: Optional[str] = None,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Shield)
    if name:
        query = query.filter(Shield.name.ilike(f"%{name}%"))
    if category:
        query = query.filter(Shield.category == category)
    if min_weight is not None:
        query = query.filter(Shield.weight >= min_weight)
    if max_weight is not None:
        query = query.filter(Shield.weight <= max_weight)
    total = query.count()
    items = query.order_by(Shield.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{shield_id}", response_model=ShieldResponse)
def get_shield(shield_id: str, db: Session = Depends(get_db)):
    shield = db.query(Shield).filter(Shield.id == shield_id).first()
    if not shield:
        raise HTTPException(status_code=404, detail=f"Shield with id '{shield_id}' not found")
    return shield


@router.post("", response_model=ShieldResponse, status_code=201)
def create_shield(data: ShieldCreate, db: Session = Depends(get_db)):
    shield = Shield(id=str(uuid.uuid4()), **data.model_dump())
    db.add(shield)
    db.commit()
    db.refresh(shield)
    return shield


@router.put("/{shield_id}", response_model=ShieldResponse)
def update_shield(shield_id: str, data: ShieldCreate, db: Session = Depends(get_db)):
    shield = db.query(Shield).filter(Shield.id == shield_id).first()
    if not shield:
        raise HTTPException(status_code=404, detail=f"Shield with id '{shield_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(shield, key, value)
    db.commit()
    db.refresh(shield)
    return shield


@router.delete("/{shield_id}", status_code=204)
def delete_shield(shield_id: str, db: Session = Depends(get_db)):
    shield = db.query(Shield).filter(Shield.id == shield_id).first()
    if not shield:
        raise HTTPException(status_code=404, detail=f"Shield with id '{shield_id}' not found")
    db.delete(shield)
    db.commit()
