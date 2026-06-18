import sys
import pandas as pd

from db.connection import SessionLocal
from etl.extract import ENTITY_FILES, DATA_DIR
from etl.transform import TRANSFORMERS
from etl.load import MODELS, upsert_dataframe


def process_entity(session, entity: str) -> int:
    """Extract, transform, and load a single entity. Returns rows loaded."""
    path = DATA_DIR / ENTITY_FILES[entity]
    df = pd.read_csv(path)
    df = TRANSFORMERS[entity](df)
    return upsert_dataframe(session, MODELS[entity], df)


def run_pipeline(session) -> tuple[list[str], list[str]]:
    """Process every entity in isolation.

    Returns (loaded, failed) lists of entity names. A failure in one entity
    is caught, logged, and rolled back so the rest still load.
    """
    loaded, failed = [], []
    for entity in ENTITY_FILES:
        try:
            count = process_entity(session, entity)
            session.commit()
            loaded.append(entity)
            print(f"  Loaded {entity}: {count} rows")
        except Exception as exc:
            session.rollback()
            failed.append(entity)
            print(f"  FAILED {entity}: {type(exc).__name__}: {exc}")
    return loaded, failed


def run():
    print("=== ETL Pipeline Starting ===\n")
    session = SessionLocal()
    try:
        loaded, failed = run_pipeline(session)
    finally:
        session.close()

    total = len(ENTITY_FILES)
    print(f"\n=== ETL Pipeline Complete: Loaded {len(loaded)}/{total} entities ===")
    if failed:
        print(f"Failed: {', '.join(failed)}")
        sys.exit(1)


if __name__ == "__main__":
    run()
