from backend.app.database import SessionLocal
from backend.app.main import dashboard, customers, optimize, incrementality, fraud, review
from backend.app.schemas import OptimizeRequest, IncrementalityRequest, ReviewRequest
from backend.app.services.data_validation import validate_customer_csv
from backend.app.services.demo import seed_demo

_seed = SessionLocal()
try:
    seed_demo(_seed, 42)
finally:
    _seed.close()


def test_dashboard_customer_filters_and_pagination():
    db=SessionLocal()
    try:
        result=dashboard(days=365,db=db)
        assert result["kpis"]["customers"] == 2000
        page=customers(q="",product="DramaHits",segment="",page=1,page_size=2,db=db)
        assert len(page["items"]) == 2
        assert all(row["product_source"] == "DramaHits" for row in page["items"])
    finally: db.close()


def test_csv_upload_validation_only():
    body=b"id,product\n1,DramaHits\n1,Other\n"
    result=validate_customer_csv(body,"text/csv")
    assert result["duplicate_ids"] == 1 and result["invalid_products"] == 1
    assert result["valid"] is False and result["mode"] == "validation_only"


def test_incrementality_budget_and_persistent_review():
    result=incrementality(IncrementalityRequest(treatment_size=100,treatment_conversions=20,control_size=100,control_conversions=10,spend=100,value_per_conversion=5,randomized=False))
    assert result["estimated_incremental_conversions"] == 10
    assert result["causal_claim_supported"] is False
    budget=optimize(OptimizeRequest(budget=100,campaigns=[{"name":"a","expected_return":1,"cost_per_unit":1},{"name":"b","expected_return":2,"cost_per_unit":1}]))
    assert round(sum(x["amount"] for x in budget["allocation"]),2) == 100
    db=SessionLocal()
    try:
        alerts=fraud(db)
        assert alerts
        target=alerts[0]["alert_id"]
        response=review(target,ReviewRequest(status="reviewed"),db)
        assert response["status"] == "reviewed"
        assert next(a for a in fraud(db) if a["alert_id"]==target)["status"] == "reviewed"
    finally: db.close()
import asyncio

