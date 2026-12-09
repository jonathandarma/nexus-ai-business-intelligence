# ZIP manifest

`NEXUS-AI-FINAL.zip` packages the NEXUS-AI project under a single `NEXUS-AI/` directory. It includes the React/Vite frontend source and dependency manifest, FastAPI backend and requirements, demo data generation scripts, generated XGBoost demo artifact, tests, architecture/schema/API/ML/user/test/deployment/audit documentation, Docker Compose, environment example, ignore rules and README.

Excluded: local SQLite databases, `.env` secrets, `node_modules`, Python virtual environments, bytecode/cache directories, test caches, build outputs, logs, and temporary workspace assets. `data/synthetic/README.md` explains that reproducible demo rows are generated on initialization rather than bundled as a flat data export.
