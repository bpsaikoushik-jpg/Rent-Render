"""ML Platform FastAPI entrypoint. Wires up middleware, static storage,
and every module router (implemented and scaffolded)."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import cleaning, datasets, eda, features, models, predictions, reports, training
from app.core.config import get_settings
from app.core.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title="ML Platform API",
    description="No-code machine learning platform backend.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(datasets.router, prefix=API_PREFIX)
app.include_router(cleaning.router, prefix=API_PREFIX)
app.include_router(eda.router, prefix=API_PREFIX)
app.include_router(features.router, prefix=API_PREFIX)
app.include_router(training.router, prefix=API_PREFIX)
app.include_router(models.router, prefix=API_PREFIX)
app.include_router(predictions.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {"status": "ok", "env": settings.env}


@app.on_event("startup")
async def on_startup() -> None:
    settings.ensure_directories()
    logger.info("ML Platform API starting up (env=%s)", settings.env)
