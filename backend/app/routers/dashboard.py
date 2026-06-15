from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import func
from app.core.database import get_db
from app.models.models import Community, House, Bill, RepairOrder, Visitor, Announcement
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_communities = db.query(Community).count()
    total_houses = db.query(House).count()
    total_owners = db.query(House).filter(House.owner_name != None).count()
    unpaid_bills = db.query(Bill).filter(Bill.status == "unpaid").count()
    total_unpaid = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee - Bill.paid_amount), 0)).filter(Bill.status == "unpaid").scalar()
    pending_repairs = db.query(RepairOrder).filter(RepairOrder.status.in_(["pending", "assigned", "processing"])).count()
    today = datetime.now().replace(hour=0, minute=0, second=0)
    today_visitors = db.query(Visitor).filter(Visitor.visit_date >= today).count()

    # Monthly revenue (last 6 months)
    monthly_revenue = []
    for i in range(5, -1, -1):
        month_start = (datetime.now().replace(day=1) - timedelta(days=i*30)).replace(day=1)
        month_end = month_start + timedelta(days=32)
        revenue = db.query(func.coalesce(func.sum(Bill.paid_amount), 0)).filter(
            Bill.paid_at >= month_start, Bill.paid_at < month_end
        ).scalar()
        monthly_revenue.append({"month": month_start.strftime("%Y-%m"), "revenue": float(revenue or 0)})

    # Bill stats
    bill_stats = []
    for status in ["unpaid", "paid", "overdue"]:
        count = db.query(Bill).filter(Bill.status == status).count()
        amount = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee), 0)).filter(Bill.status == status).scalar()
        bill_stats.append({"status": status, "count": count, "amount": float(amount or 0)})

    recent_repairs = db.query(RepairOrder).order_by(RepairOrder.created_at.desc()).limit(5).all()
    announcements = db.query(Announcement).filter(
        (Announcement.expire_at == None) | (Announcement.expire_at >= datetime.now())
    ).order_by(Announcement.is_top.desc(), Announcement.created_at.desc()).limit(5).all()

    return {
        "stats": {
            "total_communities": total_communities,
            "total_houses": total_houses,
            "total_owners": total_owners,
            "unpaid_bills": unpaid_bills,
            "total_unpaid_amount": float(total_unpaid or 0),
            "pending_repairs": pending_repairs,
            "today_visitors": today_visitors,
        },
        "monthly_revenue": monthly_revenue,
        "bill_stats": bill_stats,
        "recent_repairs": recent_repairs,
        "announcements": announcements,
    }
