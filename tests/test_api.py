"""PhotoShield Backend API integration tests.

Tests root endpoint, health check, image protection, parameter validation,
error handling, and response schemas using FastAPI TestClient.
"""

import base64
import io
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture(scope="session")
def client():
    """Session-scoped TestClient fixture with lifespan activation."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_png_bytes():
    """Generates a small (32x32) PNG image in BytesIO."""
    img = Image.new("RGB", (32, 32), color=(73, 109, 137))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


@pytest.fixture
def sample_jpeg_bytes():
    """Generates a small (32x32) JPEG image in BytesIO."""
    img = Image.new("RGB", (32, 32), color=(120, 80, 160))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.getvalue()


def test_root_endpoint(client):
    """GET / returns 200 with status message."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)


def test_health_endpoint(client):
    """GET /api/health returns 200 with status, device, vae_loaded fields."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "operational"
    assert "device" in data
    assert "vae_loaded" in data


@pytest.mark.slow
def test_protect_valid_png(client, sample_png_bytes):
    """POST /api/protect with a valid PNG, verify 200, response has protected_image, heatmap_image, metrics."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "protected_image" in data
    assert "heatmap_image" in data
    assert "metrics" in data


@pytest.mark.slow
def test_protect_valid_jpeg(client, sample_jpeg_bytes):
    """POST /api/protect with a valid JPEG, verify 200."""
    files = {"file": ("test.jpg", sample_jpeg_bytes, "image/jpeg")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "protected_image" in data
    assert "heatmap_image" in data
    assert "metrics" in data


@pytest.mark.slow
def test_protect_custom_epsilon(client, sample_png_bytes):
    """POST with epsilon=8, verify 200."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 8, "mode": "gray"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "protected_image" in data


@pytest.mark.slow
def test_protect_custom_mode_noise(client, sample_png_bytes):
    """POST with mode='noise', verify 200."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "noise"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "protected_image" in data


def test_protect_invalid_file_type(client):
    """POST with a .txt file, verify 400 Bad Request."""
    files = {"file": ("document.txt", b"plain text content here", "text/plain")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 400


def test_protect_invalid_epsilon_low(client, sample_png_bytes):
    """POST with epsilon=2 (below min 4), verify 400 or validation error."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 2, "mode": "gray"},
    )
    assert response.status_code in (400, 422)


def test_protect_invalid_epsilon_high(client, sample_png_bytes):
    """POST with epsilon=64 (above max 32), verify 400 or validation error."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 64, "mode": "gray"},
    )
    assert response.status_code in (400, 422)


def test_protect_invalid_mode(client, sample_png_bytes):
    """POST with mode='invalid', verify 400 or validation error."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "invalid"},
    )
    assert response.status_code in (400, 422)


def test_protect_no_file(client):
    """POST without file, verify 422 Unprocessable Entity."""
    response = client.post(
        "/api/protect",
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 422


@pytest.mark.slow
def test_metrics_structure(client, sample_png_bytes):
    """Verify metrics has psnr (float), ssim (float), latency_seconds (float)."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 200
    metrics = response.json()["metrics"]
    assert "psnr" in metrics
    assert "ssim" in metrics
    assert "latency_seconds" in metrics
    assert isinstance(metrics["psnr"], (float, int))
    assert isinstance(metrics["ssim"], (float, int))
    assert isinstance(metrics["latency_seconds"], (float, int))


@pytest.mark.slow
def test_protected_image_is_base64_png(client, sample_png_bytes):
    """Verify the base64 string decodes to valid PNG."""
    files = {"file": ("test.png", sample_png_bytes, "image/png")}
    response = client.post(
        "/api/protect",
        files=files,
        data={"epsilon": 16, "mode": "gray"},
    )
    assert response.status_code == 200
    b64_str = response.json()["protected_image"]

    # Strip data URL scheme prefix if present
    if "," in b64_str:
        b64_str = b64_str.split(",", 1)[1]

    raw_bytes = base64.b64decode(b64_str)
    # PNG standard header magic bytes
    assert raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"), "Decoded bytes do not match PNG header"

    # Verify PIL can open and validate the image
    img = Image.open(io.BytesIO(raw_bytes))
    assert img.format == "PNG"
    assert img.size == (32, 32)
