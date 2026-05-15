"""
NEXORA — Intent Detector
NLP-based intent detection for customer messages.
Classifies messages into actionable intents.
"""
import re
from typing import Tuple


class IntentDetector:
    """Detect customer intent from message text."""

    # Intent patterns (Turkish)
    PATTERNS = {
        "greeting": [
            r"\bmerhaba\b", r"\bselam\b", r"\bgünaydin\b", r"\biyi\s*günler\b",
            r"\biyi\s*akşamlar\b", r"\bhello\b", r"\bhi\b", r"\bhey\b",
        ],
        "reservation_check": [
            r"\bboş\s*mu\b", r"\bmüsait\b", r"\byer\s*var\s*mı\b", r"\brandevu\b",
            r"\brezervasyon\b", r"\bsaat\b.*\b(var|boş|müsait)\b",
            r"\byarın\b.*\b(var|boş|müsait)\b", r"\bbugün\b.*\b(var|boş|müsait)\b",
            r"\bne\s*zaman\b.*\b(boş|müsait|uygun)\b",
        ],
        "reservation_create": [
            r"\brandevu\s*(al|oluştur|yap|ayarla)\b", r"\brezervasyon\s*(yap|al)\b",
            r"\bayır\b", r"\bkayıt\b.*\byap\b", r"\bo\s*saate?\s*(olsun|ayarla|al)\b",
        ],
        "price_inquiry": [
            r"\bfiyat\b", r"\bücret\b", r"\bne\s*kadar\b", r"\bkaç\s*(tl|lira|para)\b",
            r"\btarife\b", r"\bfiyat\s*listesi\b", r"\bpahalı\b", r"\bucuz\b",
            r"\bindirim\b", r"\bkampanya\b",
        ],
        "order_create": [
            r"\bsipariş\b", r"\balmak\s*istiyorum\b", r"\b\d+\s*tane\b",
            r"\bsatın\s*al\b", r"\bsepet\b",
        ],
        "complaint": [
            r"\bşikayet\b", r"\bkötü\b", r"\bmemnun\s*değil\b", r"\bsorun\b",
            r"\bproblem\b", r"\brezalet\b", r"\byazık\b", r"\bbeğenmedim\b",
            r"\bkızgın\b", r"\bhayır\s*böyle\b",
        ],
        "working_hours": [
            r"\bçalışma\s*saat\b", r"\bkaçta\s*açı\b", r"\bkaçta\s*kapa\b",
            r"\baçık\s*mı\b", r"\bsaat\s*kaç\b.*\baçı\b", r"\bne\s*zaman\s*açı\b",
        ],
        "thanks": [
            r"\bteşekkür\b", r"\bsağol\b", r"\beyvallah\b", r"\btşk\b",
            r"\bthank\b",
        ],
        "goodbye": [
            r"\bgörüşürüz\b", r"\bhoşça\s*kal\b", r"\biyi\s*günler\b",
            r"\bbay\s*bay\b", r"\bbye\b", r"\bgüle\s*güle\b",
        ],
    }

    @staticmethod
    def detect_intent(message: str) -> str:
        """
        Detect the primary intent of a message.
        Returns intent name string.
        """
        message_lower = message.lower().strip()

        # Check each intent pattern
        scores = {}
        for intent, patterns in IntentDetector.PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    score += 1
            if score > 0:
                scores[intent] = score

        if scores:
            return max(scores, key=scores.get)

        return "general_question"

    @staticmethod
    def detect_intent_with_confidence(message: str) -> Tuple[str, float]:
        """
        Detect intent with confidence score (0-1).
        """
        message_lower = message.lower().strip()

        scores = {}
        for intent, patterns in IntentDetector.PATTERNS.items():
            matches = sum(1 for p in patterns if re.search(p, message_lower))
            if matches > 0:
                confidence = min(matches / len(patterns) * 2, 1.0)  # Normalize
                scores[intent] = confidence

        if scores:
            best_intent = max(scores, key=scores.get)
            return best_intent, scores[best_intent]

        return "general_question", 0.3

    @staticmethod
    def extract_datetime_from_message(message: str) -> dict:
        """
        Extract date/time references from message.
        Returns dict with 'date' and 'time' keys.
        """
        result = {"date": None, "time": None}
        message_lower = message.lower()

        # Time patterns (HH:MM or HH.MM)
        time_match = re.search(r'(\d{1,2})[:\.](\d{2})', message_lower)
        if time_match:
            result["time"] = f"{time_match.group(1).zfill(2)}:{time_match.group(2)}"

        # Date keywords
        if "bugün" in message_lower:
            result["date"] = "today"
        elif "yarın" in message_lower:
            result["date"] = "tomorrow"
        elif "öbür gün" in message_lower or "ertesi gün" in message_lower:
            result["date"] = "day_after_tomorrow"

        # Day names
        days = {
            "pazartesi": 0, "salı": 1, "çarşamba": 2,
            "perşembe": 3, "cuma": 4, "cumartesi": 5, "pazar": 6
        }
        for day_name, day_num in days.items():
            if day_name in message_lower:
                result["date"] = day_name
                break

        return result
