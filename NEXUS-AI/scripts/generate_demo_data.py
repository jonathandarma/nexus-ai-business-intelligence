from backend.app.database import Base, engine, SessionLocal
from backend.app.services.demo import seed_demo
from backend.app.core.config import DEMO_SEED

Base.metadata.create_all(engine)
with SessionLocal() as db:
    created = seed_demo(db, DEMO_SEED)
    print("Synthetic demo dataset created." if created else "Database already contains demo customers; no changes made.")
