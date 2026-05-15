"""
NEXORA — Reservation Routes
Reservation management and availability checking.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationResponse, ReservationUpdate
from app.services.reservation_service import ReservationService
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/reservations", tags=["Rezervasyon Yönetimi"])


@router.get("/", response_model=List[ReservationResponse], summary="Rezervasyonları listele")
def list_reservations(
    status: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None, description="YYYY-MM-DD"),
    date_to: Optional[str] = Query(None, description="YYYY-MM-DD"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Reservation).filter(Reservation.business_id == current_user.business_id)

    if status:
        query = query.filter(Reservation.status == status)
    if date_from:
        query = query.filter(Reservation.reservation_date >= datetime.fromisoformat(date_from))
    if date_to:
        query = query.filter(Reservation.reservation_date <= datetime.fromisoformat(date_to + "T23:59:59"))

    return query.order_by(Reservation.reservation_date.desc()).offset(skip).limit(limit).all()


@router.get("/available-slots", summary="Müsait saatleri göster")
def get_available_slots(
    date: str = Query(..., description="YYYY-MM-DD"),
    staff_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_date = datetime.fromisoformat(date)
    slots = ReservationService.get_available_slots(db, current_user.business_id, target_date, staff_id)
    return {"date": date, "available_slots": slots}


@router.get("/{reservation_id}", response_model=ReservationResponse, summary="Rezervasyon detayı")
def get_reservation(reservation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.business_id == current_user.business_id
    ).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Rezervasyon bulunamadı")
    return reservation


@router.post("/", response_model=ReservationResponse, summary="Yeni rezervasyon oluştur")
def create_reservation(data: ReservationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return ReservationService.create_reservation(db, current_user.business_id, data)


@router.put("/{reservation_id}", response_model=ReservationResponse, summary="Rezervasyon güncelle")
def update_reservation(reservation_id: int, data: ReservationUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return ReservationService.update_reservation(db, reservation_id, current_user.business_id, data)


@router.delete("/{reservation_id}", summary="Rezervasyon iptal et")
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.business_id == current_user.business_id
    ).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Rezervasyon bulunamadı")
    reservation.status = "cancelled"
    db.commit()
    return {"message": "Rezervasyon iptal edildi", "id": reservation_id}
