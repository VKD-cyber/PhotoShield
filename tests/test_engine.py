"""PhotoShield Engine unit and integration tests.

Tests config defaults, device detection, preprocessing, postprocessing,
PGD protection bounds, and visualizer metrics (PSNR, SSIM, Heatmap).
"""

import io
import pytest
import torch
import numpy as np
from PIL import Image

from engine.config import ShieldConfig, get_device
from engine.cloaker import PhotoCloaker
from engine.visualizer import (
    compute_psnr,
    compute_ssim,
    generate_heatmap,
    compute_all_metrics,
)


@pytest.fixture
def sample_image_64():
    """Create a deterministic 64x64 RGB PIL Image for fast tests."""
    np.random.seed(42)
    arr = np.random.randint(40, 220, (64, 64, 3), dtype=np.uint8)
    return Image.fromarray(arr, mode="RGB")


@pytest.fixture(scope="session")
def cloaker():
    """Session-scoped PhotoCloaker fixture to avoid reloading VAE multiple times."""
    config = ShieldConfig()
    return PhotoCloaker(config)


def test_config_defaults():
    """Verify ShieldConfig has correct default values."""
    config = ShieldConfig()
    assert config.vae_model_id == "runwayml/stable-diffusion-v1-5"
    assert config.vae_subfolder == "vae"
    assert config.epsilon_default == 16
    assert np.isclose(config.alpha, 2.0 / 255.0, atol=1e-5)
    assert config.num_steps == 35
    assert config.max_resolution == 512
    assert config.device in ("cuda", "cpu")


def test_get_device():
    """Verify get_device returns valid 'cuda' or 'cpu' string matching hardware."""
    device = get_device()
    assert isinstance(device, str)
    assert device in ("cuda", "cpu")
    if torch.cuda.is_available():
        assert device == "cuda"
    else:
        assert device == "cpu"


@pytest.mark.slow
def test_preprocess_output_shape(cloaker):
    """Create a 300x200 test image, preprocess, verify tensor is [1, 3, H, W] with H,W multiples of 8."""
    img = Image.new("RGB", (300, 200), color=(100, 150, 200))
    tensor, orig_size = cloaker._preprocess(img)

    assert orig_size == (300, 200)
    assert tensor.ndim == 4
    assert tensor.shape[0] == 1
    assert tensor.shape[1] == 3
    _, _, H, W = tensor.shape
    assert H % 8 == 0, f"Height {H} must be divisible by 8"
    assert W % 8 == 0, f"Width {W} must be divisible by 8"


@pytest.mark.slow
def test_preprocess_normalization(cloaker):
    """Verify output tensor values are strictly within [-1.0, 1.0]."""
    arr = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    tensor, _ = cloaker._preprocess(img)

    assert tensor.dtype == torch.float32
    assert tensor.min().item() >= -1.0 - 1e-4
    assert tensor.max().item() <= 1.0 + 1e-4


@pytest.mark.slow
def test_protect_returns_pil(cloaker, sample_image_64):
    """Run protect on a small test image, verify returns PIL.Image.Image."""
    protected = cloaker.protect(sample_image_64, epsilon=16, mode="gray")
    assert isinstance(protected, Image.Image)


@pytest.mark.slow
def test_protect_preserves_dimensions(cloaker, sample_image_64):
    """Verify output has same dimensions as input."""
    protected = cloaker.protect(sample_image_64, epsilon=16, mode="gray")
    assert protected.size == sample_image_64.size


@pytest.mark.slow
def test_protect_linf_bound(cloaker, sample_image_64):
    """Verify max(|protected - original|) <= epsilon + 1 (allowing rounding)."""
    epsilon = 16
    protected = cloaker.protect(sample_image_64, epsilon=epsilon, mode="gray")

    orig_arr = np.array(sample_image_64, dtype=np.int32)
    prot_arr = np.array(protected, dtype=np.int32)
    max_diff = int(np.max(np.abs(prot_arr - orig_arr)))

    assert max_diff <= epsilon + 1, f"Max difference {max_diff} exceeded bound {epsilon + 1}"


@pytest.mark.slow
def test_protect_pixel_range(cloaker, sample_image_64):
    """Verify all pixels in protected image remain in valid [0, 255] range."""
    protected = cloaker.protect(sample_image_64, epsilon=16, mode="gray")
    prot_arr = np.array(protected)
    assert prot_arr.min() >= 0
    assert prot_arr.max() <= 255


@pytest.mark.slow
def test_protect_gray_mode(cloaker, sample_image_64):
    """Run with mode='gray', verify it completes successfully and returns image."""
    protected = cloaker.protect(sample_image_64, epsilon=12, mode="gray")
    assert isinstance(protected, Image.Image)
    assert protected.size == sample_image_64.size


@pytest.mark.slow
def test_protect_noise_mode(cloaker, sample_image_64):
    """Run with mode='noise', verify it completes successfully and returns image."""
    protected = cloaker.protect(sample_image_64, epsilon=12, mode="noise")
    assert isinstance(protected, Image.Image)
    assert protected.size == sample_image_64.size


def test_psnr_identical(sample_image_64):
    """PSNR of identical images should be very high (>= 50 or inf)."""
    psnr = compute_psnr(sample_image_64, sample_image_64)
    assert np.isinf(psnr) or psnr >= 50.0


@pytest.mark.slow
def test_psnr_range(cloaker, sample_image_64):
    """PSNR of protected vs original should be > 30 dB at epsilon=16."""
    protected = cloaker.protect(sample_image_64, epsilon=16, mode="gray")
    psnr = compute_psnr(sample_image_64, protected)
    assert psnr > 30.0, f"Expected PSNR > 30 dB at eps=16, got {psnr:.2f}"


def test_ssim_identical(sample_image_64):
    """SSIM of identical images should be 1.0."""
    ssim = compute_ssim(sample_image_64, sample_image_64)
    assert np.isclose(ssim, 1.0, atol=1e-3)


@pytest.mark.slow
def test_ssim_range(cloaker, sample_image_64):
    """SSIM of protected vs original should be > 0.90 at epsilon=16."""
    protected = cloaker.protect(sample_image_64, epsilon=16, mode="gray")
    ssim = compute_ssim(sample_image_64, protected)
    assert ssim > 0.90, f"Expected SSIM > 0.90 at eps=16, got {ssim:.4f}"


def test_heatmap_dimensions(sample_image_64):
    """Heatmap should match input dimensions."""
    arr = np.array(sample_image_64).copy()
    arr = np.clip(arr.astype(np.int32) + 8, 0, 255).astype(np.uint8)
    pert = Image.fromarray(arr, mode="RGB")

    heatmap = generate_heatmap(sample_image_64, pert)
    assert isinstance(heatmap, Image.Image)
    assert heatmap.size == sample_image_64.size


def test_heatmap_not_blank(sample_image_64):
    """Heatmap should not be all zeros when perturbations exist."""
    arr = np.array(sample_image_64).copy()
    arr[10:30, 10:30] = np.clip(arr[10:30, 10:30].astype(np.int32) + 15, 0, 255)
    pert = Image.fromarray(arr.astype(np.uint8), mode="RGB")

    heatmap = generate_heatmap(sample_image_64, pert)
    heatmap_arr = np.array(heatmap)
    assert np.any(heatmap_arr > 0), "Heatmap should have non-zero pixels for perturbed image"


def test_compute_all_metrics(sample_image_64):
    """Returns dict with 'psnr', 'ssim', 'heatmap' keys and expected types."""
    arr = np.array(sample_image_64).copy()
    arr = np.clip(arr.astype(np.int32) + 5, 0, 255).astype(np.uint8)
    pert = Image.fromarray(arr, mode="RGB")

    results = compute_all_metrics(sample_image_64, pert)
    assert isinstance(results, dict)
    assert "psnr" in results
    assert "ssim" in results
    assert "heatmap" in results
    assert isinstance(results["psnr"], (float, int))
    assert isinstance(results["ssim"], (float, int))
    assert isinstance(results["heatmap"], Image.Image)
