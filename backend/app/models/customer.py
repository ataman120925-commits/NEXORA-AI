"""
NEXORA — Customer Model
WhatsApp customer profiles.
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    whatsapp_number = Column(String(20), nullable=False, index=True)
    name = Column(String(200), nullable=True)
    email = Column(String(200), nullable=True)
    notes = Column(Text, nullable=True)
    tags = Column(JSON, default=list)  # ["VIP", "regular", etc.]
    total_spent = Column(Integer, default=0)  # in cents
    visit_count = Column(Integer, default=0)
    is_blocked = Column(Boolean, default=False)
    last_contact = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    business = relationship("Business", back_populates="customers")
    reservations = relationship("Reservation", back_populates="customer", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="customer", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="customer", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="customer", cascade="all, delete-orphan")
