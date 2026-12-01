# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

React 19 + Vite + Tailwind CSS v4

## Users

Digital creators, artists, photographers, and privacy-conscious individuals who want to protect their images before sharing them online. They are about to post a portrait, artwork, or personal photo to social media, a portfolio, or any public platform and want assurance that AI models (Stable Diffusion, LoRA fine-tuning, img2img pipelines) cannot meaningfully use their image.

## Product Purpose

PhotoShield injects imperceptible adversarial perturbations into user photos using Projected Gradient Descent (PGD) against a Stable Diffusion VAE encoder. The output is a visually identical image that poisons AI latent representations, making the photo unusable for AI manipulation, fine-tuning, or style transfer. Success means a user uploads an image, sees proof that protection worked (PSNR, SSIM, heatmap), and downloads a lossless PNG they trust to share publicly.

## Positioning

Lightweight, single-purpose adversarial cloaking that operates entirely on the VAE encoder — no downstream diffusion pipeline needed. Fast enough for casual use (under 5 seconds on GPU), transparent enough to verify (metrics + heatmap), and lossless enough to share without quality loss.

## Operating Context

Single-session tool use: upload → configure → protect → verify → download. No accounts, no history, no cloud storage. The backend runs PyTorch with the SD v1.5 VAE; the frontend is a static SPA that communicates via a single POST endpoint. Users may run it locally or access a hosted deployment.

## Capabilities and Constraints

- Two disruption strategies: Latent Collapse (gray target) and Stochastic Noise (random target)
- Epsilon range: 4–32 out of 255, default 16
- Accepts PNG and JPEG up to 15 MB
- Output is always lossless PNG
- Metrics: PSNR (dB), SSIM, and processing latency
- Amplified perturbation heatmap for visual verification
- Zero data retention — images are processed and discarded

## Brand Commitments

- Name: **PhotoShield** (confirmed, must remain)
- No other visual identity, icon, or aesthetic is binding

## Evidence on Hand

No testimonials, benchmarks, or case studies exist. Marketing claims about effectiveness must not be fabricated.

## Product Principles

1. **Transparent protection** — the user sees proof that their image is protected, not a black box
2. **Zero friction** — one file in, one file out, no accounts or configuration rabbit holes
3. **Lossless fidelity** — the protected image must be indistinguishable to the human eye
4. **Honest communication** — metrics and heatmaps speak for themselves; no exaggerated claims
5. **Privacy by design** — nothing is stored, nothing is tracked

## Accessibility & Inclusion

WCAG 2.1 AA compliance. The tool handles images of all subjects; no assumptions about the content being portraits.
