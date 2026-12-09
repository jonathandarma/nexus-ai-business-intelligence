from backend.app.database import Base, engine, SessionLocal
from backend.app.services.demo import seed_demo
from backend.app.core.config import DEMO_SEED

Base.metadata.create_all(engine)
with SessionLocal() as db:
    seed_demo(db, DEMO_SEED)
print("Database initialized.")
