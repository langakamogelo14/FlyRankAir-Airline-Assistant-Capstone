from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import inngest.fast_api
from backend.database import close_db, init_db
from backend.routers import bookings, flights, tickets
from backend.workflows.ticket_flow import inngest_client, triage_ticket_fn


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    close_db()


app = FastAPI(title="FlyRankAir Assistance API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(flights.router)
app.include_router(bookings.router)
app.include_router(tickets.router)

inngest.fast_api.serve(app, inngest_client, [triage_ticket_fn])


@app.get("/health")
def health():
    return {"status": "ok"}
