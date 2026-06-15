from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import RepairOrder
from app.schemas.schemas import RepairOrderOut, RepairOrderCreate, RepairAssign, RepairComplete
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[RepairOrderOut])
def list_repairs(status: Optional[str] = None, community_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(RepairOrder).order_by(RepairOrder.created_at.desc())
    if status: q = q.filter(RepairOrder.status == status)
    if community_id: q = q.filter(RepairOrder.community_id == community_id)
    return q.all()

@router.post("", response_model=RepairOrderOut)
def create_repair(data: RepairOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = RepairOrder(
        order_no=f"BX{datetime.now().strftime('%Y%m%d%H%M%S')}",
        **data.dict()
    )
    db.add(order); db.commit(); db.refresh(order); return order

@router.post("/{rid}/assign")
def assign_repair(rid: int, data: RepairAssign, db: Session = Depends(get_db), _: RepairOrder = require_role("admin", "manager")):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    order.assignee_id = data.assignee_id
    order.estimated_cost = data.estimated_cost or 0
    order.status = "assigned"
    db.commit(); return {"message": "派单成功"}

@router.post("/{rid}/start")
def start_repair(rid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    order.status = "processing"
    db.commit(); return {"message": "开始处理"}

@router.post("/{rid}/complete")
def complete_repair(rid: int, data: RepairComplete, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    order.status = "completed"
    order.actual_cost = data.actual_cost
    order.completed_at = datetime.now()
    db.commit(); return {"message": "工单已完成"}

@router.post("/{rid}/close")
def close_repair(rid: int, data: RepairComplete, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    order.status = "closed"
    order.rating = data.rating
    order.feedback = data.feedback
    db.commit(); return {"message": "工单已关闭"}
