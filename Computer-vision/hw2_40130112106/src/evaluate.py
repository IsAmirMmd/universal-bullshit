"""Evaluate the trained models and write everything in ../results/.

    python evaluate.py

  * single digits: MNIST test split (clean) and the same split after random
    distortions (rotation, blur, noise, ... from model.augment, fixed seed)
  * three-digit numbers: the two sets in ../test_images (see make_test_images.py),
    full pipeline (preprocess -> segment -> CNN), with and without the
    preprocessing filters, for the model trained with and without augmentation
  * figures: training curves, confusion matrix, pipeline steps, sample predictions
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from model import MODELS_DIR, augment, load_model, predict
from preprocess import Params, imread, preprocess
from train import load_mnist

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
TEST = HERE.parent / "test_images"
MODELS = {"MNIST, no augmentation": "digit_cnn_noaug.pt",
          "MNIST + augmentation": "digit_cnn_aug.pt",
          "MNIST + fonts + styles + augmentation": "digit_cnn_aug_fonts.pt"}
FINAL = "MNIST + fonts + styles + augmentation"
PRE_FULL = Params()
PRE_NONE = Params(flatten=False, median_k=1, gauss_sigma=0)   # only gray -> Otsu -> segmentation


def mnist_scores(models, device):
    _, (xte, yte) = load_mnist(device)
    torch.manual_seed(123)
    xdist = torch.cat([augment(xte[i:i + 2000]) for i in range(0, len(xte), 2000)])
    out = {}
    for name, m in models.items():
        with torch.no_grad():
            p_clean = torch.cat([m(xte[i:i + 2000]).argmax(1) for i in range(0, len(xte), 2000)])
            p_dist = torch.cat([m(xdist[i:i + 2000]).argmax(1) for i in range(0, len(xte), 2000)])
        out[name] = {
            "clean": (p_clean == yte).float().mean().item(),
            "distorted": (p_dist == yte).float().mean().item(),
            "pred": p_clean.cpu().numpy(),
        }
    return out, yte.cpu().numpy(), xdist[:16].cpu().numpy()


def run_set(set_dir: Path, model, pre: Params):
    rows = []
    with open(set_dir / "labels.csv") as f:
        for r in csv.DictReader(f):
            img = imread(set_dir / r["file"])
            res = preprocess(img, pre)
            prob = predict(model, res.digits)
            pred = "".join(str(int(p.argmax())) for p in prob)
            true = r["number"]
            seg_ok = len(res.digits) == len(true)
            dig_ok = sum(a == b for a, b in zip(pred, true)) if seg_ok else 0
            fixed = any(n.startswith(("merged", "split")) for n in res.notes)
            rows.append({"file": r["file"], "true": true, "pred": pred, "seg_ok": seg_ok, "seg_fixed": fixed,
                         "digits_ok": dig_ok, "conf": float(prob.max(1).min()) if len(prob) else 0.0})
    n = len(rows)
    return rows, {
        "n": n,
        "segmentation": sum(r["seg_ok"] for r in rows) / n,
        "fixed": sum(r["seg_fixed"] for r in rows) / n,
        "digit": sum(r["digits_ok"] for r in rows) / (3 * n),
        "number": sum(r["pred"] == r["true"] for r in rows) / n,
    }


def plot_history():
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for name, f in MODELS.items():
        h = json.loads((MODELS_DIR / f.replace(".pt", "_history.json")).read_text())
        line, = ax[0].plot(h["epoch"], h["train_loss"], label=f"train, {name}")
        ax[0].plot(h["epoch"], h["val_loss"], "--", color=line.get_color(), label=f"validation, {name}")
        ax[1].plot(h["epoch"], [100 * a for a in h["val_acc"]], label=name)
    ax[0].set(xlabel="epoch", ylabel="cross-entropy loss", title="Loss")
    ax[1].set(xlabel="epoch", ylabel="accuracy (%)", title="Validation accuracy", ylim=(98.5, 100))
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(RES / "training_curves.png", dpi=130)
    plt.close(fig)


def plot_confusion(y, p, path):
    cm = np.zeros((10, 10), int)
    np.add.at(cm, (y, p), 1)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(np.log1p(cm), cmap="Blues")
    for i in range(10):
        for j in range(10):
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7,
                        color="white" if i == j else "black")
    ax.set(xticks=range(10), yticks=range(10), xlabel="predicted", ylabel="true",
           title="Confusion matrix, MNIST test (10,000 digits)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return cm


def plot_pipeline(img_path: Path, model, path):
    img = imread(img_path)
    res = preprocess(img)
    prob = predict(model, res.digits)
    steps = list(res.steps.items())
    fig = plt.figure(figsize=(12, 6.2))
    order = [("0 input", cv2.cvtColor(img, cv2.COLOR_BGR2RGB))] + steps
    for k, (name, im) in enumerate(order):
        ax = fig.add_subplot(3, 4, k + 1)
        ax.imshow(im, cmap="gray" if im.ndim == 2 else None, vmin=0, vmax=255)
        ax.set_title(name, fontsize=9)
        ax.axis("off")
    for i, (d, p) in enumerate(zip(res.digits, prob)):
        ax = fig.add_subplot(3, 6, 13 + 2 * i)
        ax.imshow(d, cmap="gray", vmin=0, vmax=1)
        ax.set_title(f"28x28 #{i + 1}: {p.argmax()} ({100 * p.max():.1f}%)", fontsize=8)
        ax.axis("off")
        ax = fig.add_subplot(3, 6, 14 + 2 * i)
        ax.bar(range(10), p, color="#4a7bd0")
        ax.set_xticks(range(10))
        ax.tick_params(labelsize=6)
        ax.set_ylim(0, 1)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.04, hspace=0.35, wspace=0.25)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_samples(set_dir: Path, rows, path, n=12, title=""):
    rows = rows[:n]
    fig, axes = plt.subplots(3, 4, figsize=(12, 5.5))
    for ax, r in zip(axes.flat, rows):
        im = cv2.cvtColor(imread(set_dir / r["file"]), cv2.COLOR_BGR2RGB)
        ax.imshow(im)
        ok = r["pred"] == r["true"]
        ax.set_title(f"true {r['true']}  ->  predicted {r['pred'] or '-'}", fontsize=9,
                     color="green" if ok else "red")
        ax.axis("off")
    for ax in list(axes.flat)[len(rows):]:
        ax.axis("off")
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    RES.mkdir(exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    models = {k: load_model(v, device) for k, v in MODELS.items()}

    plot_history()
    ms, yte, xdist = mnist_scores(models, device)
    cm = plot_confusion(yte, ms[FINAL]["pred"], RES / "confusion_matrix.png")
    fig, axes = plt.subplots(2, 8, figsize=(9, 2.6))
    for ax, im in zip(axes.flat, xdist):
        ax.imshow(im[0], cmap="gray", vmin=0, vmax=1)
        ax.axis("off")
    fig.suptitle("MNIST test digits after random distortion (augment)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "augmentation_examples.png", dpi=120)
    plt.close(fig)

    lines = ["# Results", "", "Generated by `src/evaluate.py`.", "",
             "## Single digits (MNIST test split, 10,000 images)", "",
             "| model | clean | distorted |", "| --- | --- | --- |"]
    for name, s in ms.items():
        lines.append(f"| {name} | {100 * s['clean']:.2f}% | {100 * s['distorted']:.2f}% |")

    errs = [(i, j, cm[i, j]) for i in range(10) for j in range(10) if i != j and cm[i, j]]
    errs.sort(key=lambda e: -e[2])
    lines += ["", f"Most frequent confusions ({FINAL}, clean test): " +
              ", ".join(f"{i}->{j} ({c})" for i, j, c in errs[:5]), ""]

    lines += ["## Three-digit numbers (full pipeline)", "",
              "preprocessing *full* = illumination correction + median + Gaussian; *none* = gray -> threshold only.",
              "*merge/split needed* = the connected components did not give exactly 3 digits and the",
              "segmentation had to merge pieces or split touching digits.", "",
              "| test set | model | preprocessing | merge/split needed | digit acc. | number acc. |",
              "| --- | --- | --- | --- | --- | --- |"]
    summary, notes = {}, []
    for set_name in ("mnist", "font"):
        set_dir = TEST / set_name
        if not (set_dir / "labels.csv").exists():
            continue
        for mname, m in models.items():
            for pname, pre in (("full", PRE_FULL), ("none", PRE_NONE)):
                rows, s = run_set(set_dir, m, pre)
                summary[(set_name, mname, pname)] = s
                lines.append(f"| {set_name} ({s['n']}) | {mname} | {pname} | {100 * s['fixed']:.1f}% | "
                             f"{100 * s['digit']:.1f}% | {100 * s['number']:.1f}% |")
                if mname == FINAL and pname == "full":
                    with open(RES / f"predictions_{set_name}.csv", "w", newline="") as f:
                        w = csv.DictWriter(f, fieldnames=list(rows[0]))
                        w.writeheader()
                        w.writerows(rows)
                    plot_samples(set_dir, rows, RES / f"samples_{set_name}.png",
                                 title=f"test set '{set_name}': first 12 images")
                    wrong = [r for r in rows if r["pred"] != r["true"]]
                    if wrong:
                        plot_samples(set_dir, wrong, RES / f"errors_{set_name}.png",
                                     title=f"test set '{set_name}': wrong predictions")
                    pairs = {}
                    for r in wrong:
                        for a, b in zip(r["true"], r["pred"]):
                            if a != b:
                                pairs[f"{a}->{b}"] = pairs.get(f"{a}->{b}", 0) + 1
                    top = sorted(pairs.items(), key=lambda kv: -kv[1])[:6]
                    notes.append(f"- {set_name}: digit errors of the final model: " +
                                 (", ".join(f"{k} ({v})" for k, v in top) or "none"))
                    lines_err = [f"{r['file']}: {r['true']} -> {r['pred']}" for r in wrong]
                    (RES / f"errors_{set_name}.txt").write_text("\n".join(lines_err) + "\n")
    lines += ["", "Most frequent digit errors in the three-digit sets (true->predicted):", ""] + notes
    (RES / "metrics.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    first = sorted((TEST / "mnist").glob("*.jpg"))[0]
    plot_pipeline(first, models[FINAL], RES / "pipeline_mnist.png")
    font_files = sorted((TEST / "font").glob("*.jpg"))
    if font_files:
        plot_pipeline(font_files[0], models[FINAL], RES / "pipeline_font.png")


if __name__ == "__main__":
    main()
