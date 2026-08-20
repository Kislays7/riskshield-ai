"""Train, compare, evaluate, and persist the RiskShield baseline models."""

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.src.evaluate import evaluate_model, metrics_at_threshold
from ml.src.preprocess import TARGET_COLUMN, build_preprocessor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "data" / "synthetic_transactions.csv"
ARTIFACT_DIR = PROJECT_ROOT / "ml" / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "risk_model.joblib"
METRICS_PATH = ARTIFACT_DIR / "evaluation_metrics.json"
THRESHOLDS = [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]


def train_model(dataset_path: Path = DATASET_PATH) -> dict[str, object]:
    dataframe = pd.read_csv(dataset_path)
    features = dataframe.drop(columns=[TARGET_COLUMN])
    labels = dataframe[TARGET_COLUMN].astype(int)
    train_features, test_features, train_labels, test_labels = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )
    candidates = {
        "logistic_regression": LogisticRegression(max_iter=1_000, class_weight="balanced", random_state=42),
        "random_forest": RandomForestClassifier(
            n_estimators=250, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(max_iter=250, learning_rate=0.06, max_leaf_nodes=20, l2_regularization=1.0, random_state=42),
    }
    candidate_metrics: dict[str, dict[str, object]] = {}
    trained_models: dict[str, Pipeline] = {}
    for name, classifier in candidates.items():
        pipeline = Pipeline([("preprocessor", clone(build_preprocessor())), ("classifier", classifier)])
        pipeline.fit(train_features, train_labels)
        baseline_metrics = evaluate_model(pipeline, test_features, test_labels)
        probabilities = pipeline.predict_proba(test_features)[:, 1]
        threshold_metrics = {str(value): metrics_at_threshold(test_labels, probabilities, value) for value in THRESHOLDS}
        baseline_metrics["threshold_metrics"] = threshold_metrics
        candidate_metrics[name] = baseline_metrics
        trained_models[name] = pipeline

    selected_name = max(candidate_metrics, key=lambda name: candidate_metrics[name]["pr_auc"])
    selected_threshold_metrics = candidate_metrics[selected_name]["threshold_metrics"]
    selected_threshold, selected_at_threshold = max(
        [(float(value), metrics) for value, metrics in selected_threshold_metrics.items()],
        key=lambda item: item[1]["f1"],
    )
    artifact = {
        "model": trained_models[selected_name], "model_name": selected_name,
        "metrics": candidate_metrics[selected_name], "candidate_metrics": candidate_metrics,
        "train_samples": len(train_features), "test_samples": len(test_features), "selected_threshold": selected_threshold,
        "selected_threshold_metrics": selected_at_threshold, "fraud_percentage": float(labels.mean() * 100),
    }
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps({key: value for key, value in artifact.items() if key != "model"}, indent=2), encoding="utf-8")
    return artifact


if __name__ == "__main__":
    result = train_model()
    print(f"Selected model: {result['model_name']}")
    print(f"Training samples: {result['train_samples']}; test samples: {result['test_samples']}")
    print(f"Selected threshold: {result['selected_threshold']} -> {json.dumps(result['selected_threshold_metrics'])}")
    for name, metrics in result["candidate_metrics"].items():
        print(f"{name}: {json.dumps(metrics)}")
