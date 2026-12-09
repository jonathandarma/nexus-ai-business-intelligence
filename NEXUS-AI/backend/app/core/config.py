import os
from datetime import date
from pathlib import Path
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(PROJECT_ROOT / 'nexus_demo.db').as_posix()}")
DEMO_SEED = int(os.getenv("DEMO_SEED", "42"))
API_KEY = os.getenv("NEXUS_API_KEY", "")
DEMO_AS_OF = date.fromisoformat(os.getenv("DEMO_AS_OF", "2026-12-09"))
