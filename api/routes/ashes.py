import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Ash
from models.schemas import AshCreate, AshResponse, PaginatedResponse

router = APIRouter(prefix="/ashes", tags=["ashes"])


@router.get("", response_model=PaginatedResponse[AshResponse])
def list_ashes(
    name: Optional[str] = None,
    affinity: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Ash)
    if name:
        query = query.filter(Ash.name.ilike(f"%{name}%"))
    if affinity:
        query = query.filter(Ash.affinity == affinity)
    total = query.count()
    items = query.order_by(Ash.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{ash_id}", response_model=AshResponse)
def get_ash(ash_id: str, db: Session = Depends(get_db)):
    ash = db.query(Ash).filter(Ash.id == ash_id).first()
    if not ash:
        raise HTTPException(status_code=404, detail=f"Ash with id '{ash_id}' not found")
    return ash


@router.post("", response_model=AshResponse, status_code=201)
def create_ash(data: AshCreate, db: Session = Depends(get_db)):
    ash = Ash(id=str(uuid.uuid4()), **data.model_dump())
    db.add(ash)
    db.commit()
    db.refresh(ash)
    return ash


@router.put("/{ash_id}", response_model=AshResponse)
def update_ash(ash_id: str, data: AshCreate, db: Session = Depends(get_db)):
    ash = db.query(Ash).filter(Ash.id == ash_id).first()
    if not ash:
        raise HTTPException(status_code=404, detail=f"Ash with id '{ash_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ash, key, value)
    db.commit()
    db.refresh(ash)
    return ash


@router.delete("/{ash_id}", status_code=204)
def delete_ash(ash_id: str, db: Session = Depends(get_db)):
    ash = db.query(Ash).filter(Ash.id == ash_id).first()
    if not ash:
        raise HTTPException(status_code=404, detail=f"Ash with id '{ash_id}' not found")
    db.delete(ash)
    db.commit()
