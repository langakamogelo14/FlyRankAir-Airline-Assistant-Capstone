from fastapi import APIRouter, Depends
import inngest
from psycopg.rows import dict_row
from backend.auth import get_current_user
from backend.database import pool
from backend.schemas import TicketCreate
from backend.services.routing import get_referral
from backend.workflows.ticket_flow import inngest_client, run_decision_nodes

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("")
async def submit_ticket(payload: TicketCreate, user: dict = Depends(get_current_user)):
    # Attempt Inngest event dispatch; persist synchronously so Flet UI always gets immediate feedback
    classified, node_path = run_decision_nodes(payload.message)
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO tickets (user_id, message, category, urgency, confidence, reason, node_path)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    user["user_id"],
                    payload.message,
                    classified["category"],
                    classified["urgency"],
                    classified["confidence"],
                    classified["reason"],
                    node_path,
                ),
            )
            ticket = cur.fetchone()
        conn.commit()

    try:
        await inngest_client.send(
            inngest.Event(
                name="airline/ticket.submitted",
                data={"user_id": user["user_id"], "message": payload.message},
            )
        )
    except Exception:
        pass  # Inngest dev server optional during quick local testing

    referral = get_referral(ticket["category"], ticket["id"])
    return {**ticket, "referral": referral}


@router.get("/analytics")
def ticket_analytics():
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT category, COUNT(*) AS count
                FROM tickets
                GROUP BY category
                ORDER BY count DESC
                """
            )
            counts = cur.fetchall()
            cur.execute("SELECT * FROM tickets ORDER BY created_at DESC LIMIT 5")
            recent = cur.fetchall()
    return {"by_category": counts, "recent": recent}
