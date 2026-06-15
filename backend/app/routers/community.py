from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Community, Building, House
from app.schemas.schemas import CommunityOut, CommunityCreate, BuildingOut, BuildingCreate, HouseOut, HouseCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[CommunityOut])
def list_communities(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(Community).all()

@router.post("", response_model=CommunityOut)
def create_community(data: CommunityCreate, db: Session = Depends(get_db), _: Community = require_role("admin", "manager")):
    c = Community(**data.dict()); db.add(c); db.commit(); db.refresh(c); return c

@router.get("/{cid}", response_model=CommunityOut)
def get_community(cid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(Community).filter(Community.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="小区不存在")
    return c

@router.get("/{cid}/buildings", response_model=List[BuildingOut])
def list_buildings(cid: int, db: Session = Depends(get_db)):
    return db.query(Building).filter(Building.community_id == cid).all()

@router.post("/{cid}/buildings", response_model=BuildingOut)
def create_building(cid: int, data: BuildingCreate, db: Session = Depends(get_db), _: Building = require_role("admin", "manager")):
    b = Building(community_id=cid, **data.dict()); db.add(b); db.commit(); db.refresh(b); return b

@router.get("/{cid}/houses", response_model=List[HouseOut])
def list_houses(cid: int, unit_no: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(House).filter(House.community_id == cid)
    if unit_no: q = q.filter(House.unit_no == unit_no)
    return q.all()
