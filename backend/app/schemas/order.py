"""NEXORA — Order Schemas"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class OrderItemSchema(BaseModel):
    name: str
    quantity: int = 1
    price: float = 0.0
    notes: Optional[str] = None


class OrderCreate(BaseModel):
    customer_id: int
    items: List[OrderItemSchema] = []
    notes: Optional[str] = None
    source: str = "whatsapp"


class OrderUpdate(BaseModel):
    items: Optional[List[OrderItemSchema]] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    business_id: int
    customer_id: int
    items: list
    subtotal: float
    tax: float
    total: float
    currency: str
    status: str
    notes: Optional[str]
    source: str
    created_at: datetime

    class Config:
        from_attributes = True
