"""Extra training data: writing styles that MNIST does not contain.

Many people (in Iran and Europe, and programmers everywhere) write a zero with a
slash through it, so it is not confused with the letter O, and a seven with a
short bar across the stem, so it is not confused with a one. MNIST has neither,
and an MNIST-only model reads a slashed zero as 8. These variants are made from
MNIST *training* digits by drawing the extra stroke with a soft (anti-aliased)
line of random angle, length and thickness.
"""
from __future__ import annotations

import numpy as np

from preprocess import to_mnist

YY, XX = np.mgrid[:28, :28].astype(np.float32)


def soft_line(p0, p1, width):
    """28x28 image of a line segment p0-p1 (x, y) with a soft edge, values in [0, 1]."""
    p0, p1 = np.float32(p0), np.float32(p1)
    d = p1 - p0
    t = np.clip(((XX - p0[0]) * d[0] + (YY - p0[1]) * d[1]) / max(float(d @ d), 1e-6), 0, 1)
    dist = np.hypot(XX - (p0[0] + t * d[0]), YY - (p0[1] + t * d[1]))
    return np.clip(width / 2 + 0.5 - dist, 0, 1)


def stroke_width(img):
    """Rough stroke width of an MNIST digit: ink area / skeleton length ~ area / height."""
    ys = np.where(img.max(1) > 0.3)[0]
    h = np.ptp(ys) + 1 if len(ys) else 20
    return float(np.clip((img > 0.3).sum() / (1.6 * h), 1.2, 4.0))


def slashed_zero(img, rng):
    ys, xs = np.where(img > 0.3)
    cx, cy = xs.mean(), ys.mean()
    hw, hh = (np.ptp(xs) + 1) / 2, (np.ptp(ys) + 1) / 2
    ang = np.radians(rng.uniform(25, 65))                 # from lower left to upper right
    if rng.random() < 0.15:
        ang = np.pi - ang                                 # sometimes the other diagonal
    ext = rng.uniform(1.0, 1.35)                          # the slash usually sticks out a little
    dx, dy = np.cos(ang) * hw * ext, -np.sin(ang) * hh * ext
    j = rng.normal(0, 1.0, 2)
    p0 = (cx - dx + j[0], cy - dy + j[1])
    p1 = (cx + dx + j[0], cy + dy + j[1])
    w = stroke_width(img) * rng.uniform(0.6, 1.0)
    return np.maximum(img, soft_line(p0, p1, w) * rng.uniform(0.8, 1.0))


def crossed_seven(img, rng):
    rows = np.arange(11, 18)
    band = img[rows]
    if band.sum() < 1:
        return None
    cx = float((band.sum(0) * np.arange(28)).sum() / band.sum())   # where the stem is
    cy = rng.uniform(12, 16)
    half = rng.uniform(3.5, 6)
    tilt = rng.uniform(-1.5, 1.5)
    w = stroke_width(img) * rng.uniform(0.6, 1.0)
    return np.maximum(img, soft_line((cx - half, cy + tilt), (cx + half, cy - tilt), w))


def style_digit_set(x: np.ndarray, y: np.ndarray, n_zero=3000, n_seven=2000, seed=0):
    """x: (N, 28, 28) float in [0, 1] (training split only), y: labels -> extra images, labels."""
    rng = np.random.default_rng(seed)
    out, lab = [], []
    zeros, sevens = np.where(y == 0)[0], np.where(y == 7)[0]
    for i in rng.choice(zeros, n_zero):
        out.append(slashed_zero(x[i], rng))
        lab.append(0)
    for i in rng.choice(sevens, n_seven):
        im = crossed_seven(x[i], rng)
        if im is not None:
            out.append(im)
            lab.append(7)
    # crop, resize and centre again exactly like a real input (the slash may stick out
    # of the original 20x20 box)
    out = [to_mnist((im * 255).astype(np.uint8), ((im > 0.3) * 255).astype(np.uint8)) for im in out]
    return np.stack(out).astype(np.float32), np.array(lab, np.int64)


if __name__ == "__main__":
    from pathlib import Path

    import cv2
    from torchvision.datasets import MNIST

    here = Path(__file__).resolve().parent
    d = MNIST(here.parent / "data", train=True, download=True)
    x, y = d.data.numpy().astype(np.float32) / 255, d.targets.numpy()
    a, b = style_digit_set(x, y, 20, 20)
    grid = np.vstack([np.hstack(list(a[b == 0][:20])), np.hstack(list(a[b == 7][:20]))])
    cv2.imwrite(str(here.parent / "results" / "style_training_digits.png"), (grid * 255).astype(np.uint8))
