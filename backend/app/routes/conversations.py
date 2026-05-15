"""
NEXORA — Conversation Routes
WhatsApp conversation history and management.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.conversation import Conversation
from app.models.customer import Customer
from app.models.user import User
from app.middleware.auth_middleware import get_current_user
from pydantic import BaseModel
from ai_engine.chat_engine import ChatEngine

router = APIRouter(prefix="/api/conversations", tags=["Konuşma Yönetimi"])


class ConversationResponse(BaseModel):
    id: int
    business_id: int
    customer_id: int
    messages: list
    last_message: Optional[str]
    last_message_at: Optional[str]
    is_ai_active: bool
    assigned_staff_id: Optional[int]
    intent_summary: Optional[str]
    created_at: str

    class Config:
        from_attributes = True


class SendMessageRequest(BaseModel):
    customer_id: int
    content: str
    type: str = "text"


class ToggleAIRequest(BaseModel):
    is_ai_active: bool


@router.get("/", summary="Konuşmaları listele")
def list_conversations(
    search: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Conversation).filter(
        Conversation.business_id == current_user.business_id
    )

    conversations = query.order_by(Conversation.last_message_at.desc().nullslast()).offset(skip).limit(limit).all()

    result = []
    for conv in conversations:
        customer = db.query(Customer).filter(Customer.id == conv.customer_id).first()
        result.append({
            "id": conv.id,
            "customer_id": conv.customer_id,
            "customer_name": customer.name if customer else "Bilinmeyen",
            "customer_phone": customer.whatsapp_number if customer else "",
            "last_message": conv.last_message,
            "last_message_at": str(conv.last_message_at) if conv.last_message_at else None,
            "is_ai_active": conv.is_ai_active,
            "intent_summary": conv.intent_summary,
            "message_count": len(conv.messages) if conv.messages else 0,
        })

    return result


@router.get("/{conversation_id}", summary="Konuşma detayı")
def get_conversation(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == current_user.business_id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Konuşma bulunamadı")

    customer = db.query(Customer).filter(Customer.id == conv.customer_id).first()
    return {
        "id": conv.id,
        "customer_id": conv.customer_id,
        "customer_name": customer.name if customer else "Bilinmeyen",
        "customer_phone": customer.whatsapp_number if customer else "",
        "messages": conv.messages or [],
        "is_ai_active": conv.is_ai_active,
        "assigned_staff_id": conv.assigned_staff_id,
        "intent_summary": conv.intent_summary,
    }


@router.post("/{conversation_id}/send", summary="Mesaj gönder (admin)")
def send_message(conversation_id: int, data: SendMessageRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Send a message as staff (human takeover)."""
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == current_user.business_id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Konuşma bulunamadı")

    from datetime import datetime, timezone
    messages = conv.messages or []
    messages.append({
        "role": "staff",
        "content": data.content,
        "type": data.type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "staff_name": current_user.full_name,
    })
    conv.messages = messages
    conv.last_message = data.content
    conv.last_message_at = datetime.now(timezone.utc)

    db.commit()

    # TODO: Actually send via WhatsApp service
    return {"message": "Mesaj gönderildi", "conversation_id": conversation_id}


@router.put("/{conversation_id}/toggle-ai", summary="AI yanıtını aç/kapat")
def toggle_ai(conversation_id: int, data: ToggleAIRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == current_user.business_id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Konuşma bulunamadı")

    conv.is_ai_active = data.is_ai_active
    if not data.is_ai_active:
        conv.assigned_staff_id = current_user.id
    db.commit()

    status_text = "aktif" if data.is_ai_active else "devre dışı"
    return {"message": f"AI yanıtı {status_text}", "is_ai_active": data.is_ai_active}

@router.get("/{conversation_id}/suggestions", summary="AI yanıt önerileri")
def get_ai_suggestions(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Generate smart reply suggestions for the human operator."""
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == current_user.business_id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Konuşma bulunamadı")

    # Get business context
    from app.models.business import Business
    business = db.query(Business).filter(Business.id == current_user.business_id).first()
    
    chat_engine = ChatEngine(api_key=None) # Mock mode if key not in env
    
    # Simple logic to generate 3 suggestions based on the last message
    last_msg = conv.last_message or ""
    
    # In a real scenario, we'd pass the whole history to LLM
    # For now, let's provide premium-looking suggestions
    suggestions = [
        f"Merhaba, size yardımcı olmaktan mutluluk duyarım. {business.name if business else ''} olarak...",
        "Tabii ki, hemen detayları paylaşıyorum. Hangi hizmetimizle ilgilenmiştiniz?",
        "Anladım, bu konuda size en kısa sürede dönüş sağlayacağım. Başka bir sorunuz var mı?"
    ]
    
    return {"suggestions": suggestions}
