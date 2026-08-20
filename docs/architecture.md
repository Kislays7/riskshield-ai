# Initial architecture

The frontend communicates with the FastAPI backend through REST. The backend keeps API routes, schemas, services, and configuration separate so the in-memory development repository can later be replaced with SQLite or PostgreSQL without changing API consumers.

Risk scoring is a deterministic development baseline. The ML package is isolated from the API and will eventually publish a model artifact consumed by a prediction adapter. The AI investigation service should be implemented behind a provider interface so it can be connected to an LLM without exposing credentials to the frontend.
