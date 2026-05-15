"""
NEXORA — Chat Engine
OpenAI-powered conversational AI for business automation.
Supports mock mode for development without API key.
"""
import json
from typing import Optional
from datetime import datetime, timezone


class ChatEngine:
    """Main AI chat engine using OpenAI API."""

    @staticmethod
    async def get_response(db, business_id: int, customer_id: int, message: str, voice_text: Optional[str] = None) -> str:
        """
        Process a customer message and generate AI response.
        Uses OpenAI in production, mock responses in dev mode.
        """
        from backend.app.config import settings

        # Use voice transcription if available
        input_text = voice_text or message

        if settings.AI_MOCK_MODE or not settings.OPENAI_API_KEY:
            return await ChatEngine._mock_response(db, business_id, customer_id, input_text)

        return await ChatEngine._openai_response(db, business_id, customer_id, input_text)

    @staticmethod
    async def _openai_response(db, business_id: int, customer_id: int, message: str) -> str:
        """Generate response using OpenAI API."""
        from backend.app.config import settings
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        # Get business context
        system_prompt = ChatEngine._build_system_prompt(db, business_id)

        # Get conversation history
        history = ChatEngine._get_conversation_history(db, business_id, customer_id)

        messages = [
            {"role": "system", "content": system_prompt},
            *history,
            {"role": "user", "content": message}
        ]

        try:
            response = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                max_tokens=500,
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Üzgünüm, şu anda yanıt veremiyorum. Lütfen daha sonra tekrar deneyin. 🙏"

    @staticmethod
    async def _mock_response(db, business_id: int, customer_id: int, message: str) -> str:
        """Generate mock response for development/testing."""
        from ai_engine.intent_detector import IntentDetector

        intent = IntentDetector.detect_intent(message)

        mock_responses = {
            "greeting": "Merhaba! 👋 NEXORA'ya hoş geldiniz. Size nasıl yardımcı olabilirim?\n\n📋 Hizmetlerimiz\n📅 Randevu almak\n💰 Fiyat bilgisi\n📞 İletişim",
            "reservation_check": "📅 Takvimimize baktım! Yarın için müsait saatlerimiz:\n\n✅ 10:00\n✅ 11:30\n✅ 14:00\n✅ 15:30\n✅ 17:00\n\nHangi saati tercih edersiniz?",
            "reservation_create": "✅ Randevunuz başarıyla oluşturuldu!\n\n📅 Tarih: Yarın\n🕐 Saat: 15:00\n📍 Şubemize bekliyoruz!\n\nİptal veya değişiklik için bize yazabilirsiniz.",
            "price_inquiry": "💰 Fiyat listemiz:\n\n🔹 Standart Hizmet — 250 ₺\n🔹 Premium Hizmet — 450 ₺\n🔹 VIP Paket — 750 ₺\n\n🎉 Bu hafta %15 indirim var!\n\nDetaylı bilgi almak ister misiniz?",
            "order_create": "🛒 Siparişinizi aldım!\n\nÖzet:\n📦 Ürünleriniz hazırlanıyor\n💰 Toplam tutar bildirilecek\n🚚 Tahmini süre: 30-45 dk\n\nSiparişinizi takip etmek ister misiniz?",
            "complaint": "😔 Yaşadığınız sorun için çok üzgünüm. Müşteri memnuniyeti bizim için çok önemli.\n\n📝 Şikayetiniz kayıt altına alındı\n👤 Yöneticimiz en kısa sürede sizinle iletişime geçecek\n\nAnlayışınız için teşekkürler. 🙏",
            "working_hours": "🕐 Çalışma Saatlerimiz:\n\n📅 Pazartesi - Cumartesi: 09:00 - 19:00\n📅 Pazar: 10:00 - 17:00\n\n📍 Adres bilgisi için 'adres' yazabilirsiniz.",
            "thanks": "Rica ederim! 😊 Başka bir konuda yardımcı olabilir miyim?",
            "goodbye": "Hoşça kalın! 👋 Bizi tercih ettiğiniz için teşekkür ederiz. İhtiyacınız olduğunda her zaman buradayız! 💜",
            "general_question": "Sorunuz için teşekkürler! 🤔\n\nSize en doğru bilgiyi verebilmem için biraz daha detay verebilir misiniz?\n\nYa da şu konularda yardımcı olabilirim:\n📅 Randevu\n💰 Fiyatlar\n📋 Hizmetler",
        }

        return mock_responses.get(intent, mock_responses["general_question"])

    @staticmethod
    def _build_system_prompt(db, business_id: int) -> str:
        """Build a system prompt based on business context."""
        try:
            from backend.app.models.business import Business
            from backend.app.models.service import Service

            business = db.query(Business).filter(Business.id == business_id).first()
            services = db.query(Service).filter(
                Service.business_id == business_id,
                Service.is_active == True
            ).all()

            business_name = business.name if business else "İşletme"
            business_type = business.type if business else "general"

            service_list = ""
            if services:
                service_list = "\n".join([
                    f"- {s.name}: {s.price} {s.currency} ({s.duration_minutes} dk)"
                    for s in services
                ])

            return f"""Sen {business_name} işletmesinin AI asistanısın. İşletme türü: {business_type}.

Görevlerin:
1. Müşterilere nazik ve profesyonel yanıt ver
2. Randevu sorularına yardımcı ol
3. Fiyat bilgisi ver
4. Sipariş al
5. Şikayetleri kaydet ve yöneticiye bildir
6. Kampanya ve indirimlerden bahset

Hizmet Listesi:
{service_list or "Henüz hizmet tanımlanmamış."}

Kurallar:
- Her zaman Türkçe yanıt ver
- Emoji kullan ama abartma
- Kısa ve öz yanıtlar ver
- Müşteriyi kaybetmemeye çalış
- Fiyat sorulduğunda upsell yap
- Randevu sorulduğunda müsait saatleri söyle
"""
        except Exception:
            return "Sen bir işletme AI asistanısın. Müşterilere Türkçe, nazik ve profesyonel yanıt ver."

    @staticmethod
    def _get_conversation_history(db, business_id: int, customer_id: int, limit: int = 10) -> list:
        """Get recent conversation history for context."""
        try:
            from backend.app.models.conversation import Conversation

            conv = db.query(Conversation).filter(
                Conversation.business_id == business_id,
                Conversation.customer_id == customer_id
            ).first()

            if not conv or not conv.messages:
                return []

            history = []
            for msg in conv.messages[-limit:]:
                role = "assistant" if msg.get("role") in ["bot", "staff"] else "user"
                history.append({
                    "role": role,
                    "content": msg.get("content", "")
                })

            return history
        except Exception:
            return []
