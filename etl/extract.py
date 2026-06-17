import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "elden-ring-data"

ENTITY_FILES = {
    "ammos": "ammos.csv",
    "armors": "armors.csv",
    "ashes": "ashes.csv",
    "bosses": "bosses.csv",
    "classes": "classes.csv",
    "creatures": "creatures.csv",
    "incantations": "incantations.csv",
    "items": "items.csv",
    "locations": "locations.csv",
    "npcs": "npcs.csv",
    "shields": "shields.csv",
    "sorceries": "sorceries.csv",
    "spirits": "spirits.csv",
    "talismans": "talismans.csv",
    "weapons": "weapons.csv",
}


def extract_all() -> dict[str, pd.DataFrame]:
    dataframes = {}
    for entity, filename in ENTITY_FILES.items():
        path = DATA_DIR / filename
        df = pd.read_csv(path)
        print(f"  Extracted {entity}: {len(df)} rows, columns: {list(df.columns)}")
        dataframes[entity] = df
    return dataframes
