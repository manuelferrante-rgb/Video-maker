#!/usr/bin/env python3
"""Copertina del reel "Vincenzo: 16 anni, 160 kg di stacco": fotogramma della chiusura dello stacco da 160 in gara
(IMG_5763 a 27,9 s, viso visibile, bilanciere con i dischi in vista), leggermente ingrandito; titolo su 2 righe
(riquadro nero + arancio, Inter Black Italic) sulle gambe, sotto i dischi. Salva anche l'anteprima 3:4 della griglia."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/video-maker", 1080, 1920
SRC, T = f"{R}/src_vincenzo/IMG_5763.MOV", 28.9   # chiusura piena: spalle dietro il bilanciere, io che urlo
D = f"{R}/out/cover_vincenzo"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T), "-i", SRC, "-frames:v", "1", f"{D}/frame.png"], check=True)


def label(im, txt, cx, y, size, box=(0, 0, 0), fg=(255, 255, 255)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    pw, ph = 34, 18
    w, h = r - l + pw * 2, b - t + ph * 2
    d = ImageDraw.Draw(im)
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=box + (255,))
    d.text((cx - w / 2 + pw - l, y + ph - t), txt, font=ft, fill=fg)
    return y + h


src = Image.open(f"{D}/frame.png").convert("RGB")
S = 1.16                                  # testa a ~y 280 (dentro il ritaglio 3:4), dischi finiscono a ~1090
sw, sh = int(src.width * S), int(src.height * S)
big = src.resize((sw, sh), Image.LANCZOS)
cx_sub = int(0.50 * sw)                    # Vincenzo al centro
x0 = 0                                       # Vincenzo al centro e disco sinistro intero
im = big.crop((x0, 0, x0 + W, H))
# fondo scurito sotto il titolo e leggermente sopra, viso pieno
a = np.asarray(im).astype(np.float32)
yy = np.linspace(0, 1, H)[:, None, None]
a *= 1 - 0.55 * np.clip((yy - 0.55) / 0.3, 0, 1)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# riquadro "zoom" su di me dietro che lo incito: ritaglio del fotogramma originale, ingrandito, in alto a sinistra,
# con il bordo arancio e un riquadro uguale (sottile) intorno a me nella scena, cosi' si capisce lo zoom
MX, MY, MS = 715, 350, 185                       # ritaglio stretto su faccia e braccia (zoom ~2x)
z = src.crop((MX, MY, MX + MS, MY + int(MS * 1.15))).resize((350, 402), Image.LANCZOS)
z = z.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
mask = Image.new("L", z.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, z.width - 1, z.height - 1], 26, fill=255)
ZX, ZY = 32, 300
d = ImageDraw.Draw(im)
d.rounded_rectangle([ZX - 6, ZY - 6, ZX + z.width + 5, ZY + z.height + 5], 30, fill=ORANGE + (255,))
im.paste(z, (ZX, ZY), mask)
bx0, by0 = int(MX * S) - x0, int(MY * S)
d.rounded_rectangle([bx0, by0, bx0 + int(MS * S), by0 + int(MS * 1.15 * S)], 18, outline=ORANGE + (255,), width=5)

y = 1120
y = label(im, "16 ANNI, 57 KG", W / 2, y, 92)
label(im, "160 KG DI STACCO", W / 2, y + 6, 92, box=ORANGE)
im = im.convert("RGB")
im.save(f"{D}/copertina_vincenzo.jpg", quality=95)
g = im.crop((0, 240, W, 1680))
g.resize((540, 720), Image.LANCZOS).save(f"{D}/anteprima_griglia.jpg", quality=92)
print("ok", x0)
