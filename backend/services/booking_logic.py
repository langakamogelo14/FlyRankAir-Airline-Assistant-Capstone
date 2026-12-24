from datetime import datetime, timezone

CABIN_ORDER = ["ECONOMY", "PREMIUM_ECONOMY", "BUSINESS", "FIRST"]
FARE_COL = {
    "ECONOMY": "economy_fare",
    "PREMIUM_ECONOMY": "premium_fare",
    "BUSINESS": "business_fare",
    "FIRST": "first_fare",
}
SEAT_COL = {
    "ECONOMY": "available_economy",
    "PREMIUM_ECONOMY": "available_premium",
    "BUSINESS": "available_business",
    "FIRST": "available_first",
}


def cancellation_fee_rate(hours_before_departure: float) -> float:
    if hours_before_departure >= 168:  # >= 7 days
        return 0.0
    if hours_before_departure >= 24:
        return 0.25
    if hours_before_departure >= 2:
        return 0.50
    return 1.0


def compute_cancellation(fare_paid: float, departure_time: datetime, now: datetime | None = None) -> dict:
    ref = now or datetime.now(timezone.utc)
    if departure_time.tzinfo is None:
        departure_time = departure_time.replace(tzinfo=timezone.utc)
    hours_left = (departure_time - ref).total_seconds() / 3600.0
    rate = cancellation_fee_rate(hours_left)
    fee = round(fare_paid * rate, 2)
    refund = round(fare_paid - fee, 2)
    return {
        "hours_before_departure": round(hours_left, 2),
        "fee_rate": rate,
        "cancellation_fee": fee,
        "refund_amount": refund,
    }


def next_cabin(current: str) -> str | None:
    idx = CABIN_ORDER.index(current)
    if idx + 1 >= len(CABIN_ORDER):
        return None
    return CABIN_ORDER[idx + 1]
