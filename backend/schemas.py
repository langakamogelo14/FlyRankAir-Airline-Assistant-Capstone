from typing import Literal
from pydantic import BaseModel, Field

CabinClass = Literal["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"]
TicketCategory = Literal[
    "flight_delay_cancellation",
    "booking_modification",
    "refunds_billing",
    "baggage_issue",
    "seat_cabin_upgrade",
    "checkin_boarding",
    "loyalty_account",
    "general_inquiry",
]
UrgencyLevel = Literal["low", "normal", "high", "critical"]


class BookingCreate(BaseModel):
    flight_id: int
    cabin_class: CabinClass = "ECONOMY"


class CancellationPreview(BaseModel):
    booking_id: int
    hours_before_departure: float
    fee_rate: float
    cancellation_fee: float
    refund_amount: float


class TicketCreate(BaseModel):
    message: str = Field(..., min_length=5, max_length=2000)


class ClassificationResult(BaseModel):
    category: TicketCategory
    urgency: UrgencyLevel
    confidence: float = Field(..., ge=0.0, le=1.0)
    reason: str
