import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.connection import get_db
from models.orm import Class_
from models.schemas import ClassCreate, ClassResponse, PaginatedResponse

router = APIRouter(prefix="/classes", tags=["classes"])


@router.get("", response_model=PaginatedResponse[ClassResponse])
def list_classes(
    name: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Class_)
    if name:
        query = query.filter(Class_.name.ilike(f"%{name}%"))
    total = query.count()
    items = query.order_by(Class_.id).offset(offset).limit(limit).all()
    return {"data": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{class_id}", response_model=ClassResponse)
def get_class(class_id: str, db: Session = Depends(get_db)):
    cls = db.query(Class_).filter(Class_.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail=f"Class with id '{class_id}' not found")
    return cls


@router.post("", response_model=ClassResponse, status_code=201)
def create_class(data: ClassCreate, db: Session = Depends(get_db)):
    cls = Class_(id=str(uuid.uuid4()), **data.model_dump())
    db.add(cls)
    db.commit()
    db.refresh(cls)
    return cls


@router.put("/{class_id}", response_model=ClassResponse)
def update_class(class_id: str, data: ClassCreate, db: Session = Depends(get_db)):
    cls = db.query(Class_).filter(Class_.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail=f"Class with id '{class_id}' not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(cls, key, value)
    db.commit()
    db.refresh(cls)
    return cls


@router.delete("/{class_id}", status_code=204)
def delete_class(class_id: str, db: Session = Depends(get_db)):
    cls = db.query(Class_).filter(Class_.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail=f"Class with id '{class_id}' not found")
    db.delete(cls)
    db.commit()
