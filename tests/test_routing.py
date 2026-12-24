from backend.services.routing import DEPARTMENT_DIRECTORY, get_referral


def test_all_categories_mapped():
    expected = {
        "flight_delay_cancellation",
        "booking_modification",
        "refunds_billing",
        "baggage_issue",
        "seat_cabin_upgrade",
        "checkin_boarding",
        "loyalty_account",
        "general_inquiry",
    }
    assert set(DEPARTMENT_DIRECTORY.keys()) == expected
    assert all(
        info["department"].startswith("FlyRankAir ")
        and info["email"].endswith("@flyrankair.co.za")
        for info in DEPARTMENT_DIRECTORY.values()
    )


def test_referral_message_contains_contact_details():
    ref = get_referral("baggage_issue", 42)
    assert ref["department"] == "FlyRankAir Baggage Tracing & Claims"
    assert "Ticket #42" in ref["referral_message"]
    assert ref["email"] in ref["referral_message"]
    assert ref["phone"] in ref["referral_message"]
    assert ref["email"].endswith("@flyrankair.co.za")


def test_unknown_category_falls_back_to_general_care():
    ref = get_referral("unknown_category", 7)
    assert ref["department"] == "FlyRankAir Customer Care"
    assert ref["email"] == "care@flyrankair.co.za"
