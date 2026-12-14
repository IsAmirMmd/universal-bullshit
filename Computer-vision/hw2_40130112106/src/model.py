"""Digit classifier (a small CNN) and the GPU data augmentation used to train it."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE.parent / "models"
MEAN, STD = 0.1307, 0.3081   # MNIST pixel statistics, used to standardise the input


class DigitCNN(nn.Module):
    """conv(32)-conv(32)-pool -> conv(64)-conv(64)-pool -> fc(128) -> fc(10)."""

    def __init__(self, p_drop: float = 0.3):
        super().__init__()

        def block(cin, cout):
            return nn.Sequential(
                nn.Conv2d(cin, cout, 3, padding=1, bias=False), nn.BatchNorm2d(cout), nn.ReLU(inplace=True),
                nn.Conv2d(cout, cout, 3, padding=1, bias=False), nn.BatchNorm2d(cout), nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
            )

        self.features = nn.Sequential(block(1, 32), block(32, 64))      # 28 -> 14 -> 7
        self.head = nn.Sequential(
            nn.Flatten(), nn.Dropout(p_drop),
            nn.Linear(64 * 7 * 7, 128), nn.BatchNorm1d(128), nn.ReLU(inplace=True),
            nn.Dropout(p_drop), nn.Linear(128, 10),
        )

    def forward(self, x):          # x: (N, 1, 28, 28) in [0, 1]
        return self.head(self.features((x - MEAN) / STD))


def load_model(name: str = "digit_cnn_aug_fonts.pt", device: str | None = None) -> DigitCNN:
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    m = DigitCNN()
    m.load_state_dict(torch.load(MODELS_DIR / name, map_location=device, weights_only=True))
    return m.to(device).eval()


@torch.no_grad()
def predict(model: DigitCNN, digits: list[np.ndarray]) -> np.ndarray:
    """digits: list of 28x28 float arrays in [0, 1] -> (N, 10) softmax probabilities."""
    if not digits:
        return np.zeros((0, 10), np.float32)
    dev = next(model.parameters()).device
    x = torch.from_numpy(np.stack(digits)[:, None].astype(np.float32)).to(dev)
    return F.softmax(model(x), 1).cpu().numpy()


# ---------------------------------------------------------------- augmentation
def augment(x: torch.Tensor, strength: float = 1.0) -> torch.Tensor:
    """Random geometric + photometric changes on a batch (N, 1, 28, 28) in [0, 1], on the GPU.

    geometric   rotation +-15 deg, scale 0.8-1.15, shear +-0.25, translation +-3 px
                (one random affine matrix per image, applied with grid_sample)
    stroke      random dilation (thicker pen) or erosion (thinner pen) with 3x3 max-pooling
    blur        Gaussian blur with sigma 0-1 px (out-of-focus photo)
    intensity   random contrast / brightness (faded ink, grey paper)
    noise       additive Gaussian noise, and salt & pepper on some images
    """
    n, dev = x.shape[0], x.device
    s = strength

    # --- geometric: random affine
    ang = (torch.rand(n, device=dev) * 2 - 1) * math.radians(15) * s
    sc = 1 + (torch.rand(n, device=dev) * 0.35 - 0.2) * s
    sh = (torch.rand(n, device=dev) * 2 - 1) * 0.25 * s
    tx = (torch.rand(n, device=dev) * 2 - 1) * (3 / 14) * s
    ty = (torch.rand(n, device=dev) * 2 - 1) * (3 / 14) * s
    cos, sin = torch.cos(ang) / sc, torch.sin(ang) / sc
    theta = torch.stack([
        torch.stack([cos, -sin + sh * cos, tx], 1),
        torch.stack([sin, cos + sh * sin, ty], 1),
    ], 1)
    grid = F.affine_grid(theta, x.shape, align_corners=False)
    x = F.grid_sample(x, grid, align_corners=False, padding_mode="zeros")

    # --- stroke width: dilation / erosion on a third of the images each
    r = torch.rand(n, 1, 1, 1, device=dev)
    dil = F.max_pool2d(x, 3, 1, 1)
    ero = -F.max_pool2d(-x, 3, 1, 1)
    x = torch.where(r < 0.2 * s, dil, torch.where(r > 1 - 0.1 * s, torch.maximum(ero, 0.5 * x), x))

    # --- Gaussian blur with a per-image sigma (5x5 kernel)
    sig = torch.rand(n, device=dev) * 1.0 * s + 1e-3
    k = torch.arange(-2, 3, device=dev, dtype=x.dtype)
    g = torch.exp(-(k[None] ** 2) / (2 * sig[:, None] ** 2))
    g = g / g.sum(1, keepdim=True)
    xb = x.reshape(1, n, 28, 28)
    xb = F.conv2d(F.pad(xb, (2, 2, 0, 0), mode="replicate"), g[:, None, None, :], groups=n)
    xb = F.conv2d(F.pad(xb, (0, 0, 2, 2), mode="replicate"), g[:, None, :, None], groups=n)
    blur_on = (torch.rand(n, 1, 1, 1, device=dev) < 0.5 * s)
    x = torch.where(blur_on, xb.reshape(n, 1, 28, 28), x)

    # --- intensity: ink between 0.6 and 1.0, background up to 0.15
    hi = 1 - torch.rand(n, 1, 1, 1, device=dev) * 0.4 * s
    lo = torch.rand(n, 1, 1, 1, device=dev) * 0.15 * s
    x = lo + (hi - lo) * x

    # --- noise
    x = x + torch.randn_like(x) * (torch.rand(n, 1, 1, 1, device=dev) * 0.12 * s)
    sp = (torch.rand(n, 1, 1, 1, device=dev) < 0.15 * s) & (torch.rand_like(x) < 0.02)
    x = torch.where(sp, torch.randint_like(x, 0, 2), x)
    return x.clamp(0, 1)
