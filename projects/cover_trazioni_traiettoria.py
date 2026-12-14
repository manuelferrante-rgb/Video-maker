#!/usr/bin/env python3
"""Copertina reel trazioni "Ti allontani dalla sbarra" (14/12). Meta' alta: Arianna in cima alla trazione con la C
arancio gia' disegnata (fotogramma 110 del montato, sopra i sottotitoli). Meta' bassa: pannello scuro con titolo
nero/arancio e schema sbarra + C arancio "PIU' STRADA" contro linea bianca dritta. Testi entro y 1550; anteprima 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_trazioni_traiettoria"
REEL = "/root/.claude/uploads/fc334cfc-ccc5-55d3-bf36-4f8a698c84fd/b488678b-trazioni_traiettoria.mp4"
ORANGE, DARK = (232, 102, 44), (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
SPLIT = 1150
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", REEL, "-vf", "select=eq(n\\,110)", "-vsync", "0",
                "-frames:v", "1", f"{D}/f110.png"], check=True)

src = Image.open(f"{D}/f110.png").convert("RGB")
SHIFT = 170                                   # foto piu' in basso: la C resta dentro il ritaglio 3:4 (y >= 240)
top = src.crop((0, 0, W, SPLIT - SHIFT))
a = np.asarray(top).astype(np.float32)
hh = SPLIT - SHIFT
yy = np.linspace(0, 1, hh)[:, None, None]
k = np.clip((yy - 0.72) / 0.28, 0, 1) + np.clip((0.12 - yy) / 0.12, 0, 1) * 0.85
a = a * (1 - k) + np.array(DARK) * k
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, SHIFT))
d = ImageDraw.Draw(im)


def box(txt, y, size, bg):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 64, b - t + 34
    x0 = (W - w) / 2
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + 32 - l, y + 17 - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


y = box("L'ERRORE CHE NON TI FA", 1060, 64, (0, 0, 0))
box("MIGLIORARE NELLE TRAZIONI", y, 64, ORANGE)

# schema: sbarra, C arancio (piu' strada) e linea dritta bianca
BY, BOT = 1330, 1530
d.line([(560, BY), (900, BY)], fill=(255, 255, 255), width=8)
XV = 820
d.line([(XV, BOT), (XV, BY + 14)], fill=(255, 255, 255), width=7)
d.ellipse([XV - 12, BY + 2, XV + 12, BY + 26], fill=(255, 255, 255))
pts = []
for i in range(41):
    u = i / 40
    x = XV - 210 * np.sin(np.pi * u) ** 0.9
    pts.append((x, BOT - (BOT - BY - 14) * u))
d.line(pts, fill=ORANGE, width=8, joint="curve")
d.ellipse([XV - 14, BOT - 14, XV + 14, BOT + 14], fill=ORANGE)
ft = ImageFont.truetype(FB, 40)
txt = "PIU' STRADA".replace("U'", "Ù")
l, t, r, b = ft.getbbox(txt)
x0, y0 = 160, 1405
d.rectangle([x0, y0, x0 + r - l + 36, y0 + b - t + 22], fill=ORANGE + (255,))
d.text((x0 + 18 - l, y0 + 11 - t), txt, font=ft, fill=(255, 255, 255))

out = im.convert("RGB")
out.save(f"{D}/cover_trazioni_traiettoria.jpg", quality=95)
prev = out.copy()
pd = ImageDraw.Draw(prev)
for yl in (240, 1680):
    pd.line([(0, yl), (W, yl)], fill=(0, 255, 0), width=4)
pd.line([(0, 1550), (W, 1550)], fill=(255, 255, 0), width=3)
prev.save(f"{D}/preview_lines.jpg", quality=85)
out.crop((0, 240, W, 1680)).save(f"{D}/preview_3x4.jpg", quality=90)
