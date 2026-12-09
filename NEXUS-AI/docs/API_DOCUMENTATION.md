# API documentation

FastAPI OpenAPI UI is available at `/docs`; schema JSON is at `/openapi.json`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Service status and demo marker |
| GET | `/api/dashboard?product=&segment=&channel=&days=` | Filtered metrics derived from current database rows |
| GET | `/api/customers?q=&product=&segment=&page=&page_size=` | Filtered, paginated pseudonymous customer list |
| GET | `/api/customers/{customer_id}` | Customer details |
| POST | `/api/data/upload` | Validate UTF-8 CSV body (`text/csv`); max 5 MB and 50,000 rows; validation only |
| GET | `/api/data/quality` | Demo record counts and quality notes |
| GET | `/api/models` | Model availability |
| POST | `/api/models/train` | Train and persist XGBoost churn model; reports holdout metrics |
| GET | `/api/models/predict/{customer_id}` | Churn prediction after training |
| GET | `/api/models/explain/{customer_id}` | SHAP raw-margin local explanation after training |
| GET | `/api/recommendations/{DramaHits\|PasarGames}/{customer_id}` | Product-specific collaborative filtering |
| POST | `/api/campaigns/incrementality` | Validated aggregate treatment/control calculation |
| POST | `/api/budget/optimize` | Budget heuristic constrained to sum to available cents |
| GET | `/api/fraud/alerts` | Synthetic flagged transactions and persisted review state |
| POST | `/api/fraud/alerts/{alert_id}/review` | Persist one of reviewed/dismissed/confirmed |
| GET | `/api/governance` | Demo governance statements and known controls |

When `NEXUS_API_KEY` is configured, all `/api/*` calls require `x-api-key`. Production deployments need an identity provider and role-level authorization.
