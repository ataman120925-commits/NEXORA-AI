"""
NEXORA — Conversation Model
WhatsApp message history and chat tracking.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    messages = Column(JSON, default=list)
    # messages format: [{"role": "customer"|"bot"|"staff", "content": "...", "timestamp": "...", "type": "text"|"audio"|"image"}]
    last_message = Column(Text, nullable=True)
    last_message_at = Column(DateTime, nullable=True)
    is_ai_active = Column(Boolean, default=True)  # AI responds or human takeover
    assigned_staff_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    intent_summary = Column(String(100), nullable=True)  # last detected intent
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    business = relationship("Business", back_populates="conversations")
    customer = relationship("Customer", back_populates="conversations")
