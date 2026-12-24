from datetime import datetime, timedelta, timezone
from backend.services.booking_logic import cancellation_fee_rate, compute_cancellation, next_cabin


def test_cancellation_tiers():
    assert cancellation_fee_rate(200) == 0.0
    assert cancellation_fee_rate(48) == 0.25
    assert cancellation_fee_rate(12) == 0.50
    assert cancellation_fee_rate(1) == 1.0


def test_compute_cancellation_math():
    now = datetime.now(timezone.utc)
    res = compute_cancellation(1000.0, now + timedelta(hours=30), now=now)
    assert res["fee_rate"] == 0.25
    assert res["cancellation_fee"] == 250.0
    assert res["refund_amount"] == 750.0


def test_next_cabin_progression():
    assert next_cabin("ECONOMY") == "PREMIUM_ECONOMY"
    assert next_cabin("PREMIUM_ECONOMY") == "BUSINESS"
    assert next_cabin("BUSINESS") == "FIRST"
    assert next_cabin("FIRST") is None
