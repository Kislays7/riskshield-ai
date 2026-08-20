# RiskShield AI architecture

```text
┌───────────────────────────────────────────────────────────────────┐
│ React + Vite                                                      │
│ Command center · simulator · review queue · investigation panel  │
└───────────────────────────────┬───────────────────────────────────┘
                                │ REST / JSON
┌───────────────────────────────▼───────────────────────────────────┐
│ FastAPI routes                                                     │
│ transactions · risk analysis · reviews · investigation             │
└─────────────┬───────────────────────────────┬─────────────────────┘
              │                               │
┌─────────────▼─────────────┐   ┌─────────────▼────────────────────┐
│ Risk service              │   │ Transaction service              │
│ persisted sklearn pipeline│   │ repository interface             │
│ deterministic explanations│   │ SQLiteTransactionRepository      │
└─────────────┬─────────────┘   └─────────────┬────────────────────┘
              │                               │
┌─────────────▼─────────────┐   ┌─────────────▼────────────────────┐
│ Local investigation engine│   │ SQLite                           │
│ evidence categories       │   │ durable transaction/status data  │
└───────────────────────────┘   └──────────────────────────────────┘
```

The model pipeline is trained separately in `ml/`, saved as a local artifact, and loaded by the backend. The frontend never receives model artifacts, credentials, or secrets. The repository interface isolates SQLite-specific code so a PostgreSQL implementation can replace it without changing routes or services.
