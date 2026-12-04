from pathlib import Path

import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    mean_absolute_error,
    root_mean_squared_error,
    r2_score
)


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ml"
    / "occupancy_dataset.parquet"
)

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "occupancy_model.joblib"
)

PREDICTIONS_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ml"
    / "occupancy_predictions.parquet"
)

FEATURES = [
    "property_id",
    "month",
    "day_of_week",
    "is_weekend",
    "temperature_max",
    "temperature_min",
    "precipitation_mm"
]

TARGET = "occupancy_rate"


# ==========================================
# LOAD DATASET
# ==========================================

def load_dataset():

    df = pd.read_parquet(DATASET_PATH)

    df["date"] = pd.to_datetime(df["date"])

    return df


# ==========================================
# TRAIN-TEST SPLIT
# ==========================================

def split_dataset(df):

    train = df[df["date"] < "2025-01-01"].copy()

    test = df[df["date"] >= "2025-01-01"].copy()

    X_train = train[FEATURES]
    y_train = train[TARGET]

    X_test = test[FEATURES]
    y_test = test[TARGET]

    return X_train, X_test, y_train, y_test


# ==========================================
# BUILD RANDOM FOREST MODEL
# ==========================================

def build_model():

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "property",
                OneHotEncoder(handle_unknown="ignore"),
                ["property_id"]
            )
        ],
        remainder="passthrough"
    )

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_leaf=10,
        random_state=42,
        n_jobs=-1
    )

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    return pipeline


# ==========================================
# MODEL EVALUATION
# ==========================================

def evaluate_model(y_test, predictions):

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = root_mean_squared_error(
        y_test,
        predictions
    )

    r2 = r2_score(
        y_test,
        predictions
    )

    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2:   {r2:.4f}")

    return mae, rmse, r2


# ==========================================
# MAIN
# ==========================================

def main():

    df = load_dataset()

    X_train, X_test, y_train, y_test = (
        split_dataset(df)
    )

    print("--- DATASET SPLIT ---")

    print(f"Training records: {len(X_train)}")
    print(f"Test records: {len(X_test)}")

    # Baseline model

    print("\n--- BASELINE MODEL ---")

    baseline_predictions = [
        y_train.mean()
    ] * len(y_test)

    evaluate_model(
        y_test,
        baseline_predictions
    )

    # Random Forest training

    print("\nTraining Random Forest...")

    model = build_model()

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    # Model evaluation

    print("\n--- RANDOM FOREST RESULTS ---")

    evaluate_model(y_test, predictions)

    # Create predictions dataset

    results = pd.DataFrame({
        "date": df.loc[X_test.index, "date"],
        "property_id": X_test["property_id"],
        "actual_occupancy": y_test,
        "predicted_occupancy": predictions
    })

    results["absolute_error"] = (
        results["actual_occupancy"]
        - results["predicted_occupancy"]
    ).abs()

    print("\n--- SAMPLE PREDICTIONS ---")

    print(
        results.head(10).to_string(index=False)
    )

    # Create output directories

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    PREDICTIONS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save trained model

    joblib.dump(model, MODEL_PATH)

    # Save predictions

    results.to_parquet(
        PREDICTIONS_PATH,
        index=False
    )

    print("\n--- OUTPUT FILES ---")

    print(f"Model saved to: {MODEL_PATH}")

    print(f"Predictions saved to: {PREDICTIONS_PATH}")

    print(f"Saved predictions: {len(results)}")

    print("\nMachine Learning pipeline completed successfully.")


if __name__ == "__main__":
    main()