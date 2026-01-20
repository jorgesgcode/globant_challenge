from typing import Any, Dict, List

from sqlalchemy import text
from sqlalchemy.orm import Session


def hires_by_quarter(db: Session, year: int) -> List[Dict[str, Any]]:
    sql = text("""
        SELECT
            d.department AS department,
            j.job AS job,
            EXTRACT(QUARTER FROM he.datetime) AS quarter,
            COUNT(*) AS hires
        FROM hired_employees he
        JOIN departments d ON he.department_id = d.id
        JOIN jobs j ON he.job_id = j.id
        WHERE EXTRACT(YEAR FROM he.datetime) = :year
        GROUP BY
            d.department,
            j.job,
            EXTRACT(QUARTER FROM he.datetime)
        ORDER BY
            d.department,
            j.job,
            quarter;
    """)
    rows = db.execute(sql, {"year": year}).mappings().all()
    return [dict(r) for r in rows]
