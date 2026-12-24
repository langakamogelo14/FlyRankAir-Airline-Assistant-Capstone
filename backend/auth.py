from fastapi import Header, HTTPException
import httpx
from backend.config import settings


async def get_current_user(
    authorization: str | None = Header(default=None),
    x_demo_user: str | None = Header(default=None),
) -> dict:
    # Local dev / Flet demo fallback when Supabase isn't configured
    if not settings.supabase_url or not settings.supabase_key:
        return {"user_id": x_demo_user or "demo-passenger", "role": "agent"}

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    token = authorization.split(" ", 1)[1].strip()
    async with httpx.AsyncClient(timeout=8.0) as client:
        resp = await client.get(
            f"{settings.supabase_url}/auth/v1/user",
            headers={
                "Authorization": f"Bearer {token}",
                "apikey": settings.supabase_key,
            },
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    data = resp.json()
    return {
        "user_id": data["id"],
        "role": data.get("user_metadata", {}).get("role", "passenger"),
    }
