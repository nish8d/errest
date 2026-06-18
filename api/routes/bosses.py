import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Boss
from models.schemas import BossCreate, BossResponse, PaginatedResponse

router = APIRouter(prefix="/bosses", tags=["bosses"])


@router.get("", response_model=PaginatedResponse[BossResponse])
def list_bosses(
    name: Optional[str] = None,
    region: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Boss)
    if name:
        query = query.filter(Boss.name.ilike(f"%{name}%"))
    if region:
        query = query.filter(Boss.region == region)
    total = query.count()
    items = query.order_by(Boss.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{boss_id}", response_model=BossResponse)
def get_boss(boss_id: str, db: Session = Depends(get_db)):
    boss = db.query(Boss).filter(Boss.id == boss_id).first()
    if not boss:
        raise HTTPException(status_code=404, detail=f"Boss with id '{boss_id}' not found")
    return boss


@router.post("", response_model=BossResponse, status_code=201)
def create_boss(data: BossCreate, db: Session = Depends(get_db)):
    boss = Boss(id=str(uuid.uuid4()), **data.model_dump())
    db.add(boss)
    db.commit()
    db.refresh(boss)
    return boss


@router.put("/{boss_id}", response_model=BossResponse)
def update_boss(boss_id: str, data: BossCreate, db: Session = Depends(get_db)):
    boss = db.query(Boss).filter(Boss.id == boss_id).first()
    if not boss:
        raise HTTPException(status_code=404, detail=f"Boss with id '{boss_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(boss, key, value)
    db.commit()
    db.refresh(boss)
    return boss


@router.delete("/{boss_id}", status_code=204)
def delete_boss(boss_id: str, db: Session = Depends(get_db)):
    boss = db.query(Boss).filter(Boss.id == boss_id).first()
    if not boss:
        raise HTTPException(status_code=404, detail=f"Boss with id '{boss_id}' not found")
    db.delete(boss)
    db.commit()
