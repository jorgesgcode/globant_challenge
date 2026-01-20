import csv
from pathlib import Path
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from app.models import Department

DATA_DIR = Path("/app/data")
DEPARTMENTS_CSV = DATA_DIR / "departments.csv"


def load_departments_from_csv(db: Session, batch_size: int = 1000) -> Dict[str, Any]:
    if batch_size < 1 or batch_size > 1000:
        raise ValueError("batch_size must be between 1 and 1000")

    if not DEPARTMENTS_CSV.exists():
        raise FileNotFoundError(f"CSV not found at {DEPARTMENTS_CSV}")

    inserted = 0
    skipped = 0

    existing_ids = {row[0] for row in db.query(Department.id).all()}

    to_insert: List[Department] = []

    with DEPARTMENTS_CSV.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for raw in reader:
            if not raw:
                continue
            dept_id = int(raw[0])
            dept_name = raw[1].strip()

            if dept_id in existing_ids:
                skipped += 1
                continue

            to_insert.append(Department(id=dept_id, department=dept_name))

            if len(to_insert) >= batch_size:
                db.add_all(to_insert)
                db.flush()
                inserted += len(to_insert)
                to_insert.clear()

        if to_insert:
            db.add_all(to_insert)
            db.flush()
            inserted += len(to_insert)

    db.commit()

    return {
        "source": str(DEPARTMENTS_CSV),
        "inserted": inserted,
        "skipped": skipped,
        "batch_size": batch_size,
    }
