import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import NPC
from models.schemas import NPCCreate, NPCResponse, PaginatedResponse

router = APIRouter(prefix="/npcs", tags=["npcs"])


@router.get("", response_model=PaginatedResponse[NPCResponse])
def list_npcs(
    name: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(NPC)
    if name:
        query = query.filter(NPC.name.ilike(f"%{name}%"))
    total = query.count()
    items = query.order_by(NPC.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{npc_id}", response_model=NPCResponse)
def get_npc(npc_id: str, db: Session = Depends(get_db)):
    npc = db.query(NPC).filter(NPC.id == npc_id).first()
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with id '{npc_id}' not found")
    return npc


@router.post("", response_model=NPCResponse, status_code=201)
def create_npc(data: NPCCreate, db: Session = Depends(get_db)):
    npc = NPC(id=str(uuid.uuid4()), **data.model_dump())
    db.add(npc)
    db.commit()
    db.refresh(npc)
    return npc


@router.put("/{npc_id}", response_model=NPCResponse)
def update_npc(npc_id: str, data: NPCCreate, db: Session = Depends(get_db)):
    npc = db.query(NPC).filter(NPC.id == npc_id).first()
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with id '{npc_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(npc, key, value)
    db.commit()
    db.refresh(npc)
    return npc


@router.delete("/{npc_id}", status_code=204)
def delete_npc(npc_id: str, db: Session = Depends(get_db)):
    npc = db.query(NPC).filter(NPC.id == npc_id).first()
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with id '{npc_id}' not found")
    db.delete(npc)
    db.commit()
