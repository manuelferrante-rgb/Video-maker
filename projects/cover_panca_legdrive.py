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
Y0, PH = 340, 1340                              # parte del sorgente usata e altezza della foto in copertina
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3.85", "-i", f"{R}/src_broll14/IMG_9430.MOV", "-frames:v", "1",
                f"{D}/raw.png"], check=True)
src = Image.open(f"{D}/raw.png").convert("RGB").crop((0, Y0, W, Y0 + PH))
src = src.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
a = np.asarray(src).astype(np.float32)
yy = np.linspace(0, 1, PH)[:, None, None]
k = np.clip((yy - 0.92) / 0.08, 0, 1)
a = a * (1 - k) + np.array(DARK) * k
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
d = ImageDraw.Draw(im)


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


# coordinate del sorgente (1080x1920) - Y0
arrow((150, 1470 - Y0), (470, 1170 - Y0))        # dai piedi verso la testa, lungo la panca
label("IN AVANTI", 70, 1520 - Y0 + 0)
arrow((640, 900 - Y0), (760, 760 - Y0), w=12, head=38)   # petto verso il mento
label("PETTO VERSO IL MENTO", 200, 800 - Y0, size=32, bg=(0, 0, 0))


def box(txt, y, size, bg):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 64, b - t + 34
    x0 = (W - w) / 2
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + 32 - l, y + 17 - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


y = box("USA I PIEDI COSÌ", 1370, 70, (0, 0, 0))
box("E LA PANCA MIGLIORA", y, 70, ORANGE)

out = im.convert("RGB")
out.save(f"{D}/cover_panca_legdrive.jpg", quality=95)
prev = out.copy()
pd = ImageDraw.Draw(prev)
for yl in (240, 1680):
    pd.line([(0, yl), (W, yl)], fill=(0, 255, 0), width=4)
pd.line([(0, 1550), (W, 1550)], fill=(255, 255, 0), width=3)
prev.save(f"{D}/preview_lines.jpg", quality=85)
out.crop((0, 240, W, 1680)).save(f"{D}/preview_3x4.jpg", quality=90)
