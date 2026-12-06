#!/usr/bin/env python3
"""Foto profilo Instagram (3 opzioni) dal parlato 4K IMG_9584 (Drive parlati), SENZA scontorno: i ricci sul muro
chiaro non si scontornano puliti (aloni/buchi), il muro uniforme fa gia' da sfondo da ritratto.
A = sguardo deciso (155,0 s), colore naturale; B = sorriso aperto (5,17 s), colore naturale;
C = sguardo deciso in bianco e nero contrastato. Esce 1080x1080 + anteprima nel cerchio come su IG."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

R = "/home/user/Video-maker"
D = f"{R}/out/profilo"
SRC = f"{R}/src_vincenzo/IMG_9584.MOV"
subprocess.run(["mkdir", "-p", D])


def frame(t):
    out = f"{D}/raw_{t}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", SRC, "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGB")          # 2160x3840


def crop_face(im, eyes, side):
    """quadrato di lato `side` (px 4K) con gli occhi al 40% dell'altezza e al centro in orizzontale"""
    ex, ey = eyes
    x0 = int(min(max(ex - side / 2, 0), im.width - side))
    y0 = int(ey - 0.40 * side)
    return im.crop((x0, y0, x0 + side, y0 + side)).resize((1080, 1080), Image.LANCZOS)


def grade(im, bw=False):
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=3))
    if bw:
        im = ImageOps.grayscale(im)
        im = ImageOps.autocontrast(im, cutoff=0.5)
        im = ImageEnhance.Contrast(im).enhance(1.15).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:1080, 0:1080] / 1080
    v = 1 - 0.22 * np.clip((np.sqrt((xx - 0.5) ** 2 + (yy - 0.42) ** 2) - 0.35) / 0.4, 0, 1)   # vignetta leggera
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))


def save(im, name):
    im.save(f"{D}/profilo_{name}.jpg", quality=95)
    small = im.resize((330, 330), Image.LANCZOS)
    m = Image.new("L", (330, 330), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 329, 329], fill=255)
    c = Image.new("RGB", (330, 330), (255, 255, 255))
    c.paste(small, (0, 0), m)
    c.save(f"{D}/cerchio_{name}.png")


# occhi in coordinate 4K (2160x3840) = misure sul 1440x2560 x 1,5
fa, fb = frame(155.0), frame(5.17)
save(grade(crop_face(fa, (972, 1575), 2000)), "A_deciso")
save(grade(crop_face(fb, (488, 1418), 1450)), "B_sorriso")
save(grade(crop_face(fa, (972, 1575), 2000), bw=True), "C_bn")
print("ok")
