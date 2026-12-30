import logging

import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentry_sdk.integrations.logging import LoggingIntegration

from app.api.router import api_router
from app.core.config import settings

if settings.sentry_dsn:
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        # Reuses the existing environment setting rather than a new flag,
        # per Sentry's own setup guidance. 100% locally (traffic is tiny,
        # and we want to see a trace when verifying); a low rate once
        # "production" is a real thing -- 100% tracing on a busy API gets
        # expensive fast.
        traces_sample_rate=1.0 if settings.environment != "production" else 0.1,
        # sentry-sdk 3.x replaced the old `send_default_pii: bool` with this
        # structured option -- and its own default actually collects user
        # info (e.g. request IP), the opposite of the old SDK's default.
        # Explicitly disabling it here preserves the original intent: don't
        # send PII to Sentry unless opted into later.
        data_collection={"user_info": False, "http_bodies": []},
        # Logs don't ship by default in this SDK version -- they only reach
        # Sentry once something forwards them. WARNING+ only (not INFO),
        # since this app's logs could hold user data later and this is a
        # small project that doesn't need routine info-level noise.
        integrations=[LoggingIntegration(level=logging.WARNING)],
        # Tells the SDK this setup was deliberately checked against its own
        # guidance, so it stops nudging agents toward SETUP_CHECKLIST.md.
        _experiments={"agent_setup_complete": True},
    )

app = FastAPI(title="Marketplace API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
