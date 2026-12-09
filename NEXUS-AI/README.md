# NEXUS-AI

**Connecting Data, Empowering Intelligence, Accelerating Digital Growth.**

NEXUS-AI is a locally runnable business intelligence demonstration for the DramaHits and PasarGames product ecosystem. It separates synthetic demonstration data, model predictions, user-supplied assumptions and experimental comparisons. It does not connect to PT Digdaya Duta Digital production systems.

## Business objectives and current status

The MVP demonstrates filtered executive metrics, paginated pseudonymous customer browsing, data-quality checks, an XGBoost churn workflow, local SHAP explanations, product-specific collaborative-filtering recommendations, aggregate treatment/control calculations, budget scenarios, and human review of synthetic fraud flags.

This is not production ready. CSV uploads validate but do not persist data. No activation or checkout model, campaign registry, causal experiment assignment, production identity/RBAC, persistent immutable audit log, or real-time integrations are implemented. Fraud flags are synthetic random labels. Budget allocation is a transparent heuristic, not a constrained causal optimizer. See [Architecture](docs/ARCHITECTURE.md), [ML Pipeline](docs/ML_PIPELINE.md) and [Test Report](docs/TEST_REPORT.md).

## Architecture and stack

- Frontend: React 18, TypeScript, Vite, Recharts, Lucide React, responsive custom CSS.
- Backend: Python 3.11+, FastAPI, Pydantic 2, SQLAlchemy 2.
- Storage: SQLite by default; configure a SQLAlchemy PostgreSQL URL for PostgreSQL.
- ML: XGBoost, scikit-learn, SHAP TreeExplainer, NumPy, joblib.
- API documentation: FastAPI OpenAPI at `/docs` and `/openapi.json`.

## Project structure

```text
frontend/                 React + Vite client
backend/app/              API, SQLAlchemy models, ML, demo/data services
backend/requirements.txt  Python dependencies
data/models/              generated XGBoost demo artifact
scripts/                  database and demo-data commands
tests/                    service and API-function tests
docs/                     architecture, schema, API, ML, user, test, deployment docs
docker-compose.yml
.env.example
```

## Requirements and installation

Requirements: Python 3.11+, Node.js 20+, npm. Copy `.env.example` to `.env`; backend dotenv support loads it when `python-dotenv` is installed. Keep secrets out of source control.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API creates the schema and seeds an empty database during startup. With the defaults, the database file is `nexus_demo.db` in the project root regardless of the current working directory. Open [http://localhost:8000/docs](http://localhost:8000/docs).

### Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Set `VITE_API_URL` in the frontend environment to configure the API origin. It defaults to `http://localhost:8000`.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./nexus_demo.db` | SQLAlchemy database URL |
| `DEMO_SEED` | `42` | Reproducible demo generator seed |
| `DEMO_AS_OF` | `2026-12-09` | Fixed as-of date so generated dates/metrics are reproducible |
| `NEXUS_API_KEY` | empty | Optional shared API key; when set, `/api/*` needs `x-api-key` |
| `VITE_API_URL` | `http://localhost:8000` | Frontend API origin |
| `VITE_NEXUS_API_KEY` | empty | Optional frontend demo key; bundled into browser code, never a production secret |

The shared key is a local access gate only. It does not provide users, sessions, password hashing, roles, or per-action authorization.

There are no demo login credentials because the demonstration app has no login flow. The optional shared API key is configured by an operator, not a user account.

## Database and synthetic data

The generator creates 2,000 customers, 3,000 transactions and 2,000 interaction rows with reproducible links and product-specific interactions. All are synthetic. The seed script and API share the same default database path and the seed is idempotent on a populated customer table:

```powershell
python scripts/initialize_database.py
```

`python scripts/generate_demo_data.py` is also available. Set `DATABASE_URL` before invoking a script if the database should be somewhere other than the project root. Schema creation uses SQLAlchemy `create_all`; there is no migration framework yet. See [Database Schema](docs/DATABASE_SCHEMA.md).

## Model training and explanations

The Predictive Analytics view or `POST /api/models/train` trains the churn classifier and persists `data/models/churn_xgb.joblib`. Training uses a stratified random holdout, class weighting and five numeric activity features. The response includes accuracy, precision, recall, F1, ROC-AUC, confusion matrix and feature importance. Call `GET /api/models/predict/{customer_id}` and `GET /api/models/explain/{customer_id}` after training. SHAP values explain the model's raw margin and are checked for additivity; the probability is returned separately.

All labels and records are synthetic heuristic examples. A single random holdout is not temporal validation. No prediction or metric is a company result. See [ML Pipeline](docs/ML_PIPELINE.md).

## Recommendations, campaigns, budget, and fraud

- Recommendations use shared-item cosine similarity with similarity-weighted scores, separately for DramaHits and PasarGames. Cold-start customers receive an explicit empty result.
- `POST /api/campaigns/incrementality` calculates rates and lift from aggregate counts, marks whether the caller asserts randomization, and does not claim causal impact for observational input. It does not calculate uncertainty intervals.
- `POST /api/budget/optimize` allocates cents in proportion to user-supplied return/cost assumptions; output does not exceed the supplied budget.
- Fraud alerts are synthetic. Review status is persisted on a demo transaction, but reviewer identity and immutable audit events are not recorded.

See [API Documentation](docs/API_DOCUMENTATION.md) and [User Guide](docs/USER_GUIDE.md).

## Docker

```powershell
docker compose up --build
```

The demo UI is on port 5173; API and Swagger docs are on port 8000. The frontend container runs Vite's development server, not a hardened production server. See [Deployment Guide](docs/DEPLOYMENT_GUIDE.md).

## Tests

```powershell
python -m pip install -r backend/requirements.txt pytest httpx
python -m pytest -q tests
```

The tests cover data volumes/foreign references, recommender behavior, XGBoost training/evaluation/persistence/prediction, CSV validation, dashboard/customer route functions, campaign calculation, budget constraints, and persisted fraud review. UI browser tests and Docker build tests are not included. Read the dated [test report](docs/TEST_REPORT.md) for checks actually run and environment limitations.

## Troubleshooting

- **API can't open SQLite DB:** start from `backend/` for the default relative path, or set an absolute `DATABASE_URL`. In Docker the database directory is mounted at `/app/data`.
- **Frontend reports API unavailable:** start the API and set `VITE_API_URL` to a browser-reachable API origin. Check CORS if using another origin.
- **Prediction says train first:** call the training endpoint; model artifacts are stored under `data/models/` and should be retained for prediction after restart.
- **SHAP unavailable:** install all backend requirements, including `shap`; explanation failures return an explicit HTTP error.
- **PostgreSQL connection fails:** install the matching SQLAlchemy driver (for example `psycopg`) and verify the URL/credentials.
- **Demo values look real:** every demo screen is labeled synthetic; no live company data is configured.
