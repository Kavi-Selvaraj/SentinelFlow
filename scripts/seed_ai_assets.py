import csv
import joblib
import numpy as np
from pathlib import Path
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "ai_assets" / "datasets" / "network_traffic_sample.csv"
MODEL_PATH = BASE_DIR / "ai_assets" / "models" / "intrusion_detector.joblib"
def seed_assets() -> dict:
    """Generate a synthetic network traffic dataset and train a baseline classifier."""
    DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Generate 200 synthetic samples with 6 numerical features (lightweight for 8GB RAM)
    X, y = make_classification(
        n_samples=200,
        n_features=6,
        n_informative=4,
        n_redundant=1,
        random_state=42
    )
    feature_names = [
        "packet_rate",
        "byte_count",
        "syn_flag_ratio",
        "failed_logins",
        "session_duration",
        "port_entropy"
    ]
    # Write dataset to CSV
    with DATASET_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(feature_names + ["is_malicious"])
        for features, label in zip(X, y):
            row = [round(float(val), 6) for val in features] + [int(label)]
            writer.writerow(row)
    # Train and evaluate baseline LogisticRegression model
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    model = LogisticRegression(random_state=42)
    model.fit(X_train, y_train)
    baseline_acc = round(float(accuracy_score(y_test, model.predict(X_test))), 4)
    artifact = {
        "model": model,
        "feature_names": feature_names,
        "baseline_accuracy": baseline_acc
    }
    joblib.dump(artifact, MODEL_PATH)
    return {
        "dataset_path": str(DATASET_PATH),
        "model_path": str(MODEL_PATH),
        "baseline_accuracy": baseline_acc
    }
if __name__ == "__main__":
    info = seed_assets()
    print("Seeded AI assets:", info)
