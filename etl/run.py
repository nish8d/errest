from etl.extract import extract_all
from etl.transform import transform_all
from etl.load import load_all


def run():
    print("=== ETL Pipeline Starting ===")

    print("\n[1/3] Extracting...")
    raw = extract_all()

    print("\n[2/3] Transforming...")
    clean = transform_all(raw)

    print("\n[3/3] Loading...")
    load_all(clean)

    print("\n=== ETL Pipeline Complete ===")


if __name__ == "__main__":
    run()
