from collections import defaultdict
from datetime import date
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from sqlalchemy import select

from .models import Customer, Interaction
from .core.config import DEMO_AS_OF

FEATURES = ["sessions", "transactions", "spending", "engagement", "days_since_activity"]
MODEL_PATH = Path(__file__).resolve().parents[2] / "data" / "models" / "churn_xgb.joblib"
_model = None


def feature_row(customer):
    age = max(0, (DEMO_AS_OF - date.fromisoformat(customer.last_activity)).days)
    return [customer.sessions, customer.transactions, customer.spending, customer.engagement, age]


def load_model():
    global _model
    if _model is None and MODEL_PATH.exists():
        _model = joblib.load(MODEL_PATH)
    return _model


def train_churn(db):
    global _model
    rows = db.scalars(select(Customer).order_by(Customer.id)).all()
    if len(rows) < 30:
        return {"trained": False, "message": "At least 30 customer records are required."}
    X = np.asarray([feature_row(row) for row in rows], dtype=float)
    y = np.asarray([int(row.churn_risk) for row in rows], dtype=int)
    classes, counts = np.unique(y, return_counts=True)
    if len(classes) < 2 or counts.min() < 2:
        return {"trained": False, "message": "Training requires at least two records in each class."}
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25, random_state=42, stratify=y)
    train_classes, train_counts = np.unique(ytr, return_counts=True)
    count_by_class = dict(zip(train_classes.tolist(), train_counts.tolist()))
    imbalance = float(count_by_class.get(0, 1) / count_by_class.get(1, 1))
    model = XGBClassifier(n_estimators=80, max_depth=3, learning_rate=.06, subsample=.9,
                          colsample_bytree=.9, eval_metric="logloss", random_state=42,
                          scale_pos_weight=imbalance, n_jobs=1)
    model.fit(Xtr, ytr)
    probs = model.predict_proba(Xte)[:, 1]
    preds = (probs >= .5).astype(int)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    _model = model
    return {
        "trained": True, "model": "XGBoost churn demo", "records": len(rows),
        "train_records": len(ytr), "test_records": len(yte), "threshold": .5,
        "metrics": {
            "accuracy": round(float(accuracy_score(yte, preds)), 4),
            "precision": round(float(precision_score(yte, preds, zero_division=0)), 4),
            "recall": round(float(recall_score(yte, preds, zero_division=0)), 4),
            "f1": round(float(f1_score(yte, preds, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(yte, probs)), 4),
            "confusion_matrix": confusion_matrix(yte, preds, labels=[0, 1]).tolist(),
        },
        "features": FEATURES,
        "feature_importance": {k: round(float(v), 4) for k, v in zip(FEATURES, model.feature_importances_)},
        "limitations": ["Synthetic heuristic labels", "Single stratified holdout; no temporal validation", "Metrics are not production evidence"],
    }


def predict_churn(customer):
    model = load_model()
    if model is None:
        return None
    probability = float(model.predict_proba(np.asarray([feature_row(customer)], dtype=float))[0, 1])
    return {"customer_id": customer.id, "churn_probability": round(probability, 4),
            "risk_band": "high" if probability >= .65 else "medium" if probability >= .35 else "low",
            "model": "XGBoost churn demo", "data_mode": "synthetic demonstration"}


def explain_churn(customer):
    model = load_model()
    if model is None:
        return None
    try:
        import shap
        values = np.asarray([feature_row(customer)], dtype=float)
        explainer = shap.TreeExplainer(model, model_output="raw")
        shap_values = explainer.shap_values(values)
        contribution = np.asarray(shap_values)
        if contribution.ndim == 3:
            contribution = contribution[:, :, 1]
        if contribution.ndim == 2 and contribution.shape[1] == len(FEATURES):
            contrib = contribution[0]
        else:
            raise ValueError("Unexpected SHAP output shape")
        raw_margin = float(model.predict(values, output_margin=True)[0])
        if not np.isclose(float(np.sum(contrib) + np.asarray(explainer.expected_value).reshape(-1)[-1]), raw_margin, atol=1e-3):
            raise ValueError("SHAP additivity check failed for this customer explanation")
        return {"customer_id": customer.id, "prediction": predict_churn(customer),
                "features": [{"name": name, "value": float(value), "shap_value": round(float(sv), 6)}
                             for name, value, sv in zip(FEATURES, values[0], contrib)],
                "base_value": float(np.asarray(explainer.expected_value).reshape(-1)[-1]),
                "raw_margin": raw_margin, "explained_output": "XGBoost raw margin (log-odds)",
                "method": "SHAP TreeExplainer", "note": "SHAP contributions sum to the raw margin. The separate churn_probability is the logistic transform of that margin."}
    except Exception as exc:
        raise RuntimeError(f"SHAP explanation failed: {exc}") from exc


def recommendations(db, customer_id, product, limit=8):
    rows = db.scalars(select(Interaction).where(Interaction.product == product)).all()
    matrix = defaultdict(dict)
    for row in rows:
        matrix[row.customer_id][row.item_id] = row.score
    if customer_id not in matrix:
        return {"customer_id": customer_id, "cold_start": True, "items": [], "fallback": "No history-based results available."}
    mine = matrix[customer_id]
    candidates, weights = defaultdict(float), defaultdict(float)
    for other, vals in matrix.items():
        if other == customer_id:
            continue
        common = set(mine) & set(vals)
        if not common:
            continue
        a = np.array([mine[item] for item in common]); b = np.array([vals[item] for item in common])
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        similarity = float(np.dot(a, b) / denom) if denom else 0.0
        for item, score in vals.items():
            if item not in mine and similarity > 0:
                candidates[item] += similarity * score
                weights[item] += similarity
    ranked = sorted(((item, round(score / weights[item], 3)) for item, score in candidates.items() if weights[item]),
                    key=lambda pair: pair[1], reverse=True)[:limit]
    return {"customer_id": customer_id, "cold_start": False,
            "method": "item-overlap cosine weighted collaborative filtering",
            "items": [{"item_id": item, "score": score} for item, score in ranked]}
