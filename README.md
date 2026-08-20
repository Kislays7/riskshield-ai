# RiskShield AI

**Agentic Payment Risk Intelligence** — *Detect. Explain. Investigate. Decide.*

RiskShield AI is a hackathon decision-support prototype for payment-risk operations. It scores a transaction with an explainable scikit-learn model, turns grounded signals into investigation evidence, and gives a human reviewer a durable review queue.

> All records and labels in this repository are synthetic development data. They are not Razorpay data, production payment data, or real customer data. RiskShield is not production-ready fraud detection and never makes a final fraud determination.

## Problem and solution

Payment reviewers need to quickly identify suspicious behaviours without treating a probability as proof. RiskShield combines a baseline ML probability with concrete transaction evidence, recommends `APPROVE`, `REVIEW`, or `HOLD`, and leaves the final decision with a reviewer.

## Architecture

```text
React / Vite dashboard
        │ REST
FastAPI routes → services → repository interface → SQLite
        │                    │
        └→ sklearn pipeline  └→ review status persistence
              │
              └→ Local RiskShield Investigation Engine
```

See [architecture.md](docs/architecture.md) for a detailed flow.

## ML approach

The reproducible generator creates 10,000 synthetic transactions (6.24% synthetic fraud labels). The persisted sklearn pipeline handles missing values, numeric scaling, categorical encoding, boolean features, amount-to-average ratio, time-derived features, device/location change, velocity, distance, and chargeback history. IDs are excluded from model features.

The latest local run compares Logistic Regression, Random Forest, and HistGradientBoosting. Logistic Regression was selected by PR-AUC (`0.324`) / ROC-AUC (`0.798`). At the selected `0.70` decision threshold: precision `0.289`, recall `0.456`, F1 `0.354`. The threshold reduces false positives versus a lower threshold, at the cost of missing more synthetic fraud cases. This trade-off must be monitored and tuned with real, governed evaluation data in a real system.

Risk score is a dashboard-friendly 0–100 rendering of model probability, not a financial-institution score. Bands: 0–29 low, 30–69 medium, 70–100 high.

## Human review workflow

- Low: approve automatically in the prototype.
- Medium: send for additional review.
- High: hold for human investigation; never permanently block a real payment.
- `APPROVED`, `REVIEW`, `HELD`, and `RESOLVED` statuses are stored in SQLite and survive restart.

The local investigation engine is always available and labels its output as local evidence. It does not pretend to be LLM-generated. OpenAI credentials are neither required nor stored in the frontend.

## Run locally

From `riskshield-ai`:

```powershell
# Train / refresh development artifacts
pip install -r ml/requirements.txt
python -m ml.src.generate_dataset
python -m ml.src.train

# Terminal 1: API
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 2: dashboard
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`; API docs are at `http://localhost:8000/docs`.

## Demo flow

1. Open the command center and identify the `HELD` / high-risk queue.
2. Select **Investigate** to view model probability, risk gauge, feature evidence, and recommendation.
3. Hold, review, approve, or resolve the case; the dashboard and SQLite record update immediately.
4. Use **Simulate high risk** to send a clearly synthetic transaction through API → ML → review queue → investigation.
5. Explain that the local evidence engine provides the fallback investigation without API credits.

## API

- `GET /health`
- `GET, POST /api/v1/transactions`
- `GET /api/v1/transactions/{transaction_id}`
- `PATCH /api/v1/transactions/{transaction_id}/status`
- `GET /api/v1/transactions/{transaction_id}/investigation`
- `GET /api/v1/reviews`
- `POST /api/v1/risk/analyze`

## Future improvements

Add calibrated models trained on legally governed data, reviewer audit identities, PostgreSQL, authentication/RBAC, drift monitoring, and evaluated LLM assistance with strict evidence grounding.
