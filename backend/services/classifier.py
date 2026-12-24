from backend.config import settings
from backend.schemas import ClassificationResult
from backend.services.llm_client import call_llm_json

SYSTEM_PROMPT = """You are a customer-support triage classifier for FlyRankAir.
Respond ONLY with valid JSON matching:
{
  "category": "flight_delay_cancellation | booking_modification | refunds_billing | baggage_issue | seat_cabin_upgrade | checkin_boarding | loyalty_account | general_inquiry",
  "urgency": "low | normal | high | critical",
  "confidence": 0.0-1.0,
  "reason": "short 1-sentence reason"
}"""


def _stub_classify(text: str) -> ClassificationResult:
    t = text.lower()
    if any(k in t for k in ("charged twice", "refund", "billing", "invoice", "double charge")):
        return ClassificationResult(category="refunds_billing", urgency="high", confidence=0.93, reason="Billing or refund issue detected.")
    if any(k in t for k in ("delay", "cancelled", "canceled", "missed connection")):
        return ClassificationResult(category="flight_delay_cancellation", urgency="high", confidence=0.92, reason="Flight disruption keyword detected.")
    if any(k in t for k in ("baggage", "luggage", "suitcase", "bag lost", "missing bag")):
        return ClassificationResult(category="baggage_issue", urgency="high", confidence=0.94, reason="Baggage issue detected.")
    if any(k in t for k in ("upgrade", "business class", "first class", "seat")):
        return ClassificationResult(category="seat_cabin_upgrade", urgency="normal", confidence=0.89, reason="Seat or cabin upgrade query.")
    if any(k in t for k in ("boarding pass", "check-in", "check in", "gate")):
        return ClassificationResult(category="checkin_boarding", urgency="critical", confidence=0.91, reason="Check-in or boarding issue.")
    if any(k in t for k in ("cancel", "reschedule", "change flight", "change date")):
        return ClassificationResult(category="booking_modification", urgency="normal", confidence=0.90, reason="Booking change request.")
    if any(k in t for k in ("miles", "points", "loyalty", "frequent flyer")):
        return ClassificationResult(category="loyalty_account", urgency="low", confidence=0.88, reason="Loyalty account inquiry.")
    return ClassificationResult(category="general_inquiry", urgency="low", confidence=0.80, reason="General policy or support inquiry.")


def classify_message(text: str) -> ClassificationResult:
    if settings.llm_stub or not settings.llm_api_key:
        return _stub_classify(text)
    raw = call_llm_json(SYSTEM_PROMPT, text)
    return ClassificationResult.model_validate(raw)
