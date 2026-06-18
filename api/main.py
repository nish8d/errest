import os

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from db.connection import get_db
from api.routes import (
    weapons, armors, shields, ammos, items, bosses,
    creatures, npcs, locations, classes, sorceries,
    incantations, ashes, spirits, talismans,
)

app = FastAPI(
    title="Elden Ring API",
    description="REST API for Elden Ring game data",
    version="1.0.0",
)

origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "*").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weapons.router)
app.include_router(armors.router)
app.include_router(shields.router)
app.include_router(ammos.router)
app.include_router(items.router)
app.include_router(bosses.router)
app.include_router(creatures.router)
app.include_router(npcs.router)
app.include_router(locations.router)
app.include_router(classes.router)
app.include_router(sorceries.router)
app.include_router(incantations.router)
app.include_router(ashes.router)
app.include_router(spirits.router)
app.include_router(talismans.router)


@app.get("/")
def root():
    return {"message": "Elden Ring API", "docs": "/docs"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception:
        # Return 503 so load balancers / orchestrators detect the DB outage
        # from the status code, not just the body.
        return JSONResponse(status_code=503, content={"status": "degraded"})
