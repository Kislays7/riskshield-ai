# RiskShield AI

RiskShield AI is a hackathon prototype for payment-risk intelligence and fraud investigation. It provides a FastAPI REST service, a React risk dashboard, and a structured starting point for a future machine-learning pipeline.

> The included dataset is synthetic, generated solely for local development. It does not represent Razorpay data or real customer activity.

## Project layout

```text
riskshield-ai/
├── frontend/     # React + Vite dashboard
├── backend/      # FastAPI REST API
├── ml/           # ML pipeline scaffolding
├── data/         # Synthetic development dataset
└── docs/         # Project documentation
```

## Run the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`; interactive API documentation is at `http://localhost:8000/docs`.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the address printed by Vite (normally `http://localhost:5173`). The dashboard uses `http://localhost:8000/api/v1` by default. Set `VITE_API_BASE_URL` in a `frontend/.env` file to override it.

## Current scope

This project uses a development-only ML baseline trained on synthetic data. It is not production-grade fraud detection and does not use Razorpay data, customer data, or real financial transaction data. SQLite is bootstrapped on API startup; the current seeded transaction feed is intentionally in memory while a repository implementation is the next persistence step.

## ML risk engine

The synthetic dataset generator creates 5,000 transactions with a clearly named `fraud_label` target. Features include amount, account age, payment failures, recent transaction velocity, average transaction amount, device/location changes, previous chargebacks, merchant category, payment method, location, and time-derived hour/day features. Identifiers are excluded from model features to avoid memorization.

Training uses one persisted sklearn pipeline: timestamp feature engineering, missing-value handling, numerical scaling, categorical one-hot encoding, boolean conversion, and the classifier. Logistic Regression and Random Forest are evaluated using a stratified 80/20 split; the candidate with better held-out ROC-AUC is saved to `ml/artifacts/risk_model.joblib`.

Run from the project root:

```powershell
pip install -r ml/requirements.txt
python -m ml.src.generate_dataset
python -m ml.src.train
```

Latest local run (synthetic development data only): Logistic Regression was selected. On 4,000 training / 1,000 test samples it achieved precision `0.202`, recall `0.636`, F1 `0.307`, ROC-AUC `0.744`, and confusion matrix `[[652, 249], [36, 63]]`. The model deliberately prioritizes recall over accuracy, which results in false positives and requires human review.

The API returns a fraud probability, a 0–100 risk score, configurable LOW/MEDIUM/HIGH thresholds, and deterministic risk factors tied to transaction inputs and model feature importance. If the local artifact is missing, ML analysis returns a clear `503` response instructing the developer to train the model.

## API highlights

- `GET /health`
- `GET /api/v1/transactions`
- `GET /api/v1/transactions/{transaction_id}`
- `POST /api/v1/transactions`
- `POST /api/v1/risk/analyze`
