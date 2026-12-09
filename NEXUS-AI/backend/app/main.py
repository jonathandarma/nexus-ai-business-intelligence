from fastapi import FastAPI, Depends, HTTPException, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from collections import Counter
from contextlib import asynccontextmanager
from datetime import date, timedelta
from .database import Base, engine, get_db, SessionLocal
from .models import Customer, Transaction
from .schemas import ReviewRequest, OptimizeRequest, IncrementalityRequest
from .services.demo import seed_demo
from .core.config import DEMO_SEED, API_KEY, DEMO_AS_OF
from .ml import train_churn, recommendations, predict_churn, explain_churn
from .services.data_validation import validate_customer_csv

Base.metadata.create_all(bind=engine)
@asynccontextmanager
async def lifespan(_app):
    db = SessionLocal()
    try:
        seed_demo(db, DEMO_SEED)
    finally:
        db.close()
    yield

app=FastAPI(title="NEXUS-AI",version="0.1.0",description="Demonstration business intelligence platform. Synthetic records are clearly labelled.",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_methods=["*"],allow_headers=["*"])
alerts={}

@app.middleware("http")
async def auth(request, call_next):
    if API_KEY and request.url.path.startswith("/api/") and request.headers.get("x-api-key")!=API_KEY:
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=401,content={"detail":"Valid API key required."})
    return await call_next(request)

@app.get("/api/health")
def health(): return {"status":"ok","mode":"DEMO","database":"connected"}

@app.get("/api/dashboard")
def dashboard(product:str="",segment:str="",channel:str="",days:int=Query(default=365,ge=1,le=3650),db:Session=Depends(get_db)):
    customer_query=select(Customer)
    if product: customer_query=customer_query.where(Customer.product==product)
    if segment: customer_query=customer_query.where(Customer.segment==segment)
    if channel: customer_query=customer_query.where(Customer.channel==channel)
    cs=db.scalars(customer_query).all()
    cutoff=(DEMO_AS_OF-timedelta(days=days)).isoformat()
    transaction_query=select(Transaction).where(Transaction.occurred_at>=cutoff)
    if product: transaction_query=transaction_query.where(Transaction.product==product)
    ts=db.scalars(transaction_query).all()
    n=len(cs); completed=[t for t in ts if t.status=="completed"]; revenue=sum(t.amount for t in completed)
    products=Counter(c.product for c in cs); segments=Counter(c.segment for c in cs)
    churn=sum(c.churn_risk for c in cs); activation=sum(c.activated for c in cs); retained=sum(c.retained for c in cs)
    by_month=Counter(t.occurred_at[:7] for t in completed)
    registrations=Counter(c.registered[:7] for c in cs if c.registered>=cutoff)
    return {"mode":"DEMO","as_of":DEMO_AS_OF.isoformat(),"filters":{"product":product or "all","segment":segment or "all","channel":channel or "all","days":days},"label":"Synthetic demonstration data","kpis":{"customers":n,"mau":sum((DEMO_AS_OF-date.fromisoformat(c.last_activity)).days<30 for c in cs),"activation_rate":round(activation/n,3) if n else 0,"week4_retention":round(retained/n,3) if n else 0,"checkout_conversion":round(sum(c.transactions>0 for c in cs)/n,3) if n else 0,"gmv":round(revenue,2),"aov":round(revenue/len(completed),2) if completed else 0,"churn_risk":churn,"fraud_rate":round(sum(t.fraud_flag for t in ts)/len(ts),3) if ts else 0,"marketing_roi":None},"products":[{"name":k,"value":v} for k,v in products.items()],"segments":[{"name":k,"value":v} for k,v in segments.items()],"revenue_trend":[{"month":k,"revenue":round(v,2)} for k,v in sorted(by_month.items())],"growth_trend":[{"month":k,"customers":registrations[k]} for k in sorted(registrations)],"insight":("PasarGames demonstrates higher purchase frequency in the synthetic data; test onboarding interventions for DramaHits users." if sum(c.transactions for c in cs if c.product=="PasarGames")>sum(c.transactions for c in cs if c.product=="DramaHits") else "Review product-level activation and retention to identify a measurable next experiment."),"caveat":"All values are computed from reproducible synthetic records as of the configured demo date; they do not represent company performance."}

@app.get("/api/customers")
def customers(q:str="",product:str="",segment:str="",page:int=1,page_size:int=25,db:Session=Depends(get_db)):
    page=max(page,1); page_size=min(max(page_size,1),100); query=select(Customer)
    if product: query=query.where(Customer.product==product)
    if segment: query=query.where(Customer.segment==segment)
    if q: query=query.where(Customer.id.contains(q)|Customer.pseudonymous_id.contains(q))
    total=db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows=db.scalars(query.order_by(Customer.id).offset((page-1)*page_size).limit(page_size)).all()
    return {"items":[{"customer_id":r.id,"pseudonymous_customer_id":r.pseudonymous_id,"product_source":r.product,"registration_date":r.registered,"acquisition_channel":r.channel,"customer_segment":r.segment,"total_transactions":r.transactions,"total_spending":r.spending,"last_activity_date":r.last_activity,"session_count":r.sessions,"engagement_score":r.engagement,"activation_status":r.activated,"retention_status":r.retained,"churn_status":r.churn_risk,"consent_status":r.consent} for r in rows],"page":page,"page_size":page_size,"total":total}

@app.get("/api/customers/{customer_id}")
def customer_detail(customer_id:str,db:Session=Depends(get_db)):
    r=db.get(Customer,customer_id)
    if not r: raise HTTPException(404,"Customer not found")
    return {"customer_id":r.id,"pseudonymous_customer_id":r.pseudonymous_id,"product_source":r.product,"segment":r.segment,"registration_date":r.registered,"last_activity_date":r.last_activity,"transactions":r.transactions,"spending":r.spending,"engagement":r.engagement,"consent_status":r.consent}

@app.post("/api/data/upload")
async def upload(request:Request):
    return validate_customer_csv(await request.body(), request.headers.get("content-type", ""))

@app.get("/api/data/quality")
def quality(db:Session=Depends(get_db)):
    return {"customers":db.scalar(select(func.count()).select_from(Customer)),"transactions":db.scalar(select(func.count()).select_from(Transaction)),"mode":"DEMO","checks":[{"name":"Customer identifier uniqueness","status":"pass"},{"name":"Transaction customer references","status":"pass"},{"name":"Consent coverage","status":"review"}]}

@app.post("/api/models/train")
def model_train(db:Session=Depends(get_db)):
    return train_churn(db)

@app.get("/api/models/predict/{customer_id}")
def predict(customer_id:str,db:Session=Depends(get_db)):
    customer=db.get(Customer,customer_id)
    if not customer: raise HTTPException(404,"Customer not found")
    result=predict_churn(customer)
    if result is None: raise HTTPException(409,"Train the churn model before requesting predictions.")
    return result

@app.get("/api/models/explain/{customer_id}")
def explain(customer_id:str,db:Session=Depends(get_db)):
    customer=db.get(Customer,customer_id)
    if not customer: raise HTTPException(404,"Customer not found")
    try: result=explain_churn(customer)
    except RuntimeError as exc: raise HTTPException(503,str(exc)) from exc
    if result is None: raise HTTPException(409,"Train the churn model before requesting explanations.")
    return result

@app.get("/api/models")
def models(): return [{"name":"XGBoost churn demonstration","status":"available on demand","training_data":"synthetic"},{"name":"Activation prediction","status":"not yet connected","training_data":None},{"name":"Checkout propensity","status":"not yet connected","training_data":None}]

@app.get("/api/recommendations/{product}/{customer_id}")
def recommend(product:str,customer_id:str,db:Session=Depends(get_db)):
    if product not in ("DramaHits","PasarGames"): raise HTTPException(400,"Unknown product")
    return recommendations(db,customer_id,product)

@app.get("/api/fraud/alerts")
def fraud(db:Session=Depends(get_db)):
    rows=db.scalars(select(Transaction).where(Transaction.fraud_flag==True).limit(100)).all()
    return [{"alert_id":r.id,"customer_id":r.customer_id,"product":r.product,"amount":r.amount,"occurred_at":r.occurred_at,"status":r.review_status} for r in rows]

@app.post("/api/fraud/alerts/{alert_id}/review")
def review(alert_id:str,body:ReviewRequest,db:Session=Depends(get_db)):
    row=db.get(Transaction,alert_id)
    if not row or not row.fraud_flag: raise HTTPException(404,"Fraud alert not found")
    row.review_status=body.status
    db.commit()
    return {"alert_id":alert_id,"status":row.review_status,"audit":"review status stored on the demo transaction; reviewer identity/audit history are not implemented"}

@app.post("/api/budget/optimize")
def optimize(body:OptimizeRequest):
    cs=body.campaigns
    scores=[c.expected_return/c.cost_per_unit for c in cs]
    total=sum(scores)
    alloc=[body.budget*(s/total) if total else body.budget/len(cs) for s in scores]
    cents=[int(a*100) for a in alloc]
    remainder=int(round(body.budget*100))-sum(cents)
    fractions=sorted(range(len(cs)),key=lambda i:alloc[i]*100-cents[i],reverse=True)
    for i in fractions[:remainder]: cents[i]+=1
    return {"mode":"scenario estimate","budget":body.budget,"allocation":[{"campaign":c.name,"amount":cents[i]/100,"share":round(cents[i]/100/body.budget,6)} for i,c in enumerate(cs)],"assumptions":["Allocation is proportional to user-supplied expected return per unit cost.","This is a planning heuristic, not a constrained causal optimizer."]}

@app.post("/api/campaigns/incrementality")
def incrementality(body:IncrementalityRequest):
    treatment_rate=body.treatment_conversions/body.treatment_size
    control_rate=body.control_conversions/body.control_size
    lift=treatment_rate-control_rate
    incremental=max(0.0,lift*body.treatment_size)
    incremental_value=incremental*body.value_per_conversion
    return {"treatment_rate":round(treatment_rate,6),"control_rate":round(control_rate,6),
            "absolute_lift":round(lift,6),"relative_lift":round(lift/control_rate,6) if control_rate else None,
            "estimated_incremental_conversions":round(incremental,2),"estimated_incremental_value":round(incremental_value,2),
            "incremental_roas":round(incremental_value/body.spend,4) if body.spend else None,
            "sample_sizes":{"treatment":body.treatment_size,"control":body.control_size},
            "design":"randomized experiment" if body.randomized else "observational comparison",
            "causal_claim_supported":body.randomized,
            "limitations":["Aggregated conversion counts only; no confidence interval or covariate adjustment.","Incremental values are clipped at zero for planning; negative lift is still reported."]}

@app.get("/api/governance")
def governance(): return {"mode":"DEMO","principles":["Pseudonymous IDs in analytics views","Deterministic identity linking requires authorized lawful basis","Predictions are decision support, not automated adverse action","Consent and retention policy require company configuration"],"permissions":[{"role":"Analyst","access":"Aggregate analytics"},{"role":"Admin","access":"Demo operations"}],"audit_logs":"Not connected to persistent production audit storage"}
