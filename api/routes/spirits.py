import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Spirit
from models.schemas import SpiritCreate, SpiritResponse, PaginatedResponse

router = APIRouter(prefix="/spirits", tags=["spirits"])


@router.get("", response_model=PaginatedResponse[SpiritResponse])
def list_spirits(
    name: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Spirit)
    if name:
        query = query.filter(Spirit.name.ilike(f"%{name}%"))
    total = query.count()
    items = query.order_by(Spirit.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{spirit_id}", response_model=SpiritResponse)
def get_spirit(spirit_id: str, db: Session = Depends(get_db)):
    spirit = db.query(Spirit).filter(Spirit.id == spirit_id).first()
    if not spirit:
        raise HTTPException(status_code=404, detail=f"Spirit with id '{spirit_id}' not found")
    return spirit


@router.post("", response_model=SpiritResponse, status_code=201)
def create_spirit(data: SpiritCreate, db: Session = Depends(get_db)):
    spirit = Spirit(id=str(uuid.uuid4()), **data.model_dump())
    db.add(spirit)
    db.commit()
    db.refresh(spirit)
    return spirit


@router.put("/{spirit_id}", response_model=SpiritResponse)
def update_spirit(spirit_id: str, data: SpiritCreate, db: Session = Depends(get_db)):
    spirit = db.query(Spirit).filter(Spirit.id == spirit_id).first()
    if not spirit:
        raise HTTPException(status_code=404, detail=f"Spirit with id '{spirit_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(spirit, key, value)
    db.commit()
    db.refresh(spirit)
    return spirit


@router.delete("/{spirit_id}", status_code=204)
def delete_spirit(spirit_id: str, db: Session = Depends(get_db)):
    spirit = db.query(Spirit).filter(Spirit.id == spirit_id).first()
    if not spirit:
        raise HTTPException(status_code=404, detail=f"Spirit with id '{spirit_id}' not found")
    db.delete(spirit)
    db.commit()
