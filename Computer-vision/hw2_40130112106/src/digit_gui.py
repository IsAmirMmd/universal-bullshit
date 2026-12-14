"""Three-digit handwritten number recognition GUI (Computer Vision, HW2).

    python digit_gui.py [image]                              # interactive
    python digit_gui.py image.png --screenshot out.png       # recognise once, save the window, quit

Open a photo or scan of a handwritten number; the program shows every
preprocessing step, the segmented digits in the 28x28 format the network was
trained on, the class probabilities of each digit, and the final number.
"""
from __future__ import annotations

import argparse
import ctypes
import random
import re
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
from PIL import Image, ImageGrab, ImageTk

from model import load_model, predict
from preprocess import Params, imread, preprocess

HERE = Path(__file__).resolve().parent
TEST_DIR = HERE.parent / "test_images"
MODEL_FILES = {"CNN: MNIST + fonts + 0/7 styles + augmentation": "digit_cnn_aug_fonts.pt",
               "CNN: MNIST + augmentation": "digit_cnn_aug.pt",
               "CNN: MNIST, no augmentation": "digit_cnn_noaug.pt"}
VIEW_W, VIEW_H = 520, 300
DIGIT_PX = 112


class App(tk.Tk):
    def __init__(self, image_path: Path | None):
        super().__init__()
        self.title("Handwritten three-digit number recognition — Computer Vision HW2")
        self.configure(padx=8, pady=8)
        self.models = {}
        self.model_name = tk.StringVar(value=next(iter(MODEL_FILES)))
        self.n_digits = tk.IntVar(value=3)
        self.median_k = tk.IntVar(value=3)
        self.sigma = tk.DoubleVar(value=1.0)
        self.flatten = tk.BooleanVar(value=True)
        self.polarity = tk.StringVar(value="auto")
        self.step = tk.StringVar(value="7 segments")
        self.test_set = tk.StringVar(value="mnist")
        self.img = self.res = self.path = None
        self._photos = {}
        self._blank = tk.PhotoImage(width=VIEW_W, height=VIEW_H)
        self._build()
        self._pending = None
        for v in (self.model_name, self.n_digits, self.median_k, self.sigma, self.flatten, self.polarity):
            v.trace_add("write", lambda *_: self._schedule())
        if image_path:
            self.load(image_path)
        else:
            self.random_test()

    # ------------------------------------------------------------------ UI
    def _build(self):
        ctl = ttk.Frame(self)
        ctl.grid(row=0, column=0, sticky="ns", padx=(0, 10))
        view = ttk.Frame(self)
        view.grid(row=0, column=1, sticky="nsew")

        f = ttk.LabelFrame(ctl, text="Image", padding=6)
        f.pack(fill="x")
        ttk.Button(f, text="Open image…", command=self.ask_image).pack(fill="x")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(4, 0))
        ttk.Button(row, text="Random test image", command=self.random_test).pack(side="left", fill="x", expand=True)
        ttk.Combobox(row, textvariable=self.test_set, values=("mnist", "font"), state="readonly",
                     width=7).pack(side="right", padx=(4, 0))
        ttk.Button(f, text="Save steps image…", command=self.save).pack(fill="x", pady=(4, 0))

        f = ttk.LabelFrame(ctl, text="1. Preprocessing", padding=6)
        f.pack(fill="x", pady=6)
        self._spin(f, "digits in the number", self.n_digits, (0, 1, 2, 3, 4, 5, 6))
        self._spin(f, "median filter size", self.median_k, (1, 3, 5, 7, 9))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=2)
        ttk.Label(row, text="Gaussian σ").pack(side="left")
        self.sigma_lab = ttk.Label(row, text="1.0", width=4)
        self.sigma_lab.pack(side="right")
        ttk.Scale(f, from_=0, to=3, variable=self.sigma,
                  command=lambda v: self.sigma_lab.config(text=f"{float(v):.1f}")).pack(fill="x")
        ttk.Checkbutton(f, text="illumination correction", variable=self.flatten).pack(anchor="w", pady=(4, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=2)
        ttk.Label(row, text="ink").pack(side="left")
        ttk.Combobox(row, textvariable=self.polarity, values=("auto", "dark ink", "light ink"),
                     state="readonly", width=10).pack(side="right")

        f = ttk.LabelFrame(ctl, text="2. Model", padding=6)
        f.pack(fill="x")
        ttk.Combobox(f, textvariable=self.model_name, values=list(MODEL_FILES), state="readonly",
                     width=32).pack(fill="x")
        ttk.Button(f, text="Recognize", command=self.run).pack(fill="x", pady=(6, 0))

        f = ttk.LabelFrame(ctl, text="Result", padding=6)
        f.pack(fill="x", pady=6)
        self.number = tk.Label(f, text="—", font=("Segoe UI", 40, "bold"), fg="#1f4e9c")
        self.number.pack()
        self.truth = ttk.Label(f, text="", font=("Segoe UI", 10))
        self.truth.pack()
        self.info = ttk.Label(f, text="", font=("Consolas", 9), justify="left", wraplength=280)
        self.info.pack(anchor="w", pady=(4, 0))

        # images: original and a chosen preprocessing step
        imgs = ttk.Frame(view)
        imgs.pack(fill="x")
        ttk.Label(imgs, text="Input", font=("Segoe UI", 10, "bold")).grid(row=0, column=0)
        hdr = ttk.Frame(imgs)
        hdr.grid(row=0, column=1)
        ttk.Label(hdr, text="Step:", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.step_cb = ttk.Combobox(hdr, textvariable=self.step, state="readonly", width=14)
        self.step_cb.pack(side="left", padx=4)
        self.step_cb.bind("<<ComboboxSelected>>", lambda e: self.show_step())
        self.pan_in = tk.Label(imgs, image=self._blank, bg="#ddd")
        self.pan_in.grid(row=1, column=0, padx=4)
        self.pan_step = tk.Label(imgs, image=self._blank, bg="#ddd")
        self.pan_step.grid(row=1, column=1, padx=4)
        self.path_lab = ttk.Label(view, text="", foreground="#555")
        self.path_lab.pack(anchor="w", pady=(2, 6))

        ttk.Label(view, text="Segmented digits (28×28 network input) and class probabilities",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.digit_row = ttk.Frame(view)
        self.digit_row.pack(fill="x", pady=4)

    def _spin(self, parent, text, var, values):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=2)
        ttk.Label(row, text=text).pack(side="left")
        ttk.Spinbox(row, values=values, textvariable=var, width=5, state="readonly").pack(side="right")

    # ------------------------------------------------------------------ actions
    def ask_image(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.webp"),
                                                  ("All files", "*.*")])
        if p:
            self.load(Path(p))

    def random_test(self):
        files = sorted((TEST_DIR / self.test_set.get()).glob("*.jpg"))
        if not files:
            messagebox.showinfo("No test images", "Run make_test_images.py first.")
            return
        self.load(random.choice(files))

    def load(self, path: Path):
        try:
            self.img = imread(path)
        except Exception as e:
            messagebox.showerror("Cannot open image", str(e))
            return
        self.path = Path(path)
        self.path_lab.config(text=str(self.path))
        self.run()

    def _schedule(self):
        """Re-run shortly after a parameter changes (the slider fires many events)."""
        if self._pending:
            self.after_cancel(self._pending)
        self._pending = self.after(150, self.run)

    def model(self):
        name = self.model_name.get()
        if name not in self.models:
            self.models[name] = load_model(MODEL_FILES[name])
        return self.models[name]

    def params(self) -> Params:
        return Params(n_digits=self.n_digits.get(), median_k=self.median_k.get(),
                      gauss_sigma=round(self.sigma.get(), 1), flatten=self.flatten.get(),
                      polarity=self.polarity.get())

    def run(self):
        if self.img is None:
            return
        self.res = preprocess(self.img, self.params())
        prob = predict(self.model(), self.res.digits)
        pred = "".join(str(int(p.argmax())) for p in prob)
        self.number.config(text=pred or "—")

        m = re.search(r"_(\d+)\.\w+$", self.path.name)
        if m:
            ok = m.group(1) == pred
            self.truth.config(text=f"true number: {m.group(1)}  {'✓ correct' if ok else '✗ wrong'}",
                              foreground="#1a7f37" if ok else "#c62828")
        else:
            self.truth.config(text="")
        notes = list(dict.fromkeys(self.res.notes))
        if len(prob):
            notes.append("confidence: " + ", ".join(f"{100 * p.max():.1f}%" for p in prob))
        self.info.config(text="\n".join(notes))

        self._show(self.pan_in, cv2.cvtColor(self.img[..., :3] if self.img.ndim == 3 else self.img,
                                             cv2.COLOR_BGR2RGB if self.img.ndim == 3 else cv2.COLOR_GRAY2RGB),
                   "in")
        self.step_cb.config(values=list(self.res.steps))
        if self.step.get() not in self.res.steps:
            self.step.set("7 segments")
        self.show_step()
        self.show_digits(prob)

    def show_step(self):
        if self.res:
            self._show(self.pan_step, self.res.steps[self.step.get()], "step")

    def _show(self, panel, im, key):
        pil = Image.fromarray(im)
        pil.thumbnail((VIEW_W, VIEW_H), Image.LANCZOS if max(pil.size) > VIEW_W else Image.NEAREST)
        if pil.width < VIEW_W // 2 and pil.height < VIEW_H // 2:
            s = min(VIEW_W / pil.width, VIEW_H / pil.height)
            pil = pil.resize((int(pil.width * s), int(pil.height * s)), Image.LANCZOS)
        ph = ImageTk.PhotoImage(pil)
        self._photos[key] = ph
        panel.config(image=ph, width=VIEW_W, height=VIEW_H)

    def show_digits(self, prob):
        for w in self.digit_row.winfo_children():
            w.destroy()
        for i, (d, p) in enumerate(zip(self.res.digits, prob)):
            cell = ttk.Frame(self.digit_row, padding=(0, 0, 14, 0))
            cell.grid(row=0, column=i)
            pil = Image.fromarray((d * 255).astype(np.uint8)).resize((DIGIT_PX, DIGIT_PX), Image.NEAREST)
            ph = ImageTk.PhotoImage(pil)
            self._photos[f"d{i}"] = ph
            tk.Label(cell, image=ph, bd=2, relief="solid").grid(row=0, column=0, rowspan=2)
            tk.Label(cell, text=str(int(p.argmax())), font=("Segoe UI", 28, "bold"),
                     fg="#1f4e9c").grid(row=0, column=1, padx=6)
            ttk.Label(cell, text=f"{100 * p.max():.1f}%").grid(row=1, column=1)
            cv = tk.Canvas(cell, width=180, height=80, bg="white", highlightthickness=0)
            cv.grid(row=2, column=0, columnspan=2, pady=(4, 0))
            best = int(p.argmax())
            for k in range(10):
                h = 60 * float(p[k])
                x0 = 4 + k * 17.5
                cv.create_rectangle(x0, 64 - h, x0 + 13, 64, fill="#1f4e9c" if k == best else "#9db4d8",
                                    outline="")
                cv.create_text(x0 + 6.5, 73, text=str(k), font=("Segoe UI", 8))

    def save(self):
        if self.res is None:
            return
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if not p:
            return
        tiles = []
        for name, im in self.res.steps.items():
            im = im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2RGB)
            im = cv2.resize(im, (int(im.shape[1] * 200 / im.shape[0]), 200))
            cv2.putText(im, name, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 60, 60), 2)
            tiles.append(im)
        w = max(t.shape[1] for t in tiles)
        tiles = [cv2.copyMakeBorder(t, 2, 2, 0, w - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
                 for t in tiles]
        Image.fromarray(np.vstack(tiles)).save(p)

    def screenshot(self, path: Path):
        """Save an image of this window only (PrintWindow on Windows, so other windows
        on top of it do not end up in the picture)."""
        self.update_idletasks()
        self.update()
        path.parent.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            window_image(int(self.wm_frame(), 16)).save(path)
        else:
            x, y = self.winfo_rootx(), self.winfo_rooty()
            ImageGrab.grab(bbox=(x, y, x + self.winfo_width(), y + self.winfo_height())).save(path)


def window_image(hwnd: int) -> Image.Image:
    """Render a window into a bitmap with user32.PrintWindow and return it as a PIL image."""
    from ctypes import wintypes
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    hdc = user32.GetWindowDC(hwnd)
    mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)          # 2 = PW_RENDERFULLCONTENT

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                    ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                    ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                    ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                    ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]

    bi = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, hdc)
    return Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image", nargs="?")
    ap.add_argument("--step", default="7 segments", help="preprocessing step shown on the right")
    ap.add_argument("--screenshot", help="recognise, save a window screenshot and exit")
    args = ap.parse_args()

    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    app = App(Path(args.image) if args.image else None)
    app.step.set(args.step)
    app.show_step()
    if args.screenshot:
        app.after(900, lambda: (app.screenshot(Path(args.screenshot)), app.destroy()))
    app.mainloop()


if __name__ == "__main__":
    main()
