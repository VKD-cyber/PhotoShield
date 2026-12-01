"""Pydantic schemas and response models for PhotoShield API."""

from typing import Optional
from pydantic import BaseModel, Field


class MetricsModel(BaseModel):
    """Fidelity and performance metrics for the cloaking operation."""

    psnr: float = Field(
        ...,
        description="Peak Signal-to-Noise Ratio (dB) between original and protected images.",
    )
    ssim: float = Field(
        ...,
        description="Structural Similarity Index score between original and protected images.",
    )
    latency_seconds: float = Field(
        ...,
        description="Wall-clock execution time of the cloaking process in seconds.",
    )


class ProtectResponse(BaseModel):
    """Response payload returned by the image protection endpoint."""

    protected_image: str = Field(
        ...,
        description="Base64-encoded PNG string (or data URI) of the protected image.",
    )
    heatmap_image: str = Field(
        ...,
        description="Base64-encoded PNG string (or data URI) of the perturbation heatmap.",
    )
    metrics: MetricsModel = Field(
        ...,
        description="Calculated fidelity and latency metrics for the protection process.",
    )


class HealthResponse(BaseModel):
    """System health and hardware accelerator status."""

    status: str = Field(
        ...,
        description="Overall API status (e.g., 'operational').",
    )
    device: str = Field(
        ...,
        description="Torch device currently targeted by the cloaking engine ('cuda' or 'cpu').",
    )
    gpu_name: Optional[str] = Field(
        None,
        description="Name of the active CUDA GPU device if available, otherwise None.",
    )
    vae_loaded: bool = Field(
        ...,
        description="Whether the AutoencoderKL VAE model is successfully loaded in memory.",
    )
