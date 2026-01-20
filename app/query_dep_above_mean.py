from typing import Any, Dict, List

from sqlalchemy import text
from sqlalchemy.orm import Session


def dep_above_mean(db: Session, year: int) -> List[Dict[str, Any]]:
    sql = text("""
        WITH hires_by_dep AS (
            SELECT
                d.id AS dep_id,
                d.department AS dep,
                COUNT(*) AS hires
            FROM hired_employees he
            JOIN departments d ON he.department_id = d.id
            WHERE EXTRACT(YEAR FROM he.datetime) = :year
            GROUP BY d.id, d.department
        ),
        dep_avg AS (
            SELECT AVG(hires)::numeric AS avg_hires
            FROM hires_by_dep
        )
        SELECT
            h.dep_id,
            h.dep,
            h.hires
        FROM hires_by_dep h
        CROSS JOIN dep_avg a
        WHERE h.hires > a.avg_hires
        ORDER BY h.hires DESC, h.dep;
    """)
    rows = db.execute(sql, {"year": year}).mappings().all()
    return [dict(r) for r in rows]

