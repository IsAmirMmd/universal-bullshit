"""Train the digit CNN from scratch on MNIST.

    python train.py                   # trains the three models below
    python train.py --only aug_fonts  # just one of them

  digit_cnn_noaug       MNIST only, no augmentation
  digit_cnn_aug         MNIST only, with augmentation
  digit_cnn_aug_fonts   MNIST + printed-font digits (font_digits.py) + slashed zeros and
                        crossed sevens (style_digits.py), with augmentation

The whole of MNIST (60k + 10k images, 28x28) fits in GPU memory, so the batches are
sliced from one tensor and augmented on the GPU (see model.augment); no DataLoader.
5,000 training images are held out for validation; the epoch with the best
validation accuracy is kept. The MNIST test set is never used here.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import torch
import torch.nn.functional as F
from torchvision.datasets import MNIST

from font_digits import font_digit_set
from style_digits import style_digit_set
from model import MODELS_DIR, DigitCNN, augment, HERE

DATA_DIR = HERE.parent / "data"


def load_mnist(device):
    tr = MNIST(DATA_DIR, train=True, download=True)
    te = MNIST(DATA_DIR, train=False, download=True)
    f = lambda d: (d.data.float().div(255).unsqueeze(1).to(device), d.targets.to(device))
    return f(tr), f(te)


def evaluate(model, x, y, bs=2000):
    model.eval()
    correct, loss = 0, 0.0
    with torch.no_grad():
        for i in range(0, len(x), bs):
            out = model(x[i:i + bs])
            loss += F.cross_entropy(out, y[i:i + bs], reduction="sum").item()
            correct += (out.argmax(1) == y[i:i + bs]).sum().item()
    return correct / len(x), loss / len(x)


def load_font_digits(device):
    cache = DATA_DIR / "font_digits.npz"
    if cache.exists():
        z = np.load(cache)
        x, y = z["x"], z["y"]
    else:
        x, y = font_digit_set(per_font_digit=20)
        np.savez_compressed(cache, x=x, y=y)
    return torch.from_numpy(x).unsqueeze(1).to(device), torch.from_numpy(y).to(device)


def train(name, use_aug, epochs, device, fonts=False, seed=0, bs=128, lr=3e-3):
    torch.manual_seed(seed)
    np.random.seed(seed)
    (xtr, ytr), _ = load_mnist(device)
    perm = torch.randperm(len(xtr), generator=torch.Generator().manual_seed(seed)).to(device)
    xval, yval = xtr[perm[:5000]], ytr[perm[:5000]]
    xtr, ytr = xtr[perm[5000:]], ytr[perm[5000:]]
    if fonts:
        xf, yf = load_font_digits(device)
        # slashed zeros / crossed sevens, made from this run's training split only
        xs, ys = style_digit_set(xtr[:, 0].cpu().numpy(), ytr.cpu().numpy(), seed=seed)
        xs, ys = torch.from_numpy(xs).unsqueeze(1).to(device), torch.from_numpy(ys).to(device)
        xtr, ytr = torch.cat([xtr, xf, xs]), torch.cat([ytr, yf, ys])
        print(f"[{name}] + {len(xf)} printed-font digits + {len(xs)} slashed 0 / crossed 7 "
              f"-> {len(xtr)} training images")

    model = DigitCNN().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    steps = epochs * (len(xtr) // bs)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps)
    hist = {"epoch": [], "train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best, best_state = -1, None
    for ep in range(1, epochs + 1):
        model.train()
        t0 = time.time()
        idx = torch.randperm(len(xtr), device=device)
        tl, tc, seen = 0.0, 0, 0
        for i in range(0, len(xtr) - bs + 1, bs):
            xb, yb = xtr[idx[i:i + bs]], ytr[idx[i:i + bs]]
            if use_aug:
                xb = augment(xb)
            out = model(xb)
            loss = F.cross_entropy(out, yb, label_smoothing=0.05)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            tl += loss.item() * bs
            tc += (out.argmax(1) == yb).sum().item()
            seen += bs
        va, vl = evaluate(model, xval, yval)
        for k, v in zip(hist, (ep, tl / seen, tc / seen, vl, va)):
            hist[k].append(v)
        print(f"[{name}] epoch {ep:2d}  train loss {tl / seen:.4f} acc {tc / seen:.4f}  "
              f"val loss {vl:.4f} acc {va:.4f}  ({time.time() - t0:.1f}s)", flush=True)
        if va > best:
            best, best_state = va, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    MODELS_DIR.mkdir(exist_ok=True)
    torch.save(best_state, MODELS_DIR / f"{name}.pt")
    hist["best_val_acc"] = best
    hist["augmentation"] = use_aug
    hist["fonts"] = fonts
    (MODELS_DIR / f"{name}_history.json").write_text(json.dumps(hist, indent=1))
    print(f"[{name}] saved, best val acc {best:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--only", choices=["noaug", "aug", "aug_fonts"])
    args = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("device:", device)
    runs = {"noaug": (False, False), "aug": (True, False), "aug_fonts": (True, True)}
    for key, (use_aug, fonts) in runs.items():
        if args.only in (None, key):
            train(f"digit_cnn_{key}", use_aug, args.epochs, device, fonts=fonts)


if __name__ == "__main__":
    main()
