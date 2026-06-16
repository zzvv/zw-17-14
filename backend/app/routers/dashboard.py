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

    total_completed_repairs = db.query(RepairOrder).filter(RepairOrder.status.in_(["completed", "closed"])).count()
    total_rated_repairs = db.query(RepairOrder).filter(RepairOrder.rating != None).count()
    avg_rating = db.query(func.coalesce(func.avg(RepairOrder.rating), 0)).filter(RepairOrder.rating != None).scalar()

    rating_stats = []
    for i in range(5, 0, -1):
        count = db.query(RepairOrder).filter(RepairOrder.rating == i).count()
        rating_stats.append({"rating": i, "count": count})

    monthly_revenue = []
    for i in range(5, -1, -1):
        month_start = (datetime.now().replace(day=1) - timedelta(days=i*30)).replace(day=1)
        month_end = month_start + timedelta(days=32)
        revenue = db.query(func.coalesce(func.sum(Bill.paid_amount), 0)).filter(
            Bill.paid_at >= month_start, Bill.paid_at < month_end
        ).scalar()
        monthly_revenue.append({"month": month_start.strftime("%Y-%m"), "revenue": float(revenue or 0)})

    monthly_repairs = []
    for i in range(5, -1, -1):
        month_start = (datetime.now().replace(day=1) - timedelta(days=i*30)).replace(day=1)
        month_end = month_start + timedelta(days=32)
        month_total = db.query(RepairOrder).filter(
            RepairOrder.created_at >= month_start, RepairOrder.created_at < month_end
        ).count()
        month_completed = db.query(RepairOrder).filter(
            RepairOrder.completed_at >= month_start, RepairOrder.completed_at < month_end
        ).count()
        month_avg_rating = db.query(func.coalesce(func.avg(RepairOrder.rating), 0)).filter(
            RepairOrder.rating != None,
            RepairOrder.created_at >= month_start, RepairOrder.created_at < month_end
        ).scalar()
        monthly_repairs.append({
            "month": month_start.strftime("%Y-%m"),
            "total": month_total,
            "completed": month_completed,
            "avg_rating": float(month_avg_rating or 0)
        })

    bill_stats = []
    for status in ["unpaid", "paid", "overdue"]:
        count = db.query(Bill).filter(Bill.status == status).count()
        amount = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee), 0)).filter(Bill.status == status).scalar()
        bill_stats.append({"status": status, "count": count, "amount": float(amount or 0)})

    repair_status_stats = []
    for status in ["pending", "assigned", "processing", "completed", "closed"]:
        count = db.query(RepairOrder).filter(RepairOrder.status == status).count()
        repair_status_stats.append({"status": status, "count": count})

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
            "total_completed_repairs": total_completed_repairs,
            "total_rated_repairs": total_rated_repairs,
            "avg_rating": float(avg_rating or 0),
        },
        "monthly_revenue": monthly_revenue,
        "monthly_repairs": monthly_repairs,
        "bill_stats": bill_stats,
        "repair_status_stats": repair_status_stats,
        "rating_stats": rating_stats,
        "recent_repairs": recent_repairs,
        "announcements": announcements,
    }
