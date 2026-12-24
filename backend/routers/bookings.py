from fastapi import APIRouter, Depends, HTTPException
from psycopg.rows import dict_row
from backend.auth import get_current_user
from backend.database import pool
from backend.schemas import BookingCreate
from backend.services.booking_logic import FARE_COL, SEAT_COL, compute_cancellation, next_cabin

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("")
def my_bookings(user: dict = Depends(get_current_user)):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT b.*, f.flight_number, f.origin, f.destination, f.departure_time
                FROM bookings b
                JOIN flights f ON f.id = b.flight_id
                WHERE b.user_id = %s
                ORDER BY b.created_at DESC
                """,
                (user["user_id"],),
            )
            return cur.fetchall()


@router.post("")
def create_booking(payload: BookingCreate, user: dict = Depends(get_current_user)):
    fare_col = FARE_COL[payload.cabin_class]
    seat_col = SEAT_COL[payload.cabin_class]

    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                f"SELECT id, {fare_col} AS fare, {seat_col} AS seats FROM flights WHERE id = %s FOR UPDATE",
                (payload.flight_id,),
            )
            flight = cur.fetchone()
            if not flight:
                raise HTTPException(status_code=404, detail="Flight not found")
            if flight["seats"] < 1:
                raise HTTPException(status_code=409, detail="No seats available in selected cabin")

            cur.execute(f"UPDATE flights SET {seat_col} = {seat_col} - 1 WHERE id = %s", (payload.flight_id,))
            cur.execute(
                """
                INSERT INTO bookings (user_id, flight_id, cabin_class, fare_paid)
                VALUES (%s, %s, %s, %s)
                RETURNING *
                """,
                (user["user_id"], payload.flight_id, payload.cabin_class, flight["fare"]),
            )
            booking = cur.fetchone()
            cur.execute(
                "INSERT INTO booking_events (booking_id, event_type, details) VALUES (%s, 'BOOKED', %s)",
                (booking["id"], f"Booked {payload.cabin_class} at {flight['fare']}"),
            )
        conn.commit()
        return booking


@router.get("/{booking_id}/cancel-preview")
def preview_cancellation(booking_id: int, user: dict = Depends(get_current_user)):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT b.id, b.fare_paid, b.status, f.departure_time
                FROM bookings b JOIN flights f ON f.id = b.flight_id
                WHERE b.id = %s AND b.user_id = %s
                """,
                (booking_id, user["user_id"]),
            )
            row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Booking not found")
    if row["status"] != "CONFIRMED":
        raise HTTPException(status_code=400, detail="Booking already cancelled")
    return {"booking_id": booking_id, **compute_cancellation(float(row["fare_paid"]), row["departure_time"])}


@router.post("/{booking_id}/cancel")
def cancel_booking(booking_id: int, user: dict = Depends(get_current_user)):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT b.*, f.departure_time
                FROM bookings b JOIN flights f ON f.id = b.flight_id
                WHERE b.id = %s AND b.user_id = %s FOR UPDATE
                """,
                (booking_id, user["user_id"]),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Booking not found")
            if row["status"] != "CONFIRMED":
                raise HTTPException(status_code=400, detail="Booking already cancelled")

            calc = compute_cancellation(float(row["fare_paid"]), row["departure_time"])
            seat_col = SEAT_COL[row["cabin_class"]]
            cur.execute(f"UPDATE flights SET {seat_col} = {seat_col} + 1 WHERE id = %s", (row["flight_id"],))
            cur.execute(
                """
                UPDATE bookings
                SET status = 'CANCELLED', cancellation_fee = %s, refund_amount = %s, cancelled_at = NOW()
                WHERE id = %s RETURNING *
                """,
                (calc["cancellation_fee"], calc["refund_amount"], booking_id),
            )
            updated = cur.fetchone()
            cur.execute(
                "INSERT INTO booking_events (booking_id, event_type, details) VALUES (%s, 'CANCELLED', %s)",
                (booking_id, f"Fee {calc['cancellation_fee']}, Refund {calc['refund_amount']}"),
            )
        conn.commit()
        return {**updated, **calc}


@router.post("/{booking_id}/upgrade")
def upgrade_seat(booking_id: int, user: dict = Depends(get_current_user)):
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT * FROM bookings WHERE id = %s AND user_id = %s FOR UPDATE",
                (booking_id, user["user_id"]),
            )
            booking = cur.fetchone()
            if not booking:
                raise HTTPException(status_code=404, detail="Booking not found")
            if booking["status"] != "CONFIRMED":
                raise HTTPException(status_code=400, detail="Cannot upgrade cancelled booking")

            target = next_cabin(booking["cabin_class"])
            if not target:
                raise HTTPException(status_code=400, detail="Already in highest cabin (FIRST)")

            old_seat_col = SEAT_COL[booking["cabin_class"]]
            new_seat_col = SEAT_COL[target]
            new_fare_col = FARE_COL[target]

            cur.execute(
                f"SELECT {new_seat_col} AS seats, {new_fare_col} AS fare FROM flights WHERE id = %s FOR UPDATE",
                (booking["flight_id"],),
            )
            flight = cur.fetchone()
            if flight["seats"] < 1:
                raise HTTPException(status_code=409, detail=f"No seats left in {target}")

            upgrade_cost = round(float(flight["fare"]) - float(booking["fare_paid"]), 2)
            cur.execute(
                f"UPDATE flights SET {old_seat_col} = {old_seat_col} + 1, {new_seat_col} = {new_seat_col} - 1 WHERE id = %s",
                (booking["flight_id"],),
            )
            cur.execute(
                "UPDATE bookings SET cabin_class = %s, fare_paid = %s WHERE id = %s RETURNING *",
                (target, flight["fare"], booking_id),
            )
            updated = cur.fetchone()
            cur.execute(
                "INSERT INTO booking_events (booking_id, event_type, details) VALUES (%s, 'UPGRADED', %s)",
                (booking_id, f"{booking['cabin_class']} -> {target} (+{upgrade_cost})"),
            )
        conn.commit()
        return {**updated, "upgrade_cost": upgrade_cost}
