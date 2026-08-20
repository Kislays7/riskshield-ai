from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.repositories.transaction_repository import SQLiteTransactionRepository, TransactionRepository
from app.schemas.transaction import ReviewStatus, Transaction, TransactionCreate
from app.services.risk_service import ModelUnavailableError, risk_service


def _seed_payloads() -> list[TransactionCreate]:
    now = datetime.now(timezone.utc)
    return [
        TransactionCreate(transaction_id="txn_demo_10284", user_id="usr_8921", amount=18450, timestamp=now - timedelta(minutes=3), merchant_category="Electronics", payment_method="Card", device_id="dev_new_17", location="Mumbai", account_age=6, failed_attempts=4, transactions_last_10min=7, transactions_last_hour=12, average_transaction_amount=1200, device_change=True, location_change=True, distance_from_normal_location=620, unusual_transaction_time=True, new_account_indicator=True, previous_chargebacks=1),
        TransactionCreate(transaction_id="txn_demo_10283", user_id="usr_4088", amount=1299, timestamp=now - timedelta(minutes=8), merchant_category="Food & Dining", payment_method="UPI", device_id="dev_224", location="Bengaluru", account_age=380, failed_attempts=0, transactions_last_10min=1, transactions_last_hour=2, average_transaction_amount=1100, previous_chargebacks=0),
        TransactionCreate(transaction_id="txn_demo_10282", user_id="usr_1542", amount=7200, timestamp=now - timedelta(minutes=16), merchant_category="Travel", payment_method="Card", device_id="dev_771", location="Delhi", account_age=32, failed_attempts=1, transactions_last_10min=3, transactions_last_hour=5, average_transaction_amount=2300, device_change=True, previous_chargebacks=0),
        TransactionCreate(transaction_id="txn_demo_10281", user_id="usr_7254", amount=540, timestamp=now - timedelta(minutes=27), merchant_category="Groceries", payment_method="Wallet", device_id="dev_388", location="Pune", account_age=210, failed_attempts=0, transactions_last_10min=1, transactions_last_hour=2, average_transaction_amount=760, previous_chargebacks=0),
        TransactionCreate(transaction_id="txn_demo_10280", user_id="usr_9377", amount=9800, timestamp=now - timedelta(minutes=41), merchant_category="Digital Goods", payment_method="Card", device_id="dev_912", location="Kolkata", account_age=9, failed_attempts=3, transactions_last_10min=4, transactions_last_hour=8, average_transaction_amount=1600, location_change=True, distance_from_normal_location=490, new_account_indicator=True, previous_chargebacks=0),
    ]


def _initial_status(risk_level: str) -> ReviewStatus:
    return {"low": "APPROVED", "medium": "REVIEW", "high": "HELD"}[risk_level]  # type: ignore[return-value]


class TransactionService:
    def __init__(self, repository: TransactionRepository | None = None) -> None:
        self.repository = repository or SQLiteTransactionRepository()
        if not self.repository.list():
            for payload in _seed_payloads():
                try:
                    self.create(payload)
                except ModelUnavailableError:
                    break

    def list(self) -> list[Transaction]:
        return self.repository.list()

    def get(self, transaction_id: str) -> Transaction | None:
        return self.repository.get(transaction_id)

    def list_review_queue(self) -> list[Transaction]:
        return self.repository.list_review_queue()

    def create(self, payload: TransactionCreate) -> Transaction:
        analysis = risk_service.analyze(payload)
        return self.repository.save(Transaction(
            **payload.model_dump(), risk_score=analysis.risk_score, risk_level=analysis.risk_level,
            risk_reasons=analysis.reasons, fraud_probability=analysis.fraud_probability, risk_factors=analysis.risk_factors,
            contextual_signals=analysis.contextual_signals, status=_initial_status(analysis.risk_level),
            model_name=analysis.model_name, decision_threshold=analysis.decision_threshold,
        ))

    def update_status(self, transaction_id: str, review_status: ReviewStatus) -> Transaction | None:
        return self.repository.update_status(transaction_id, review_status)


transaction_service = TransactionService()
