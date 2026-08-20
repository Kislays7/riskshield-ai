from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_transactions_are_available() -> None:
    response = client.get("/api/v1/transactions")
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_ml_risk_analysis() -> None:
    response = client.post("/api/v1/risk/analyze", json={
        "transaction_id": "txn_api_test", "user_id": "usr_api_test", "amount": 15_000,
        "timestamp": "2026-08-20T02:15:00Z", "merchant_category": "Digital Goods", "payment_method": "Card",
        "device_id": "dev_api_test", "location": "Mumbai", "account_age": 4, "failed_attempts": 3,
        "transactions_last_10min": 6, "average_transaction_amount": 900, "device_change": True,
        "location_change": True, "previous_chargebacks": 1,
    })
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["fraud_probability"] <= 1
    assert body["risk_factors"]


def test_review_queue_status_update_and_persistence() -> None:
    payload = {
        "transaction_id": "txn_review_queue_test", "user_id": "usr_review_queue_test", "amount": 25_000,
        "timestamp": "2026-08-20T02:15:00Z", "merchant_category": "Digital Goods", "payment_method": "Card",
        "device_id": "dev_review_queue_test", "location": "Mumbai", "account_age": 3, "failed_attempts": 5,
        "transactions_last_10min": 8, "transactions_last_hour": 14, "average_transaction_amount": 900,
        "device_change": True, "location_change": True, "distance_from_normal_location": 700,
        "unusual_transaction_time": True, "new_account_indicator": True, "previous_chargebacks": 2,
    }
    created = client.post("/api/v1/transactions", json=payload)
    assert created.status_code == 201
    transaction_id = created.json()["transaction_id"]
    queue = client.get("/api/v1/reviews")
    assert queue.status_code == 200
    assert transaction_id in {item["transaction_id"] for item in queue.json()}
    updated = client.patch(f"/api/v1/transactions/{transaction_id}/status", json={"status": "RESOLVED"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "RESOLVED"
    persisted = client.get(f"/api/v1/transactions/{transaction_id}")
    assert persisted.json()["status"] == "RESOLVED"


def test_local_investigation_response() -> None:
    transaction_id = client.get("/api/v1/transactions").json()[0]["transaction_id"]
    response = client.get(f"/api/v1/transactions/{transaction_id}/investigation")
    assert response.status_code == 200
    body = response.json()
    assert body["engine"] == "local_evidence"
    assert body["ai_generated"] is False
    assert body["evidence"]
