from fastapi import FastAPI, Query, Depends
from sqlalchemy.orm import Session

from app.db import get_db_session
from app.ingest_departments import load_departments_from_csv
from app.ingest_jobs import load_jobs_from_csv
from app.ingest_hired_employees import load_hired_employees_from_csv
from app.query_hires_by_quarter import hires_by_quarter
from app.query_dep_above_mean import dep_above_mean



app = FastAPI(title="Globant Challenge", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ingest/departments")
def ingest_departments(
    batch_size: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db_session),
):
    return load_departments_from_csv(db=db, batch_size=batch_size)

@app.post("/ingest/jobs")
def ingest_jobs(
    batch_size: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db_session),
):
    return load_jobs_from_csv(db=db, batch_size=batch_size)

@app.post("/ingest/hired-employees")
def ingest_hired_employees(
    batch_size: int = Query(1000, ge=1, le=1000),
    db: Session = Depends(get_db_session),
):
    return load_hired_employees_from_csv(db=db, batch_size=batch_size)

@app.get("/query/hires-by-quarter")
def query_hires_by_quarter(
    year: int = Query(..., ge=1900, le=2100),
    db: Session = Depends(get_db_session),
):
    return {"year": year, "results": hires_by_quarter(db=db, year=year)}

@app.get("/query/dep-above-mean")
def query_dep_above_mean(
    year: int = Query(..., ge=1900, le=2100),
    db: Session = Depends(get_db_session),
):
    return {
        "year": year,
        "results": dep_above_mean(db=db, year=year)
    }
