import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.src.predict import load_model, probability_to_risk_score, risk_level_from_score

from app.core.config import get_settings
from app.schemas.transaction import RiskAnalysis, RiskAnalysisRequest


class ModelUnavailableError(RuntimeError):
    """The local development model has not been trained yet."""


class RiskService:
    """ML-backed risk scoring with feature-informed, deterministic explanations."""

    def __init__(self) -> None:
        self._artifact: dict | None = None

    def _model_artifact(self) -> dict:
        if self._artifact is None:
            try:
                self._artifact = load_model()
            except FileNotFoundError as error:
                raise ModelUnavailableError(str(error)) from error
        return self._artifact

    def _risk_factors(self, transaction: RiskAnalysisRequest, artifact: dict) -> list[str]:
        classifier = artifact["model"].named_steps["classifier"]
        columns = artifact["model"].named_steps["preprocessor"].named_steps["columns"]
        feature_names = columns.get_feature_names_out()
        coefficients = getattr(classifier, "coef_", [[1] * len(feature_names)])[0]
        importance = {name: abs(float(weight)) for name, weight in zip(feature_names, coefficients)}
        candidates: list[tuple[str, str]] = []
        amount_ratio = transaction.amount / max(transaction.average_transaction_amount, 1)
        if amount_ratio > 1.8:
            candidates.append(("amount", f"Amount is {amount_ratio:.1f}x the user's historical average."))
        if transaction.device_change:
            candidates.append(("device_change", "Device change detected."))
        if transaction.location_change:
            candidates.append(("location_change", "Location change detected."))
        if transaction.failed_attempts >= 2:
            candidates.append(("failed_attempts", f"{transaction.failed_attempts} failed payment attempts detected."))
        if transaction.transactions_last_10min >= 4:
            candidates.append(("transactions_last_10min", f"{transaction.transactions_last_10min} transactions within 10 minutes."))
        if transaction.previous_chargebacks:
            candidates.append(("previous_chargebacks", "Previous chargeback history detected."))
        if transaction.account_age < 21:
            candidates.append(("account_age", "Account has limited transaction history."))
        if transaction.merchant_category == "Digital Goods":
            candidates.append(("merchant_category", "Merchant category is associated with elevated synthetic-data risk."))
        def rank(candidate: tuple[str, str]) -> float:
            key = candidate[0]
            return max((weight for name, weight in importance.items() if key in name), default=0.0)
        factors = [message for _, message in sorted(candidates, key=rank, reverse=True)[:3]]
        return factors or ["No elevated transaction feature signals were detected."]

    def _contextual_signals(self, transaction: RiskAnalysisRequest) -> list[str]:
        signals: list[str] = []
        if transaction.location_change:
            signals.append(f"Location change; {transaction.distance_from_normal_location:.0f} km from normal location.")
        if transaction.unusual_transaction_time:
            signals.append("Transaction occurred at an unusual time for this account.")
        if transaction.new_account_indicator or transaction.account_age < 21:
            signals.append(f"New-account signal: account age is {transaction.account_age} days.")
        if transaction.transactions_last_hour >= 8:
            signals.append(f"High one-hour velocity: {transaction.transactions_last_hour} transactions.")
        return signals

    def analyze(self, transaction: RiskAnalysisRequest) -> RiskAnalysis:
        artifact = self._model_artifact()
        model = artifact["model"]
        probability = float(model.predict_proba(pd.DataFrame([transaction.model_dump()]))[0, 1])
        score = probability_to_risk_score(probability)
        settings = get_settings()
        risk_level = risk_level_from_score(score, settings.risk_low_threshold, settings.risk_medium_threshold)
        factors = self._risk_factors(transaction, artifact)
        contextual_signals = self._contextual_signals(transaction)
        recommendation = {
            "high": "Hold for human investigation; this prototype does not permanently block payments.",
            "medium": "Send for additional review before completing the payment decision.",
            "low": "Approve automatically while continuing standard monitoring.",
        }[risk_level]
        return RiskAnalysis(
            transaction_id=transaction.transaction_id,
            risk_score=score,
            risk_level=risk_level,
            reasons=factors,
            fraud_probability=probability,
            risk_factors=factors,
            contextual_signals=contextual_signals,
            recommendation=recommendation,
            model_name=artifact["model_name"],
            decision_threshold=float(artifact.get("selected_threshold", 0.5)),
        )


risk_service = RiskService()
