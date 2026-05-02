import os
import pickle
import sqlite3
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

DATA_DIR = os.environ.get("DATA_DIR", "./data")
DB_PATH = os.path.join(DATA_DIR, "census.db")
MODEL_PATH = os.path.join(DATA_DIR, "model.pkl")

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


def main():
    print("Loading data from database...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM input_data", conn)
    conn.close()

    print(f"Loaded {len(df)} rows.")

    # Binary encode target
    df["target"] = (df["income"].str.contains(">50K")).astype(int)
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df["target"]

    print("Splitting data (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Build preprocessing pipelines
    numeric_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    preprocessor = ColumnTransformer(
        [
            ("num", numeric_pipe, NUMERIC_FEATURES),
            ("cat", categorical_pipe, CATEGORICAL_FEATURES),
        ]
    )

    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )

    print("Training LogisticRegression model...")
    model.fit(X_train, y_train)

    print("\nModel performance on test set:")
    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred, target_names=["<=50K", ">50K"]))

    print(f"\nSaving model to {MODEL_PATH}...")
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print("Done!")


if __name__ == "__main__":
    main()
