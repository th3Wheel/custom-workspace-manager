# Data Contracts

## SQLite Contract

Database file: `/data/state/jobs.db`

### jobs

```sql
CREATE TABLE IF NOT EXISTS jobs (
  job_id TEXT PRIMARY KEY,
  component_name TEXT NOT NULL,
  source_path TEXT NOT NULL,
  source_fingerprint TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('queued','running','succeeded','failed','quarantined')),
  failure_code TEXT,
  failure_message TEXT,
  created_at TEXT NOT NULL,
  started_at TEXT,
  ended_at TEXT,
  attempt_number INTEGER NOT NULL,
  parent_job_id TEXT,
  UNIQUE(component_name, source_fingerprint, attempt_number)
);
```

### job_events

```sql
CREATE TABLE IF NOT EXISTS job_events (
  event_id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id TEXT NOT NULL,
  stage TEXT NOT NULL,
  level TEXT NOT NULL CHECK (level IN ('info','warning','error')),
  code TEXT,
  message TEXT NOT NULL,
  event_at TEXT NOT NULL,
  FOREIGN KEY (job_id) REFERENCES jobs(job_id)
);
```

### artifacts

```sql
CREATE TABLE IF NOT EXISTS artifacts (
  artifact_id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id TEXT NOT NULL,
  artifact_type TEXT NOT NULL,
  artifact_path TEXT NOT NULL,
  checksum TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY (job_id) REFERENCES jobs(job_id)
);
```

### Indices

```sql
CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created_at);
CREATE INDEX IF NOT EXISTS idx_events_job_time ON job_events(job_id, event_at);
CREATE INDEX IF NOT EXISTS idx_artifacts_job ON artifacts(job_id);
```

## Terminal Status File Contract (`status.yaml`)

Write timing:
- Only after `jobs.status` is terminal (`succeeded`, `failed`, `quarantined`)
- Write atomically via `.tmp` then rename

### Schema (v1)

```yaml
schema_version: "1.0"
component:
  name: "Tail_RS485"
  source_path: "/data/incoming/Tail_RS485"
job:
  id: "job_20260522_0001"
  attempt_number: 1
  status: "failed"
  created_at: "2026-05-22T22:10:12Z"
  started_at: "2026-05-22T22:10:14Z"
  ended_at: "2026-05-22T22:10:19Z"
result:
  output_path: null
  rejected_path: "/data/rejected/Tail_RS485"
  artifacts: []
  warnings: []
  errors:
    - code: "MISSING_SVG_REFERENCE"
      message: "Missing SVG references: pcb/pcb.svg"
      file: "part.Tail_RS485_abc123.fzp"
```

### Required Fields

- `schema_version`
- `component.name`
- `job.id`
- `job.attempt_number`
- `job.status`
- `job.created_at`
- `job.ended_at`
- `result.errors` (empty array allowed)

### Optional Fields

- `job.started_at`
- `result.output_path`
- `result.rejected_path`
- `result.artifacts`
- `result.warnings`
