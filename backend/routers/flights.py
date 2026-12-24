from fastapi import APIRouter
from psycopg.rows import dict_row
from backend.database import pool

router = APIRouter(prefix="/flights", tags=["flights"])


@router.get("")
def list_flights(origin: str | None = None, destination: str | None = None):
    query = "SELECT * FROM flights WHERE TRUE"
    params = []
    if origin:
        query += " AND UPPER(origin) = UPPER(%s)"
        params.append(origin)
    if destination:
        query += " AND UPPER(destination) = UPPER(%s)"
        params.append(destination)
    query += " ORDER BY departure_time ASC"

    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            return cur.fetchall()
