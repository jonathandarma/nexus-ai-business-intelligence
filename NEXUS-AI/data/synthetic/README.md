# Synthetic data

No exported customer dataset is bundled. The backend reproducibly generates 2,000 synthetic customers, 3,000 synthetic transactions and 2,000 synthetic interactions on first startup using `DEMO_SEED` and fixed `DEMO_AS_OF`. All records are demonstration-only and do not represent company performance. Use `python scripts/initialize_database.py` to initialize the database.
