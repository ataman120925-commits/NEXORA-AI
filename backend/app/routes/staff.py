"""
NEXORA — Staff Routes
Staff/personnel management.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.auth_service import AuthService
from app.middleware.auth_middleware import get_current_user, require_admin

router = APIRouter(prefix="/api/staff", tags=["Personel Yönetimi"])


@router.get("/", response_model=List[UserResponse], summary="Personelleri listele")
def list_staff(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(User).filter(
        User.business_id == current_user.business_id
    ).order_by(User.full_name).all()


@router.get("/{staff_id}", response_model=UserResponse, summary="Personel detayı")
def get_staff(staff_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    staff = db.query(User).filter(
        User.id == staff_id,
        User.business_id == current_user.business_id
    ).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Personel bulunamadı")
    return staff


@router.post("/", response_model=UserResponse, summary="Yeni personel ekle")
def create_staff(data: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    data.business_id = current_user.business_id
    return AuthService.register(db, data)


@router.put("/{staff_id}", response_model=UserResponse, summary="Personel güncelle")
def update_staff(staff_id: int, data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    staff = db.query(User).filter(
        User.id == staff_id,
        User.business_id == current_user.business_id
    ).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Personel bulunamadı")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(staff, key, value)

    db.commit()
    db.refresh(staff)
    return staff


@router.delete("/{staff_id}", summary="Personel sil")
def delete_staff(staff_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    staff = db.query(User).filter(
        User.id == staff_id,
        User.business_id == current_user.business_id
    ).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Personel bulunamadı")
    if staff.id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinizi silemezsiniz")
    db.delete(staff)
    db.commit()
    return {"message": "Personel silindi", "id": staff_id}
