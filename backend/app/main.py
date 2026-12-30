import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings

if settings.sentry_dsn:
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        # Traffic is tiny at this stage (dev/early use), so tracing every
        # request is cheap and gives full visibility. Turn this down (e.g.
        # 0.1) before any real production traffic -- 100% tracing on a busy
        # API gets expensive fast.
        traces_sample_rate=1.0,
        # Off by default: don't send request/user PII (emails, cookies,
        # IPs) to Sentry unless explicitly opted into later.
        send_default_pii=False,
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
