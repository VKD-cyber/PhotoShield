"""Image protection route for PhotoShield backend API."""

import base64
import io
import time
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from PIL import Image

try:
    from backend.schemas import MetricsModel, ProtectResponse
except ImportError:
    from schemas import MetricsModel, ProtectResponse

from engine.visualizer import compute_all_metrics

router = APIRouter(prefix="/api", tags=["protect"])

# Maximum allowable upload size: 15 megabytes
MAX_FILE_SIZE = 15 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/jpg"}


def image_to_base64_png(image: Image.Image) -> str:
    """
    Encode a PIL Image as a base64 Data URI PNG string.

    Args:
        image: The PIL Image to encode.

    Returns:
        str: Base64 data URI format ('data:image/png;base64,...').
    """
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    b64_str = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{b64_str}"


@router.post("/protect", response_model=ProtectResponse)
async def protect_image(
    request: Request,
    file: UploadFile = File(..., description="Image file to cloak (PNG or JPEG, max 15MB)"),
    epsilon: int = Form(16, description="Perturbation budget in [4, 32] range (default 16)"),
    mode: str = Form("gray", description="Disruption target mode: 'gray' or 'noise'"),
) -> ProtectResponse:
    """
    Apply adversarial cloaking to an uploaded image using Stable Diffusion VAE PGD.

    Validates file format, payload size, perturbation bound epsilon, and disruption mode,
    then executes iterative PGD optimization and returns the protected image along
    with an amplified perturbation heatmap and quantitative fidelity metrics.
    """
    # 1. Validate content type
    if not file.content_type or file.content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file type: '{file.content_type}'. "
                "Only 'image/png' and 'image/jpeg' are supported."
            ),
        )

    # 2. Validate epsilon range [4, 32]
    if epsilon < 4 or epsilon > 32:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid epsilon: {epsilon}. Epsilon must be an integer between 4 and 32 inclusive.",
        )

    # 3. Validate mode ('gray' or 'noise')
    mode_clean = mode.strip().lower()
    if mode_clean not in ("gray", "noise"):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mode: '{mode}'. Allowed disruption modes are 'gray' and 'noise'.",
        )

    # 4. Read file bytes and check 15MB size limit
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=(
                f"Uploaded file exceeds the maximum limit of 15MB "
                f"({len(contents)} bytes > {MAX_FILE_SIZE} bytes)."
            ),
        )
    if len(contents) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    # 5. Open image with PIL and verify valid image format
    try:
        pil_image = Image.open(io.BytesIO(contents))
        pil_image.load()
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to decode image: {str(exc)}",
        )

    # 6. Retrieve cloaker model from application state
    cloaker = getattr(request.app.state, "cloaker", None)
    if cloaker is None:
        raise HTTPException(
            status_code=503,
            detail="PhotoCloaker engine is not loaded or currently unavailable.",
        )

    # 7. Execute protection and calculate metrics with timer
    start_time = time.perf_counter()

    try:
        protected_image = cloaker.protect(pil_image, epsilon=epsilon, mode=mode_clean)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Adversarial cloaking failed: {str(exc)}",
        )

    try:
        metrics = compute_all_metrics(pil_image, protected_image)
        heatmap_image = metrics["heatmap"]
        psnr_score = float(metrics["psnr"])
        ssim_score = float(metrics["ssim"])
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Metrics computation failed: {str(exc)}",
        )

    latency_seconds = round(time.perf_counter() - start_time, 4)

    # 8. Encode outputs as base64 PNG data URIs
    protected_b64 = image_to_base64_png(protected_image)
    heatmap_b64 = image_to_base64_png(heatmap_image)

    return ProtectResponse(
        protected_image=protected_b64,
        heatmap_image=heatmap_b64,
        metrics=MetricsModel(
            psnr=round(psnr_score, 2),
            ssim=round(ssim_score, 4),
            latency_seconds=latency_seconds,
        ),
    )
