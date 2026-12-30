import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
from sklearn.metrics import accuracy_score
from app.config.settings import BASE_DIR
REPORTS_DIR = BASE_DIR / "ai_assets" / "integrity_reports"
def evaluate_model_robustness(
    dataset_rel_path: str = "ai_assets/datasets/network_traffic_sample.csv",
    model_rel_path: str = "ai_assets/models/intrusion_detector.joblib",
    noise_levels: list[float] | None = None,
) -> dict:
    """Measure model accuracy stability under controlled Gaussian feature perturbations."""
    if noise_levels is None:
        noise_levels = [0.05, 0.15, 0.30]
    dataset_path = (BASE_DIR / dataset_rel_path).resolve()
    model_path = (BASE_DIR / model_rel_path).resolve()
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    if not model_path.exists():
        raise FileNotFoundError(f"Model artifact not found: {model_path}")
    # Load dataset features and target labels
    rows = []
    labels = []
    with dataset_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        feature_cols = [col for col in (reader.fieldnames or []) if col != "is_malicious"]
        for row in reader:
            rows.append([float(row[col]) for col in feature_cols])
            labels.append(int(row["is_malicious"]))
    X = np.array(rows, dtype=float)
    y = np.array(labels, dtype=int)
    artifact = joblib.load(model_path)
    model = artifact["model"]
    clean_preds = model.predict(X)
    clean_accuracy = round(float(accuracy_score(y, clean_preds)), 4)
    rng = np.random.default_rng(seed=42)
    perturbation_results = []
    for sigma in noise_levels:
        noise = rng.normal(loc=0.0, scale=sigma, size=X.shape)
        X_perturbed = X + noise
        perturbed_preds = model.predict(X_perturbed)
        perturbed_acc = round(float(accuracy_score(y, perturbed_preds)), 4)
        acc_drop = round(clean_accuracy - perturbed_acc, 4)
        perturbation_results.append({
            "noise_sigma": sigma,
            "perturbed_accuracy": perturbed_acc,
            "accuracy_drop": acc_drop,
            "status": "PASS" if acc_drop <= 0.15 else "DEGRADED"
        })
    overall_robust = all(item["status"] == "PASS" for item in perturbation_results)
    report = {
        "evaluation_type": "gaussian_perturbation_robustness",
        "dataset": dataset_rel_path,
        "model": model_rel_path,
        "sample_count": len(y),
        "clean_accuracy": clean_accuracy,
        "overall_status": "ROBUST" if overall_robust else "VULNERABLE_TO_NOISE",
        "evaluations": perturbation_results,
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat()
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = REPORTS_DIR / "robustness_report.json"
    out_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
