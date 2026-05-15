"""
NEXORA — Order Service
Order creation with automatic total calculation.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime, timezone
from app.models.order import Order
from app.models.customer import Customer
from app.schemas.order import OrderCreate, OrderUpdate


class OrderService:

    @staticmethod
    def create_order(db: Session, business_id: int, data: OrderCreate) -> Order:
        """Create a new order with calculated totals."""
        items_list = [item.model_dump() for item in data.items]

        subtotal = sum(item["price"] * item["quantity"] for item in items_list)
        tax = round(subtotal * 0.08, 2)  # %8 KDV
        total = round(subtotal + tax, 2)

        order = Order(
            business_id=business_id,
            customer_id=data.customer_id,
            items=items_list,
            subtotal=subtotal,
            tax=tax,
            total=total,
            notes=data.notes,
            source=data.source,
        )
        db.add(order)

        # Update customer total spent
        customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
        if customer:
            customer.total_spent += int(total * 100)  # cents
            customer.last_contact = datetime.now(timezone.utc)

        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def update_order(db: Session, order_id: int, business_id: int, data: OrderUpdate) -> Order:
        """Update an existing order."""
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.business_id == business_id
        ).first()

        if not order:
            raise HTTPException(status_code=404, detail="Sipariş bulunamadı")

        update_data = data.model_dump(exclude_unset=True)

        if "items" in update_data and update_data["items"] is not None:
            items_list = [item.model_dump() if hasattr(item, 'model_dump') else item for item in update_data["items"]]
            order.items = items_list
            order.subtotal = sum(item["price"] * item["quantity"] for item in items_list)
            order.tax = round(order.subtotal * 0.08, 2)
            order.total = round(order.subtotal + order.tax, 2)
            del update_data["items"]

        for key, value in update_data.items():
            setattr(order, key, value)

        db.commit()
        db.refresh(order)
        return order
