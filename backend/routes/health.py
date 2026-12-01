"""Health check route for PhotoShield backend API."""

from typing import Optional
from fastapi import APIRouter, Request
import torch

try:
    from backend.schemas import HealthResponse
except ImportError:
    from schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def get_health(request: Request) -> HealthResponse:
    """
    Check system health, hardware allocation, and VAE cloaker status.

    Returns:
        HealthResponse: Current operational status, compute device, GPU name,
        and VAE loading state.
    """
    cloaker = getattr(request.app.state, "cloaker", None)
    vae_loaded = bool(
        cloaker is not None and getattr(cloaker, "vae", None) is not None
    )

    # Determine device string
    device_str = "cpu"
    if cloaker is not None and hasattr(cloaker, "config"):
        device_str = str(cloaker.config.device)
    elif torch.cuda.is_available():
        device_str = "cuda"

    # Identify GPU device name if CUDA is available
    gpu_name: Optional[str] = None
    if "cuda" in device_str and torch.cuda.is_available():
        try:
            gpu_name = torch.cuda.get_device_name(0)
        except Exception:
            gpu_name = None

    return HealthResponse(
        status="operational",
        device=device_str,
        gpu_name=gpu_name,
        vae_loaded=vae_loaded,
    )
