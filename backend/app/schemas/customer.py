"""NEXORA — Customer Schemas"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CustomerCreate(BaseModel):
    whatsapp_number: str
    name: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = []


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    is_blocked: Optional[bool] = None


class CustomerResponse(BaseModel):
    id: int
    business_id: int
    whatsapp_number: str
    name: Optional[str]
    email: Optional[str]
    notes: Optional[str]
    tags: Optional[List[str]]
    total_spent: int
    visit_count: int
    is_blocked: bool
    last_contact: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True
