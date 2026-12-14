#!/usr/bin/env python3
"""Copertina reel panca "Spingi come se fosse una leg extension" (14/12). Foto: panca di Manuel (IMG_9430, 3,85 s,
verticale) con piedi, gambe, arco e bilanciere; freccia arancio dai piedi verso la testa "IN AVANTI" e freccia dal petto
verso il mento. Titolo nero/arancio in basso entro y 1550. Anteprima del ritaglio 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_panca_legdrive"
ORANGE, DARK = (232, 102, 44), (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
# finestra del sorgente: dal disco in alto (y 520) alle scarpe (y 1660), rimpicciolita del 5% e messa tra y 290 e 1370
# cosi' tutto entra nel ritaglio 3:4 e nel 4:5 del feed (y 285-1635); i 28 px ai lati sono la stessa foto sfocata.
SY0, SY1, TOP = 520, 1660, 290
SC = (1370 - TOP) / (SY1 - SY0)
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3.85", "-i", f"{R}/src_broll14/IMG_9430.MOV", "-frames:v", "1",
                f"{D}/raw.png"], check=True)
raw = Image.open(f"{D}/raw.png").convert("RGB").crop((0, SY0, W, SY1))
pw, ph = round(W * SC), round((SY1 - SY0) * SC)
XO = (W - pw) // 2
im = Image.new("RGBA", (W, H), DARK + (255,))
bg = raw.resize((W, ph)).filter(ImageFilter.GaussianBlur(25))
im.paste(bg, (0, TOP))
im.paste(raw.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2)), (XO, TOP))
a = np.asarray(im.convert("RGB")).astype(np.float32)
yy = np.arange(H)[:, None, None]
k = np.clip((yy - 1290) / 90, 0, 1) + np.clip((TOP + 60 - yy) / 120, 0, 1)
a = a * (1 - np.clip(k, 0, 1)) + np.array(DARK) * np.clip(k, 0, 1)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
d = ImageDraw.Draw(im)
P = lambda x, y: (XO + x * SC, TOP + (y - SY0) * SC)   # coordinate del sorgente -> copertina


def arrow(p0, p1, w=16, head=46):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    v = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-v[1], v[0]])
    base = p1 - v * head
    for col, extra in (((255, 255, 255, 255), 6), (ORANGE + (255,), 0)):
        d.line([tuple(p0), tuple(base)], fill=col, width=w + extra)
        tri = [tuple(p1 + v * extra * 0.8), tuple(base + n * (head * 0.62 + extra)), tuple(base - n * (head * 0.62 + extra))]
        d.polygon(tri, fill=col)


def label(txt, x, y, size=38, bg=ORANGE):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    d.rectangle([x, y, x + r - l + 32, y + b - t + 20], fill=bg + (255,))
    d.text((x + 16 - l, y + 10 - t), txt, font=ft, fill=(255, 255, 255))


arrow(P(150, 1470), P(470, 1170))        # dai piedi verso la testa, lungo la panca
label("IN AVANTI", *P(70, 1500))
arrow(P(640, 900), P(760, 760), w=12, head=38)   # petto verso il mento
label("PETTO VERSO IL MENTO", *P(200, 800), size=32, bg=(0, 0, 0))


def box(txt, y, size, bg):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 64, b - t + 34
    x0 = (W - w) / 2
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + 32 - l, y + 17 - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


y = box("USA I PIEDI COSÌ", 1380, 58, (0, 0, 0))
box("E LA PANCA MIGLIORA", y, 58, ORANGE)

out = im.convert("RGB")
out.save(f"{D}/cover_panca_legdrive.jpg", quality=95)
prev = out.copy()
pd = ImageDraw.Draw(prev)
for yl in (240, 1680):
    pd.line([(0, yl), (W, yl)], fill=(0, 255, 0), width=4)
pd.line([(0, 1550), (W, 1550)], fill=(255, 255, 0), width=3)
prev.save(f"{D}/preview_lines.jpg", quality=85)
out.crop((0, 240, W, 1680)).save(f"{D}/preview_3x4.jpg", quality=90)
