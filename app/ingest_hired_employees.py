import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List

from sqlalchemy.orm import Session

from app.models import Department, Job, HiredEmployee

DATA_DIR = Path("/app/data")
HIRED_EMPLOYEES_CSV = DATA_DIR / "hired_employees.csv"


def _parse_iso_z(ts: str) -> datetime:
    ts = ts.strip()
    if ts.endswith("Z"):
        ts = ts.replace("Z", "+00:00")
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def load_hired_employees_from_csv(db: Session, batch_size: int = 1000) -> Dict[str, Any]:
    if batch_size < 1 or batch_size > 1000:
        raise ValueError("batch_size must be between 1 and 1000")

    if not HIRED_EMPLOYEES_CSV.exists():
        raise FileNotFoundError(f"CSV not found at {HIRED_EMPLOYEES_CSV}")

    valid_departments = {row[0] for row in db.query(Department.id).all()}
    valid_jobs = {row[0] for row in db.query(Job.id).all()}

    existing_employee_ids = {row[0] for row in db.query(HiredEmployee.id).all()}

    inserted = 0
    skipped_existing = 0
    skipped_bad_fk = 0
    skipped_incomplete = 0


    buffer: List[HiredEmployee] = []

    with HIRED_EMPLOYEES_CSV.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for raw in reader:
            if not raw:
                continue
                        
            if len(raw) < 5 or any(cell.strip() == "" for cell in raw):
                skipped_incomplete += 1
                continue


            emp_id = int(raw[0])
            name = raw[1].strip()
            hired_at = _parse_iso_z(raw[2])
            dept_id = int(raw[3])
            job_id = int(raw[4])

            if emp_id in existing_employee_ids:
                skipped_existing += 1
                continue

            if dept_id not in valid_departments or job_id not in valid_jobs:
                skipped_bad_fk += 1
                continue

            buffer.append(
                HiredEmployee(
                    id=emp_id,
                    name=name,
                    datetime=hired_at,
                    department_id=dept_id,
                    job_id=job_id,
                )
            )

            if len(buffer) >= batch_size:
                db.add_all(buffer)
                db.flush()
                inserted += len(buffer)
                buffer.clear()

        if buffer:
            db.add_all(buffer)
            db.flush()
            inserted += len(buffer)

    db.commit()

    return {
        "source": str(HIRED_EMPLOYEES_CSV),
        "inserted": inserted,
        "skipped_existing": skipped_existing,
        "skipped_bad_fk": skipped_bad_fk,
        "batch_size": batch_size,
        "skipped_incomplete": skipped_incomplete,

    }
