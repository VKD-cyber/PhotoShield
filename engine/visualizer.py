"""Visualizer and evaluation metrics for PhotoShield engine."""

import math
from typing import Any, Dict
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim_fn

try:
    RESAMPLE_FILTER = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE_FILTER = Image.LANCZOS


def compute_psnr(original: Image.Image, protected: Image.Image) -> float:
    """
    Compute Peak Signal-to-Noise Ratio (PSNR) between original and protected images.

    Args:
        original: PIL Image of the original photo.
        protected: PIL Image of the protected photo.

    Returns:
        float: PSNR value in dB. Returns 100.0 if images are identical.
    """
    orig = original.convert("RGB")
    prot = protected.convert("RGB")

    # Match dimensions if differing
    if prot.size != orig.size:
        prot = prot.resize(orig.size, RESAMPLE_FILTER)

    arr_orig = np.asarray(orig, dtype=np.float32)
    arr_prot = np.asarray(prot, dtype=np.float32)

    mse = float(np.mean((arr_orig - arr_prot) ** 2))

    if mse == 0.0 or mse < 1e-10:
        return 100.0

    psnr = 20.0 * math.log10(255.0 / math.sqrt(mse))
    return float(psnr)


def compute_ssim(original: Image.Image, protected: Image.Image) -> float:
    """
    Compute Structural Similarity Index (SSIM) between original and protected images.

    Args:
        original: PIL Image of the original photo.
        protected: PIL Image of the protected photo.

    Returns:
        float: SSIM score in range [-1.0, 1.0].
    """
    orig = original.convert("RGB")
    prot = protected.convert("RGB")

    # Match dimensions if differing
    if prot.size != orig.size:
        prot = prot.resize(orig.size, RESAMPLE_FILTER)

    arr_orig = np.asarray(orig, dtype=np.uint8)
    arr_prot = np.asarray(prot, dtype=np.uint8)

    # Determine valid window size if image is small
    min_side = min(arr_orig.shape[0], arr_orig.shape[1])
    win_size = min(7, min_side)
    if win_size % 2 == 0:
        win_size -= 1

    kwargs: Dict[str, Any] = {
        "channel_axis": 2,
        "data_range": 255,
    }
    if win_size >= 3 and win_size < 7:
        kwargs["win_size"] = win_size

    score = ssim_fn(arr_orig, arr_prot, **kwargs)
    return float(score)


def generate_heatmap(original: Image.Image, protected: Image.Image) -> Image.Image:
    """
    Generate an amplified perturbation heatmap (|protected - original| * 10).

    Args:
        original: PIL Image of the original photo.
        protected: PIL Image of the protected photo.

    Returns:
        PIL.Image: Heatmap as an RGB PIL Image clamped to [0, 255].
    """
    orig = original.convert("RGB")
    prot = protected.convert("RGB")

    # Match dimensions if differing
    if prot.size != orig.size:
        prot = prot.resize(orig.size, RESAMPLE_FILTER)

    arr_orig = np.asarray(orig, dtype=np.float32)
    arr_prot = np.asarray(prot, dtype=np.float32)

    # Compute absolute difference amplified by 10x
    diff = np.abs(arr_prot - arr_orig) * 10.0
    diff_clamped = np.clip(diff, 0.0, 255.0).astype(np.uint8)

    return Image.fromarray(diff_clamped, mode="RGB")


def compute_all_metrics(original: Image.Image, protected: Image.Image) -> Dict[str, Any]:
    """
    Compute all metrics (PSNR, SSIM, and Heatmap) between original and protected images.

    Args:
        original: PIL Image of the original photo.
        protected: PIL Image of the protected photo.

    Returns:
        dict: {"psnr": float, "ssim": float, "heatmap": PIL.Image}
    """
    return {
        "psnr": compute_psnr(original, protected),
        "ssim": compute_ssim(original, protected),
        "heatmap": generate_heatmap(original, protected),
    }
