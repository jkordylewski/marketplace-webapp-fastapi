FROM python:3.11-slim AS builder

# uv manages deps from pyproject.toml/uv.lock instead of pip.
COPY --from=ghcr.io/astral-sh/uv:0.9.9 /uv /uvx /usr/local/bin/

WORKDIR /app
COPY pyproject.toml uv.lock ./
# --no-install-project: cache the dependency layer separately from app code,
# so editing app/ doesn't bust the (slow) dependency-resolution layer.
RUN uv sync --frozen --no-install-project --no-dev

COPY . .
RUN uv sync --frozen --no-dev

FROM python:3.11-slim

RUN useradd --create-home appuser
WORKDIR /app
COPY --from=builder --chown=appuser /app /app
USER appuser

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000

# Migrate then serve. Fly runs one instance of the release command's worth
# of risk on every deploy, so this keeps schema and app version in lockstep
# without a separate release-command step to maintain.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
