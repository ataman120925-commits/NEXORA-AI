"""
NEXORA — Analytics Routes
Dashboard statistics and AI-powered analytics.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta, timezone
from app.database import get_db
from app.models.user import User
from app.models.customer import Customer
from app.models.reservation import Reservation
from app.models.order import Order
from app.models.conversation import Conversation
from app.models.notification import Notification
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Analiz & İstatistik"])


@router.get("/dashboard", summary="Dashboard istatistikleri")
def get_dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get overview stats for the dashboard."""
    bid = current_user.business_id
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # Counts
    total_customers = db.query(func.count(Customer.id)).filter(Customer.business_id == bid).scalar() or 0
    total_reservations = db.query(func.count(Reservation.id)).filter(Reservation.business_id == bid).scalar() or 0
    total_orders = db.query(func.count(Order.id)).filter(Order.business_id == bid).scalar() or 0
    total_conversations = db.query(func.count(Conversation.id)).filter(Conversation.business_id == bid).scalar() or 0

    # Today
    today_reservations = db.query(func.count(Reservation.id)).filter(
        Reservation.business_id == bid,
        Reservation.reservation_date >= today_start
    ).scalar() or 0

    today_orders = db.query(func.count(Order.id)).filter(
        Order.business_id == bid,
        Order.created_at >= today_start
    ).scalar() or 0

    # Revenue
    total_revenue = db.query(func.sum(Order.total)).filter(
        Order.business_id == bid,
        Order.status != "cancelled"
    ).scalar() or 0

    monthly_revenue = db.query(func.sum(Order.total)).filter(
        Order.business_id == bid,
        Order.status != "cancelled",
        Order.created_at >= month_ago
    ).scalar() or 0

    weekly_revenue = db.query(func.sum(Order.total)).filter(
        Order.business_id == bid,
        Order.status != "cancelled",
        Order.created_at >= week_ago
    ).scalar() or 0

    # Pending items
    pending_reservations = db.query(func.count(Reservation.id)).filter(
        Reservation.business_id == bid,
        Reservation.status == "pending"
    ).scalar() or 0

    pending_orders = db.query(func.count(Order.id)).filter(
        Order.business_id == bid,
        Order.status == "pending"
    ).scalar() or 0

    # Recent activity (last 7 days daily breakdown)
    daily_revenue = []
    for i in range(7):
        day = now - timedelta(days=6-i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        rev = db.query(func.sum(Order.total)).filter(
            Order.business_id == bid,
            Order.status != "cancelled",
            Order.created_at >= day_start,
            Order.created_at < day_end
        ).scalar() or 0
        daily_revenue.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "day": day_start.strftime("%a"),
            "revenue": round(float(rev), 2)
        })

    return {
        "overview": {
            "total_customers": total_customers,
            "total_reservations": total_reservations,
            "total_orders": total_orders,
            "total_conversations": total_conversations,
            "total_revenue": round(float(total_revenue), 2),
            "monthly_revenue": round(float(monthly_revenue), 2),
            "weekly_revenue": round(float(weekly_revenue), 2),
        },
        "today": {
            "reservations": today_reservations,
            "orders": today_orders,
        },
        "pending": {
            "reservations": pending_reservations,
            "orders": pending_orders,
        },
        "daily_revenue": daily_revenue,
    }


@router.get("/customers/top", summary="En iyi müşteriler")
def get_top_customers(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customers = db.query(Customer).filter(
        Customer.business_id == current_user.business_id
    ).order_by(Customer.total_spent.desc()).limit(limit).all()

    return [{
        "id": c.id,
        "name": c.name or c.whatsapp_number,
        "phone": c.whatsapp_number,
        "total_spent": c.total_spent / 100,  # cents to TRY
        "visit_count": c.visit_count,
        "tags": c.tags or [],
    } for c in customers]


@router.get("/reservations/stats", summary="Rezervasyon istatistikleri")
def get_reservation_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    bid = current_user.business_id

    by_status = db.query(
        Reservation.status, func.count(Reservation.id)
    ).filter(Reservation.business_id == bid).group_by(Reservation.status).all()

    return {
        "by_status": {status: count for status, count in by_status},
    }
