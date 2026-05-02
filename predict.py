import os
import pickle
import sqlite3
import pandas as pd
import logging
import sys
from datetime import datetime, timezone

DATA_DIR = os.environ.get("DATA_DIR", "./data")
DB_PATH = os.path.join(DATA_DIR, "census.db")
MODEL_PATH = os.path.join(DATA_DIR, "model.pkl")
LOG_FILE = os.path.join(DATA_DIR, "scheduler.log")

os.makedirs(DATA_DIR, exist_ok=True)

# Configure logging to use shared log file (append mode)
logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S',
    filename=LOG_FILE,
    filemode='a'  # Append to existing log
)

logger = logging.getLogger(__name__)

NUMERIC_FEATURES = [
    "age",
    "fnlwgt",
    "education_num",
    "capital_gain",
    "capital_loss",
    "hours_per_week",
]
CATEGORICAL_FEATURES = [
    "workclass",
    "education",
    "marital_status",
    "occupation",
    "relationship",
    "race",
    "sex",
    "native_country",
]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

BATCH_SIZE = 1000


def run_predictions():
    logger.info("[PREDICT] run_predictions() called")

    try:
        if not os.path.exists(MODEL_PATH):
            logger.warning(f"[PREDICT] Model not found at {MODEL_PATH}; skipping")
            return

        logger.info("[PREDICT] Loading model...")
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
        logger.info("[PREDICT] Model loaded")

        logger.info("[PREDICT] Connecting to database...")
        conn = sqlite3.connect(DB_PATH)

        # Find IDs that have not been predicted yet
        logger.info(f"[PREDICT] Querying unpredicted rows (limit {BATCH_SIZE})...")
        unpredicted = pd.read_sql(
            """
            SELECT i.id, i.age, i.workclass, i.fnlwgt, i.education, i.education_num,
                   i.marital_status, i.occupation, i.relationship, i.race, i.sex,
                   i.capital_gain, i.capital_loss, i.hours_per_week, i.native_country
            FROM input_data i
            LEFT JOIN predictions p ON i.id = p.id
            WHERE p.id IS NULL
            LIMIT ?
            """,
            conn,
            params=(BATCH_SIZE,),
        )

        logger.info(f"[PREDICT] Found {len(unpredicted)} unpredicted rows")

        if unpredicted.empty:
            logger.info("[PREDICT] No new rows to predict")
            conn.close()
            return

        logger.info(f"[PREDICT] Extracting {len(unpredicted)} rows, running model...")
        ids = unpredicted["id"].tolist()
        X = unpredicted[ALL_FEATURES]

        preds = model.predict(X)
        ts = datetime.now(timezone.utc).isoformat()

        logger.info(f"[PREDICT] Predictions made, preparing to insert {len(preds)} rows...")

        rows = [(int(row_id), int(pred), ts) for row_id, pred in zip(ids, preds)]

        logger.info(f"[PREDICT] Inserting predictions into database...")
        conn.executemany(
            "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
            rows,
        )
        conn.commit()
        logger.info(f"[PREDICT] Committed {len(rows)} rows to database")

        conn.close()
        logger.info(f"[PREDICT] SUCCESS - Predicted {len(rows)} rows at {ts}")
        print(f"✓ Predicted {len(rows)} rows")

    except Exception as e:
        logger.error(f"[PREDICT] ERROR: {type(e).__name__}: {str(e)}", exc_info=True)
        print(f"✗ Error in predict: {e}")


if __name__ == "__main__":
    run_predictions()
