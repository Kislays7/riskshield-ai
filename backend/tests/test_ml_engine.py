from app.services.risk_service import risk_service
from app.schemas.transaction import RiskAnalysisRequest
from ml.src.predict import load_model, probability_to_risk_score, risk_level_from_score
from ml.src.preprocess import build_preprocessor


SAMPLE_TRANSACTION = {
    "transaction_id": "txn_test_001", "user_id": "usr_test_001", "amount": 12_000,
    "timestamp": "2026-08-20T02:15:00Z", "merchant_category": "Digital Goods", "payment_method": "Card",
    "device_id": "dev_test_001", "location": "Mumbai", "account_age": 5, "failed_attempts": 4,
    "transactions_last_10min": 7, "average_transaction_amount": 1_000, "device_change": True,
    "location_change": True, "previous_chargebacks": 1,
}


def test_preprocessing_pipeline_handles_transaction_features() -> None:
    import pandas as pd

    transformed = build_preprocessor().fit_transform(pd.DataFrame([SAMPLE_TRANSACTION, SAMPLE_TRANSACTION]))
    assert transformed.shape[0] == 2


def test_model_loads_and_predicts() -> None:
    artifact = load_model()
    analysis = risk_service.analyze(RiskAnalysisRequest(**SAMPLE_TRANSACTION))
    assert artifact["model_name"] in {"logistic_regression", "random_forest"}
    assert artifact["selected_threshold"] in {0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8}
    assert 0 <= analysis.fraud_probability <= 1
    assert 0 <= analysis.risk_score <= 100
    assert analysis.risk_factors


def test_risk_score_and_level_conversion() -> None:
    assert probability_to_risk_score(0.876) == 88
    assert risk_level_from_score(29) == "low"
    assert risk_level_from_score(30) == "medium"
    assert risk_level_from_score(70) == "high"
    assert risk_level_from_score(70, low_threshold=25, medium_threshold=60) == "high"
