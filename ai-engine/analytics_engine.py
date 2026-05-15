"""
NEXORA — Analytics Engine
AI-powered business insights and reporting.
"""
from typing import Dict, List
from datetime import datetime, timedelta, timezone


class AnalyticsEngine:
    @staticmethod
    def generate_daily_report(stats: dict) -> str:
        overview = stats.get("overview", {})
        today = stats.get("today", {})
        pending = stats.get("pending", {})
        return f"""📊 NEXORA Günlük Rapor — {datetime.now().strftime('%d/%m/%Y')}

💰 Gelir: {overview.get('monthly_revenue', 0):.0f} ₺ (aylık)
📅 Bugün: {today.get('reservations', 0)} randevu, {today.get('orders', 0)} sipariş
⏳ Bekleyen: {pending.get('reservations', 0)} randevu, {pending.get('orders', 0)} sipariş
👥 Toplam Müşteri: {overview.get('total_customers', 0)}
💬 Toplam Konuşma: {overview.get('total_conversations', 0)}
"""

    @staticmethod
    def get_peak_hours(reservations: list) -> List[dict]:
        hour_counts = {}
        for r in reservations:
            if hasattr(r, 'reservation_date') and r.reservation_date:
                hour = r.reservation_date.hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
        return sorted(
            [{"hour": f"{h:02d}:00", "count": c} for h, c in hour_counts.items()],
            key=lambda x: x["count"], reverse=True
        )[:5]

    @staticmethod
    def predict_busy_times(historical_data: list) -> dict:
        day_counts = {i: 0 for i in range(7)}
        for r in historical_data:
            if hasattr(r, 'reservation_date') and r.reservation_date:
                day_counts[r.reservation_date.weekday()] += 1
        days_tr = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
        sorted_days = sorted(day_counts.items(), key=lambda x: x[1], reverse=True)
        return {
            "busiest_day": days_tr[sorted_days[0][0]] if sorted_days else "Bilinmiyor",
            "quietest_day": days_tr[sorted_days[-1][0]] if sorted_days else "Bilinmiyor",
            "breakdown": {days_tr[d]: c for d, c in sorted_days}
        }
