import inngest
from backend.database import pool
from backend.services.classifier import classify_message
from backend.services.routing import get_referral

inngest_client = inngest.Inngest(app_id="airline-assistant-capstone")


def run_decision_nodes(message: str) -> tuple[dict, list[str]]:
    """Pure node evaluator reused by both Inngest and unit tests."""
    result = classify_message(message)
    path = []

    if result.category == "flight_delay_cancellation" or result.urgency == "critical":
        path.append("Node 1: Disruption/Critical? -> YES")
    else:
        path.append("Node 1: Disruption/Critical? -> NO")
        if result.category in ("refunds_billing", "booking_modification"):
            path.append("Node 2: Money/Booking change? -> YES")
        else:
            path.append("Node 2: Money/Booking change? -> NO")
            if result.category in ("baggage_issue", "seat_cabin_upgrade", "checkin_boarding"):
                path.append("Node 3: Travel Ops? -> YES")
            else:
                path.append("Node 3: Travel Ops? -> NO")

    path.append(f"Node 4: Categorized -> {result.category} ({result.urgency})")
    return result.model_dump(), path


@inngest_client.create_function(
    fn_id="triage-airline-ticket",
    trigger=inngest.TriggerEvent(event="airline/ticket.submitted"),
)
async def triage_ticket_fn(ctx: inngest.Context, step: inngest.Step) -> dict:
    user_id = ctx.event.data["user_id"]
    message = ctx.event.data["message"]

    classified, node_path = await step.run(
        "classify-and-route", lambda: run_decision_nodes(message)
    )

    def _save():
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO tickets (user_id, message, category, urgency, confidence, reason, node_path)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        user_id,
                        message,
                        classified["category"],
                        classified["urgency"],
                        classified["confidence"],
                        classified["reason"],
                        node_path,
                    ),
                )
                ticket_id = cur.fetchone()[0]
            conn.commit()
        return ticket_id

    ticket_id = await step.run("persist-ticket", _save)
    referral = get_referral(classified["category"], ticket_id)
    return {"ticket_id": ticket_id, **classified, "node_path": node_path, "referral": referral}
