# Micro-Monolith Template (FastAPI + PostgreSQL + Redis)

A backend starter template to clone and build features fast, while keeping software architecture disciplined from the first commit.

## What "Micro-Monolith" Means Here

This repository follows a **micro-monolith** approach: one deployable service, one codebase, and one operational unit, but internally organized with modular boundaries similar to microservices.

In practice, this means:
- Single application process (simple deployment and debugging).
- Internal separation by concerns (`core`, `storage`, `api`, future `modules`).
- Shared foundations (security, localization, error contract, rate limiting) reused by all features.
- Evolution path to extract modules later only if scale truly requires it.

This structure is used for teams or solo engineers who want:
- Fast product delivery without early distributed-system complexity.
- Strong architectural discipline and clean growth strategy.
- Production-ready defaults (health, migrations, cache, database, observability-ready dependencies).

## Why This Template Exists

I designed this template to solve a common backend problem: projects often move fast at the beginning, then become hard to maintain because structure and standards were delayed.

This template front-loads the fundamentals:
- Centralized and localized error handling.
- Clear infrastructure boundaries (database, cache, config).
- Reusable security primitives (JWT and password utilities).
- Migration-first mindset for schema evolution.
- Operational diagnostics through health and latency checks.

## Advantages and Trade-offs

### Advantages

- **High delivery speed:** feature teams can start immediately from a ready foundation.
- **Lower operational complexity:** one service to run, monitor, and deploy.
- **Consistent developer experience:** shared conventions for config, exceptions, and infra access.
- **Refactor-friendly architecture:** modular boundaries reduce coupling and simplify future extraction.
- **Frontend-friendly API contract:** stable error shape and message localization from day one.

### Disadvantages / Constraints

- **Single service scaling boundary:** all modules scale together unless later extracted.
- **Larger blast radius than microservices:** one process failure can affect all business domains.
- **Requires discipline:** module boundaries must be respected to avoid monolith entropy.
- **Potentially noisy dependency graph over time:** without periodic cleanup, shared code can become too broad.

## Engineering Principles Behind This Template

This template reflects a deliberate way of working:
- **Design for clarity first:** folder boundaries map directly to architecture decisions.
- **Stability before feature volume:** infrastructure and error contracts are treated as first-class.
- **Convention over ambiguity:** explicit settings, explicit exception types, explicit migration workflow.
- **Incremental architecture:** start monolithic, modularize internally, extract externally only with evidence.
- **Production-aware development:** health checks, latency classification, and secure primitives are built in early.

## Intended Outcomes

Publicly, this repository demonstrates:
- Detail-oriented backend architecture thinking.
- Organized and maintainable project design.
- Pragmatic system design choices with clear trade-offs.
- A repeatable engineering method for building reliable services quickly.

---

## Stack and Key Packages

Core technologies currently used in this template (from `requirements.txt`):

- `fastapi`, `starlette`, `uvicorn` - API framework and ASGI server.
- `sqlalchemy`, `asyncpg`, `psycopg-binary`, `alembic` - async database layer and migrations.
- `redis`, `fastapi-cache2` - Redis client and HTTP response caching backend.
- `slowapi`, `limits` - request rate limiting support.
- `pydantic`, `pydantic-settings`, `pydantic-extra-types` - settings and data validation.
- `python-jose`, `passlib`, `cryptography` - JWT and password hashing utilities.
- `pytest`, `pytest-asyncio` - testing support.
- `sentry-sdk` - error monitoring dependency available for future integration.

---

## Current Project Structure

```text
micro-monolith/
├── src/
│   ├── main.py                          # FastAPI app entry point + lifespan + health check
│   ├── api/
│   │   └── __init__.py                  # Expects versioned API packages (e.g., v1)
│   ├── core/
│   │   ├── app_settings.py              # Environment-based application settings
│   │   ├── localization.py              # i18n loader (accept-language -> locale map)
│   │   ├── security_dependency.py       # JWT and password utilities
│   │   ├── rate_limiter.py              # SlowAPI limiter with Redis storage
│   │   ├── postgres_encrypted_column.py # SQLAlchemy pgcrypto encrypted string column type
│   │   ├── exceptions/
│   │   │   ├── custom_exceptions.py     # Typed HTTP exceptions
│   │   │   ├── handlers.py              # Unified exception response handlers
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── storage/
│   │   ├── postgres.py                  # Async SQLAlchemy engine/session + DB ping
│   │   ├── redis.py                     # Async Redis client + Redis ping
│   │   ├── latency_class.py             # Latency classification helper
│   │   └── __init__.py
│   ├── locales/
│   │   ├── en.json                      # English message keys
│   │   └── ar.json                      # Arabic message keys
│   └── __init__.py
├── migrations/
│   ├── env.py                           # Alembic environment config
│   ├── script.py.mako                   # Alembic revision template
│   └── versions/
│       └── bbb0ef66e5d6_postgres_database_configuration.py
├── alembic.ini
├── requirements.txt
├── .gitignore
└── README.md
```

---

## What Is Already Implemented

### 1) FastAPI app lifecycle and middleware

`src/main.py` currently provides:
- App lifespan hook to verify Redis connectivity on startup.
- `FastAPICache` initialization using Redis backend.
- CORS middleware configured to allow all origins (update for production).
- Global exception handler registration.
- A health endpoint at `GET /xyz` to check API + Redis + PostgreSQL.

### 2) Health and latency diagnostics

`GET /xyz` returns:
- API status.
- Redis and database connection states.
- Response time in milliseconds.
- Latency class (`green`/`yellow`/`red`) using thresholds from `src/storage/latency_class.py`.

### 3) Centralized exception handling

`src/core/exceptions/handlers.py` standardizes JSON errors with:
- `status_code`
- localized `message`
- `message_key`
- `error_type`
- `timestamp`

This keeps frontend handling predictable across all errors.

### 4) Localization support

`src/core/localization.py`:
- Reads `accept-language` header.
- Supports `ar` and `en` locale files.
- Falls back to Arabic (`ar`) when language is missing/unsupported.
- Translates message keys from `src/locales/*.json`.

### 5) Security utilities

`src/core/security_dependency.py` includes:
- Password hashing and verification (Passlib/Argon2).
- Access token signing/decoding.
- Refresh token signing/decoding.
- JWT payload generation with `iat` and `exp`.

### 6) PostgreSQL encrypted column type

`EncryptedStringColumn` in `src/core/postgres_encrypted_column.py`:
- Encrypts on write using `pgp_sym_encrypt`.
- Decrypts on read using `pgp_sym_decrypt`.
- Relies on PostgreSQL `pgcrypto` extension.

### 7) Alembic migration baseline

Initial migration:
- Enables `pgcrypto` and `citext` extensions.
- Sets DB timezone to `Asia/Riyadh`.
- Shows optional `postgis` extension line commented for geospatial projects.

---

## Environment Configuration

Configuration is loaded from `.env` by `AppSettings` in `src/core/app_settings.py`.

Create a `.env` file in repository root and define these keys:

```env
DB_NAME=
SYNC_DB_URL=
ASYNC_DB_URL=
DB_ENCRYPTION_SECRET=

REDIS_URL=
REDIS_HOST=
REDIS_PORT=
REDIS_DB=

PROJECT=
API_VERSION_STR=
ENV=

JWT_SIGNING_ALGORITHM=
JWT_SECRET_KEY=
TOKEN_EXPIRY_MINUTES=
REFRESH_TOKEN_EXPIRY_DAYS=

RATE_LIMIT_LOCKOUT_MINUTES=
```

### Notes

- `SYNC_DB_URL` example: `postgresql+psycopg://user:password@localhost:5432/dbname`
- `ASYNC_DB_URL` example: `postgresql+asyncpg://user:password@localhost:5432/dbname`
- `REDIS_URL` example: `redis://localhost:6379/0`
- `ENV` expected values: `production` / `development` / `testing`

---

## Setup Guide

## 1) Clone repository

```bash
git clone git@github.com:4ami/micro-monolith.git
cd micro-monolith
```

## 2) Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3) Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 4) Prepare `.env`

- Copy the environment keys shown above.
- Add valid PostgreSQL and Redis connection values.

## 5) Run database migrations

```bash
alembic upgrade head
```

## 6) Start the API server

```bash
uvicorn src.main:app --reload
```

Server default URL: `http://127.0.0.1:8000`

---

## API Health Check

Endpoint:

```http
GET /xyz
```

Purpose:
- Confirms API process is up.
- Verifies PostgreSQL and Redis reachability.
- Reports service latency and timestamp.

If either dependency is down, response still provides diagnostic status details to help debugging.

---

## Migrations and Database Notes

- Alembic script location is configured in `alembic.ini` via `script_location = %(here)s/migrations`.
- Migration runtime DB URL is injected from app settings in `migrations/env.py`.
- The first revision is infrastructure-oriented (extensions/timezone), ideal for template bootstrap.
- For encrypted columns, ensure `DB_ENCRYPTION_SECRET` is set and `pgcrypto` extension remains enabled.

Create new migration:

```bash
alembic revision -m "describe_change"
```

Apply latest migrations:

```bash
alembic upgrade head
```

Rollback one step:

```bash
alembic downgrade -1
```

---

## How to Extend This Template (Feature Development Flow)

Recommended workflow when adding a new feature:

1. Create module structure under `src/modules/<feature_name>/`.
2. Add SQLAlchemy models and repository/service logic.
3. Add Pydantic schemas for request/response.
4. Add API routes in `src/api/v1/<feature_routes>.py`.
5. Register your router in an API aggregator (e.g., `src/api/v1/__init__.py`).
6. Include the API router in `src/main.py` via `app.include_router(...)`.
7. Add migration files for schema changes.
8. Add locale keys for new error and validation messages.
9. Add tests with `pytest` and `pytest-asyncio`.

---

## Production Hardening Checklist

Before deploying:

- Restrict CORS origins (do not keep `*`).
- Add structured logging (replace `print` fallback in security helpers).
- Add Sentry initialization if monitoring is required.
- Configure proper reverse proxy and HTTPS termination.
- Add auth/role dependencies on protected endpoints.
- Add CI checks for tests + linting + migrations validation.

---

## Template Status and Important Notes

This repository is a strong base template and already includes major infrastructure pieces. While extending it, keep these points in mind:

- `src/api/__init__.py` imports `v1`, but `src/api/v1` is not created yet.
- `src/__init__.py` imports `modules`, but `src/modules` is not created yet.
- Security settings naming should be kept consistent between settings keys and how they are accessed in code.

These are normal template-completion tasks and can be finalized quickly when you start implementing real domain features.

---

## Quick Commands

Run app:

```bash
uvicorn src.main:app --reload
```

Run tests:

```bash
pytest -q
```

Generate migration:

```bash
alembic revision -m "new_change"
```

Apply migration:

```bash
alembic upgrade head
```
