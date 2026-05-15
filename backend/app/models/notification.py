"""
NEXORA — Notification Model
Smart notification system for reminders, campaigns, and alerts.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base
import enum


class NotificationType(str, enum.Enum):
    RESERVATION_REMINDER = "reservation_reminder"
    PAYMENT_REMINDER = "payment_reminder"
    CAMPAIGN = "campaign"
    ORDER_UPDATE = "order_update"
    WELCOME = "welcome"
    CUSTOM = "custom"


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    DELIVERED = "delivered"
    READ = "read"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    type = Column(String(30), default=NotificationType.CUSTOM)
    title = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    status = Column(String(20), default=NotificationStatus.PENDING)
    scheduled_at = Column(DateTime, nullable=True)
    sent_at = Column(DateTime, nullable=True)
    is_bulk = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    business = relationship("Business", back_populates="notifications")
    customer = relationship("Customer", back_populates="notifications")
