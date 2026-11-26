#!/usr/bin/env python3
"""Turn a photo into the 1-bit dithered portrait used on the home page.

    pip install rembg pillow numpy opencv-python-headless
    python scripts/make-portrait.py photo.jpg            # writes public/portrait.png

Writes two transparency masks (opaque pixels are dots, everything else is clear):
  portrait.png       dots where the photo is dark   (light mode: dark dots on light)
  portrait-dark.png  dots where the photo is light  (dark mode: light dots on dark)
The page paints whichever matches the theme with the current text colour, so the face
reads like a photo (not a negative) in both modes.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("photo")
ap.add_argument("-o", "--out", default="public/portrait.png")
ap.add_argument("--width", type=int, default=120, help="dot columns (= CSS px wide on screen)")
ap.add_argument("--height-ratio", type=float, default=0.9, help="crop height as a fraction of width (head and shoulders)")
ap.add_argument("--contrast", type=float, default=1.15)
ap.add_argument("--max-density", type=float, default=0.85, help="darkest tone as a fraction of solid dots; lower = airier")
ap.add_argument("--gamma", type=float, default=0.9, help="<1 lightens midtones (fewer dots)")
ap.add_argument("--scale", type=int, default=2, help="pixels per dot, for sharp retina rendering")
args = ap.parse_args()

src = Image.open(args.photo).convert("RGB")

# 1. Cut the person out of the background.
from rembg import new_session, remove
cut = remove(src, session=new_session("u2net_human_seg"))
alpha = np.asarray(cut.getchannel("A"))
ys, xs = np.nonzero(alpha > 128)
if len(xs) == 0:
    raise SystemExit("No person found in the photo.")

# 2. Crop to the subject, keeping head and shoulders.
x0, x1, y0 = xs.min(), xs.max(), ys.min()
w = x1 - x0
h = int(w * args.height_ratio)
box = (x0, y0, x1, min(y0 + h, src.height))
gray = np.asarray(src.crop(box).convert("L"), dtype=np.float32)
mask = alpha[box[1]:box[3], box[0]:box[2]].astype(np.float32) / 255

# 3. Resize to the dot grid and even out the lighting.
W = args.width
H = round(gray.shape[0] * W / gray.shape[1])
gray = cv2.resize(gray, (W, H), interpolation=cv2.INTER_AREA)
mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_AREA)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
gray = clahe.apply(gray.clip(0, 255).astype(np.uint8)).astype(np.float32) / 255
gray = ((gray - 0.5) * args.contrast + 0.5).clip(0, 1) ** args.gamma
gray = gray * mask + (1 - mask)  # background counts as white (no dots)

# 4. Atkinson dither: crisp, slightly airy dots.
def atkinson(img):
    g = img.copy()
    ink = np.zeros_like(g, dtype=bool)
    for y in range(H):
        for x in range(W):
            old = g[y, x]
            new = 1.0 if old >= 0.5 else 0.0
            ink[y, x] = new == 0.0
            err = (old - new) / 8
            for dx, dy in ((1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
                if 0 <= x + dx < W and 0 <= y + dy < H:
                    g[y + dy, x + dx] += err
    return ink & (mask > 0.5)

def save(ink, path):
    a = (ink * 255).astype(np.uint8)
    out = Image.merge("LA", (Image.new("L", (W, H), 0), Image.fromarray(a)))
    out = out.resize((W * args.scale, H * args.scale), Image.NEAREST)
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, optimize=True)
    print(f"wrote {path} ({W}x{H} dots)")

# 5. Light-mode mask (dots = shadows) and dark-mode mask (dots = highlights).
out = Path(args.out)
lo = 1 - args.max_density  # map tones into [lo, 1] so nothing goes fully solid
save(atkinson((lo + gray * (1 - lo)) * mask + (1 - mask)), out)
inv = (lo + (1 - gray) * (1 - lo)) * mask + (1 - mask)  # invert the subject, keep the background empty
save(atkinson(inv), out.with_name(out.stem + "-dark" + out.suffix))
