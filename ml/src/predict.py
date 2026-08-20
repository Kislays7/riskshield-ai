"""Prediction utilities for the persisted RiskShield ML artifact."""

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "artifacts" / "risk_model.joblib"


def load_model(model_path: Path = DEFAULT_MODEL_PATH) -> dict[str, Any]:
    if not model_path.exists():
        raise FileNotFoundError(f"Risk model artifact is missing at {model_path}. Run `python -m ml.src.train` first.")
    return joblib.load(model_path)


def probability_to_risk_score(probability: float) -> int:
    return max(0, min(100, round(probability * 100)))


def risk_level_from_score(score: int, low_threshold: int = 30, medium_threshold: int = 70) -> str:
    if score <= low_threshold:
        return "low"
    if score <= medium_threshold:
        return "medium"
    return "high"


def predict_transaction(transaction: dict[str, Any], artifact: dict[str, Any] | None = None) -> dict[str, Any]:
    loaded_artifact = artifact or load_model()
    probability = float(loaded_artifact["model"].predict_proba(pd.DataFrame([transaction]))[0, 1])
    score = probability_to_risk_score(probability)
    return {"fraud_probability": probability, "risk_score": score, "risk_level": risk_level_from_score(score), "decision_threshold": loaded_artifact.get("selected_threshold", 0.5)}
