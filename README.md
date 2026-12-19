# Online Reading Portal

A Kindle-style reading portal: Readers browse books and read page by page, and the portal
remembers the last page on the server, so reading resumes after logout or on another device.
Admins manage books and users and watch usage.

**Stack:** Django 5.2 LTS + Django REST Framework (JSON API), React + TypeScript (Vite),
PostgreSQL in the cloud. Requirements, design and decisions are in
[`ai_agent_assessment_kit/code/`](ai_agent_assessment_kit/code/) (`PROJECT_CONTEXT.md`,
`DECISION_LOG.md`).

## Status

All Must-have features are built (accounts, books, catalog and search, reader with resume, library, bookmarks, ratings, dashboards, user management, demo data). See `docs/ASSESSMENT.md` for the summary, demo script and known limits. (Original note: M0 and M1 were built first.) What works: sign-up (always a
Reader), login, logout, server-side sessions with CSRF protection, Admin and Reader roles checked
on the server, the first Admin created from configuration, and a React app with login, sign-up
and role-based pages. Books, reading and dashboards are the following milestones.

## Prerequisites

| Tool | Needed for | Tested with |
|---|---|---|
| Python 3.13 (`py -3.13`) | backend | 3.13.7 |
| Node.js 22.12 or newer, npm | frontend | Node 24.11.0, npm 11.6.1 |
| Docker Desktop | backend tests only (a throwaway PostgreSQL container) | engine 28.5.1 |
| A cloud PostgreSQL database (Neon is the proposed provider) | running the app | not yet connected |

The commands below are PowerShell, run from the repository root. The virtual environment and
`node_modules` live **outside** the repository because it sits in OneDrive, which would
otherwise sync thousands of dependency files.

## One-time setup

```powershell
# 1. Backend: virtual environment outside OneDrive, then dependencies
py -3.13 -m venv "$HOME\.venvs\reading-portal"
& "$HOME\.venvs\reading-portal\Scripts\python.exe" -m pip install -r backend\requirements-dev.txt

# 2. Frontend: install, then move node_modules outside OneDrive and link it back
npm --prefix frontend install
.\scripts\link-node-modules.ps1
```

Run `.\scripts\link-node-modules.ps1` again after every `npm install` or `npm ci`; npm replaces
the link with a real folder.

### Configuration (secrets)

```powershell
Copy-Item .env.example .env
```

Edit `.env` yourself and fill in the values. `.env` is git-ignored: never commit it and never
paste its values into chat, issues or logs.

| Variable | Needed for | Notes |
|---|---|---|
| `DJANGO_SECRET_KEY` | run | Generate: `& "$HOME\.venvs\reading-portal\Scripts\python.exe" -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEMO_PASSWORD` | `seed_demo` | Password for 3 demo Readers (`asha@`, `ben@`, `chloe@demo.example`); run on an empty database only |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME` | `seed_admin` | The first Admin. The command refuses weak passwords, never prints the password and never changes an existing account |
| `DATABASE_URL` | run | `postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require` from your cloud provider. Use the direct (non-pooled) string. A non-local host without `sslmode=require` is refused. |
| `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | production only | Comma-separated |
| `LOG_LEVEL` | optional | Defaults to INFO |
| `TEST_DATABASE_URL` | tests | Set for you by `scripts\with-test-db.ps1`; must be on this machine |

## Run (development)

```powershell
# Terminal 1: apply migrations to your cloud database, then start the API on 127.0.0.1:8000
cd backend
& "$HOME\.venvs\reading-portal\Scripts\python.exe" manage.py migrate
& "$HOME\.venvs\reading-portal\Scripts\python.exe" manage.py seed_admin
& "$HOME\.venvs\reading-portal\Scripts\python.exe" manage.py runserver

# Terminal 2: start the web app on http://localhost:5173
npm --prefix frontend run dev
```

Open <http://localhost:5173>. Sign up as a Reader, or log in as the Admin you seeded. The footer
says whether the server and database are reachable. The Vite server forwards `/api` to Django, so
the browser only ever talks to one origin (needed for the session and CSRF cookies).

## Test, lint and type-check

Pull the test database image once (a download of about 440 MB on disk):

```powershell
docker pull postgres:17-alpine
```

Backend (from `backend`):

```powershell
cd backend
$venv = "$HOME\.venvs\reading-portal\Scripts"
& "$venv\ruff.exe" check .
& "$venv\ruff.exe" format --check .
& "$venv\mypy.exe" .
..\scripts\with-test-db.ps1 { & "$venv\pytest.exe" }
..\scripts\with-test-db.ps1 { & "$venv\python.exe" manage.py makemigrations --check --dry-run --settings=config.settings.test }
```

`with-test-db.ps1` starts a disposable PostgreSQL container (no volume, `127.0.0.1` only, random
throwaway password), runs the script block, and removes the container afterwards. Tests never
touch the cloud database; the test settings refuse a non-local `TEST_DATABASE_URL`.

Frontend (from the repository root):

```powershell
npm --prefix frontend run lint
npm --prefix frontend run format:check
npm --prefix frontend run typecheck
npm --prefix frontend test
npm --prefix frontend run build
```

### After changing the API

```powershell
cd backend
& "$HOME\.venvs\reading-portal\Scripts\python.exe" manage.py spectacular --settings=config.settings.test --validate --fail-on-warn --file ..\docs\openapi.yaml
cd ..
npm --prefix frontend run gen:api
```

Commit `docs/openapi.yaml` and `frontend/src/api/schema.d.ts` together. CI fails if either is stale.

## Project layout

```
backend/            Django project: config/ (settings, env loading), accounts/, common/
frontend/           React + TypeScript app (Vite)
docs/openapi.yaml   API contract generated from the backend (committed)
scripts/            with-test-db.ps1 (throwaway test database), link-node-modules.ps1
.github/workflows/  CI: backend and frontend jobs
```

## What has and has not been verified (2026-12-19, Windows 11)

Verified by running them: backend install; ruff, ruff format and mypy; all 98 backend tests on a
throwaway PostgreSQL 17 container; `makemigrations --check`; OpenAPI generation and validation;
frontend install, ESLint, Prettier, `tsc`, 25 Vitest tests and the production build; Django on
`:8000` with Vite on `:5173`, driving sign-up, login, logout, roles and CSRF over real HTTP through
the proxy; a real HTTP 503 when the database is unreachable; `check --deploy` (two known warnings,
see below). The browser UI itself was exercised only through component tests so far.

**Not verified:** connecting to your cloud database (`.env` was not provided); the GitHub Actions
workflow (nothing has been pushed); a fresh-clone run of this README on another machine; the
Python virtual-environment `Activate.ps1` path (commands above use explicit paths instead).

## Known limitations of the skeleton

- Production settings exist but are incomplete: `check --deploy` warns about `SECURE_HSTS_SECONDS`
  and `SECURE_SSL_REDIRECT`. A Content-Security-Policy header, static-file serving, a production
  WSGI server and a least-privilege database role are planned for milestones M12 and M14.
- No statement timeout yet: poolers such as Neon's reject the startup option, so it will be set
  at the database-role level in M12.
- `pip-audit`, `bandit` and Playwright end-to-end tests arrive with their milestones; `npm audit`
  reports no vulnerabilities today.
