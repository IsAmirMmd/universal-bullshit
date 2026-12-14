"""Extra training data: digits drawn with ordinary *printed* fonts.

MNIST was written by American census employees and students, so its "1" is
almost always a single vertical stroke and its "7" rarely has a crossbar. Many
writers (in Iran and Europe too) put a flag and a foot on the "1", which an
MNIST-only model reads as 7 or 2. Printed fonts (Arial, Times, Georgia, ...)
draw the 1 with a flag and often a foot, so mixing them into the training set
teaches the network that shape.

These fonts are disjoint from the handwriting-style fonts used for the 'font'
test set in make_test_images.py, so that test set stays unseen.
"""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from preprocess import to_mnist

FONT_DIR = Path("C:/Windows/Fonts")
TRAIN_FONTS = [
    "arial.ttf", "arialbd.ttf", "times.ttf", "timesbd.ttf", "calibri.ttf", "calibrib.ttf",
    "cambria.ttc", "cambriab.ttf", "consola.ttf", "georgia.ttf", "georgiab.ttf", "verdana.ttf",
    "tahoma.ttf", "tahomabd.ttf", "trebuc.ttf", "segoeui.ttf", "segoeuib.ttf", "segoeuil.ttf",
    "cour.ttf", "courbd.ttf", "lucon.ttf", "bahnschrift.ttf", "Candara.ttf", "Candarab.ttf",
    "constan.ttf", "corbel.ttf", "corbelb.ttf", "framd.ttf", "pala.ttf", "palab.ttf",
    "GOTHIC.TTF", "impact.ttf", "LTYPE.TTF", "sylfaen.ttf", "ebrima.ttf", "micross.ttf",
    "Nirmala.ttf", "BOOKOS.TTF", "GARA.TTF", "ROCK.TTF", "CENTURY.TTF", "BKANT.TTF", "MAIAN.TTF",
]


def render(font_path: Path, digit: int, rng, size=96) -> np.ndarray:
    font = ImageFont.truetype(str(font_path), size)
    im = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(im).text((size // 3, size // 6), str(digit), fill=255, font=font)
    a = np.asarray(im, np.uint8)
    # random shear (slanted writing) and stroke thickness
    sh = rng.uniform(-0.3, 0.3)
    M = np.float32([[1, sh, -sh * size], [0, 1, 0]])
    a = cv2.warpAffine(a, M, a.shape[::-1])
    k = int(rng.integers(0, 4))
    if k:
        op = cv2.dilate if rng.random() < 0.7 else cv2.erode
        a = op(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    if a.max() == 0:
        return None
    mask = (a > 100).astype(np.uint8) * 255
    out = to_mnist(a, mask)
    if (out > 0.5).mean() > 0.4:      # a filled box = the font has no such glyph
        return None
    return out


def font_digit_set(per_font_digit: int = 20, seed: int = 0):
    """-> images (N, 28, 28) float32 in [0, 1], labels (N,) int64."""
    rng = np.random.default_rng(seed)
    fonts = [FONT_DIR / f for f in TRAIN_FONTS if (FONT_DIR / f).exists()]
    xs, ys = [], []
    for f in fonts:
        for d in range(10):
            for _ in range(per_font_digit):
                img = render(f, d, rng)
                if img is not None:
                    xs.append(img)
                    ys.append(d)
    if not xs:
        return np.zeros((0, 28, 28), np.float32), np.zeros(0, np.int64)
    return np.stack(xs), np.array(ys, np.int64)


if __name__ == "__main__":
    x, y = font_digit_set(1)
    print(x.shape, np.bincount(y))
    grid = np.vstack([np.hstack(list(x[y == d][:20])) for d in range(10)])
    cv2.imwrite(str(Path(__file__).resolve().parent.parent / "results" / "font_training_digits.png"),
                (grid * 255).astype(np.uint8))
