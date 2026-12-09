# Architecture

NEXUS-AI is a local demonstration composed of a React + TypeScript + Vite single-page client and a FastAPI service. The service owns validation, persistence, model execution, recommendation scoring, budget calculations, and fraud case status. SQLAlchemy maps a SQLite database by default; a PostgreSQL SQLAlchemy URL can be supplied for deployment.

```text
React/Vite browser client ── HTTP/JSON ── FastAPI
                                      ├── SQLAlchemy ── SQLite/PostgreSQL
                                      ├── XGBoost + joblib ── data/models
                                      ├── SHAP TreeExplainer
                                      └── cosine weighted collaborative filtering
```

Synthetic seed data is created on API startup only when the customer table is empty. The frontend displays demo labeling and reads dashboard/customer/recommendation/fraud/model APIs. The CSV flow is validation only; it never writes uploaded data. Campaign analysis accepts aggregate counts rather than a campaign registry. No real Digdaya systems are connected.

## Boundaries and gaps

The optional shared API key is a coarse local gate, not user authentication or RBAC. There is no database migration framework; `create_all` handles new databases, while schema changes require a migration before existing installations are upgraded. Fraud flags are synthetic labels and review status persists, but reviewer identity and immutable audit events do not. SHAP local explanations are available after training; plots/global summary are not implemented. Campaign lift is a calculation over user supplied counts, not a powered experiment platform.
