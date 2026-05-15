"""
NEXORA — Service Routes
Business services/products management.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.service import Service
from app.models.user import User
from app.schemas.service import ServiceCreate, ServiceResponse, ServiceUpdate
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/services", tags=["Hizmet/Ürün Yönetimi"])


@router.get("/", response_model=List[ServiceResponse], summary="Hizmetleri listele")
def list_services(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Service).filter(
        Service.business_id == current_user.business_id
    ).order_by(Service.sort_order, Service.name).all()


@router.get("/active", response_model=List[ServiceResponse], summary="Aktif hizmetleri listele")
def list_active_services(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Service).filter(
        Service.business_id == current_user.business_id,
        Service.is_active == True
    ).order_by(Service.sort_order, Service.name).all()


@router.get("/{service_id}", response_model=ServiceResponse, summary="Hizmet detayı")
def get_service(service_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = db.query(Service).filter(
        Service.id == service_id,
        Service.business_id == current_user.business_id
    ).first()
    if not service:
        raise HTTPException(status_code=404, detail="Hizmet bulunamadı")
    return service


@router.post("/", response_model=ServiceResponse, summary="Yeni hizmet ekle")
def create_service(data: ServiceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = Service(
        business_id=current_user.business_id,
        **data.model_dump()
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.put("/{service_id}", response_model=ServiceResponse, summary="Hizmet güncelle")
def update_service(service_id: int, data: ServiceUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = db.query(Service).filter(
        Service.id == service_id,
        Service.business_id == current_user.business_id
    ).first()
    if not service:
        raise HTTPException(status_code=404, detail="Hizmet bulunamadı")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(service, key, value)

    db.commit()
    db.refresh(service)
    return service


@router.delete("/{service_id}", summary="Hizmet sil")
def delete_service(service_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    service = db.query(Service).filter(
        Service.id == service_id,
        Service.business_id == current_user.business_id
    ).first()
    if not service:
        raise HTTPException(status_code=404, detail="Hizmet bulunamadı")
    db.delete(service)
    db.commit()
    return {"message": "Hizmet silindi", "id": service_id}
