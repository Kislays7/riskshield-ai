from fastapi import APIRouter, HTTPException, status

from app.schemas.transaction import (
    RiskAnalysis,
    RiskAnalysisRequest,
    Investigation,
    ReviewStatusUpdate,
    Transaction,
    TransactionCreate,
)
from app.services.investigator_service import investigator_service
from app.services.risk_service import ModelUnavailableError, risk_service
from app.services.transaction_service import transaction_service

router = APIRouter()


@router.get("/transactions", response_model=list[Transaction])
def list_transactions() -> list[Transaction]:
    return transaction_service.list()


@router.get("/transactions/{transaction_id}/investigation", response_model=Investigation)
def investigate_transaction(transaction_id: str) -> Investigation:
    transaction = transaction_service.get(transaction_id)

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return investigator_service.investigate(transaction)


@router.get("/transactions/{transaction_id}", response_model=Transaction)
def get_transaction(transaction_id: str) -> Transaction:
    transaction = transaction_service.get(transaction_id)

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return transaction


@router.get("/reviews", response_model=list[Transaction])
def list_review_queue() -> list[Transaction]:
    return transaction_service.list_review_queue()


@router.patch("/transactions/{transaction_id}/status", response_model=Transaction)
def update_review_status(
    transaction_id: str,
    payload: ReviewStatusUpdate,
) -> Transaction:
    transaction = transaction_service.update_status(
        transaction_id,
        payload.status,
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return transaction


@router.post(
    "/transactions",
    response_model=Transaction,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(payload: TransactionCreate) -> Transaction:
    try:
        return transaction_service.create(payload)
    except ModelUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error


@router.post("/risk/analyze", response_model=RiskAnalysis)
def analyze_risk(payload: RiskAnalysisRequest) -> RiskAnalysis:
    try:
        return risk_service.analyze(payload)
    except ModelUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
