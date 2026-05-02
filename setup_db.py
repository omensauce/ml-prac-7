import os
import sqlite3
import pandas as pd
from ucimlrepo import fetch_ucirepo

DATA_DIR = os.environ.get("DATA_DIR", "./data")
DB_PATH = os.path.join(DATA_DIR, "census.db")

DDL = """
CREATE TABLE IF NOT EXISTS input_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    age INTEGER,
    workclass TEXT,
    fnlwgt INTEGER,
    education TEXT,
    education_num INTEGER,
    marital_status TEXT,
    occupation TEXT,
    relationship TEXT,
    race TEXT,
    sex TEXT,
    capital_gain INTEGER,
    capital_loss INTEGER,
    hours_per_week INTEGER,
    native_country TEXT,
    income TEXT
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,
    prediction INTEGER,
    prediction_timestamp TEXT,
    FOREIGN KEY (id) REFERENCES input_data(id)
);
"""


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create tables
    cur.executescript(DDL)
    conn.commit()

    # Idempotency guard: skip if data already loaded
    count = cur.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    if count > 0:
        print(f"input_data already has {count} rows, skipping download.")
        conn.close()
        return

    # Fetch dataset
    print("Fetching Census Income dataset from UCI...")
    dataset = fetch_ucirepo(id=2)
    X = dataset.data.features
    y = dataset.data.targets

    df = pd.concat([X, y], axis=1)

    # Normalize column names
    df.columns = [
        "age",
        "workclass",
        "fnlwgt",
        "education",
        "education_num",
        "marital_status",
        "occupation",
        "relationship",
        "race",
        "sex",
        "capital_gain",
        "capital_loss",
        "hours_per_week",
        "native_country",
        "income",
    ]

    # Strip whitespace from string columns
    str_cols = df.select_dtypes("object").columns
    df[str_cols] = df[str_cols].apply(lambda c: c.str.strip())

    # Insert into database
    df.to_sql("input_data", conn, if_exists="append", index=False)
    print(f"Inserted {len(df)} rows into input_data.")

    conn.close()


if __name__ == "__main__":
    main()
