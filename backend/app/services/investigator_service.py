"""Grounded, local-first investigation summaries for human risk reviewers."""

import json
import os

from app.schemas.transaction import Investigation, InvestigationEvidence, Transaction


class InvestigationService:
    def __init__(self) -> None:
        self.client = None
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and os.getenv("RISKSHIELD_ENABLE_OPENAI", "false").lower() == "true":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
            except ImportError:
                # The local engine remains the supported no-credits default.
                self.client = None
    def _evidence(self, transaction: Transaction) -> list[InvestigationEvidence]:
        entries: list[InvestigationEvidence] = []
        ratio = transaction.amount / max(transaction.average_transaction_amount, 1)
        if ratio > 1.8:
            entries.append(InvestigationEvidence(category="AMOUNT ANOMALY", severity="high" if ratio > 3 else "medium", detail=f"Amount is {ratio:.1f}× the historical average."))
        if transaction.device_change:
            entries.append(InvestigationEvidence(category="DEVICE ANOMALY", severity="high", detail="New device detected for this transaction."))
        if transaction.location_change:
            entries.append(InvestigationEvidence(category="LOCATION ANOMALY", severity="high" if transaction.distance_from_normal_location > 300 else "medium", detail=f"Location changed; {transaction.distance_from_normal_location:.0f} km from the normal location."))
        if transaction.transactions_last_10min >= 4 or transaction.transactions_last_hour >= 8:
            entries.append(InvestigationEvidence(category="PAYMENT VELOCITY", severity="high" if transaction.transactions_last_hour >= 10 else "medium", detail=f"{transaction.transactions_last_10min} transactions in 10 minutes; {transaction.transactions_last_hour} in one hour."))
        if transaction.failed_attempts >= 2:
            entries.append(InvestigationEvidence(category="FAILED ATTEMPTS", severity="medium", detail=f"{transaction.failed_attempts} failed payment attempts were observed."))
        if transaction.account_age < 21:
            entries.append(InvestigationEvidence(category="ACCOUNT AGE", severity="medium", detail=f"Account age is {transaction.account_age} days."))
        if transaction.previous_chargebacks:
            entries.append(InvestigationEvidence(category="CHARGEBACK HISTORY", severity="high", detail=f"Prior chargebacks recorded: {transaction.previous_chargebacks}."))
        if transaction.merchant_category == "Digital Goods":
            entries.append(InvestigationEvidence(category="MERCHANT RISK", severity="low", detail="Digital goods category has elevated synthetic-data model risk."))
        if transaction.unusual_transaction_time:
            entries.append(InvestigationEvidence(category="TRANSACTION TIMING", severity="low", detail="Transaction time is unusual for the account."))
        entries.append(InvestigationEvidence(category="MODEL EVIDENCE", severity=transaction.risk_level, detail=f"{transaction.model_name.replace('_', ' ')} estimated {transaction.fraud_probability:.1%} fraud probability at a {(transaction.decision_threshold * 100):.0f}% decision threshold."))
        return entries

    def _local_investigation(self, transaction: Transaction) -> Investigation:
        action = {"high": "HOLD", "medium": "REVIEW", "low": "APPROVE"}[transaction.risk_level]
        evidence = self._evidence(transaction)
        findings = [item.detail for item in evidence if item.category != "MODEL EVIDENCE"] or ["No elevated contextual anomalies were found."]
        return Investigation(
            transaction_id=transaction.transaction_id, risk_level=transaction.risk_level, risk_score=transaction.risk_score,
            fraud_probability=transaction.fraud_probability, status=transaction.status, model_name=transaction.model_name,
            decision_threshold=transaction.decision_threshold, engine="local_evidence", ai_generated=False,
            summary="Local RiskShield Investigation Engine assembled this evidence from the transaction and ML output. It is decision support for a human reviewer, not a fraud determination.",
            key_findings=findings[:5], recommended_action=action, confidence="HIGH" if transaction.risk_level == "high" else "MEDIUM" if transaction.risk_level == "medium" else "LOW", evidence=evidence,
        )

    def investigate(self, transaction: Transaction) -> Investigation:
        local = self._local_investigation(transaction)
        if self.client is None:
            return local
        prompt = json.dumps({"transaction_id": local.transaction_id, "risk_score": local.risk_score, "risk_level": local.risk_level, "evidence": [item.model_dump() for item in local.evidence]})
        try:
            response = self.client.responses.create(model="gpt-5.6-luna", instructions="Summarize only the supplied evidence. Return JSON with summary, key_findings, recommended_action, confidence. Never claim certainty.", input=prompt)
            result = json.loads(response.output_text)
            return local.model_copy(update={"engine": "openai", "ai_generated": True, "summary": result["summary"], "key_findings": result["key_findings"], "recommended_action": result["recommended_action"], "confidence": result["confidence"]})
        except Exception:
            return local


investigator_service = InvestigationService()
