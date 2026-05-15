"""
NEXORA — Reservation Service
Reservation management, availability checking, and scheduling.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from app.models.reservation import Reservation
from app.models.service import Service
from app.models.customer import Customer
from app.schemas.reservation import ReservationCreate, ReservationUpdate


class ReservationService:

    @staticmethod
    def check_availability(db: Session, business_id: int, date: datetime, staff_id: Optional[int] = None, duration_minutes: int = 30) -> bool:
        """Check if a time slot is available."""
        end_time = date + timedelta(minutes=duration_minutes)

        query = db.query(Reservation).filter(
            Reservation.business_id == business_id,
            Reservation.status.in_(["pending", "confirmed"]),
            Reservation.reservation_date < end_time,
        )

        if staff_id:
            query = query.filter(Reservation.staff_id == staff_id)

        # Check for overlapping reservations
        existing = query.filter(
            Reservation.reservation_date < end_time,
        ).all()

        for res in existing:
            res_end = res.end_date or (res.reservation_date + timedelta(minutes=30))
            if date < res_end and end_time > res.reservation_date:
                return False

        return True

    @staticmethod
    def get_available_slots(db: Session, business_id: int, date: datetime, staff_id: Optional[int] = None) -> List[str]:
        """Get available time slots for a given date."""
        slots = []
        # Business hours: 09:00 - 18:00 (configurable later)
        start_hour = 9
        end_hour = 18
        slot_duration = 30  # minutes

        current = date.replace(hour=start_hour, minute=0, second=0, microsecond=0)
        end = date.replace(hour=end_hour, minute=0, second=0, microsecond=0)

        while current < end:
            if ReservationService.check_availability(db, business_id, current, staff_id, slot_duration):
                slots.append(current.strftime("%H:%M"))
            current += timedelta(minutes=slot_duration)

        return slots

    @staticmethod
    def create_reservation(db: Session, business_id: int, data: ReservationCreate) -> Reservation:
        """Create a new reservation after availability check."""
        # Get service duration
        duration = 30
        if data.service_id:
            service = db.query(Service).filter(Service.id == data.service_id).first()
            if service:
                duration = service.duration_minutes

        # Check availability
        if not ReservationService.check_availability(db, business_id, data.reservation_date, data.staff_id, duration):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bu saat dilimi müsait değil. Lütfen başka bir saat seçin."
            )

        end_date = data.end_date or (data.reservation_date + timedelta(minutes=duration))

        reservation = Reservation(
            business_id=business_id,
            customer_id=data.customer_id,
            service_id=data.service_id,
            staff_id=data.staff_id,
            reservation_date=data.reservation_date,
            end_date=end_date,
            notes=data.notes,
            source=data.source,
        )
        db.add(reservation)

        # Update customer visit count
        customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
        if customer:
            customer.visit_count += 1
            customer.last_contact = datetime.now(timezone.utc)

        db.commit()
        db.refresh(reservation)
        return reservation

    @staticmethod
    def update_reservation(db: Session, reservation_id: int, business_id: int, data: ReservationUpdate) -> Reservation:
        """Update an existing reservation."""
        reservation = db.query(Reservation).filter(
            Reservation.id == reservation_id,
            Reservation.business_id == business_id
        ).first()

        if not reservation:
            raise HTTPException(status_code=404, detail="Rezervasyon bulunamadı")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(reservation, key, value)

        db.commit()
        db.refresh(reservation)
        return reservation
