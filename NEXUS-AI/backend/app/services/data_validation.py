import csv
import io
from fastapi import HTTPException


def validate_customer_csv(body: bytes, content_type: str):
    if "text/csv" not in content_type and "text/plain" not in content_type:
        raise HTTPException(400, "Send a CSV file with text/csv content type.")
    if len(body) > 5 * 1024 * 1024:
        raise HTTPException(413, "CSV file exceeds the 5 MB demo limit.")
    try:
        raw = body.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(400, "CSV must use UTF-8 encoding.") from exc
    reader = csv.DictReader(io.StringIO(raw))
    required = {"id", "product"}
    missing = required - set(reader.fieldnames or [])
    if missing:
        raise HTTPException(400, f"Missing required columns: {', '.join(sorted(missing))}")
    records = list(reader)
    if len(records) > 50000:
        raise HTTPException(413, "CSV file exceeds the 50,000 row demo limit.")
    if any(None in row for row in records):
        raise HTTPException(400, "Some CSV rows have a different number of columns than the header.")
    ids = [(row.get("id") or "").strip() for row in records]
    empty_ids = sum(not value for value in ids)
    duplicates = len(ids) - len(set(value for value in ids if value))
    invalid_products = sum((row.get("product") or "").strip() not in {"DramaHits", "PasarGames"} for row in records)
    return {"mode": "validation_only", "rows": len(records), "duplicate_ids": duplicates,
            "empty_ids": empty_ids, "invalid_products": invalid_products,
            "columns": reader.fieldnames, "valid": not (duplicates or empty_ids or invalid_products),
            "status": "validated; persistence requires mapping and review",
            "message": "Upload was checked but not merged into the demo database."}
