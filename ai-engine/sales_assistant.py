"""
NEXORA — Sales Assistant
AI-powered upselling and campaign recommendations.
"""
from typing import List, Optional


class SalesAssistant:
    @staticmethod
    def get_upsell_suggestions(current_service: dict, all_services: List[dict]) -> List[dict]:
        suggestions = []
        current_price = current_service.get("price", 0)
        current_category = current_service.get("category", "")
        for service in all_services:
            if service.get("id") == current_service.get("id"):
                continue
            if not service.get("is_active", True):
                continue
            if service.get("category") == current_category and service.get("price", 0) > current_price:
                suggestions.append({**service, "suggestion_type": "premium",
                    "message": f"🌟 Premium: {service['name']} — +{service['price'] - current_price:.0f} ₺"})
            elif service.get("category") != current_category:
                suggestions.append({**service, "suggestion_type": "cross_sell",
                    "message": f"💡 Ekleyin: {service['name']} — {service['price']:.0f} ₺"})
        suggestions.sort(key=lambda x: (0 if x["suggestion_type"] == "premium" else 1, x.get("price", 0)))
        return suggestions[:3]

    @staticmethod
    def generate_campaign_message(campaign_type: str, discount: int = 15, service: Optional[str] = None) -> str:
        svc = service or "Tüm hizmetlerde"
        templates = {
            "seasonal": f"🎉 Sezon İndirimi!\n{svc} %{discount} indirim!\n⏰ Sınırlı süre!",
            "loyalty": f"💜 Sadık Müşterimize Özel %{discount} indirim!\n{svc}",
            "new_customer": f"👋 Hoş Geldiniz! İlk ziyarete %{discount} indirim!\n🎁 Kod: HOSGELDIN",
            "weekend": f"🌟 Hafta Sonu: {svc} %{discount} indirim!",
            "flash": f"⚡ Flash İndirim! Sadece BUGÜN %{discount}!",
        }
        return templates.get(campaign_type, templates["seasonal"])

    @staticmethod
    def analyze_customer_value(customer_data: dict) -> dict:
        spent = customer_data.get("total_spent", 0) / 100
        visits = customer_data.get("visit_count", 0)
        if spent > 5000 or visits > 20:
            return {"segment": "VIP", "color": "🟣", "actions": ["VIP indirimi", "Öncelikli tanıtım"]}
        elif spent > 1000 or visits > 5:
            return {"segment": "Sadık", "color": "🔵", "actions": ["Sadakat indirimi", "Premium öneri"]}
        elif visits > 1:
            return {"segment": "Düzenli", "color": "🟢", "actions": ["Kampanya bildirimi"]}
        return {"segment": "Yeni", "color": "⚪", "actions": ["Hoşgeldin indirimi"]}
