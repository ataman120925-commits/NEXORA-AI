"""
NEXORA — Order Routes
Order management.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.order import Order
from app.models.user import User
from app.schemas.order import OrderCreate, OrderResponse, OrderUpdate
from app.services.order_service import OrderService
from app.middleware.auth_middleware import get_current_user
from app.utils.pdf_generator import generate_invoice_pdf
from fastapi.responses import StreamingResponse
import io

router = APIRouter(prefix="/api/orders", tags=["Sipariş Yönetimi"])


@router.get("/", response_model=List[OrderResponse], summary="Siparişleri listele")
def list_orders(
    status: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Order).filter(Order.business_id == current_user.business_id)
    if status:
        query = query.filter(Order.status == status)
    return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{order_id}", response_model=OrderResponse, summary="Sipariş detayı")
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.business_id == current_user.business_id
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
    return order


@router.post("/", response_model=OrderResponse, summary="Yeni sipariş oluştur")
def create_order(data: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return OrderService.create_order(db, current_user.business_id, data)


@router.put("/{order_id}", response_model=OrderResponse, summary="Sipariş güncelle")
def update_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return OrderService.update_order(db, order_id, current_user.business_id, data)


@router.get("/{order_id}/invoice", summary="Fatura PDF oluştur")
def get_invoice(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Generate and download invoice PDF for an order."""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.business_id == current_user.business_id
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="Sipariş bulunamadı")

    from app.models.business import Business
    business = db.query(Business).filter(Business.id == current_user.business_id).first()

    order_data = {
        "id": order.id,
        "items": order.items,
        "subtotal": order.subtotal,
        "tax": order.tax,
        "total": order.total,
    }
    business_data = {
        "name": business.name if business else "NEXORA",
        "address": business.address if business else "",
        "phone": business.phone if business else "",
    }

    pdf_bytes = generate_invoice_pdf(order_data, business_data)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=fatura_{order.id}.pdf"}
    )
