CREATE TABLE IF NOT EXISTS departments (
  id INTEGER PRIMARY KEY,
  department TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY,
  job TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hired_employees (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  datetime TIMESTAMP NOT NULL,
  department_id INTEGER NOT NULL,
  job_id INTEGER NOT NULL,
  CONSTRAINT fk_department
    FOREIGN KEY (department_id) REFERENCES departments(id),
  CONSTRAINT fk_job
    FOREIGN KEY (job_id) REFERENCES jobs(id)
);
