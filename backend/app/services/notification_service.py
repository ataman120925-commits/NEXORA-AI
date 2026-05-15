"""
NEXORA — Notification Service
Smart notification management and delivery.
"""
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List, Optional
from app.models.notification import Notification
from app.models.customer import Customer
import httpx
from app.config import settings


class NotificationService:

    @staticmethod
    def create_notification(db: Session, business_id: int, customer_id: int, content: str,
                            notif_type: str = "custom", title: Optional[str] = None,
                            scheduled_at: Optional[datetime] = None) -> Notification:
        """Create a single notification."""
        notification = Notification(
            business_id=business_id,
            customer_id=customer_id,
            type=notif_type,
            title=title,
            content=content,
            scheduled_at=scheduled_at,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def create_bulk_notification(db: Session, business_id: int, content: str,
                                  notif_type: str = "campaign", title: Optional[str] = None,
                                  customer_ids: Optional[List[int]] = None) -> List[Notification]:
        """Create bulk notifications for multiple customers."""
        if customer_ids:
            customers = db.query(Customer).filter(
                Customer.id.in_(customer_ids),
                Customer.business_id == business_id,
                Customer.is_blocked == False
            ).all()
        else:
            # Send to all customers
            customers = db.query(Customer).filter(
                Customer.business_id == business_id,
                Customer.is_blocked == False
            ).all()

        notifications = []
        for customer in customers:
            notif = Notification(
                business_id=business_id,
                customer_id=customer.id,
                type=notif_type,
                title=title,
                content=content,
                is_bulk=True,
            )
            db.add(notif)
            notifications.append(notif)

        db.commit()
        return notifications

    @staticmethod
    async def send_whatsapp_message(phone: str, message: str) -> bool:
        """Send a WhatsApp message via the WhatsApp service."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{settings.WHATSAPP_API_URL}/api/send",
                    json={"phone": phone, "message": message},
                    timeout=10.0
                )
                return response.status_code == 200
        except Exception:
            return False

    @staticmethod
    async def send_notification(db: Session, notification_id: int) -> bool:
        """Send a notification via WhatsApp."""
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        if not notification:
            return False

        customer = db.query(Customer).filter(Customer.id == notification.customer_id).first()
        if not customer:
            return False

        success = await NotificationService.send_whatsapp_message(
            customer.whatsapp_number,
            notification.content
        )

        if success:
            notification.status = "sent"
            notification.sent_at = datetime.now(timezone.utc)
        else:
            notification.status = "failed"

        db.commit()
        return success
