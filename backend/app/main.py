"""
NEXORA — WhatsApp AI Powered Business Automation System
Main FastAPI Application
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import init_db

# Import routes
from app.routes import auth, business, customers, reservations, orders, services, staff, conversations, notifications, analytics, campaigns


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    print("[NEXORA] Baslatiliyor...")
    init_db()
    print("[NEXORA] Veritabani tablolari olusturuldu")
    print(f"[NEXORA] API: http://{settings.HOST}:{settings.PORT}")
    print(f"[NEXORA] Docs: http://{settings.HOST}:{settings.PORT}/docs")
    yield
    print("[NEXORA] Kapatiliyor...")


app = FastAPI(
    title="NEXORA API",
    description="WhatsApp destekli akıllı işletme otomasyon sistemi",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "services": {
            "database": "online",
            "whatsapp": "online", # Mock check
            "ai_engine": "ready"
        }
    }

# Register routes
app.include_router(auth.router)
app.include_router(business.router)
app.include_router(customers.router)
app.include_router(reservations.router)
app.include_router(orders.router)
app.include_router(services.router)
app.include_router(staff.router)
app.include_router(conversations.router)
app.include_router(notifications.router)
app.include_router(analytics.router)
app.include_router(campaigns.router, prefix="/api/campaigns", tags=["Kampanyalar"])


# ─── WebSocket for real-time updates ───
class ConnectionManager:
    """Manage WebSocket connections per business."""

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, business_id: int):
        await websocket.accept()
        if business_id not in self.active_connections:
            self.active_connections[business_id] = []
        self.active_connections[business_id].append(websocket)

    def disconnect(self, websocket: WebSocket, business_id: int):
        if business_id in self.active_connections:
            self.active_connections[business_id].remove(websocket)

    async def broadcast(self, business_id: int, message: dict):
        if business_id in self.active_connections:
            for connection in self.active_connections[business_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


ws_manager = ConnectionManager()


@app.websocket("/ws/{business_id}")
async def websocket_endpoint(websocket: WebSocket, business_id: int):
    await ws_manager.connect(websocket, business_id)
    try:
        while True:
            data = await websocket.receive_json()
            # Handle incoming WebSocket messages
            event_type = data.get("type", "ping")

            if event_type == "ping":
                await websocket.send_json({"type": "pong"})
            elif event_type == "message":
                # Broadcast to all connections for this business
                await ws_manager.broadcast(business_id, {
                    "type": "new_message",
                    "data": data.get("data", {})
                })
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, business_id)


# ─── Root endpoints ───
@app.get("/", tags=["Sistem"])
async def root():
    return {
        "project": "NEXORA",
        "slogan": "WhatsApp destekli akıllı işletme otomasyon sistemi",
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Sistem"])
async def health():
    return {"status": "healthy", "server": "online"}


# ─── WhatsApp webhook (receives messages from WhatsApp service) ───
from pydantic import BaseModel
from typing import Optional


class WhatsAppIncomingMessage(BaseModel):
    phone: str
    message: str
    type: str = "text"  # text, audio, image
    media_url: Optional[str] = None
    business_id: int


@app.post("/api/webhook/whatsapp", tags=["WhatsApp"])
async def whatsapp_webhook(data: WhatsAppIncomingMessage):
    """
    Receives messages from the WhatsApp service.
    Processes with AI and sends response back.
    """
    from sqlalchemy.orm import Session
    from app.database import SessionLocal
    from app.models.customer import Customer
    from app.models.conversation import Conversation
    from datetime import datetime, timezone

    db = SessionLocal()
    try:
        # Find or create customer
        customer = db.query(Customer).filter(
            Customer.business_id == data.business_id,
            Customer.whatsapp_number == data.phone
        ).first()

        if not customer:
            customer = Customer(
                business_id=data.business_id,
                whatsapp_number=data.phone,
                name=data.phone,
            )
            db.add(customer)
            db.flush()

        # Find or create conversation
        conversation = db.query(Conversation).filter(
            Conversation.business_id == data.business_id,
            Conversation.customer_id == customer.id
        ).first()

        if not conversation:
            conversation = Conversation(
                business_id=data.business_id,
                customer_id=customer.id,
                messages=[],
            )
            db.add(conversation)
            db.flush()

        # Add incoming message
        messages = conversation.messages or []
        messages.append({
            "role": "customer",
            "content": data.message,
            "type": data.type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        # AI Response (mock mode or real)
        if conversation.is_ai_active:
            try:
                from ai_engine.chat_engine import ChatEngine
                ai_response = await ChatEngine.get_response(
                    db, data.business_id, customer.id, data.message
                )
            except Exception:
                ai_response = "Merhaba! Mesajınız alındı. En kısa sürede size dönüş yapacağız. 🙏"

            messages.append({
                "role": "bot",
                "content": ai_response,
                "type": "text",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

        conversation.messages = messages
        conversation.last_message = data.message
        conversation.last_message_at = datetime.now(timezone.utc)
        customer.last_contact = datetime.now(timezone.utc)

        db.commit()

        # Broadcast via WebSocket
        await ws_manager.broadcast(data.business_id, {
            "type": "new_message",
            "data": {
                "customer_id": customer.id,
                "customer_name": customer.name,
                "customer_phone": customer.whatsapp_number,
                "message": data.message,
                "ai_response": ai_response if conversation.is_ai_active else None,
            }
        })

        return {
            "status": "processed",
            "response": ai_response if conversation.is_ai_active else None,
            "customer_id": customer.id,
        }
    finally:
        db.close()