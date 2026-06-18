import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Creature
from models.schemas import CreatureCreate, CreatureResponse, PaginatedResponse

router = APIRouter(prefix="/creatures", tags=["creatures"])


@router.get("", response_model=PaginatedResponse[CreatureResponse])
def list_creatures(
    name: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Creature)
    if name:
        query = query.filter(Creature.name.ilike(f"%{name}%"))
    total = query.count()
    items = query.order_by(Creature.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{creature_id}", response_model=CreatureResponse)
def get_creature(creature_id: str, db: Session = Depends(get_db)):
    creature = db.query(Creature).filter(Creature.id == creature_id).first()
    if not creature:
        raise HTTPException(status_code=404, detail=f"Creature with id '{creature_id}' not found")
    return creature


@router.post("", response_model=CreatureResponse, status_code=201)
def create_creature(data: CreatureCreate, db: Session = Depends(get_db)):
    creature = Creature(id=str(uuid.uuid4()), **data.model_dump())
    db.add(creature)
    db.commit()
    db.refresh(creature)
    return creature


@router.put("/{creature_id}", response_model=CreatureResponse)
def update_creature(creature_id: str, data: CreatureCreate, db: Session = Depends(get_db)):
    creature = db.query(Creature).filter(Creature.id == creature_id).first()
    if not creature:
        raise HTTPException(status_code=404, detail=f"Creature with id '{creature_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(creature, key, value)
    db.commit()
    db.refresh(creature)
    return creature


@router.delete("/{creature_id}", status_code=204)
def delete_creature(creature_id: str, db: Session = Depends(get_db)):
    creature = db.query(Creature).filter(Creature.id == creature_id).first()
    if not creature:
        raise HTTPException(status_code=404, detail=f"Creature with id '{creature_id}' not found")
    db.delete(creature)
    db.commit()
