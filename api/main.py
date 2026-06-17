from fastapi import FastAPI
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
