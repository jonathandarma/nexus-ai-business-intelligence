"""Build and integrity-check the user-facing NEXUS-AI release archive."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "NEXUS-AI-FINAL.zip"
INCLUDE = ["frontend", "backend", "data", "scripts", "docs", "tests",
           "docker-compose.yml", ".env.example", ".gitignore", "README.md",
           "requirements.txt", "ZIP_MANIFEST.md"]
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
             "node_modules", ".venv", "venv", ".git", "dist", "build"}
REQUIRED = {
    "NEXUS-AI/README.md", "NEXUS-AI/.env.example", "NEXUS-AI/docker-compose.yml",
    "NEXUS-AI/frontend/package.json", "NEXUS-AI/backend/app/main.py",
    "NEXUS-AI/data/synthetic/README.md", "NEXUS-AI/data/models/churn_xgb.joblib",
    "NEXUS-AI/docs/ARCHITECTURE.md", "NEXUS-AI/docs/DATABASE_SCHEMA.md",
    "NEXUS-AI/docs/API_DOCUMENTATION.md", "NEXUS-AI/docs/ML_PIPELINE.md",
    "NEXUS-AI/docs/USER_GUIDE.md", "NEXUS-AI/docs/TEST_REPORT.md",
    "NEXUS-AI/docs/DEPLOYMENT_GUIDE.md", "NEXUS-AI/docs/PROJECT_AUDIT.md",
    "NEXUS-AI/tests/test_api.py", "NEXUS-AI/tests/test_services.py",
}


def included_files():
    for item in INCLUDE:
        path = ROOT / item
        if not path.exists():
            raise FileNotFoundError(f"Required project path is missing: {path}")
        if path.is_file():
            yield path
            continue
        for child in path.rglob("*"):
            if not child.is_file():
                continue
            relative = child.relative_to(path)
            if any(part in SKIP_DIRS for part in relative.parts):
                continue
            if child.name == ".env" or child.suffix.lower() in {".db", ".log", ".pyc"}:
                continue
            yield child


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(set(included_files()))
    with ZipFile(OUT, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for file in files:
            archive.write(file, Path("NEXUS-AI") / file.relative_to(ROOT))

    with ZipFile(OUT, "r") as archive:
        broken = archive.testzip()
        names = set(archive.namelist())
        missing = REQUIRED - names
        forbidden = [name for name in names if name.endswith((".db", ".pyc", ".log")) or name.endswith("/.env")]
        if broken:
            raise RuntimeError(f"Corrupt ZIP member: {broken}")
        if missing:
            raise RuntimeError(f"ZIP is missing required paths: {sorted(missing)}")
        if forbidden:
            raise RuntimeError(f"ZIP contains excluded local files: {forbidden}")
        with TemporaryDirectory(prefix="nexus_zip_verify_") as temp:
            archive.extractall(temp)
            for relative in REQUIRED:
                if not (Path(temp) / relative).is_file():
                    raise RuntimeError(f"Extraction check failed for: {relative}")
    print(f"Created and verified {OUT}")
    print(f"Files: {len(files)} | ZIP size: {OUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
