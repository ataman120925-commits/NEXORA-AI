from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.campaign import Campaign
from app.models.user import User
from app.middleware.auth import get_current_user
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class CampaignBase(BaseModel):
    name: str
    content: str
    target_tags: List[str] = []
    scheduled_at: datetime = None

class CampaignCreate(CampaignBase):
    pass

class CampaignResponse(CampaignBase):
    id: int
    business_id: int
    status: str
    sent_count: int
    failed_count: int
    created_at: datetime

    class Config:
        from_attributes = True

@router.get("/", response_model=List[CampaignResponse])
def get_campaigns(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Campaign).filter(Campaign.business_id == current_user.business_id).all()

@router.post("/", response_model=CampaignResponse)
def create_campaign(campaign: CampaignCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_campaign = Campaign(**campaign.dict(), business_id=current_user.business_id)
    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)
    return db_campaign

@router.post("/{campaign_id}/send")
def send_campaign(campaign_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.business_id == current_user.business_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Kampanya bulunamadı")
    
    # Logic to trigger bulk sending (mocked for now)
    campaign.status = "sending"
    db.commit()
    
    # In a real app, this would trigger a background task
    return {"message": "Kampanya gönderimi başlatıldı"}
