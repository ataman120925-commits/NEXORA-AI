"""NEXORA — Service Schemas"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ServiceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = 0.0
    currency: str = "TRY"
    duration_minutes: int = 30
    category: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int = 0


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    duration_minutes: Optional[int] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class ServiceResponse(BaseModel):
    id: int
    business_id: int
    name: str
    description: Optional[str]
    price: float
    currency: str
    duration_minutes: int
    category: Optional[str]
    image_url: Optional[str]
    is_active: bool
    sort_order: int
    created_at: datetime

    class Config:
        from_attributes = True
