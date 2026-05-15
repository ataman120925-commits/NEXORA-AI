"""
NEXORA — Customer Routes
Customer management for WhatsApp contacts.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.customer import Customer
from app.models.user import User
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/customers", tags=["Müşteri Yönetimi"])


@router.get("/", response_model=List[CustomerResponse], summary="Müşterileri listele")
def list_customers(
    search: Optional[str] = Query(None, description="İsim veya numara ile ara"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Customer).filter(Customer.business_id == current_user.business_id)
    if search:
        query = query.filter(
            (Customer.name.ilike(f"%{search}%")) |
            (Customer.whatsapp_number.ilike(f"%{search}%"))
        )
    return query.order_by(Customer.last_contact.desc().nullslast()).offset(skip).limit(limit).all()


@router.get("/{customer_id}", response_model=CustomerResponse, summary="Müşteri detayı")
def get_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == current_user.business_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Müşteri bulunamadı")
    return customer


@router.post("/", response_model=CustomerResponse, summary="Yeni müşteri ekle")
def create_customer(data: CustomerCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Check if phone already exists for this business
    existing = db.query(Customer).filter(
        Customer.business_id == current_user.business_id,
        Customer.whatsapp_number == data.whatsapp_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bu numara zaten kayıtlı")

    customer = Customer(
        business_id=current_user.business_id,
        **data.model_dump()
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.put("/{customer_id}", response_model=CustomerResponse, summary="Müşteri güncelle")
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == current_user.business_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Müşteri bulunamadı")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)
    return customer


@router.delete("/{customer_id}", summary="Müşteri sil")
def delete_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == current_user.business_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Müşteri bulunamadı")
    db.delete(customer)
    db.commit()
    return {"message": "Müşteri silindi", "id": customer_id}
