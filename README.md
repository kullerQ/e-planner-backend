# E-Planner Backend

Modern backend API for E-Planner, built with FastAPI and async SQLAlchemy.
It provides authentication and domain APIs for users, groups, tags, tasks, activity history, and background jobs.

## Features

- JWT authentication (register/login)
- User profile endpoints
- Task groups, task tags, and task CRUD flows
- Activity history endpoints
- Background jobs API
- OpenAPI docs via Swagger and ReDoc

## Tech Stack

- Python 3.13
- FastAPI + Uvicorn
- SQLAlchemy (async) + Alembic
- PostgreSQL + asyncpg
- Pydantic Settings
- `uv` for environment and dependency management
- Ruff + MyPy (strict mode)

## Prerequisites

- Python 3.13+
- Docker (for local PostgreSQL or Compose workflow)
- `uv` installed

## Quick Start (Local)

```bash
uv sync --locked
```

Create `.env` with at least:

```bash
E_PLANNER_BACKEND_HOST=127.0.0.1
E_PLANNER_BACKEND_PORT=8000
E_PLANNER_BACKEND_RELOAD=True
E_PLANNER_BACKEND_ENVIRONMENT=dev

E_PLANNER_BACKEND_DB_HOST=localhost
E_PLANNER_BACKEND_DB_PORT=5432
E_PLANNER_BACKEND_DB_USER=e_planner_backend
E_PLANNER_BACKEND_DB_PASS=e_planner_backend
E_PLANNER_BACKEND_DB_BASE=e_planner_backend

E_PLANNER_BACKEND_AUTH__JWT_ALGORITHM=HS256
E_PLANNER_BACKEND_AUTH__JWT_SECRET_KEY=replace_with_long_random_secret
E_PLANNER_BACKEND_AUTH__SECURE_COOKIE=False
```

Start Postgres (example):

```bash
docker run --name e-planner-db -p 5432:5432 -e POSTGRES_PASSWORD=e_planner_backend -e POSTGRES_USER=e_planner_backend -e POSTGRES_DB=e_planner_backend postgres:18.1-bookworm
```

Run DB migrations and start API:

```bash
uv run alembic upgrade head
uv run -m e_planner_backend
```

API URL: [http://localhost:8000](http://localhost:8000)

## API Documentation

- Swagger UI: [http://localhost:8000/api/docs](http://localhost:8000/api/docs)
- ReDoc: [http://localhost:8000/api/redoc](http://localhost:8000/api/redoc)
- OpenAPI JSON: [http://localhost:8000/api/openapi.json](http://localhost:8000/api/openapi.json)

## Scripts

```bash
uv run ruff check . --fix   # lint and auto-fix
uv run mypy --strict .      # strict type checking
uv run pytest -vv .         # run test suite
uv run pre-commit install   # install git hooks
```

## Docker Compose

This repository compose file runs backend services only (API + DB + migrator).
Frontend must run separately and join the same shared Docker network.

Create the shared network once (or use your existing one):

```bash
docker network create eplanner-shared-network
```

Run backend stack:

```bash
docker compose up --build
```

Expected backend ports:
- Backend API: `8000`
- PostgreSQL: `5432`

Network notes:
- Backend joins `SHARED_BACKEND_NETWORK` (default: `eplanner-shared-network`).
- Frontend container must also join the same network.
- Frontend API URL in that network should typically target `http://backend:8000/api`.

## Migrations

```bash
uv run alembic upgrade head                              # apply all pending migrations
uv run alembic downgrade <revision_id>                   # downgrade to specific revision
uv run alembic downgrade base                            # rollback everything
uv run alembic revision --autogenerate -m "desc change" # generate migration
```

## Project Structure

```text
e_planner_backend/
  db/            # SQLAlchemy models, DAO layer, migrations
  services/      # auth/security/storage and domain services
  web/
    api/         # API routers and schemas
    application.py
  settings.py    # environment-driven app settings
tests/           # unit and integration tests
```

## Development Notes

- Environment variables use the `E_PLANNER_BACKEND_` prefix.
- Nested settings use `__` (example: `E_PLANNER_BACKEND_AUTH__JWT_SECRET_KEY`).
- Keep secrets out of git (`.env` should stay local).
