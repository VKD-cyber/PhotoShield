"""PhotoCloaker: PGD adversarial cloaking engine using Stable Diffusion VAE."""

from typing import Callable, Optional, Tuple, Union
import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F
from diffusers import AutoencoderKL

from .config import ShieldConfig

try:
    RESAMPLE_FILTER = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE_FILTER = Image.LANCZOS


class PhotoCloaker:
    """Adversarial cloaking engine protecting facial photos from AI recognition models."""

    def __init__(self, config: Optional[ShieldConfig] = None) -> None:
        """
        Initialize the PhotoCloaker with Stable Diffusion VAE.

        Args:
            config: Optional ShieldConfig. If None, default ShieldConfig is used.
        """
        self.config = config if config is not None else ShieldConfig()
        self.device = torch.device(self.config.device)

        # Load AutoencoderKL in float32 for numerical stability
        self.vae = AutoencoderKL.from_pretrained(
            self.config.vae_model_id,
            subfolder=self.config.vae_subfolder,
            torch_dtype=torch.float32,
        )

        # Freeze all parameters
        for param in self.vae.parameters():
            param.requires_grad = False

        self.vae.to(self.device)
        self.vae.eval()

        # VAE latent scaling factor (0.18215 for Stable Diffusion v1-5)
        self.scaling_factor: float = float(
            getattr(self.vae.config, "scaling_factor", 0.18215)
        )

    def _preprocess(self, pil_image: Image.Image) -> Tuple[torch.Tensor, Tuple[int, int]]:
        """
        Preprocess PIL Image: convert to RGB, resize longest edge to max_resolution,
        pad to multiples of 8, and normalize to [-1.0, 1.0].

        Args:
            pil_image: Input PIL Image.

        Returns:
            Tuple[torch.Tensor, Tuple[int, int]]: Float32 tensor on device, original (W, H).
        """
        # Convert to RGB
        pil_image = pil_image.convert("RGB")
        original_size = pil_image.size  # (W, H)
        orig_w, orig_h = original_size

        # Resize longest edge to max_resolution (512) while maintaining aspect ratio
        max_dim = max(orig_w, orig_h)
        if max_dim > 0:
            scale = float(self.config.max_resolution) / float(max_dim)
            new_w = max(1, int(round(orig_w * scale)))
            new_h = max(1, int(round(orig_h * scale)))
        else:
            new_w, new_h = self.config.max_resolution, self.config.max_resolution

        resized = pil_image.resize((new_w, new_h), RESAMPLE_FILTER)

        # Pad dimensions to multiples of 8 for 8x VAE downsampling
        pad_w = (8 - (new_w % 8)) % 8
        pad_h = (8 - (new_h % 8)) % 8

        if pad_w > 0 or pad_h > 0:
            padded = Image.new("RGB", (new_w + pad_w, new_h + pad_h), (0, 0, 0))
            padded.paste(resized, (0, 0))
        else:
            padded = resized

        # Convert to float32 NumPy array and scale to [-1.0, 1.0]
        arr = np.array(padded, dtype=np.float32)
        # Shape: (H, W, C) -> (1, C, H, W)
        tensor = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0)
        tensor = (tensor / 127.5) - 1.0
        tensor = tensor.to(device=self.device, dtype=torch.float32)

        return tensor, original_size

    def _postprocess(self, tensor: torch.Tensor, original_size: Tuple[int, int]) -> Image.Image:
        """
        Postprocess protected tensor back to PIL Image. Denormalizes [-1, 1] to [0, 255],
        unpads, and resizes back to original dimensions.

        Args:
            tensor: Clamped adversarial image tensor in range [-1.0, 1.0].
            original_size: Tuple of original (width, height).

        Returns:
            PIL.Image: Protected RGB PIL Image.
        """
        # Denormalize [-1.0, 1.0] -> [0.0, 255.0]
        tensor = (torch.clamp(tensor, -1.0, 1.0) + 1.0) * 127.5
        tensor = torch.clamp(tensor, 0.0, 255.0)

        # Calculate unpadded dimensions
        orig_w, orig_h = original_size
        max_dim = max(orig_w, orig_h)
        if max_dim > 0:
            scale = float(self.config.max_resolution) / float(max_dim)
            new_w = max(1, int(round(orig_w * scale)))
            new_h = max(1, int(round(orig_h * scale)))
        else:
            new_w, new_h = tensor.shape[3], tensor.shape[2]

        # Slice away padding
        unpadded = tensor[:, :, :new_h, :new_w]

        # Convert to uint8 PIL Image
        arr = (
            unpadded.squeeze(0)
            .permute(1, 2, 0)
            .detach()
            .cpu()
            .numpy()
            .round()
            .astype(np.uint8)
        )
        pil_out = Image.fromarray(arr, mode="RGB")

        # Resize back to exact original dimensions
        if pil_out.size != original_size:
            pil_out = pil_out.resize(original_size, RESAMPLE_FILTER)

        return pil_out

    def _encode(self, x: torch.Tensor) -> torch.Tensor:
        """
        Pass image through VAE encoder and return scaled latent distribution mean.

        Args:
            x: Input image tensor of shape (B, 3, H, W) in range [-1.0, 1.0].

        Returns:
            torch.Tensor: Scaled latent mean tensor of shape (B, 4, H//8, W//8).
        """
        x = x.to(dtype=torch.float32)
        posterior = self.vae.encode(x).latent_dist
        return posterior.mean * self.scaling_factor

    def _get_target_latent(
        self, latent_shape: Tuple[int, ...], mode: str = "gray"
    ) -> torch.Tensor:
        """
        Compute detached target latent based on cloaking mode.

        Args:
            latent_shape: Shape tuple of latent tensor (B, C, H, W).
            mode: Cloaking target mode ('gray' for collapsed latent, 'noise' for random noise).

        Returns:
            torch.Tensor: Detached target latent tensor.
        """
        mode_lower = mode.lower()
        with torch.no_grad():
            if mode_lower == "gray":
                b, _, h, w = latent_shape
                # Zero tensor in [-1.0, 1.0] corresponds to flat mid-gray
                zero_img = torch.zeros(
                    (b, 3, h * 8, w * 8),
                    dtype=torch.float32,
                    device=self.device,
                )
                target = self._encode(zero_img)
            elif mode_lower == "noise":
                target = torch.randn(
                    latent_shape,
                    dtype=torch.float32,
                    device=self.device,
                )
            else:
                raise ValueError(
                    f"Unsupported target mode '{mode}'. Choose 'gray' or 'noise'."
                )

        return target.detach()

    def protect(
        self,
        pil_image: Image.Image,
        epsilon: Union[int, float] = 16,
        mode: str = "gray",
        callback: Optional[Callable[[int, int], None]] = None,
    ) -> Image.Image:
        """
        Apply PGD adversarial cloaking to protect an image from VAE-based feature extraction.

        Args:
            pil_image: Original input PIL Image.
            epsilon: Perturbation budget (default 16, integer divided by 255 internally).
            mode: Target latent mode ('gray' or 'noise', default 'gray').
            callback: Optional callback(step, total_steps) called after each iteration.

        Returns:
            PIL.Image: Adversarially protected PIL Image.
        """
        # Convert epsilon from int to float in normalized scale [0.0, 1.0]
        if epsilon is None:
            epsilon = self.config.epsilon_default

        if isinstance(epsilon, (int, float)):
            eps = float(epsilon) / 255.0 if epsilon >= 1.0 else float(epsilon)
        else:
            eps = float(epsilon) / 255.0

        alpha = float(self.config.alpha)

        # Preprocess input image
        x_orig, original_size = self._preprocess(pil_image)

        # Compute detached target latent
        with torch.no_grad():
            orig_latent = self._encode(x_orig)
            target_latent = self._get_target_latent(orig_latent.shape, mode=mode)

        # Initialize adversarial tensor with requires_grad
        x_adv = x_orig.clone().detach().requires_grad_(True)

        # Projected Gradient Descent (PGD) optimization loop
        for step in range(self.config.num_steps):
            # Step 2: encode x_adv, compute MSE loss vs target, backward
            latent_adv = self._encode(x_adv)
            loss = F.mse_loss(latent_adv, target_latent)

            # Compute gradients
            loss.backward()

            # Steps 3, 4, 5: Update, Project, Clamp
            with torch.no_grad():
                grad = x_adv.grad
                if grad is None:
                    break

                # DESCENT: subtract gradient sign to minimize loss
                x_adv = x_adv - alpha * grad.sign()

                # Project onto L_infinity epsilon ball around x_orig
                delta = torch.clamp(x_adv - x_orig, -eps, eps)

                # Clamp to valid image space [-1.0, 1.0]
                x_adv = torch.clamp(x_orig + delta, -1.0, 1.0)

            # Step 6: Detach and re-require grad for next iteration
            x_adv = x_adv.detach().requires_grad_(True)

            if callback is not None:
                callback(step + 1, self.config.num_steps)

        # Postprocess to PIL Image
        with torch.no_grad():
            protected_image = self._postprocess(x_adv.detach(), original_size)

        # Clean up intermediate tensors and release memory
        del x_adv, x_orig, target_latent, orig_latent
        if self.device.type == "cuda":
            torch.cuda.empty_cache()

        return protected_image
