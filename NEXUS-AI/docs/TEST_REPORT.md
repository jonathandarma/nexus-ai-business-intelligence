# Test report

Execution date: 2026-12-09. Tests below were run after the core review changes. Results describe this workspace environment and do not claim production readiness.

| Test | Expected result | Actual result | Status |
|---|---|---|---|
| Python compileall (`backend`, `scripts`, `tests`) | No syntax errors | Completed without reported errors | PASS |
| Synthetic seed integrity | 2,000 customers, 3,000 transactions, 2,000 interactions; aligned product refs and transaction aggregates; repeat seed no-op | Assertions passed | PASS |
| Collaborative filtering | Similar customer item ranks; unknown customer receives cold-start response | Assertions passed | PASS |
| XGBoost train/evaluate/persist/predict | Model trains, metric fields and confusion matrix valid, prediction probability in [0,1] | Assertions passed against synthetic seed | PASS |
| Dashboard/customer route functions | Calculated customer KPI, customer product filter and page size behave | Assertions passed | PASS |
| CSV validation | Detect duplicate IDs/unsupported products; validation-only result | Assertions passed | PASS |
| Campaign and budget functions | Count input validation and allocation bounded by budget | Assertions passed | PASS |
| Fraud review | Review status persists on database transaction | Assertions passed | PASS |
| SHAP explanation execution | TreeExplainer returns contributions passing additivity check | SHAP package unavailable in environment; not executed | NOT RUN |
| Frontend dependency install/build | npm install and Vite production build succeed | Registry unreachable; `npm install --offline` returned ENOTCACHED | NOT RUN |
| Live API startup/HTTP smoke | Uvicorn responds over loopback | Local socket access is restricted; HTTP smoke unavailable | NOT RUN |
| Docker Compose build | API and web images build | `docker compose build` blocked: access denied to Docker Buildx lock | NOT RUN |
| Browser responsive/E2E workflow | Core UI workflows complete without console errors | Browser test tooling/dependencies unavailable | NOT RUN |
| ZIP packaging/integrity/extraction | Required project files included, no local DB/secrets, ZIP can be read and extracted | Release script verified required paths, `testzip()`, forbidden-file scan and extraction | PASS |

Backend test command: `python -m pytest -q tests` — **6 passed**. The test suite uses direct API handler/service calls where the environment prevents loopback HTTP. XGBoost results are not published here as product claims; they are generated from synthetic heuristic labels. See [Project Audit](PROJECT_AUDIT.md) for scope and limitations.
