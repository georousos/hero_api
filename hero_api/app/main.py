from fastapi import FastAPI
from contextlib import asynccontextmanager

from .db import create_db_and_tables
from .routers import auth, heroes, missions


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Τρέχει κατά την εκκίνηση — δημιουργεί τους πίνακες"""
    create_db_and_tables()
    yield


app = FastAPI(
    title="Secure Hero Missions API",
    description="REST API για διαχείριση υπερηρώων και αποστολών",
    version="1.0.0",
    lifespan=lifespan
)

# Σύνδεση routers
app.include_router(auth.router)
app.include_router(heroes.router)
app.include_router(missions.router)


@app.get("/")
def root():
    return {"message": "Welcome to the Hero Missions API!"}