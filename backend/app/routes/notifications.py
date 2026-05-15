"""
NEXORA — Notification Routes
Notification management and bulk messaging.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.notification import Notification
from app.models.user import User
from app.services.notification_service import NotificationService
from app.middleware.auth_middleware import get_current_user
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/api/notifications", tags=["Bildirim Yönetimi"])


class NotificationCreateRequest(BaseModel):
    customer_id: int
    content: str
    type: str = "custom"
    title: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class BulkNotificationRequest(BaseModel):
    content: str
    type: str = "campaign"
    title: Optional[str] = None
    customer_ids: Optional[List[int]] = None  # None = all customers


@router.get("/", summary="Bildirimleri listele")
def list_notifications(
    status: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Notification).filter(Notification.business_id == current_user.business_id)
    if status:
        query = query.filter(Notification.status == status)
    if type:
        query = query.filter(Notification.type == type)
    return query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/send", summary="Bildirim gönder")
def send_notification(data: NotificationCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notification = NotificationService.create_notification(
        db, current_user.business_id, data.customer_id, data.content,
        data.type, data.title, data.scheduled_at
    )
    return {"message": "Bildirim oluşturuldu", "id": notification.id}


@router.post("/bulk", summary="Toplu bildirim gönder")
def send_bulk_notification(data: BulkNotificationRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notifications = NotificationService.create_bulk_notification(
        db, current_user.business_id, data.content, data.type, data.title, data.customer_ids
    )
    return {"message": f"{len(notifications)} bildirim oluşturuldu", "count": len(notifications)}
