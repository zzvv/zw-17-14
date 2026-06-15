from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Visitor
from app.schemas.schemas import VisitorOut, VisitorCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[VisitorOut])
def list_visitors(status: Optional[str] = None, community_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(Visitor).order_by(Visitor.visit_date.desc())
    if status: q = q.filter(Visitor.status == status)
    if community_id: q = q.filter(Visitor.community_id == community_id)
    return q.all()

@router.post("", response_model=VisitorOut)
def create_visitor(data: VisitorCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    v = Visitor(**data.dict()); db.add(v); db.commit(); db.refresh(v); return v

@router.post("/{vid}/approve")
def approve_visitor(vid: int, db: Session = Depends(get_db), _: Visitor = require_role("admin", "manager", "staff")):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    v.status = "approved"; db.commit(); return {"message": "已批准"}

@router.post("/{vid}/checkin")
def checkin_visitor(vid: int, db: Session = Depends(get_db)):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    v.status = "checked_in"; v.checked_in_at = datetime.now(); db.commit(); return {"message": "已签到"}

@router.post("/{vid}/checkout")
def checkout_visitor(vid: int, db: Session = Depends(get_db)):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    v.status = "checked_out"; v.checked_out_at = datetime.now(); db.commit(); return {"message": "已签离"}
