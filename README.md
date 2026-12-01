---
title: PhotoShield API
emoji: 🛡️
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# 🛡️ PhotoShield

> Lightweight, high-performance adversarial image cloaking utility defending user photos against unauthorized AI manipulation and diffusion-based synthesis.

---

## 📖 Overview

**PhotoShield** is a standalone, privacy-preserving web utility designed to protect personal photos from unauthorized AI feature extraction, model personalization (e.g., LoRA, DreamBooth), and diffusion-based image-to-image manipulation.

Instead of running heavy downstream diffusion models, PhotoShield targets the critical entry point of modern image synthesis pipelines: the **Variational Autoencoder (VAE) latent space**. By running Projected Gradient Descent (PGD) optimization directly against a pre-trained VAE encoder (`runwayml/stable-diffusion-v1-5`), PhotoShield crafts imperceptible, bounded perturbations ($L_\infty \le \epsilon$) that severely distort latent representations while preserving human visual fidelity.

---

## ✨ Features

- **Adversarial Latent Disruption**: Injects mathematically optimized perturbations that cause VAE latent representations to collapse or diverge.
- **Strict $L_\infty$ Guarantees**: Guarantees bounded pixel deltas ($\le \epsilon/255$) to keep perturbations virtually invisible to the naked human eye.
- **Dual Disruption Modes**:
  - `gray` (Latent Collapse): Minimizes loss toward an all-zero latent representation.
  - `noise` (Latent Scrambling): Guides the latent code toward high-entropy Gaussian noise.
- **Lossless PNG Pipeline**: End-to-end lossless encoding avoids JPEG compression artifacts from wiping out high-frequency adversarial perturbations.
- **Instant Proof-of-Protection Metrics**:
  - **PSNR (Peak Signal-to-Noise Ratio)**: Verifies that perturbation magnitude remains well within high-fidelity thresholds (> 30 dB).
  - **SSIM (Structural Similarity Index)**: Confirms structural fidelity (> 0.90).
  - **Amplified Perturbation Heatmap**: $10\times$ magnified delta visualization reveals the exact spatial distribution of injected shields.
- **Ultra-Fast Performance**: Typically under 5 seconds on modern CUDA-enabled GPUs, with seamless CPU fallback.
- **Decoupled Architecture**: Clean separation between PyTorch engine, FastAPI REST backend, and responsive modern frontend.

---

## 🏛️ Architecture Overview

```mermaid
flowchart LR
    A[User Upload\nPNG / JPEG] --> B[Frontend UI\nReact + Vite]
    B -->|POST /api/protect| C[FastAPI Backend\nValidation & Orchestration]
    C --> D[PGD Engine\nStable Diffusion VAE Encoder]
    D -->|Adversarial Optimization| E[Protected Image\n+ Metrics PSNR/SSIM/Heatmap]
    E -->|JSON + Base64 PNG| C
    C -->|Response| B
    B --> F[Frontend Display\nInspect Mask & Download]
```

---

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: 18.0.0 or higher (with `npm`)
- **Hardware**:
  - NVIDIA GPU with CUDA support recommended (>= 4GB VRAM) for sub-5s processing.
  - CPU mode is fully supported as an automated fallback.

---

## 🚀 Quick Start

### Linux & macOS

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone https://github.com/your-username/PhotoShield.git
   cd PhotoShield
   ```

2. Make `run.sh` executable and run it:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

The script will automatically initialize a virtual environment (`.venv`), install Python and Node dependencies, start the Vite frontend on `http://localhost:5173`, and run the FastAPI server on `http://localhost:8000`.

### Windows

1. Open PowerShell or Command Prompt in the project folder:
   ```cmd
   cd PhotoShield
   ```

2. Run the Windows launcher:
   ```cmd
   run.bat
   ```

This creates/activates `.venv`, installs requirements, opens a new window for the Vite frontend (`http://localhost:5173`), and serves the backend on `http://localhost:8000`.

---

## 📡 API Reference

### 1. Health Check
Checks service readiness, torch device allocation, and model loading state.

- **Endpoint**: `GET /api/health`
- **Headers**: None required

#### Example Request
```bash
curl -X GET http://localhost:8000/api/health
```

#### Example Response
```json
{
  "status": "operational",
  "device": "cuda",
  "gpu_name": "NVIDIA GeForce RTX 4090",
  "vae_loaded": true
}
```

---

### 2. Protect Image
Protects an uploaded photo using adversarial PGD optimization.

- **Endpoint**: `POST /api/protect`
- **Content-Type**: `multipart/form-data`

#### Parameters

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `file` | `UploadFile` (Binary) | Yes | — | Uploaded image file (`image/png` or `image/jpeg`, max 15MB). |
| `epsilon` | `integer` | No | `16` | Maximum allowed pixel deviation in $[0, 255]$ range. Valid values: `4` to `32`. |
| `mode` | `string` | No | `"gray"` | Disruption strategy: `"gray"` (collapse) or `"noise"` (scramble). |

#### Response Schema
```json
{
  "protected_image": "data:image/png;base64,iVBORw0KGgo...",
  "heatmap_image": "data:image/png;base64,iVBORw0KGgo...",
  "metrics": {
    "psnr": 34.12,
    "ssim": 0.945,
    "latency_seconds": 2.45
  }
}
```

#### Example Curl Command
```bash
curl -X POST http://localhost:8000/api/protect \
  -F "file=@sample.jpg;type=image/jpeg" \
  -F "epsilon=16" \
  -F "mode=gray"
```

---

## ⚙️ Configuration & Parameters

| Parameter | Recommended Range | Description |
|---|---|---|
| **`epsilon`** | `4` – `32` (Default: `16`) | The perturbation magnitude bound ($L_\infty$). Specifically, $|x_{\text{adv}} - x_{\text{orig}}| \le \epsilon/255$. Values around `8` are virtually invisible; `16` is balanced; `24`–`32` provides maximum robustness against heavy preprocessing. |
| **`mode`** | `"gray"` or `"noise"` | Optimization objective. <br>• **`gray`**: Forces latent codes toward all-zeros (mean latent of blank gray canvas), causing generative pipelines to produce empty or washed-out images.<br>• **`noise`**: Directs latent codes toward arbitrary normal noise, resulting in nonsensical generative artifacts. |
| **`num_steps`** | `35` (Internal) | Number of iterative PGD steps. 35 steps reliably converges the perturbation within the $\epsilon$-ball while staying under latency targets. |
| **`alpha`** | `2 / 255` (Internal) | Step size per PGD iteration, ensuring fine-grained ascent/descent along loss gradients. |

---

## 🧠 How It Works

Latent Diffusion Models (like Stable Diffusion) compress pixel-space images $x \in \mathbb{R}^{3 \times H \times W}$ into continuous latent representations $z = \mathcal{E}(x) \in \mathbb{R}^{4 \times \frac{H}{8} \times \frac{W}{8}}$ through an encoder $\mathcal{E}$.

PhotoShield solves a constrained adversarial optimization problem:

$$\min_{\delta} \mathcal{L}(\mathcal{E}(x + \delta), z_{\text{target}}) \quad \text{subject to } \|\delta\|_\infty \le \epsilon$$

Where:
1. $z_{\text{target}}$ is a target latent tensor (either collapsed zeros $\mathcal{E}(\mathbf{0})$ or random Gaussian noise $\mathcal{N}(0, \mathbf{I})$).
2. The optimization updates the adversarial delta iteratively:
   $$\delta^{(t+1)} = \Pi_{[-\epsilon, \epsilon]} \left( \delta^{(t)} - \alpha \cdot \operatorname{sign}\left(\nabla_{\delta} \mathcal{L}\right) \right)$$
3. The image is clamped to the valid normalized color range $[-1.0, 1.0]$ at each step.
4. When third-party AI systems encode the protected image, the injected perturbations distort the latent code, preventing accurate feature extraction or identity modeling.

---

## 🧪 Testing

PhotoShield includes comprehensive automated tests for both the engine and backend API.

Run the test suite with:

```bash
# Run fast tests (skipping heavy model initialization)
pytest -m "not slow"

# Run all tests (including VAE optimization checks)
pytest
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
