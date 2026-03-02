"""
OreCortex API – Entry point.

Run locally:
  uvicorn main:app --reload --port 8000

Interactive docs:
  http://localhost:8000/docs
  http://localhost:8000/redoc
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import batches, simulation_ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Train both ML models once before the server starts accepting requests."""
    import logging
    logger = logging.getLogger("orecortex.startup")

    logger.info("Training Phase 1 AI engine (classifier)…")
    from app.services.ai_engine import ai_engine
    ai_engine.train(n_samples=10_000)
    logger.info("Phase 1 AI engine ready.")

    logger.info("Training Phase 2 Process Optimizer (regressor × 4)…")
    from app.services.process_optimizer import process_optimizer
    process_optimizer.train(n_samples=10_000)
    logger.info("Phase 2 Process Optimizer ready.")

    yield
    # (shutdown cleanup would go here if needed)


app = FastAPI(
    lifespan=lifespan,
    title=settings.app_name,
    description=(
        "AI-powered waste rejection engine for lithium clay processing plants. "
        "Implements the Tesla Patent (US 2021/0207243 A1) economics model: "
        "SEE → THINK → ACT in under 3 seconds."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# CORS – allow the Next.js frontend on localhost:3000
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(batches.router, prefix="/api/v1")
app.include_router(simulation_ws.router)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok", "service": settings.app_name}


@app.get("/", tags=["meta"])
def root() -> dict:
    return {
        "service": settings.app_name,
        "docs": "/docs",
        "websocket": "ws://localhost:8000/ws/simulation",
    }
