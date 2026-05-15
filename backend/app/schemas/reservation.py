"""NEXORA — Reservation Schemas"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ReservationCreate(BaseModel):
    customer_id: int
    service_id: Optional[int] = None
    staff_id: Optional[int] = None
    reservation_date: datetime
    end_date: Optional[datetime] = None
    notes: Optional[str] = None
    source: str = "whatsapp"


class ReservationUpdate(BaseModel):
    service_id: Optional[int] = None
    staff_id: Optional[int] = None
    reservation_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class ReservationResponse(BaseModel):
    id: int
    business_id: int
    customer_id: int
    service_id: Optional[int]
    staff_id: Optional[int]
    reservation_date: datetime
    end_date: Optional[datetime]
    status: str
    notes: Optional[str]
    source: str
    created_at: datetime

    class Config:
        from_attributes = True
