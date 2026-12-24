import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://127.0.0.1:8000"
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

_access_token: str | None = None
_user_email: str | None = None


def auth_enabled() -> bool:
    return bool(SUPABASE_URL and SUPABASE_KEY)


def get_user_email() -> str | None:
    return _user_email


def _headers() -> dict[str, str]:
    if _access_token:
        return {"Authorization": f"Bearer {_access_token}"}
    return {"X-Demo-User": "demo-passenger"}


def sign_in(email: str, password: str) -> dict:
    global _access_token, _user_email
    r = requests.post(
        f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
        headers={"apikey": SUPABASE_KEY, "Content-Type": "application/json"},
        json={"email": email, "password": password},
        timeout=10,
    )
    if r.status_code != 200:
        detail = r.json().get("error_description") or r.json().get("msg") or r.text
        raise RuntimeError(detail)
    data = r.json()
    _access_token = data["access_token"]
    _user_email = data.get("user", {}).get("email", email)
    return data


def sign_up(email: str, password: str) -> dict:
    global _access_token, _user_email
    r = requests.post(
        f"{SUPABASE_URL}/auth/v1/signup",
        headers={"apikey": SUPABASE_KEY, "Content-Type": "application/json"},
        json={"email": email, "password": password},
        timeout=10,
    )
    if r.status_code not in (200, 201):
        detail = r.json().get("msg") or r.json().get("error_description") or r.text
        raise RuntimeError(detail)
    data = r.json()
    if data.get("access_token"):
        _access_token = data["access_token"]
        _user_email = data.get("user", {}).get("email", email)
    return data


def sign_out() -> None:
    global _access_token, _user_email
    _access_token = None
    _user_email = None


def get_flights(origin: str = "", destination: str = ""):
    params = {}
    if origin:
        params["origin"] = origin
    if destination:
        params["destination"] = destination
    r = requests.get(f"{BASE_URL}/flights", params=params, headers=_headers(), timeout=10)
    r.raise_for_status()
    return r.json()


def book_flight(flight_id: int, cabin_class: str = "ECONOMY"):
    r = requests.post(
        f"{BASE_URL}/bookings",
        json={"flight_id": flight_id, "cabin_class": cabin_class},
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


def get_bookings():
    r = requests.get(f"{BASE_URL}/bookings", headers=_headers(), timeout=10)
    r.raise_for_status()
    return r.json()


def preview_cancel(booking_id: int):
    r = requests.get(
        f"{BASE_URL}/bookings/{booking_id}/cancel-preview",
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


def cancel_booking(booking_id: int):
    r = requests.post(
        f"{BASE_URL}/bookings/{booking_id}/cancel",
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


def upgrade_booking(booking_id: int):
    r = requests.post(
        f"{BASE_URL}/bookings/{booking_id}/upgrade",
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return r.json()


def submit_ticket(message: str):
    r = requests.post(
        f"{BASE_URL}/tickets",
        json={"message": message},
        headers=_headers(),
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def get_analytics():
    r = requests.get(f"{BASE_URL}/tickets/analytics", headers=_headers(), timeout=10)
    r.raise_for_status()
    return r.json()