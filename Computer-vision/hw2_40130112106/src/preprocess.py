"""Image preprocessing and digit segmentation (Computer Vision, HW2).

Turns a photo / scan of a handwritten number into a list of 28x28 digit images
in MNIST format (white ink on black, digit fitted in a 20x20 box, centre of
mass at the centre of the 28x28 frame).

Pipeline (every intermediate image is kept in `Result.steps` for the GUI):

  1. gray         colour -> gray level
  2. flat         illumination correction: divide by a background estimate
                  (a large median filter of the image), then contrast stretch
  3. denoised     median filter (impulse noise) + Gaussian low-pass
  4. ink          polarity fixed so that ink is bright and paper is dark
  5. binary       Otsu threshold + hysteresis (weak ink kept if it touches strong ink)
  6. cleaned      morphological opening (specks) and closing (broken strokes)
  7. segments     connected components -> merge / split into n digits
  8. digits       crop, stroke-width normalisation, MNIST-style resize + centring
"""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np


@dataclass
class Params:
    n_digits: int = 3          # how many digits the number has (0 = whatever is found)
    median_k: int = 3          # median filter window (odd); 1 = off
    gauss_sigma: float = 1.0   # Gaussian low-pass sigma in px at the working size; 0 = off
    flatten: bool = True       # illumination correction on/off
    polarity: str = "auto"     # "auto", "dark ink", "light ink"
    work_height: int = 160     # the image is rescaled so the number is about this tall


@dataclass
class Result:
    steps: dict[str, np.ndarray] = field(default_factory=dict)   # name -> uint8 image
    boxes: list[tuple[int, int, int, int]] = field(default_factory=list)  # x, y, w, h (working image)
    digits: list[np.ndarray] = field(default_factory=list)       # float32 28x28 in [0, 1]
    scale: float = 1.0          # working image = original * scale
    notes: list[str] = field(default_factory=list)


# ---------------------------------------------------------------- utilities
def to_gray(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img.astype(np.uint8)
    if img.shape[2] == 4:                       # transparent PNG: put it on white paper
        a = img[..., 3:4].astype(np.float32) / 255
        img = (img[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    return cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)


def stretch(g: np.ndarray, lo_pct=1.0, hi_pct=99.0) -> np.ndarray:
    """Contrast stretching (piecewise-linear intensity transform) between percentiles."""
    lo, hi = np.percentile(g, (lo_pct, hi_pct))
    if hi - lo < 1:
        return g.astype(np.uint8)
    out = (g.astype(np.float32) - lo) * (255.0 / (hi - lo))
    return np.clip(out, 0, 255).astype(np.uint8)


def odd(k: float) -> int:
    k = max(1, int(round(k)))
    return k if k % 2 else k + 1


# ---------------------------------------------------------------- pipeline
def preprocess(img: np.ndarray, p: Params = Params()) -> Result:
    r = Result()
    g = to_gray(img)

    # bring the image to a working size; the number height is unknown yet, so use
    # the image height first and refine after a rough segmentation below
    r.scale = p.work_height * 1.6 / g.shape[0]
    r.scale = float(np.clip(r.scale, 0.05, 4.0))
    g = cv2.resize(g, None, fx=r.scale, fy=r.scale,
                   interpolation=cv2.INTER_AREA if r.scale < 1 else cv2.INTER_CUBIC)
    r.steps["1 gray"] = g

    # 2. illumination correction: background = big median (strokes are thin, so a
    # window several stroke widths wide sees only paper), then g / background
    if p.flatten:
        # median on a 4x smaller copy: same result for a smooth background, 16x
        # faster, and allows a window as large as half of the image height
        small = cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        k = min(odd(min(small.shape) * 0.5), 99)
        bg = cv2.medianBlur(small, k)
        bg = cv2.resize(bg, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32) + 1
        flat = g.astype(np.float32) / bg
        flat = stretch(flat * 128)
    else:
        flat = stretch(g)
    r.steps["2 flat"] = flat

    # 3. denoising: median removes salt & pepper, Gaussian smooths sensor noise
    d = flat
    if p.median_k > 1:
        d = cv2.medianBlur(d, odd(p.median_k))
    if p.gauss_sigma > 0:
        d = cv2.GaussianBlur(d, (0, 0), p.gauss_sigma)
    r.steps["3 denoised"] = d

    # 4. polarity: paper is the majority of pixels, so the median tells which side it is on
    if p.polarity == "dark ink":
        inv = True
    elif p.polarity == "light ink":
        inv = False
    else:
        inv = np.median(d) > 127
    ink = 255 - d if inv else d.copy()
    r.steps["4 ink"] = ink
    if p.polarity == "auto":
        r.notes.append("dark ink on light paper" if inv else "light ink on dark background")

    # 5. threshold: Otsu gives the 'strong' ink; pixels half-way between the paper level
    # and Otsu are 'weak' ink and are kept only if they touch strong ink (hysteresis,
    # as in the Canny edge detector). This keeps faint parts of a stroke (less pen
    # pressure) without picking up isolated noise.
    t, strong = cv2.threshold(ink, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    paper = float(np.median(ink))
    t_low = paper + 0.5 * (t - paper)
    weak = (ink > t_low).astype(np.uint8)
    n, lab = cv2.connectedComponents(weak, connectivity=8)
    has_strong = np.zeros(n, bool)
    has_strong[np.unique(lab[strong > 0])] = True
    has_strong[0] = False
    binary = (has_strong[lab] * 255).astype(np.uint8)
    r.steps["5 binary"] = binary
    r.notes.append(f"Otsu threshold = {t:.0f}, low threshold = {t_low:.0f}")

    # 6. morphology: opening removes isolated specks, closing bridges small gaps in strokes
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    clean = cv2.morphologyEx(binary, cv2.MORPH_OPEN, se)
    clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, se)
    clean = remove_border_blobs(clean)
    r.steps["6 cleaned"] = clean

    # 7. segmentation
    boxes = segment(clean, p.n_digits, r.notes)
    r.boxes = boxes

    # 8. each digit -> MNIST format
    for (x, y, w, h) in boxes:
        mask = np.zeros_like(clean)
        crop_mask = clean[y:y + h, x:x + w]
        mask[y:y + h, x:x + w] = crop_mask
        # soft (anti-aliased) strokes: the stretched ink image inside the dilated mask
        soft = cv2.bitwise_and(ink, cv2.dilate(mask, se, iterations=1))
        soft = soft[y:y + h, x:x + w]
        soft = stretch(soft, 0, 99.5)
        r.digits.append(to_mnist(soft, crop_mask))

    r.steps["7 segments"] = draw_boxes(clean, boxes)
    return r


def remove_border_blobs(b: np.ndarray) -> np.ndarray:
    """Drop components that touch the image border and are large (shadows, page edges)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    H, W = b.shape
    out = b.copy()
    for i in range(1, n):
        x, y, w, h, a = st[i]
        touches = x == 0 or y == 0 or x + w == W or y + h == H
        if touches and (w > 0.9 * W or h > 0.9 * H):
            out[lab == i] = 0
    return out


def segment(b: np.ndarray, n: int, notes: list[str]) -> list[tuple[int, int, int, int]]:
    """Connected components -> one bounding box per digit, left to right."""
    cnt, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    comps = [tuple(int(v) for v in st[i, :4]) for i in range(1, cnt)]
    areas = [int(st[i, 4]) for i in range(1, cnt)]
    if not comps:
        notes.append("no ink found")
        return []

    # noise: components much smaller than the biggest one, or tiny ones far from the text line
    amax = max(areas)
    keep = [c for c, a in zip(comps, areas) if a >= 0.04 * amax]
    hmax = max(c[3] for c in keep)
    keep = [c for c in keep if c[3] >= 0.25 * hmax or c[2] >= 0.25 * hmax]
    keep.sort(key=lambda c: c[0])

    # pieces of one digit (e.g. a broken 4 or 5) overlap a lot horizontally -> merge
    merged: list[list[int]] = []
    for c in keep:
        if merged:
            m = merged[-1]
            ov = min(m[0] + m[2], c[0] + c[2]) - max(m[0], c[0])
            if ov > 0.5 * min(m[2], c[2]):
                merged[-1] = union(m, c)
                continue
        merged.append(list(c))

    if n > 0:
        # too many pieces: merge the two neighbours with the smallest gap
        while len(merged) > n:
            gaps = [merged[i + 1][0] - (merged[i][0] + merged[i][2]) for i in range(len(merged) - 1)]
            i = int(np.argmin(gaps))
            merged[i:i + 2] = [union(merged[i], merged[i + 1])]
            notes.append("merged two pieces")
        # too few: split the widest box (touching digits) at the column with least ink
        while len(merged) < n:
            i = int(np.argmax([m[2] / m[3] for m in merged]))
            parts = split_box(b, merged[i], 2)
            if parts is None:
                break
            merged[i:i + 1] = parts
            notes.append("split touching digits")
    return [tuple(m) for m in merged]


def union(a, b):
    x0, y0 = min(a[0], b[0]), min(a[1], b[1])
    x1, y1 = max(a[0] + a[2], b[0] + b[2]), max(a[1] + a[3], b[1] + b[3])
    return [x0, y0, x1 - x0, y1 - y0]


def split_box(b, box, k):
    """Split a box into k parts at the minima of the vertical projection (ink per column)."""
    x, y, w, h = box
    if w < 6:
        return None
    proj = (b[y:y + h, x:x + w] > 0).sum(0).astype(np.float32)
    proj = np.convolve(proj, np.ones(3) / 3, mode="same")
    cuts = []
    for j in range(1, k):
        c = w * j / k
        lo, hi = int(c - 0.2 * w / k * 1.5), int(c + 0.2 * w / k * 1.5)
        lo, hi = max(1, lo), min(w - 1, hi)
        cuts.append(lo + int(np.argmin(proj[lo:hi])))
    parts, prev = [], 0
    for c in cuts + [w]:
        sub = b[y:y + h, x + prev:x + c]
        rows = np.where(sub.any(1))[0]
        if len(rows) == 0:
            return None
        parts.append([x + prev, y + int(rows[0]), c - prev, int(rows[-1] - rows[0] + 1)])
        prev = c
    return parts


def stroke_width(mask: np.ndarray) -> float:
    """Mean stroke width: twice the distance-transform value along the stroke centre lines."""
    m = (mask > 0).astype(np.uint8)
    if m.sum() == 0:
        return 0.0
    # zero border: a crop whose bounding box is entirely ink would otherwise give FLT_MAX
    m = cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    ridge = dt[(dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8))) & (dt > 0)]
    return float(2 * np.median(ridge)) if ridge.size else 1.0


def to_mnist(soft: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Crop to ink, normalise stroke width, fit in 20x20, centre of mass to the middle of 28x28."""
    ys, xs = np.where(mask > 0)
    if len(ys) == 0:
        return np.zeros((28, 28), np.float32)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    d = soft[y0:y1, x0:x1].astype(np.float32)
    m = mask[y0:y1, x0:x1]
    h, w = d.shape

    # MNIST strokes are ~ 0.13 of the digit height after scaling to 20 px. A thin pen
    # stroke would almost disappear after shrinking, so thicken it with dilation;
    # a very thick marker is thinned with erosion.
    sw = stroke_width(m) / max(h, w)
    target = 0.13
    if sw < 0.75 * target:
        k = odd((target - sw) * max(h, w))
        d = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    elif sw > 1.6 * target:
        k = odd((sw - target) * max(h, w) * 0.5)
        d = cv2.erode(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))

    s = 20.0 / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    d = cv2.resize(d, (nw, nh), interpolation=cv2.INTER_AREA)
    out = np.zeros((28, 28), np.float32)
    oy, ox = (28 - nh) // 2, (28 - nw) // 2
    out[oy:oy + nh, ox:ox + nw] = d
    # shift so that the centre of mass is at (14, 14), like the original MNIST preparation
    tot = out.sum()
    if tot > 0:
        yy, xx = np.mgrid[:28, :28]
        cy, cx = (out * yy).sum() / tot, (out * xx).sum() / tot
        M = np.float32([[1, 0, 13.5 - cx], [0, 1, 13.5 - cy]])
        out = cv2.warpAffine(out, M, (28, 28), flags=cv2.INTER_LINEAR, borderValue=0)
    out = np.clip(out / max(out.max(), 1e-6), 0, 1)
    return out.astype(np.float32)


COLORS = [(230, 80, 60), (60, 170, 80), (60, 110, 230), (220, 170, 40), (170, 70, 200), (40, 180, 190)]


def draw_boxes(binary: np.ndarray, boxes) -> np.ndarray:
    """Binary image in RGB with one coloured box per digit."""
    rgb = cv2.cvtColor(binary, cv2.COLOR_GRAY2RGB)
    rgb = (rgb * 0.75).astype(np.uint8)
    t = max(1, binary.shape[0] // 150)
    for i, (x, y, w, h) in enumerate(boxes):
        c = COLORS[i % len(COLORS)]
        cv2.rectangle(rgb, (x - 2, y - 2), (x + w + 1, y + h + 1), c, t)
        cv2.putText(rgb, str(i + 1), (x, max(12, y - 5)), cv2.FONT_HERSHEY_SIMPLEX,
                    0.4 * t + 0.2, c, t, cv2.LINE_AA)
    return rgb


def imread(path) -> np.ndarray:
    """cv2.imread that also works with non-ASCII Windows paths."""
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"cannot read image: {path}")
    return img
