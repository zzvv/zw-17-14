from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import FeeItem, Bill
from app.schemas.schemas import FeeItemOut, FeeItemCreate, BillOut, BillCreate, PaymentCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("/items", response_model=List[FeeItemOut])
def list_fee_items(db: Session = Depends(get_db)):
    return db.query(FeeItem).filter(FeeItem.is_active == True).all()

@router.post("/items", response_model=FeeItemOut)
def create_fee_item(data: FeeItemCreate, db: Session = Depends(get_db), _: FeeItem = require_role("admin", "manager")):
    item = FeeItem(**data.dict()); db.add(item); db.commit(); db.refresh(item); return item

@router.get("/bills", response_model=List[BillOut])
def list_bills(status: Optional[str] = None, house_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(Bill).order_by(Bill.created_at.desc())
    if status: q = q.filter(Bill.status == status)
    if house_id: q = q.filter(Bill.house_id == house_id)
    return q.all()

@router.post("/bills", response_model=BillOut)
def create_bill(data: BillCreate, db: Session = Depends(get_db), _: Bill = require_role("admin", "manager")):
    from datetime import datetime
    bill = Bill(
        bill_no=f"ZD{datetime.now().strftime('%Y%m%d%H%M%S')}",
        **data.dict()
    )
    db.add(bill); db.commit(); db.refresh(bill); return bill

@router.post("/bills/{bill_id}/pay")
def pay_bill(bill_id: int, data: PaymentCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    bill = db.query(Bill).filter(Bill.id == bill_id).first()
    if not bill: raise HTTPException(status_code=404, detail="账单不存在")
    if bill.status == "paid": raise HTTPException(status_code=400, detail="账单已缴清")
    bill.paid_amount += float(data.amount)
    if bill.paid_amount >= bill.amount + bill.late_fee:
        bill.status = "paid"
        bill.paid_at = datetime.now()
    db.commit()
    return {"message": "缴费成功"}
