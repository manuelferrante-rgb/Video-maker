#!/usr/bin/env python3
"""Copertina "FASTIDIO ALLA SPALLA / NEL DIP?" (dip 4/1): IMG_0218 in buca di lato, cerchio sulla spalla,
allarme come nel reel (rosso ai bordi del ritaglio 3:4 e lampeggiante)."""
import subprocess, sys
import numpy as np
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from dip_spalla import ROSA, OUT, OR, WH, RED
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

Z, C = 1.5, (430, 1010)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "15.85", "-i", ROSA, "-frames:v", "1", "-vf", "scale=1080:1920",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
im = k.zoom(Image.frombytes("RGB", (1080, 1920), raw), Z, C)
# sfondo piu' scuro attorno al corpo, luce sulla spalla
m = Image.new("L", im.size, 0)
ImageDraw.Draw(m).ellipse([60, 560, 1010, 1330], fill=255)
m = m.filter(ImageFilter.GaussianBlur(150))
im = Image.composite(ImageEnhance.Contrast(im).enhance(1.05), ImageEnhance.Brightness(im).enhance(0.42), m).convert("RGBA")
c = k.map_pt((440, 965), Z, C)


def red(m):
    r = Image.new("RGBA", (1080, 1920), RED + (0,))
    r.putalpha(Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8)))
    im.alpha_composite(r)


yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
e = np.minimum(np.minimum(xx, 1080 - xx) / 260, np.minimum(yy + 60, 1980 - yy) / 620)      # bordi visibili anche in griglia
red(np.clip(1 - np.clip(e, 0, 1), 0, 1) ** 1.6 * 0.50)
BXY, BS = (540, 500), 1.25                                       # lampeggiante al centro, sopra la spalla
ang = np.abs(yy - BXY[1]) / (np.abs(xx - BXY[0]) + 1)            # due fasci di luce ai lati
red(np.clip(1 - ang / 0.36, 0, 1) ** 0.7 * np.clip(1 - np.abs(xx - BXY[0]) / 560, 0, 1) * 0.55)
red(np.clip(1 - np.hypot(xx - BXY[0], yy - BXY[1]) / 300, 0, 1) ** 1.5 * 0.5)
red(np.clip(1 - np.hypot(xx - c[0], yy - c[1]) / 260, 0, 1) ** 1.3 * 0.6)


def beacon(d, Q, ss):
    x, y = BXY
    q = lambda a, b: Q(x + a * BS, y + b * BS)
    w = int(6 * BS * ss)
    d.rounded_rectangle([q(-62, -82), q(62, 90)], radius=int(60 * BS * ss), fill=(255, 62, 44, 255), outline=WH + (255,), width=w)
    d.ellipse([q(-26, -36), q(26, 28)], fill=(255, 245, 220, 255))
    d.rounded_rectangle([q(-84, 44), q(84, 92)], radius=int(12 * BS * ss), fill=(22, 22, 24, 255), outline=WH + (255,), width=w)


k.aa(im, (BXY[0] - 150, BXY[1] - 150, BXY[0] + 150, BXY[1] + 160), beacon)
glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([c[0] - 120, c[1] - 120, c[0] + 120, c[1] + 120], outline=OR + (255,), width=34)
im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))


def rings(d, Q, ss):
    for r, a, w, col in ((165, 110, 7, WH), (127, 255, 5, WH), (120, 255, 15, OR)):
        d.ellipse([Q(c[0] - r, c[1] - r), Q(c[0] + r, c[1] + r)], outline=col + (a,), width=w * ss)


lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
k.aa(lay, (c[0] - 180, c[1] - 180, c[0] + 180, c[1] + 180), rings)
im.alpha_composite(lay)
a, b = k.label_img("FASTIDIO ALLA SPALLA", k.BLACK, size=76, padx=30, h=128), k.label_img("NEL DIP?", OR, size=120, padx=40, h=172)
k.put(im, a, 540, 1310)
k.put(im, b, 540, 1310 + 64 + 86)
im = im.convert("RGB")
im.save(f"{OUT}/copertina_dip_spalla.jpg", quality=94)
im.crop((0, 240, 1080, 1680)).save(f"{OUT}/anteprima_griglia.jpg", quality=88)
print(a.width, b.width)
