from __future__ import annotations

import json
from typing import Protocol

from app.core.database import get_connection
from app.schemas.transaction import ReviewStatus, Transaction


class TransactionRepository(Protocol):
    def list(self) -> list[Transaction]: ...
    def get(self, transaction_id: str) -> Transaction | None: ...
    def save(self, transaction: Transaction) -> Transaction: ...
    def list_review_queue(self) -> list[Transaction]: ...
    def update_status(self, transaction_id: str, status: ReviewStatus) -> Transaction | None: ...


class SQLiteTransactionRepository:
    @staticmethod
    def _deserialize(row: object) -> Transaction:
        return Transaction(**json.loads(row["transaction_json"]))  # type: ignore[index]

    def list(self) -> list[Transaction]:
        with get_connection() as connection:
            rows = connection.execute("SELECT transaction_json FROM transactions ORDER BY created_at DESC").fetchall()
        return [self._deserialize(row) for row in rows]

    def get(self, transaction_id: str) -> Transaction | None:
        with get_connection() as connection:
            row = connection.execute("SELECT transaction_json FROM transactions WHERE transaction_id = ?", (transaction_id,)).fetchone()
        return self._deserialize(row) if row else None

    def save(self, transaction: Transaction) -> Transaction:
        with get_connection() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO transactions (transaction_id, transaction_json, risk_score, risk_level, fraud_probability, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (transaction.transaction_id, json.dumps(transaction.model_dump(mode="json")), transaction.risk_score, transaction.risk_level, transaction.fraud_probability, transaction.status, transaction.timestamp.isoformat()),
            )
        return transaction

    def list_review_queue(self) -> list[Transaction]:
        with get_connection() as connection:
            rows = connection.execute("SELECT transaction_json FROM transactions WHERE status IN ('REVIEW', 'HELD') ORDER BY risk_score DESC, created_at DESC").fetchall()
        return [self._deserialize(row) for row in rows]

    def update_status(self, transaction_id: str, status: ReviewStatus) -> Transaction | None:
        transaction = self.get(transaction_id)
        if transaction is None:
            return None
        return self.save(transaction.model_copy(update={"status": status}))
