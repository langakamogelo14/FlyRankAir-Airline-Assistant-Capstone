from psycopg_pool import ConnectionPool
from backend.config import settings

pool = ConnectionPool(conninfo=settings.database_url, min_size=1, max_size=10, open=False)


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS flights (
    id SERIAL PRIMARY KEY,
    flight_number TEXT NOT NULL UNIQUE,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    departure_time TIMESTAMPTZ NOT NULL,
    economy_fare NUMERIC(10, 2) NOT NULL,
    premium_fare NUMERIC(10, 2) NOT NULL,
    business_fare NUMERIC(10, 2) NOT NULL,
    first_fare NUMERIC(10, 2) NOT NULL,
    available_economy INT NOT NULL DEFAULT 20,
    available_premium INT NOT NULL DEFAULT 8,
    available_business INT NOT NULL DEFAULT 4,
    available_first INT NOT NULL DEFAULT 2
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    flight_id INT NOT NULL REFERENCES flights(id),
    cabin_class TEXT NOT NULL CHECK (cabin_class IN ('ECONOMY', 'PREMIUM_ECONOMY', 'BUSINESS', 'FIRST')),
    fare_paid NUMERIC(10, 2) NOT NULL,
    status TEXT NOT NULL DEFAULT 'CONFIRMED' CHECK (status IN ('CONFIRMED', 'CANCELLED')),
    cancellation_fee NUMERIC(10, 2) DEFAULT 0,
    refund_amount NUMERIC(10, 2) DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cancelled_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS booking_events (
    id SERIAL PRIMARY KEY,
    booking_id INT NOT NULL REFERENCES bookings(id),
    event_type TEXT NOT NULL,
    details TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tickets (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    message TEXT NOT NULL,
    category TEXT NOT NULL,
    urgency TEXT NOT NULL,
    confidence NUMERIC(4, 3) NOT NULL,
    reason TEXT NOT NULL,
    node_path TEXT[] NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""


SEED_FLIGHTS_SQL = """
INSERT INTO flights (
    flight_number, origin, destination, departure_time,
    economy_fare, premium_fare, business_fare, first_fare
)
VALUES
    ('SA101', 'JNB', 'CPT', NOW() + INTERVAL '10 days', 1200, 2100, 4200, 7500),
    ('SA202', 'CPT', 'DUR', NOW() + INTERVAL '3 days',  1500, 2400, 4800, 8200),
    ('SA303', 'JNB', 'DUR', NOW() + INTERVAL '12 hours', 950, 1750, 3500, 6200),
    ('SA404', 'JNB', 'PLZ', NOW() + INTERVAL '1 hour',  1100, 1950, 3900, 6800)
ON CONFLICT (flight_number) DO NOTHING;
"""


def init_db() -> None:
    pool.open()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(SCHEMA_SQL)
            cur.execute(SEED_FLIGHTS_SQL)
        conn.commit()


def close_db() -> None:
    pool.close()
