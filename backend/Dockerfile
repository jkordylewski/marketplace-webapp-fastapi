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
#
# --host 0.0.0.0, not the IPv6 wildcard: this guest's network stack turned
# out to be IPv4-only end to end (confirmed by testing inside the Machine),
# despite Fly's private network addresses looking like IPv6. The frontend
# reaches this app via its public fly-proxy route (flycast), not a direct
# connection to this bind address, so this doesn't need to change for that.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
