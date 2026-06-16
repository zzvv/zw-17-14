from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
import os
import uuid
from app.core.database import get_db
from app.core.config import settings
from app.models.models import RepairOrder, RepairPhoto, RepairStatusHistory, RepairMaterial, RepairLabor
from app.schemas.schemas import (
    RepairOrderOut, RepairOrderCreate, RepairAssign, RepairComplete, RepairRate,
    RepairPhotoOut, RepairPhotoCreate, RepairMaterialOut, RepairMaterialCreate,
    RepairLaborOut, RepairLaborCreate, RepairStatusHistoryOut
)
from app.routers.auth import get_current_user, require_role

router = APIRouter()

UPLOAD_DIR = getattr(settings, 'UPLOAD_DIR', 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

def add_status_history(db: Session, repair_order_id: int, old_status: Optional[str], new_status: str, operator_id: Optional[int] = None, remark: Optional[str] = None):
    history = RepairStatusHistory(
        repair_order_id=repair_order_id,
        old_status=old_status,
        new_status=new_status,
        operator_id=operator_id,
        remark=remark
    )
    db.add(history)

@router.get("", response_model=List[RepairOrderOut])
def list_repairs(status: Optional[str] = None, community_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(RepairOrder).order_by(RepairOrder.created_at.desc())
    if status: q = q.filter(RepairOrder.status == status)
    if community_id: q = q.filter(RepairOrder.community_id == community_id)
    return q.all()

@router.get("/{rid}", response_model=RepairOrderOut)
def get_repair_detail(rid: int, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    return order

@router.post("", response_model=RepairOrderOut)
def create_repair(data: RepairOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = RepairOrder(
        order_no=f"BX{datetime.now().strftime('%Y%m%d%H%M%S')}",
        **data.dict()
    )
    db.add(order)
    db.flush()
    add_status_history(db, order.id, None, "pending", current_user.id if current_user else None, "工单创建")
    db.commit(); db.refresh(order); return order

@router.post("/{rid}/assign")
def assign_repair(rid: int, data: RepairAssign, db: Session = Depends(get_db), _: RepairOrder = require_role("admin", "manager"), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    old_status = order.status
    order.assignee_id = data.assignee_id
    order.estimated_cost = data.estimated_cost or 0
    order.status = "assigned"
    add_status_history(db, rid, old_status, "assigned", current_user.id if current_user else None, "工单已派单")
    db.commit(); return {"message": "派单成功"}

@router.post("/{rid}/start")
def start_repair(rid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    old_status = order.status
    order.status = "processing"
    add_status_history(db, rid, old_status, "processing", current_user.id if current_user else None, "开始处理工单")
    db.commit(); return {"message": "开始处理"}

@router.post("/{rid}/complete")
def complete_repair(rid: int, data: RepairComplete, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    old_status = order.status
    order.status = "completed"
    order.completed_at = datetime.now()
    
    total_material_cost = Decimal("0")
    total_labor_cost = Decimal("0")
    
    if data.materials:
        for mat in data.materials:
            total_price = Decimal(str(mat.quantity)) * mat.unit_price
            db_mat = RepairMaterial(
                repair_order_id=rid,
                material_name=mat.material_name,
                quantity=mat.quantity,
                unit_price=mat.unit_price,
                total_price=total_price,
                remark=mat.remark
            )
            db.add(db_mat)
            total_material_cost += total_price
    
    if data.labors:
        for labor in data.labors:
            total_price = labor.work_hours * labor.hourly_rate
            db_labor = RepairLabor(
                repair_order_id=rid,
                worker_name=labor.worker_name,
                work_type=labor.work_type,
                work_hours=labor.work_hours,
                hourly_rate=labor.hourly_rate,
                total_price=total_price,
                remark=labor.remark
            )
            db.add(db_labor)
            total_labor_cost += total_price
    
    if data.photos:
        for photo in data.photos:
            db_photo = RepairPhoto(
                repair_order_id=rid,
                photo_url=photo.photo_url,
                photo_type=photo.photo_type,
                uploaded_by=current_user.id if current_user else None
            )
            db.add(db_photo)
    
    if data.actual_cost and data.actual_cost > 0:
        order.actual_cost = data.actual_cost
    else:
        order.actual_cost = total_material_cost + total_labor_cost
    
    add_status_history(db, rid, old_status, "completed", current_user.id if current_user else None, "工单处理完成")
    db.commit(); return {"message": "工单已完成"}

@router.post("/{rid}/rate")
def rate_repair(rid: int, data: RepairRate, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    if order.status != "completed" and order.status != "closed":
        raise HTTPException(status_code=400, detail="工单未完成，无法评价")
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(status_code=400, detail="评分必须在1-5之间")
    old_status = order.status
    order.rating = data.rating
    order.feedback = data.feedback
    order.status = "closed"
    add_status_history(db, rid, old_status, "closed", None, f"业主评价：{data.rating}星")
    db.commit(); return {"message": "评价成功"}

@router.post("/{rid}/close")
def close_repair(rid: int, data: RepairComplete, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    old_status = order.status
    order.status = "closed"
    order.rating = data.rating
    order.feedback = data.feedback
    add_status_history(db, rid, old_status, "closed", None, "工单已关闭")
    db.commit(); return {"message": "工单已关闭"}

@router.post("/{rid}/photos", response_model=List[RepairPhotoOut])
def upload_photos(rid: int, files: List[UploadFile] = File(...), db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    
    saved_photos = []
    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            continue
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(file.file.read())
        photo_url = f"/uploads/{filename}"
        photo = RepairPhoto(
            repair_order_id=rid,
            photo_url=photo_url,
            photo_type="scene",
            uploaded_by=current_user.id if current_user else None
        )
        db.add(photo)
        db.flush()
        db.refresh(photo)
        saved_photos.append(photo)
    db.commit()
    return saved_photos

@router.get("/{rid}/photos", response_model=List[RepairPhotoOut])
def list_photos(rid: int, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    return db.query(RepairPhoto).filter(RepairPhoto.repair_order_id == rid).order_by(RepairPhoto.created_at.desc()).all()

@router.get("/{rid}/history", response_model=List[RepairStatusHistoryOut])
def list_status_history(rid: int, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    return db.query(RepairStatusHistory).filter(RepairStatusHistory.repair_order_id == rid).order_by(RepairStatusHistory.created_at.asc()).all()

@router.post("/{rid}/materials", response_model=RepairMaterialOut)
def add_material(rid: int, data: RepairMaterialCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    total_price = Decimal(str(data.quantity)) * data.unit_price
    material = RepairMaterial(
        repair_order_id=rid,
        material_name=data.material_name,
        quantity=data.quantity,
        unit_price=data.unit_price,
        total_price=total_price,
        remark=data.remark
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return material

@router.get("/{rid}/materials", response_model=List[RepairMaterialOut])
def list_materials(rid: int, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    return db.query(RepairMaterial).filter(RepairMaterial.repair_order_id == rid).order_by(RepairMaterial.created_at.asc()).all()

@router.delete("/materials/{mid}")
def delete_material(mid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    material = db.query(RepairMaterial).filter(RepairMaterial.id == mid).first()
    if not material: raise HTTPException(status_code=404, detail="耗材记录不存在")
    db.delete(material)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{rid}/labors", response_model=RepairLaborOut)
def add_labor(rid: int, data: RepairLaborCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    total_price = data.work_hours * data.hourly_rate
    labor = RepairLabor(
        repair_order_id=rid,
        worker_name=data.worker_name,
        work_type=data.work_type,
        work_hours=data.work_hours,
        hourly_rate=data.hourly_rate,
        total_price=total_price,
        remark=data.remark
    )
    db.add(labor)
    db.commit()
    db.refresh(labor)
    return labor

@router.get("/{rid}/labors", response_model=List[RepairLaborOut])
def list_labors(rid: int, db: Session = Depends(get_db)):
    order = db.query(RepairOrder).filter(RepairOrder.id == rid).first()
    if not order: raise HTTPException(status_code=404, detail="工单不存在")
    return db.query(RepairLabor).filter(RepairLabor.repair_order_id == rid).order_by(RepairLabor.created_at.asc()).all()

@router.delete("/labors/{lid}")
def delete_labor(lid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    labor = db.query(RepairLabor).filter(RepairLabor.id == lid).first()
    if not labor: raise HTTPException(status_code=404, detail="人工记录不存在")
    db.delete(labor)
    db.commit()
    return {"message": "删除成功"}
