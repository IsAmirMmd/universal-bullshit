"""Build new three-digit test images that the model never saw during training.

    python make_test_images.py

Two sets, written to ../test_images/<set>/ with the true number in the file name
and a labels.csv:

  mnist   digits taken from the MNIST *test* split (training uses only the train
          split), written on simulated paper: random size, spacing, tilt, ink
          colour, pen pressure, uneven lighting, blur, sensor noise, JPEG.
  font    digits drawn with handwriting-style Windows fonts (Ink Free, Segoe
          Print, Segoe Script, MV Boli, Comic Sans, Gabriola): different writing
          styles from a different source than MNIST, same photographic degradations.

Some images get a dark background with light ink (board / negative), some have
salt & pepper noise and about one in ten has two digits touching each other.
"""
from __future__ import annotations

import csv
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "test_images"
DATA_DIR = HERE.parent / "data"
FONT_DIR = Path("C:/Windows/Fonts")
FONTS = ["Inkfree.ttf", "segoepr.ttf", "segoesc.ttf", "mvboli.ttf", "comic.ttf", "Gabriola.ttf"]


def random_number(rng) -> str:
    return str(rng.integers(1, 10)) + "".join(str(d) for d in rng.integers(0, 10, 2))


# ---------------------------------------------------------------- digit glyphs (white ink, float 0..1)
class MnistGlyphs:
    def __init__(self):
        from torchvision.datasets import MNIST
        te = MNIST(DATA_DIR, train=False, download=True)
        self.x = te.data.numpy()
        self.y = te.targets.numpy()
        self.by = {d: np.where(self.y == d)[0] for d in range(10)}

    def __call__(self, d: int, h: int, rng) -> np.ndarray:
        img = self.x[rng.choice(self.by[d])].astype(np.float32) / 255
        ys, xs = np.where(img > 0.1)
        img = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        s = h / img.shape[0]
        return cv2.resize(img, (max(1, round(img.shape[1] * s)), h), interpolation=cv2.INTER_CUBIC).clip(0, 1)


class FontGlyphs:
    def __init__(self):
        self.fonts = [FONT_DIR / f for f in FONTS if (FONT_DIR / f).exists()]

    def __call__(self, d: int, h: int, rng, font=None) -> np.ndarray:
        font = ImageFont.truetype(str(font), int(h * 1.6))
        im = Image.new("L", (int(h * 2.5), int(h * 2.5)), 0)
        ImageDraw.Draw(im).text((h * 0.3, h * 0.1), str(d), fill=255, font=font)
        a = np.asarray(im, np.float32) / 255
        ys, xs = np.where(a > 0.1)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        # a little random shear / thickness so the same font does not give identical glyphs
        sh = rng.uniform(-0.2, 0.2)
        M = np.float32([[1, sh, max(0, -sh) * a.shape[0]], [0, 1, 0]])
        a = cv2.warpAffine(a, M, (a.shape[1] + int(abs(sh) * a.shape[0]) + 1, a.shape[0]))
        if rng.random() < 0.4:
            k = rng.integers(2, 5)
            a = cv2.dilate(a, np.ones((k, k), np.uint8))
        s = h / a.shape[0]
        return cv2.resize(a, (max(1, round(a.shape[1] * s)), h), interpolation=cv2.INTER_AREA).clip(0, 1)


# ---------------------------------------------------------------- composition and degradation
def smooth_noise(shape, scale, rng):
    """Low-frequency random field in [0, 1] (paper texture, pen pressure, lighting)."""
    small = rng.random((max(2, shape[0] // scale), max(2, shape[1] // scale))).astype(np.float32)
    f = cv2.resize(small, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
    return (f - f.min()) / (f.max() - f.min() + 1e-6)


def compose(glyphs: list[np.ndarray], h: int, rng) -> np.ndarray:
    """Place the glyphs left to right with random spacing / baseline -> ink mask."""
    touching = rng.random() < 0.1
    gaps = [rng.uniform(-0.08, 0.0) * h if touching and i == 1 else rng.uniform(0.08, 0.6) * h
            for i in range(len(glyphs))]
    mx, my = int(rng.uniform(0.3, 1.0) * h), int(rng.uniform(0.3, 0.8) * h)
    W = 2 * mx + sum(g.shape[1] for g in glyphs) + int(sum(gaps[1:])) + 4
    H = 2 * my + h + int(0.3 * h)
    ink = np.zeros((H, W), np.float32)
    x = mx
    for i, g in enumerate(glyphs):
        if i:
            x += int(gaps[i])
        y = my + int(rng.uniform(0, 0.3) * h)
        gh, gw = g.shape
        ink[y:y + gh, x:x + gw] = np.maximum(ink[y:y + gh, x:x + gw], g)
        x += gw
    # overall tilt of the line
    ang = rng.uniform(-6, 6)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1.0)
    return cv2.warpAffine(ink, M, (W, H))


def photograph(ink: np.ndarray, rng) -> np.ndarray:
    """Ink mask -> JPEG bytes of a 'photo' of the paper."""
    H, W = ink.shape
    dark_bg = rng.random() < 0.15
    pressure = 0.65 + 0.35 * smooth_noise(ink.shape, 40, rng)
    alpha = np.clip(ink * pressure * rng.uniform(0.75, 1.0), 0, 1)[..., None]

    if dark_bg:
        paper = np.array([rng.uniform(25, 70)] * 3)
        pen = np.array([rng.uniform(190, 245)] * 3)
    else:
        b = rng.uniform(175, 245)
        paper = np.array([b * rng.uniform(0.85, 1.0), b * rng.uniform(0.95, 1.0), b])  # BGR, warm paper
        pen = rng.choice([np.array([30, 30, 30]), np.array([120, 40, 20]), np.array([40, 30, 90])]) \
            * rng.uniform(0.6, 1.4)
    tex = (smooth_noise(ink.shape, 6, rng) - 0.5) * rng.uniform(0, 18)
    img = paper[None, None] + tex[..., None]
    img = img * (1 - alpha) + pen[None, None] * alpha

    # uneven lighting: linear gradient + vignette (a shadow over part of the page)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    gx, gy = rng.uniform(-1, 1, 2)
    grad = 1 + rng.uniform(0, 0.45) * (gx * (xx / W - 0.5) + gy * (yy / H - 0.5))
    vig = 1 - rng.uniform(0, 0.35) * (((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2)
    img = img * (grad * vig)[..., None]

    # optics and sensor
    sig = rng.uniform(0, 1.6)
    if sig > 0.3:
        img = cv2.GaussianBlur(img, (0, 0), sig)
    img = img + rng.normal(0, rng.uniform(0, 12), img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    if rng.random() < 0.15:
        m = rng.random(img.shape[:2])
        p = rng.uniform(0.005, 0.03)
        img[m < p / 2] = 0
        img[m > 1 - p / 2] = 255
    ok, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(35, 92))])
    return enc.tobytes()          # the JPEG file itself (JPEG artefacts are part of the test)


def build(set_name: str, n: int, rng):
    d = OUT / set_name
    d.mkdir(parents=True, exist_ok=True)
    for f in list(d.glob("*.png")) + list(d.glob("*.jpg")):
        f.unlink()
    rows = []
    if set_name == "mnist":
        src = MnistGlyphs()
        glyph = lambda dig, h, font: src(dig, h, rng)
    else:
        src = FontGlyphs()
        if not src.fonts:
            print("no handwriting fonts found, skipping the font set")
            return
        glyph = lambda dig, h, font: src(dig, h, rng, font)
    for i in range(n):
        num = random_number(rng)
        h = int(rng.integers(40, 150))
        font = src.fonts[rng.integers(len(src.fonts))] if set_name == "font" else None
        gl = [glyph(int(c), int(h * rng.uniform(0.9, 1.1)), font) for c in num]
        img = photograph(compose(gl, h, rng), rng)
        name = f"{set_name}_{i:03d}_{num}.jpg"
        (d / name).write_bytes(img)
        rows.append((name, num, Path(font).stem if font else ""))
    with open(d / "labels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "number", "font"])
        w.writerows(rows)
    print(f"{set_name}: {n} images -> {d}")


def main():
    rng = np.random.default_rng(2026)
    build("mnist", 300, rng)
    build("font", 200, rng)


if __name__ == "__main__":
    main()
