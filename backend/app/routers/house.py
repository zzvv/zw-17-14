from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import House
from app.schemas.schemas import HouseOut, HouseCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[HouseOut])
def list_houses(community_id: Optional[int] = None, building_id: Optional[int] = None, keyword: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(House)
    if community_id: q = q.filter(House.community_id == community_id)
    if building_id: q = q.filter(House.building_id == building_id)
    if keyword: q = q.filter(House.owner_name.contains(keyword) | House.room_no.contains(keyword))
    return q.all()

@router.post("", response_model=HouseOut)
def create_house(data: HouseCreate, db: Session = Depends(get_db), _: House = require_role("admin", "manager")):
    h = House(**data.dict()); db.add(h); db.commit(); db.refresh(h); return h

@router.put("/{hid}", response_model=HouseOut)
def update_house(hid: int, data: HouseCreate, db: Session = Depends(get_db), _: House = require_role("admin", "manager")):
    h = db.query(House).filter(House.id == hid).first()
    if not h: raise HTTPException(status_code=404, detail="房屋不存在")
    for k, v in data.dict().items(): setattr(h, k, v)
    db.commit(); db.refresh(h); return h
