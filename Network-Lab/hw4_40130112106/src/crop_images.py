"""Crops Packet Tracer screenshots: dialogs to their purple window frame, topology to the canvas diagram."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

DIALOGS = {
    "img_p2_0": "router0-module", "img_p5_0": "pc0-ip", "img_p6_0": "router0-cli",
    "img_p7_0": "router2-cli", "img_p8_0": "router1-cli", "img_p9_0": "router3-cli",
    "img_p10_0": "router0-route", "img_p10_1": "router2-route", "img_p11_0": "router1-route",
    "img_p12_0": "router3-route", "img_p13_0": "pc0-ping", "img_p13_1": "pc0-tracert",
}
TOPOLOGY = {"img_p14_0": "topology-pt"}


def crop_dialog(im):
    arr = np.asarray(im.convert("RGB")).astype(int)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    mask = (abs(r - 178) < 25) & (abs(g - 55) < 30) & (abs(b - 222) < 25)
    # title bar = long dark-purple run; bottom edge = last row that is purple across the dialog width
    rows = np.where(mask.sum(1) > 150)[0]
    y0 = rows.min()
    xs = np.where(mask[rows].any(0))[0]
    x0, x1 = xs.min(), xs.max()
    # bottom edge: last row below the title that is purple across most of the dialog width
    pur = (b - g > 45) & (r > 150)
    full = np.where(pur[:, x0:x1 + 1].sum(1) > 0.3 * (x1 - x0))[0]
    y1 = full[full > y0 + 60].max() if (full > y0 + 60).any() else arr.shape[0] - 1
    return im.crop((x0 - 2, y0 - 2, x1 + 3, y1 + 3))


def crop_topology(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    h, w, _ = a.shape
    # canvas lies between the blue Logical/Physical bar and the bottom blue bar
    blue = (a[..., 2] > 170) & (a[..., 0] < 40) & (a[..., 1] > 100) & (a[..., 1] < 190)
    brow = np.where(blue.sum(1) > w * 0.8)[0]
    top = brow.min() + 12 + (brow.max() - brow.min() + 1 if False else 0)
    top = brow[brow < h // 2].max() + 1
    bottom = brow[brow > h // 2].min() - 8
    sub = a[top:bottom, 6:w - 40]
    dark = (sub.sum(2) < 690)
    ys, xs = np.where(dark)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    pad = 12
    out = im.crop((6 + max(x0 - pad, 0), top + max(y0 - pad, 0), 6 + x1 + pad, top + y1 + pad))
    # drop the Packet Tracer toolbar strips left at the edges, then trim to the diagram
    return out.crop((228, 14, 990, 472))


for stem, name in DIALOGS.items():
    crop_dialog(Image.open(SRC / f"{stem}.png")).save(OUT / f"{name}.png")
for stem, name in TOPOLOGY.items():
    crop_topology(Image.open(SRC / f"{stem}.png")).save(OUT / f"{name}.png")
(OUT / "topology-diagram.png").write_bytes((SRC / "img_p2_1.png").read_bytes())
for p in sorted(OUT.glob("*.png")):
    print(p.name, Image.open(p).size)
