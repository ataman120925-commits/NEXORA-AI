"""
NEXORA — Business Routes
Business CRUD operations.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.business import Business
from app.models.user import User
from app.schemas.business import BusinessCreate, BusinessResponse, BusinessUpdate
from app.middleware.auth_middleware import get_current_user, require_admin

router = APIRouter(prefix="/api/business", tags=["İşletme Yönetimi"])


@router.get("/", response_model=List[BusinessResponse], summary="Tüm işletmeleri listele")
def list_businesses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "super_admin":
        return db.query(Business).all()
    return db.query(Business).filter(Business.id == current_user.business_id).all()


@router.get("/{business_id}", response_model=BusinessResponse, summary="İşletme detayı")
def get_business(business_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="İşletme bulunamadı")
    return business


@router.post("/", response_model=BusinessResponse, summary="Yeni işletme oluştur")
def create_business(data: BusinessCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    business = Business(**data.model_dump())
    db.add(business)
    db.commit()
    db.refresh(business)
    return business


@router.put("/{business_id}", response_model=BusinessResponse, summary="İşletme güncelle")
def update_business(business_id: int, data: BusinessUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="İşletme bulunamadı")
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(business, key, value)
    
    db.commit()
    db.refresh(business)
    return business


@router.delete("/{business_id}", summary="İşletme sil")
def delete_business(business_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="İşletme bulunamadı")
    db.delete(business)
    db.commit()
    return {"message": "İşletme silindi", "id": business_id}
