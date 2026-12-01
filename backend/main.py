"""PhotoShield Backend API entry point."""

from contextlib import asynccontextmanager
import gc
import logging
from typing import Any, Dict
import torch
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from engine.config import ShieldConfig
from engine.cloaker import PhotoCloaker

try:
    from backend.routes.health import router as health_router
    from backend.routes.protect import router as protect_router
except ImportError:
    from routes.health import router as health_router
    from routes.protect import router as protect_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("photoshield.api")

MAX_UPLOAD_SIZE = 15 * 1024 * 1024  # 15 Megabytes


class LimitUploadSizeMiddleware(BaseHTTPMiddleware):
    """Enforce a strict 15MB request payload limit at the HTTP transport level."""

    def __init__(self, app: FastAPI, max_upload_size: int = MAX_UPLOAD_SIZE):
        super().__init__(app)
        self.max_upload_size = max_upload_size

    async def dispatch(self, request: Request, call_next):
        content_length_header = request.headers.get("content-length")
        if content_length_header:
            try:
                content_length = int(content_length_header)
                if content_length > self.max_upload_size:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "detail": (
                                f"Payload Too Large: Content-Length ({content_length} bytes) "
                                f"exceeds maximum allowed size of {self.max_upload_size} bytes (15MB)."
                            )
                        },
                    )
            except (ValueError, TypeError):
                pass
        return await call_next(request)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan: initialize VAE cloaker on startup, cleanup on shutdown."""
    logger.info("Initializing PhotoShield engine on startup...")
    try:
        config = ShieldConfig()
        cloaker = PhotoCloaker(config)
        app.state.config = config
        app.state.cloaker = cloaker
        logger.info(
            f"PhotoCloaker engine loaded successfully on device: '{config.device}'"
        )
    except Exception as exc:
        logger.error(f"Failed to initialize PhotoCloaker on startup: {exc}")
        app.state.config = ShieldConfig()
        app.state.cloaker = None

    yield

    logger.info("Shutting down PhotoShield engine: Releasing model weights...")
    if hasattr(app.state, "cloaker"):
        try:
            del app.state.cloaker
        except Exception:
            pass
    if hasattr(app.state, "config"):
        try:
            del app.state.config
        except Exception:
            pass

    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    logger.info("PhotoShield engine cleanup complete.")


# Initialize FastAPI Application
app = FastAPI(
    title="PhotoShield API",
    description="High-performance adversarial facial cloaking API protecting photos from AI feature extraction.",
    version="1.0.0",
    lifespan=lifespan,
)

# Request body size limiter (inner middleware)
app.add_middleware(LimitUploadSizeMiddleware, max_upload_size=MAX_UPLOAD_SIZE)

# CORS middleware (outer middleware) allowing all origins, methods, and headers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API route modules
app.include_router(health_router)
app.include_router(protect_router)


@app.get("/", tags=["root"])
async def root() -> Dict[str, Any]:
    """Root endpoint welcoming clients and indicating operational status."""
    return {
        "name": "PhotoShield API",
        "description": "Adversarial facial image cloaking against unauthorized AI synthesis",
        "version": "1.0.0",
        "status": "operational",
        "docs_url": "/docs",
    }
