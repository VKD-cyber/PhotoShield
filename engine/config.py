"""Configuration module for PhotoShield engine."""

from dataclasses import dataclass, field
import torch


def get_device() -> str:
    """Auto-detect and return best available device ('cuda' if available else 'cpu')."""
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


@dataclass
class ShieldConfig:
    """Configuration settings for PhotoShield cloaking and VAE processing."""

    vae_model_id: str = "runwayml/stable-diffusion-v1-5"
    vae_subfolder: str = "vae"
    epsilon_default: int = 16  # Integer pixel perturbation budget (divided by 255 internally)
    alpha: float = 2.0 / 255.0  # PGD step size
    num_steps: int = 35  # Number of PGD optimization iterations
    max_resolution: int = 512  # Maximum dimension for longest edge
    device: str = field(default_factory=get_device)
