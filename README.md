# Marketplace

Local marketplace app (Craigslist/Marketplace-style): post items, browse/search by category and location, message sellers, save favorites.

## Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + Alembic, PostgreSQL
- **Frontend**: Vite + React + TypeScript, React Router, Tailwind CSS

## Running locally

```bash
# Postgres
docker compose up -d

# Backend (from backend/)
uv sync
uv run uvicorn app.main:app --reload

# Frontend (from frontend/)
npm install
npm run dev
```

Backend: http://localhost:8000 (docs at `/docs`)
Frontend: http://localhost:5173
