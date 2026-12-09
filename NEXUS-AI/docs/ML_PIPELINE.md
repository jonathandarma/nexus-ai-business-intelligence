# ML pipeline and limitations

## XGBoost churn demo

Training reads customer session count, transaction count, spending, engagement, and days since activity. Features are numeric and have no missing values in the generated data. The split is stratified (75/25, fixed seed); class weighting is used. The current demo labels are synthetic heuristic labels, and one random holdout is not temporal validation. Accuracy, precision, recall, F1, ROC-AUC and a 2×2 confusion matrix are returned. The fitted XGBoost object is saved with joblib under `data/models/churn_xgb.joblib` and loaded for prediction/explanation.

SHAP TreeExplainer returns local feature contributions on the model's raw-margin (log-odds) output. An additivity check verifies the contributions and base value sum to the raw margin. Probability is separately returned by the prediction endpoint. Do not interpret synthetic model metrics or scores as real business outcomes.

## Collaborative filtering

Interactions are separated by product. For a customer, the service compares their item-score vector with other customers using cosine similarity over shared items, then ranks items not yet seen by similarity-weighted score. New customers without product-specific interaction history receive an explicit cold-start result; no random suggestions are returned. The generator is sparse and should be treated as a functional algorithm demo, not a quality benchmark.

## Incrementality and budget

Incrementality accepts aggregate experiment counts. It computes treatment/control rates, absolute and relative lift, treatment-size scaled incremental conversions, value, and incremental ROAS. Causal status is true only if the caller asserts randomization. No uncertainty interval or experiment integrity check is computed. Budget optimization is a proportional expected-return-per-cost scenario, not a constrained response-curve optimizer. It distributes integer cents and never exceeds the budget.
