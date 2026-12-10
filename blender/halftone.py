"""Turn grayscale renders into blue halftone duotone images (Hermes-like print look)."""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "render")
OUT = os.path.join(HERE, "..", "public", "img", "work")
BLUE = (0, 0, 242)
PAPER = (210, 214, 255)
CELL = 5


def halftone(path, out):
    im = Image.open(path).convert("L")
    im = ImageOps.autocontrast(im, cutoff=1).filter(ImageFilter.UnsharpMask(2, 120))
    w, h = im.size
    small = im.resize((w // CELL, h // CELL), Image.BILINEAR)
    canvas = Image.new("RGB", (w * 2, h * 2), BLUE)
    d = ImageDraw.Draw(canvas)
    for y in range(small.height):
        for x in range(small.width):
            v = small.getpixel((x, y)) / 255
            r = (v ** 1.5) * CELL * 0.8
            if r < 0.35:
                continue
            cx, cy = (x * CELL + CELL / 2) * 2, (y * CELL + CELL / 2) * 2
            # offset every other row like a print screen
            if y % 2:
                cx += CELL
            d.ellipse((cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2), fill=PAPER)
    canvas = canvas.resize((w, h), Image.LANCZOS)
    canvas.save(out, quality=82)


os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(SRC)):
    if f.endswith(".png"):
        halftone(os.path.join(SRC, f), os.path.join(OUT, f.replace(".png", ".webp")))
        print("halftoned", f)
