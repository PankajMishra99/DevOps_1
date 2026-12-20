# Pulse — System Health Monitoring API

A local-first Python monitoring application with a FastAPI REST API, responsive browser dashboard, SQLite history, structured application logs, and pytest coverage. The app reads CPU, memory, disk, and process uptime information; it does not change host settings or run external commands.

## Project structure

```text
cluster/
|-- backend/                 # FastAPI application code
|-- frontend/                # Browser dashboard
|-- projects/                # Future modules/projects
|-- tests/                   # Application tests
|-- backup/                  # PostgreSQL backup files
|-- data/                    # Application data
|-- scripts/
|   |-- backup.sh            # Linux/WSL PostgreSQL backup
|   `-- restore.sh           # Linux/WSL PostgreSQL restore
|-- .env
|-- .env.example
|-- .dockerignore
|-- .gitignore
|-- backup-pulse.ps1         # Windows PostgreSQL backup
|-- docker-compose.yml
|-- Dockerfile
|-- requirements.txt
`-- README.md
```

## Python dependencies

Python 3.11 or newer is required. Install the packages listed in `requirements.txt`:

- FastAPI, Uvicorn, Pydantic
- psutil for read-only system metrics
- SQLAlchemy for database access
- psycopg for optional PostgreSQL URLs; SQLite is the default
- python-dotenv for local `.env` configuration
- pytest and HTTPX for tests and FastAPI `TestClient`

## Database setup

SQLite is initialized automatically when the application starts. By default, the database is `data/monitor.db`; the application creates the parent directory and tables when needed. Monitoring snapshots are stored whenever `GET /api/system/overview` is requested.

To configure the application:

1. Copy `.env.example` to `.env`.
2. Keep `DATABASE_URL=sqlite:///./data/monitor.db` for the default local database.
3. Optionally set `MONITOR_DISK_PATH` to the filesystem path whose capacity should be reported and set `LOG_LEVEL` to `DEBUG`, `INFO`, `WARNING`, or `ERROR`.

The database layer uses SQLAlchemy and accepts a PostgreSQL SQLAlchemy URL such as `postgresql+psycopg://user:password@host:5432/database`. SQLite remains the initial default. Keep local secrets in `.env`, which is excluded from source control.

## Docker Compose backups

Start the Compose services before backing up or restoring the PostgreSQL database. From the project root, run the scripts with Bash on Linux or WSL:

```bash
docker compose up -d
bash scripts/backup.sh
bash scripts/restore.sh backup/pulse_YYYY-MM-DD_HH-MM-SS.dump --yes
```

Backups are written to `backup/` as PostgreSQL custom-format dumps. Restore replaces matching database objects, so verify the selected dump before confirming with `--yes`. The Windows backup workflow is available in `backup-pulse.ps1`.

## Run locally

Run these commands yourself from the project root.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --app-dir backend --reload
```

### Ubuntu / WSL

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --app-dir backend --reload
```

Open <http://127.0.0.1:8000> for the dashboard. Interactive API documentation is available at <http://127.0.0.1:8000/docs>.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application/API liveness response |
| GET | `/api/system/cpu` | CPU utilization, core count, and frequency |
| GET | `/api/system/memory` | Total, available, used, and percentage |
| GET | `/api/system/disk` | Configured disk capacity and usage |
| GET | `/api/system/overview` | Combined snapshot; also persists one history record |
| GET | `/api/system/history?limit=20` | Newest persisted monitoring records (limit 1–200) |
| GET | `/api/logs?limit=30` | Recent in-memory application log events (limit 1–100) |

The overview reports both host system uptime and service-process uptime. Log events are kept in a bounded in-memory buffer; monitoring history is stored in the configured database.

## API testing

With the virtual environment active and dependencies installed, run the tests from the project root:

```powershell
python -m pytest -v
```

```bash
python -m pytest -v
```

The tests cover all monitoring API routes, response/error behavior, metric readers, and persistence. API tests use FastAPI `TestClient` and a temporary in-memory SQLite database.

## Expected application output

The dashboard displays live CPU, memory, and disk percentages; application uptime and health; persisted recent snapshots; and recent application log entries. Values vary by machine.

Example `GET /health` response:

```json
{
  "status": "healthy",
  "service": "system-health-monitor"
}
```

Example `GET /api/system/overview` response shape:

```json
{
  "recorded_at": "2026-12-04T02:53:00Z",
  "application_status": "healthy",
  "api_status": "healthy",
  "system_uptime_seconds": 540000.0,
  "application_uptime_seconds": 18.42,
  "cpu": {
    "usage_percent": 7.3,
    "logical_cores": 8,
    "physical_cores": 4,
    "frequency_mhz": 2400.0
  },
  "memory": {
    "total_bytes": 16777216000,
    "available_bytes": 9200000000,
    "used_bytes": 7577216000,
    "usage_percent": 45.2
  },
  "disk": {
    "path": "/",
    "total_bytes": 500000000000,
    "used_bytes": 220000000000,
    "free_bytes": 280000000000,
    "usage_percent": 44.0
  }
}
```

## Manual learning challenges

These are learning tasks for you to perform yourself. No Git, container, CI, cloud, Kubernetes, or monitoring infrastructure commands or workflows are run or generated by this application.

### Level 1 — Python application

- [ ] Create your project folder and inspect the source layout.
- [ ] Create a Python virtual environment.
- [ ] Install the listed Python dependencies.
- [ ] Run the application locally and view the dashboard.
- [ ] Test `/health` and all `/api/system/*` endpoints.
- [ ] Run the pytest suite and investigate any failures.
- [ ] Change the monitored disk path using local configuration and compare results.
- [ ] Inspect a saved record in SQLite after refreshing the overview.

### Level 2 — Git and GitHub

- [ ] Initialize a Git repository and inspect which files are ignored.
- [ ] Commit the application source.
- [ ] Create a GitHub repository and push your branch.
- [ ] Create a feature branch, make a small code change, and merge it.

### Level 3 — Docker

- [ ] Write a Dockerfile manually.
- [ ] Build and run an image, mapping the app port.
- [ ] Inspect application/container logs and diagnose a deliberately introduced error.
- [ ] Write a Compose configuration manually and consider where persistent database data belongs.

### Level 4 — CI/CD

- [ ] Create a GitHub Actions workflow manually.
- [ ] Configure the workflow to run tests.
- [ ] Add image building and registry publishing only after the test job passes.
- [ ] Inspect a failed run and identify its first failing step.

### Level 5 — Kubernetes

- [ ] Start Minikube manually and inspect the cluster.
- [ ] Write Deployment and Service YAML files manually.
- [ ] Deploy the app, scale replicas, and observe pod replacement.
- [ ] Perform a rolling update and practice rollback.

### Level 6 — Monitoring

- [ ] Configure Prometheus manually and decide which app metrics to scrape.
- [ ] Connect Grafana and build a dashboard.
- [ ] Create an alert and test it with a controlled condition.
- [ ] Investigate performance using measured evidence and application logs.

### Level 7 — AI + DevOps

- [ ] Connect an LLM to the application without committing credentials.
- [ ] Build an assistant that summarizes supplied application logs.
- [ ] Analyze Docker and Kubernetes errors using actual logs and status output.
- [ ] Require human approval before any proposed corrective action is executed.
