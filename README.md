# PACUCOA Readiness Analytics — Phase 1

Local development monorepo with a React/TypeScript/Vite application and a FastAPI service. The initial phase establishes the shell, health endpoints, database schema and migration workflow. It does not calculate readiness scores, train models, or create prediction data.

## Requirements

- Windows 11, PowerShell 5.1+
- Python 3.12 (3.12 or 3.13 supported by the package metadata)
- Node.js 20+ and npm
- MySQL 8

## Setup

From the repository root in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

Set a random secret of at least 32 characters in `.env`. Set `DATABASE_URL` to a MySQL 8 database and create that database/user separately. Credentials belong only in the ignored `.env`, never source files. The example URL uses PyMySQL.

Apply schema and start both apps (run the migration from the backend folder so Alembic reads `.env`):

```powershell
Push-Location .\backend
.venv\Scripts\python.exe -m alembic upgrade head
Pop-Location
.\scripts\start.ps1
```

Open http://localhost:5173. API docs are at http://localhost:8000/docs. The login interface is a visual shell only; authentication endpoints are not part of Phase 1.

Stop the saved development processes with `.\scripts\stop.ps1`. Run type checks, the production frontend build, and backend tests with `.\scripts\verify.ps1`.

## API

- `GET /health` — process liveness
- `GET /api/v1/health` — versioned service liveness

Both endpoints are database-independent. API errors use a generic 500 message; internal exceptions are logged server-side.

## Data import plan

Historical accreditation records may be incomplete, inconsistent, or span changing rubrics. Phase 1 creates no synthetic records. Before importing, inventory source files and owners; preserve immutable originals outside the application database; document source, date range, rubric/version, institution/program identifiers, and known gaps. Define a versioned field mapping and validation rules, normalize identifiers, retain source provenance, and stage imports for review. Reject malformed rows with row-level reasons while allowing valid partial batches. Reconcile counts and samples with data owners, record import audit metadata, and only then promote approved records. Track missingness explicitly; do not impute or infer outcomes without a separately reviewed methodology. Build dataset quality reports before any model work.

## Initial tables

`users`, `roles`, `permissions`, `user_roles`, `institutions`, `colleges`, `academic_programs`, `accreditation_cycles`, and `audit_logs`. IDs are UUIDs. Timestamped entities have `created_at`/`updated_at`; associations enforce uniqueness and foreign keys restrict destructive academic hierarchy changes. Alembic is the schema authority; never create tables independently at application startup.

## Next phase

Agree the historical data dictionary and import acceptance criteria with data owners, then implement a reviewed, auditable staging/import workflow and its validation reports before readiness analytics.
