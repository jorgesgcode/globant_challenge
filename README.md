# Globant – Data Engineering Coding Challenge

This repository contains my solution for the Globant Data Engineering Coding Challenge, implemented using FastAPI, PostgreSQL, and Docker Compose.

The objective of this challenge is to ingest historical CSV data into a relational database and expose analytical queries through a clean, reproducible API.

All components run inside Docker containers. No local database or virtual environment is required.

------------------------------------------------------------

Tech Stack

- Python 3.12
- FastAPI
- PostgreSQL 16
- SQLAlchemy 2.x
- Docker & Docker Compose

------------------------------------------------------------

Project Structure

globant_challenge/
├── app/
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── ingest_departments.py
│   ├── ingest_jobs.py
│   ├── ingest_hired_employees.py
│   ├── query_hires_by_quarter.py
│   ├── query_departments_above_mean.py
│   └── sql/
│       └── init.sql
├── data/
│   ├── departments.csv
│   ├── jobs.csv
│   └── hired_employees.csv
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md

------------------------------------------------------------

How to Run the Project

1. Build and start the services

docker compose up -d --build

This will start:
- db: PostgreSQL with the schema initialized automatically
- api: FastAPI application

------------------------------------------------------------

Health Check

curl http://localhost:8000/health

Expected response:
{"status":"ok"}

------------------------------------------------------------

Data Ingestion Endpoints

CSV files are mounted as read-only volumes inside the API container and treated as immutable input data.

All ingestion endpoints:
- run inside a single database transaction
- support batch sizes between 1 and 1000
- are safe to re-run (duplicate IDs are skipped)

------------------------------------------------------------

Ingest Departments

curl -X POST "http://localhost:8000/ingest/departments?batch_size=1000"

------------------------------------------------------------

Ingest Jobs

curl -X POST "http://localhost:8000/ingest/jobs?batch_size=1000"

------------------------------------------------------------

Ingest Hired Employees

curl -X POST "http://localhost:8000/ingest/hired-employees?batch_size=1000"

During ingestion:
- timestamps ending in Z are parsed as UTC
- rows with missing mandatory fields are skipped
- foreign keys are validated before insert

Example response:
{
  "inserted": 1929,
  "skipped_existing": 0,
  "skipped_bad_fk": 0,
  "skipped_incomplete": 70
}

------------------------------------------------------------

Analytical Query Endpoints

Hires by Quarter (per Department and Job)

Returns the number of hires per quarter for a given year.

GET /query/hires-by-quarter?year=2021

Example:
curl "http://localhost:8000/query/hires-by-quarter?year=2021"

------------------------------------------------------------

Departments Above Mean Hires

Returns departments whose number of hires is above the average for a given year.

GET /query/dep-above-mean?year=2021

Example:
curl "http://localhost:8000/query/dep-above-mean?year=2021"

------------------------------------------------------------

Design Decisions

- Docker-only execution for reproducibility
- Explicit SQL for analytical queries instead of ORM abstractions
- Batch inserts to control memory usage and transaction size
- Read-only mounted CSV files to avoid side effects
- Deterministic ingestion with explicit skipped row counters
- Clear separation between ingestion logic and analytical queries

------------------------------------------------------------

Database Validation

docker compose exec db psql -U app -d company

Example:
SELECT COUNT(*) FROM hired_employees;

------------------------------------------------------------

Notes for Reviewers

This project prioritizes clarity over cleverness, explicit logic over hidden abstractions, and reproducibility over local shortcuts.

The API is intentionally minimal and focused on the challenge requirements.


