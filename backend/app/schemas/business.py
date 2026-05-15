"""NEXORA — Business Schemas"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class BusinessCreate(BaseModel):
    name: str
    type: str = "general"
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    welcome_message: Optional[str] = "Merhaba! Size nasıl yardımcı olabilirim?"
    settings: Optional[Dict[str, Any]] = {}


class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    welcome_message: Optional[str] = None
    logo_url: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class BusinessResponse(BaseModel):
    id: int
    name: str
    type: str
    phone: Optional[str]
    email: Optional[str]
    address: Optional[str]
    description: Optional[str]
    logo_url: Optional[str]
    welcome_message: Optional[str]
    settings: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
