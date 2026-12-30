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
        # sentry-sdk 3.x replaced the old `send_default_pii: bool` with this
        # structured option -- and its own default actually collects user
        # info (e.g. request IP), the opposite of the old SDK's default.
        # Explicitly disabling it here preserves the original intent: don't
        # send PII to Sentry unless opted into later.
        data_collection={"user_info": False, "http_bodies": []},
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
