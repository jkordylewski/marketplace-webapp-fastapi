import os
from pathlib import Path

from dotenv import dotenv_values

BACKEND_DIR = Path(__file__).resolve().parent.parent
_env = dotenv_values(BACKEND_DIR / ".env")
_dev_database_url = _env.get(
    "DATABASE_URL", "postgresql+psycopg://marketplace:marketplace@localhost:5433/marketplace"
)
_base_url = _dev_database_url.rsplit("/", 1)[0]
TEST_DATABASE_URL = f"{_base_url}/marketplace_test"
ADMIN_DATABASE_URL = f"{_base_url}/postgres"

# Must run before any `app.*` import: Settings() reads DATABASE_URL at import
# time, and every test should run against an isolated database, never the
# one used for manual dev/curl testing.
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

# Same reasoning as DATABASE_URL above: force this blank regardless of what's
# in .env, so app.main's `if settings.sentry_dsn` skips sentry_sdk.init()
# entirely. Without this, every test run would send real error/performance
# events to Sentry once a real SENTRY_DSN is configured for local dev.
os.environ["SENTRY_DSN"] = ""

import psycopg  # noqa: E402
import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from alembic import command  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import app  # noqa: E402


def _psycopg_dsn(sqlalchemy_url: str) -> str:
    return sqlalchemy_url.replace("postgresql+psycopg://", "postgresql://")


@pytest.fixture(scope="session", autouse=True)
def _setup_test_database():
    with (
        psycopg.connect(_psycopg_dsn(ADMIN_DATABASE_URL), autocommit=True) as conn,
        conn.cursor() as cur,
    ):
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", ("marketplace_test",))
        if cur.fetchone() is None:
            cur.execute("CREATE DATABASE marketplace_test")

    with (
        psycopg.connect(_psycopg_dsn(TEST_DATABASE_URL), autocommit=True) as conn,
        conn.cursor() as cur,
    ):
        cur.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    command.upgrade(alembic_cfg, "head")

    yield


@pytest.fixture(scope="session")
def test_engine(_setup_test_database):
    engine = create_engine(TEST_DATABASE_URL)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()
    # join_transaction_mode="create_savepoint": route code calls db.commit()
    # directly. Without this, that commit would end our outer `transaction`
    # early, and the rollback below would do nothing -- tests would leak
    # data into each other. This makes each inner commit end a SAVEPOINT
    # and open a new one, while the outer transaction (and our ability to
    # roll the whole thing back) stays intact.
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_client(client):
    """Factory for extra TestClient instances that share the same
    dependency override (and thus the same test-DB transaction) as
    `client`, but each with their own cookie jar -- for tests simulating
    two different logged-in users at once.
    """

    def _make() -> TestClient:
        return TestClient(app)

    return _make


@pytest.fixture(autouse=True)
def mock_geocoding(monkeypatch):
    """No test should hit the real Nominatim API -- slow, rate-limited,
    flaky, and not the thing under test. Returns a fixed Austin, TX point
    regardless of input.
    """

    def fake_geocode(_location_label: str) -> tuple[float, float]:
        return 30.2672, -97.7431

    monkeypatch.setattr("app.api.routes.listings.geocode_location", fake_geocode)


@pytest.fixture(autouse=True)
def mock_storage(monkeypatch):
    """No test should hit the real R2 bucket -- network, credentials, and
    not the thing under test. Fakes upload with a deterministic URL and
    makes delete a no-op, while still exercising the real validation logic
    in app.services.storage (content type, size limit).
    """

    def fake_upload(listing_id: int, content_type: str, data: bytes) -> str:
        from app.services.storage import (
            ALLOWED_CONTENT_TYPES,
            MAX_IMAGE_BYTES,
            UnsupportedImageError,
        )

        if content_type not in ALLOWED_CONTENT_TYPES:
            raise UnsupportedImageError(f"Unsupported image type: {content_type}")
        if len(data) > MAX_IMAGE_BYTES:
            raise UnsupportedImageError("Image exceeds the 5MB size limit")
        return f"https://fake-bucket.example.com/listings/{listing_id}/test.jpg"

    def fake_delete(_url: str) -> None:
        pass

    monkeypatch.setattr("app.api.routes.listings.upload_listing_image", fake_upload)
    monkeypatch.setattr("app.api.routes.listings.delete_image_from_storage", fake_delete)
