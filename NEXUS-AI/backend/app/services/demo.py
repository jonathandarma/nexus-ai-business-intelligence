from datetime import timedelta
import random
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..models import Customer, Transaction, Interaction
from ..core.config import DEMO_AS_OF

def seed_demo(db: Session, seed: int = 42):
    if db.scalar(select(func.count()).select_from(Customer)):
        return False
    rng = random.Random(seed)
    today = DEMO_AS_OF
    customer_behavior = {}
    channels = ["Organic", "Paid Social", "Referral", "Partner", "Search"]
    for i in range(2000):
        product = "DramaHits" if i % 2 == 0 else "PasarGames"
        sessions = max(0, int(rng.expovariate(1/7)))
        days = rng.randint(0, 100)
        active = days < 30
        churn = (not active) and rng.random() < .7
        segment = "At-Risk" if churn else "Active" if active else "New"
        customer_behavior[f"C{i+1:05}"] = {"churn": churn, "active": active}
        db.add(Customer(id=f"C{i+1:05}", pseudonymous_id=f"PX-{rng.getrandbits(48):012X}", product=product,
            registered=(today-timedelta(days=rng.randint(1,365))).isoformat(), channel=rng.choice(channels), segment=segment,
            transactions=0, spending=0, last_activity=(today-timedelta(days=days)).isoformat(),
            sessions=sessions, engagement=round(min(100, sessions*5+rng.random()*20),1), activated=sessions >= 2,
            retained=days > 28 and days < 70, churn_risk=churn, consent=rng.choice(["granted","granted","unknown"])))
    db.flush()
    for i in range(3000):
        c = rng.randint(1,2000)
        db.add(Transaction(id=f"T{i+1:05}", customer_id=f"C{c:05}", product="DramaHits" if c%2 else "PasarGames",
            amount=round(rng.lognormvariate(4.1,.8),2), occurred_at=(today-timedelta(days=rng.randint(0,180))).isoformat(),
            status="completed", fraud_flag=rng.random()<.025, review_status="open"))
    db.flush()
    totals = {}
    for transaction in db.scalars(select(Transaction)).all():
        count, amount = totals.get(transaction.customer_id, (0, 0.0))
        totals[transaction.customer_id] = (count + 1, amount + transaction.amount)
    for customer in db.scalars(select(Customer)).all():
        count, amount = totals.get(customer.id, (0, 0.0))
        customer.transactions = count
        customer.spending = round(amount, 2)
        customer.activated = customer.activated or count > 0
        behavior = customer_behavior[customer.id]
        customer.segment = "At-Risk" if behavior["churn"] else "High-Value" if amount > 700 else "Loyal" if count >= 3 else "Active" if behavior["active"] else "New"
    for i in range(2000):
        c=rng.randint(1,2000)
        db.add(Interaction(id=f"I{i+1:05}",customer_id=f"C{c:05}",item_id=f"ITEM-{rng.randint(1,100):03}",
            product="DramaHits" if c%2 else "PasarGames",score=round(rng.uniform(1,5),1)))
    db.commit()
    return True
