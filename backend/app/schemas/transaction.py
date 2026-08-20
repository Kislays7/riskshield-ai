from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


RiskLevel = Literal["low", "medium", "high"]
ReviewStatus = Literal["APPROVED", "REVIEW", "HELD", "RESOLVED"]


class TransactionBase(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    user_id: str
    amount: float = Field(gt=0)
    timestamp: datetime
    merchant_category: str
    payment_method: str
    device_id: str
    location: str
    account_age: int = Field(ge=0, description="Account age in days")
    failed_attempts: int = Field(ge=0)
    transactions_last_10min: int = Field(ge=0)
    transactions_last_hour: int = Field(ge=0, default=0)
    average_transaction_amount: float = Field(ge=0)
    device_change: bool = False
    location_change: bool = False
    distance_from_normal_location: float = Field(ge=0, default=0)
    unusual_transaction_time: bool | None = None
    new_account_indicator: bool | None = None
    previous_chargebacks: int = Field(ge=0)
    fraud_label: bool | None = None


class TransactionCreate(TransactionBase):
    transaction_id: str


class Transaction(TransactionCreate):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())
    risk_score: int = Field(ge=0, le=100)
    risk_level: RiskLevel
    risk_reasons: list[str]
    fraud_probability: float = Field(ge=0, le=1)
    risk_factors: list[str]
    contextual_signals: list[str]
    status: ReviewStatus
    model_name: str
    decision_threshold: float = Field(ge=0, le=1)


class RiskAnalysisRequest(TransactionBase):
    transaction_id: str = "analysis-preview"


class RiskAnalysis(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    transaction_id: str
    risk_score: int = Field(ge=0, le=100)
    risk_level: RiskLevel
    reasons: list[str]
    fraud_probability: float = Field(ge=0, le=1)
    risk_factors: list[str]
    contextual_signals: list[str]
    recommendation: str
    model_name: str
    decision_threshold: float = Field(ge=0, le=1)


class ReviewStatusUpdate(BaseModel):
    status: ReviewStatus


class InvestigationEvidence(BaseModel):
    category: str
    severity: Literal["low", "medium", "high"]
    detail: str


class Investigation(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    transaction_id: str
    risk_level: RiskLevel
    risk_score: int
    fraud_probability: float
    status: ReviewStatus
    model_name: str
    decision_threshold: float
    engine: Literal["local_evidence", "openai"]
    summary: str
    key_findings: list[str]
    recommended_action: Literal["APPROVE", "REVIEW", "HOLD"]
    confidence: Literal["LOW", "MEDIUM", "HIGH"]
    evidence: list[InvestigationEvidence]
    ai_generated: bool
