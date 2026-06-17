import math
import pandas as pd
from sqlalchemy.dialects.postgresql import insert as pg_insert
from db.connection import SessionLocal
from models.orm import (
    Ammo, Armor, Ash, Boss, Class_, Creature, Incantation, Item,
    Location, NPC, Shield, Sorcery, Spirit, Talisman, Weapon,
)

MODELS = {
    "ammos": Ammo,
    "armors": Armor,
    "ashes": Ash,
    "bosses": Boss,
    "classes": Class_,
    "creatures": Creature,
    "incantations": Incantation,
    "items": Item,
    "locations": Location,
    "npcs": NPC,
    "shields": Shield,
    "sorceries": Sorcery,
    "spirits": Spirit,
    "talismans": Talisman,
    "weapons": Weapon,
}


def _clean_record(record: dict) -> dict:
    cleaned = {}
    for k, v in record.items():
        if v is pd.NA:
            cleaned[k] = None
        elif isinstance(v, float) and math.isnan(v):
            cleaned[k] = None
        else:
            cleaned[k] = v
    return cleaned


def upsert_dataframe(session, model, df: pd.DataFrame) -> int:
    records = [_clean_record(row) for row in df.to_dict(orient="records")]
    if not records:
        return 0
    stmt = pg_insert(model.__table__).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],
        set_={col: stmt.excluded[col] for col in records[0] if col != "id"},
    )
    session.execute(stmt)
    session.commit()
    return len(records)


def load_all(dataframes: dict[str, pd.DataFrame]) -> None:
    session = SessionLocal()
    try:
        for entity, df in dataframes.items():
            model = MODELS[entity]
            count = upsert_dataframe(session, model, df)
            print(f"  Loaded {entity}: {count} rows")
    finally:
        session.close()
