"""Image preprocessing and digit segmentation (Computer Vision, HW2).

Turns a photo / scan of a handwritten number into a list of 28x28 digit images
in MNIST format (white ink on black, digit fitted in a 20x20 box, centre of
mass at the centre of the 28x28 frame).

Pipeline (every intermediate image is kept in `Result.steps` for the GUI):

  1. gray         ink polarity from the histogram tails of a high-pass image;
                  darkest colour channel (dark ink) or brightest (light ink)
  2. denoised     median filter at the original size (impulse noise), resize so the
                  longer side is 640 px, Gaussian low-pass
  3. flat         illumination correction: divide by a background estimated with a
                  morphological closing (top-hat for light ink), contrast stretch
  4. ink          inverted if needed so that ink is bright and paper is dark
  5. binary       three-class Otsu + hysteresis (weak ink kept if it touches strong ink)
  6. cleaned      morphological opening (specks) and closing (broken strokes),
                  border leftovers removed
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
    work_size: int = 640       # the longer image side is rescaled to this many pixels
    low_frac: float = 1.0      # weak threshold = paper + low_frac * (Otsu - paper)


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


def ink_is_dark(g: np.ndarray) -> bool:
    """Paper is the large peak of the histogram and ink is a small tail on one side of
    it. Uneven lighting would add tails on both sides, so it is removed first: the
    image minus a heavily blurred copy (a high-pass filter) keeps the strokes and drops
    the slow change in brightness. The ink is on the side whose 0.5% tail is farther
    from zero. (Comparing the median with 127 fails for a dark photo of white paper.)"""
    s = 320 / max(g.shape)
    small = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
    hp = small - cv2.GaussianBlur(small, (0, 0), 8)
    lo, hi = np.percentile(hp, (0.5, 99.5))
    return -lo >= hi


def otsu3(g: np.ndarray) -> tuple[int, int]:
    """Three-class Otsu: thresholds t1 < t2 that maximise the between-class variance."""
    h = np.bincount(g.ravel(), minlength=256).astype(np.float64)
    p = h / h.sum()
    i = np.arange(256)
    c = np.cumsum(p)
    m = np.cumsum(p * i)
    mt = m[-1]
    a = np.arange(256)[:, None]
    b = np.arange(256)[None, :]
    w0, w1, w2 = c[a], c[b] - c[a], 1 - c[b]
    with np.errstate(divide="ignore", invalid="ignore"):
        u0 = m[a] / w0
        u1 = (m[b] - m[a]) / w1
        u2 = (mt - m[b]) / w2
        v = w0 * (u0 - mt) ** 2 + w1 * (u1 - mt) ** 2 + w2 * (u2 - mt) ** 2
    v[~((a < b) & (w0 > 0) & (w1 > 0) & (w2 > 0))] = -1
    v = np.nan_to_num(v, nan=-1)
    t1, t2 = np.unravel_index(int(np.argmax(v)), v.shape)
    return int(t1), int(t2)


def odd(k: float) -> int:
    k = max(1, int(round(k)))
    return k if k % 2 else k + 1


# ---------------------------------------------------------------- pipeline
def preprocess(img: np.ndarray, p: Params = Params()) -> Result:
    r = Result()

    # 1. polarity and gray level. Paper covers most of the image and ink is a small
    # tail of the histogram, so the side of the longer tail tells whether the ink is
    # darker or lighter than the background (ink_is_dark).
    # For dark ink the *darkest* colour channel is used instead of plain luminance:
    # blue, red or black ink is dark in at least one channel, while grey marks
    # (pencil, writing showing through from the back of the page) are not darker
    # there than anywhere else, so coloured ink gains contrast over them.
    lum = to_gray(img)
    if p.polarity == "dark ink":
        dark_ink = True
    elif p.polarity == "light ink":
        dark_ink = False
    else:
        dark_ink = ink_is_dark(lum)
        r.notes.append("dark ink on light paper" if dark_ink else "light ink on dark background")
    if img.ndim == 3 and img.shape[2] >= 3:
        bgr = img[..., :3] if img.shape[2] == 3 else cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        g = bgr.min(2) if dark_ink else bgr.max(2)
    else:
        g = lum

    # 2. denoising. The median filter runs at the original resolution, where an impulse
    # (salt & pepper) pixel is still a single pixel; after enlarging a small image it
    # would be a blob wider than the 3x3 window. Then the image is brought to the
    # working size (longer side = work_size px, so that window sizes in pixels mean
    # the same for a 300 px scan and a 4000 px phone photo) and smoothed with a
    # Gaussian low-pass filter against sensor noise and JPEG artefacts.
    r.steps["1 gray"] = g
    if p.median_k > 1:
        g = cv2.medianBlur(g, odd(p.median_k))
    r.scale = float(np.clip(p.work_size / max(g.shape), 0.05, 4.0))
    g = cv2.resize(g, None, fx=r.scale, fy=r.scale,
                   interpolation=cv2.INTER_AREA if r.scale < 1 else cv2.INTER_CUBIC)
    if p.gauss_sigma > 0:
        g = cv2.GaussianBlur(g, (0, 0), p.gauss_sigma)
    r.steps["2 denoised"] = g

    # 3. illumination correction (shading correction), after denoising so that bright
    # noise pixels do not leak into the max filter. The background is estimated with
    # a morphological closing for dark ink (a max filter followed by a min filter
    # removes every dark structure narrower than the structuring element, i.e. the
    # strokes) or an opening for light ink, then smoothed. Dark ink: image / background
    # (lighting multiplies the paper reflectance). Light ink: image - background (top-hat).
    if p.flatten:
        k = odd(0.08 * max(g.shape))
        se_bg = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        bg = cv2.morphologyEx(g, cv2.MORPH_CLOSE if dark_ink else cv2.MORPH_OPEN, se_bg)
        bg = cv2.GaussianBlur(bg, (0, 0), k / 2).astype(np.float32) + 1
        if dark_ink:
            d = stretch(g.astype(np.float32) / bg * 128)
        else:
            d = stretch(g.astype(np.float32) - bg)
    else:
        d = stretch(g)
    r.steps["3 flat"] = d

    # 4. invert dark ink so that, as in MNIST, ink is bright and paper is dark
    ink = 255 - d if dark_ink else d.copy()
    r.steps["4 ink"] = ink

    # 5. threshold with hysteresis. Two-class Otsu separates "paper" from "everything
    # darker", which puts faint marks (writing showing through from the back of the
    # page, pencil lines, shadows) together with the ink. Three-class Otsu (paper /
    # faint marks / ink, thresholds t1 < t2) is used instead: pixels above t2 are
    # certainly ink ("strong"). Pixels above the weak threshold are kept only if they
    # are connected to strong ink, as in the Canny edge detector; this keeps the
    # faint parts of a stroke (less pen pressure) but not isolated faint marks.
    t, _ = cv2.threshold(ink, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    t1, t2 = otsu3(ink)
    paper = float(np.median(ink))
    t_strong = max(t, t2)
    t_low = paper + p.low_frac * (t - paper)
    strong = ink > t_strong
    weak = (ink > t_low).astype(np.uint8)
    n, lab = cv2.connectedComponents(weak, connectivity=8)
    has_strong = np.zeros(n, bool)
    has_strong[np.unique(lab[strong])] = True
    has_strong[0] = False
    binary = (has_strong[lab] * 255).astype(np.uint8)
    r.steps["5 binary"] = binary
    r.notes.append(f"thresholds: strong {t_strong:.0f}, weak {t_low:.0f}")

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
    """Drop components that touch the image border: page edges and shadows (very large)
    and leftovers of the illumination correction in the corners (small)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    if n <= 1:
        return b
    H, W = b.shape
    hmax = st[1:, 3].max()
    out = b.copy()
    for i in range(1, n):
        x, y, w, h, a = st[i]
        touches = x == 0 or y == 0 or x + w == W or y + h == H
        if touches and (w > 0.9 * W or h > 0.9 * H or h < 0.5 * hmax):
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
