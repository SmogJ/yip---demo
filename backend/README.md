# YIP Backend (Django Modular Monolith)

Server-rendered Django + PostgreSQL backend for **Youth Impact Project (YIP) Pilot #1** (ages 18–30, free recorded lesson + free weekly quiz).

## Module layout

- `config/` — Project settings (`settings/base.py`, `settings/dev.py`, `settings/prod.py`), root URLs, and `/healthz/` liveness check.
- `accounts/` — Custom `User` model (`display_name`, `age_verified_18_plus`), Pilot #1 signup, and participant progress dashboard.
- `content/` — `Offering` model for live events and recorded lessons (`free` vs `subscription_gated`).
- `quizzes/` — `QuizOccurrence` (explicit UTC `opens_at`/`closes_at`, displayed in `Africa/Lagos`), `Question`, `Choice`, `QuizAttempt`, server-side scoring, HTML + JSON views, and `seed_pilot` management command.
- `rewards/` — Append-only `PointLedgerEntry` with `idempotency_key` and linked reversal support.

## Local setup (Windows / PowerShell)

From the repository root:

```powershell
# 1. Create and activate virtual environment (if not already created)
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -e .\backend

# 3. Apply migrations and seed Pilot #1 sample data
python backend\manage.py migrate
python backend\manage.py seed_pilot

# 4. Run system checks and tests
python backend\manage.py check
python backend\manage.py test accounts content quizzes rewards

# 5. Start local server
python backend\manage.py runserver
```

By default, `config.settings.dev` uses SQLite (`backend/db.sqlite3`) when `POSTGRES_DB` is unset. Set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT` (see `backend/.env.example`) to run against PostgreSQL locally.

## Key routes

| Route | Purpose |
| --- | --- |
| `/` | Pilot #1 home (published lessons and quizzes) |
| `/accounts/signup/` | Pilot #1 registration (18–30 confirmation required) |
| `/accounts/login/` | Sign in |
| `/accounts/dashboard/` | Participant quiz attempts and points ledger |
| `/quizzes/play/<slug>/` | Server-rendered lesson + quiz submission page |
| `/quizzes/<slug>/` | Quiz metadata JSON (answers hidden until close) |
| `/healthz/` | Health check endpoint (`{"status": "ok"}`) |
| `/admin/` | Django admin (staff only) |

## CI

`.github/workflows/backend-ci.yml` runs `makemigrations --check --dry-run`, `manage.py check`, `manage.py migrate`, and the full Django test suite against a PostgreSQL 16 service container on pushes/PRs touching `backend/`.
