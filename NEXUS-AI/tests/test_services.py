from datetime import date

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models import Customer, Interaction, Transaction
from backend.app.services.demo import seed_demo
from backend.app.ml import recommendations, train_churn, predict_churn
from backend.app import ml


def make_db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)()


def test_demo_seed_counts_relations_and_is_idempotent():
    db = make_db()
    assert seed_demo(db, 11) is True
    assert db.scalar(select(func.count()).select_from(Customer)) == 2000
    assert db.scalar(select(func.count()).select_from(Transaction)) == 3000
    assert db.scalar(select(func.count()).select_from(Interaction)) == 2000
    assert db.scalar(select(func.count()).select_from(Transaction).where(~Transaction.customer_id.in_(select(Customer.id)))) == 0
    assert db.scalar(select(func.count()).select_from(Interaction).join(Customer, Interaction.customer_id==Customer.id).where(Interaction.product!=Customer.product)) == 0
    sample=db.get(Customer,"C00001")
    txs=db.scalars(select(Transaction).where(Transaction.customer_id==sample.id)).all()
    assert sample.transactions == len(txs)
    assert sample.spending == round(sum(t.amount for t in txs),2)
    assert seed_demo(db, 99) is False
    db.close()


def test_collaborative_filtering_ranks_and_cold_start():
    db=make_db()
    db.add_all([
        Customer(id="C1", pseudonymous_id="P1", product="DramaHits", registered="2026-01-01", channel="Organic", segment="New", last_activity=date.today().isoformat()),
        Customer(id="C2", pseudonymous_id="P2", product="DramaHits", registered="2026-01-01", channel="Organic", segment="New", last_activity=date.today().isoformat()),
    ]); db.flush()
    db.add_all([Interaction(id="I1",customer_id="C1",item_id="A",product="DramaHits",score=5),
                Interaction(id="I2",customer_id="C2",item_id="A",product="DramaHits",score=5),
                Interaction(id="I3",customer_id="C2",item_id="B",product="DramaHits",score=4)])
    db.commit()
    rec=recommendations(db,"C1","DramaHits")
    assert rec["items"][0]["item_id"] == "B"
    assert recommendations(db,"unknown","DramaHits")["cold_start"] is True
    db.close()


def test_churn_model_metrics_persistence_and_prediction():
    db=make_db()
    seed_demo(db, 42)
    result=train_churn(db)
    assert result["trained"] is True
    assert {"accuracy","precision","recall","f1","roc_auc","confusion_matrix"} <= set(result["metrics"])
    assert sum(sum(row) for row in result["metrics"]["confusion_matrix"]) == result["test_records"]
    customer=db.scalar(select(Customer).order_by(Customer.id))
    ml._model=None  # Exercise loading the persisted artifact rather than only the in-memory estimator.
    pred=predict_churn(customer)
    assert 0 <= pred["churn_probability"] <= 1
    db.close()
