# NEXUS-AI project audit

Audit date: 2026-12-09. This report distinguishes implemented paths from UI labels and remaining production work.

## Findings addressed

- XGBoost evaluation now includes accuracy, precision, recall, F1, ROC-AUC and confusion matrix; trained artifacts are persisted and loaded for customer prediction.
- SHAP TreeExplainer local explanations were implemented against the actual trained model raw margin, with an additivity check. Runtime could not be validated because SHAP is not installed in this restricted environment.
- Demo interaction and transaction records now reference customers in the matching product; transaction-derived count and spend populate customer aggregates.
- SQLite foreign keys are enabled. Transaction review state is stored in the database rather than process memory.
- CSV validation checks encoding, content type, required columns, row shape, duplicate/empty IDs, supported products and upload limits. It remains validation-only.
- Campaign count validation prevents conversions exceeding sample sizes; the result reports whether randomization was asserted and avoids causal wording for observational comparisons.
- Budget inputs use Pydantic validation and allocation sums are rounded by cents without exceeding the submitted budget.
- The frontend sends the optional shared-key header when configured. The key is exposed in frontend assets and is suitable only for a local demonstration.
- The demo reference date is fixed by `DEMO_AS_OF`, making seed data stable across runs.
- Docker API image now creates its persistent data directory.

## Implemented and connected

| Area | Evidence | Qualification |
|---|---|---|
| Dashboard | `/api/dashboard`, UI fetch + Recharts | Synthetic data only; product/segment/channel/date filters are connected |
| Customer intelligence | SQL filter/search/pagination API and pseudonymous fields | UI search, product/segment filters and paging are connected |
| CSV validation | `/api/data/upload`, unit tested | Does not persist/import records |
| Churn model | XGBoost holdout training, persistence, prediction APIs | Synthetic labels and one random holdout |
| SHAP | TreeExplainer local endpoint/UI | Implementation present; runtime not verified in this environment |
| Recommendations | Product-specific item-overlap cosine weighted CF | Sparse synthetic data; no fallback item catalog |
| Incrementality | Validated aggregate treatment/control estimator | No campaign registry, uncertainty estimates or experiment assignment |
| Budget | Expected return/cost proportional heuristic | No optimization curve or campaign constraints |
| Fraud | Synthetic flag records and persistent review status | Random flags; no anomaly scoring, actor identity or immutable audit log |
| Governance | UI and governance endpoint | Statements only; no production consent enforcement/RBAC |

## Security and operational risks

There is no password flow, token authentication, RBAC, user identity, audit event history, rate limiting, migration framework or production secrets management. The optional shared API key is not appropriate for production and frontend `VITE_` configuration is public to browser users. The CSV endpoint is size/row limited, but deployment still needs proxy limits and malware/content scanning policies. SQLite is the default local store. `create_all` does not migrate existing schemas; production upgrades need migrations. CORS origins are currently the local Vite origins only.

## Not implemented

Activation/checkout models; model registry, retrain scheduling and drift monitoring; SHAP global summary/waterfall plots; campaign CRUD and imported assignment data; event-level experimental analysis; spend-response budget optimization; anomaly scoring; data cleaning/import/identity resolution; persistent consent policy; full RBAC and audit log; all navigation routes as functional modules; complete browser/E2E tests.

## Dependency and runtime review

Frontend dependencies are pinned to explicit versions. Python ranges are constrained in `backend/requirements.txt`. Frontend dependency installation/build could not run because the package registry is unreachable and offline cache lacks Vite dependencies. Docker build was attempted but Docker Buildx lock access was denied. Live loopback HTTP verification is blocked by the execution environment; function-level API tests and backend tests are recorded separately.
