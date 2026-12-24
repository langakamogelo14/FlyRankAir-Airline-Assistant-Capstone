DEPARTMENT_DIRECTORY: dict[str, dict[str, str]] = {
    "flight_delay_cancellation": {
        "department": "FlyRankAir Flight Operations & Disruptions Desk",
        "email": "disruptions@flyrankair.co.za",
        "phone": "+27 11 555 0101",
        "hours": "24/7",
    },
    "booking_modification": {
        "department": "FlyRankAir Reservations & Changes Team",
        "email": "reservations@flyrankair.co.za",
        "phone": "+27 11 555 0102",
        "hours": "Mon–Sun, 06:00–22:00 SAST",
    },
    "refunds_billing": {
        "department": "FlyRankAir Billing & Refunds Department",
        "email": "refunds@flyrankair.co.za",
        "phone": "+27 11 555 0103",
        "hours": "Mon–Fri, 08:00–17:00 SAST",
    },
    "baggage_issue": {
        "department": "FlyRankAir Baggage Tracing & Claims",
        "email": "baggage@flyrankair.co.za",
        "phone": "+27 11 555 0104",
        "hours": "24/7",
    },
    "seat_cabin_upgrade": {
        "department": "FlyRankAir Cabin Upgrades & Seating Desk",
        "email": "upgrades@flyrankair.co.za",
        "phone": "+27 11 555 0105",
        "hours": "Mon–Sun, 07:00–21:00 SAST",
    },
    "checkin_boarding": {
        "department": "FlyRankAir Airport Check-In & Gate Support",
        "email": "boarding@flyrankair.co.za",
        "phone": "+27 11 555 0106",
        "hours": "24/7",
    },
    "loyalty_account": {
        "department": "FlyRankAir Loyalty & Frequent Flyer Desk",
        "email": "loyalty@flyrankair.co.za",
        "phone": "+27 11 555 0107",
        "hours": "Mon–Fri, 08:00–18:00 SAST",
    },
    "general_inquiry": {
        "department": "FlyRankAir Customer Care",
        "email": "care@flyrankair.co.za",
        "phone": "+27 11 555 0100",
        "hours": "Mon–Sun, 07:00–20:00 SAST",
    },
}


def get_referral(category: str, ticket_id: int) -> dict[str, str]:
    info = DEPARTMENT_DIRECTORY.get(category, DEPARTMENT_DIRECTORY["general_inquiry"])
    message = (
        f"Your request (Ticket #{ticket_id}) has been referred to the "
        f"{info['department']}. "
        f"Please contact them at {info['email']} or {info['phone']} "
        f"({info['hours']})."
    )
    return {**info, "referral_message": message}
