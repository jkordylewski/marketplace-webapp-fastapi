# Marketplace

Local marketplace app (Craigslist/Marketplace-style): post items, browse/search by category and location, message sellers, save favorites.

## Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + Alembic, PostgreSQL + PostGIS (geography search)
- **Frontend**: Vite + React + TypeScript, React Router, Tailwind CSS

## Running locally

Note: Postgres runs on host port **5433** (not 5432), since a native Postgres install may already be using 5432.

```bash
# Postgres (PostGIS-enabled)
docker compose up -d

# Backend (from backend/)
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

# Frontend (from frontend/)
npm install
npm run dev
```

Backend: http://localhost:8000 (docs at `/docs`)
Frontend: http://localhost:5173

## Testing

```bash
# from backend/ -- requires Postgres running (docker compose up -d)
uv run pytest
```

Tests run against a separate `marketplace_test` database (auto-created, migrated automatically), never the dev database. Each test runs in its own transaction that's rolled back afterward, so the test DB stays empty between runs.
