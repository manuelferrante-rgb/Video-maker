#!/usr/bin/env python3
"""Copertina reel trazioni "Ti allontani dalla sbarra" (14/12). Meta' alta: Arianna in cima alla trazione con la C
arancio gia' disegnata (fotogramma 110 del montato, sopra i sottotitoli). Meta' bassa: pannello scuro con titolo
nero/arancio e schema sbarra + C arancio "PIU' STRADA" contro linea bianca dritta. Testi entro y 1550; anteprima 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_trazioni_traiettoria"
REEL = "/root/.claude/uploads/fc334cfc-ccc5-55d3-bf36-4f8a698c84fd/b488678b-trazioni_traiettoria.mp4"
ORANGE, DARK = (232, 102, 44), (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
SPLIT = 1150
# Paragone dai file ORIGINALI (Manuel 14/12): sinistra Arianna mentre si avvicina alla sbarra (a2429, 0,867 s, il piu'
# nitido della salita), destra Matteo nel fermo alla fronte (m5074, 4,2 s). Nessuna linea disegnata sopra.
SHIFT = 170                                   # foto piu' in basso: resta dentro il ritaglio 3:4 (y >= 240)
PH = SPLIT - SHIFT                            # altezza dei due riquadri
PANELS = [(f"{R}/src_broll14/a2429.MOV", 0.867, (300, 0, 760), 170),   # (clip, s, (centro x, y0, y1), margine scuro sopra)
          (f"{R}/src_broll14/m5074.MOV", 4.2, (380, 0, 760), 120)]
im = Image.new("RGBA", (W, H), DARK + (255,))
for i, (clip, t, (cx, y0, y1), pad) in enumerate(PANELS):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", clip, "-frames:v", "1", f"{D}/p{i}.png"],
                   check=True)
    raw = Image.open(f"{D}/p{i}.png").convert("RGB")
    src = Image.new("RGB", (raw.width, raw.height + pad))
    mirror = raw.crop((0, 0, raw.width, pad)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(14))
    src.paste(mirror, (0, 0))
    src.paste(raw, (0, pad))                  # margine sopra (colore del soffitto): le teste scendono nel ritaglio 3:4
    h = y1 - y0
    w = h * (W / 2) / PH
    x0 = min(max(cx - w / 2, 0), src.width - w)
    pan = src.crop((int(x0), y0, int(x0 + w), y1)).resize((W // 2, PH), Image.LANCZOS)
    pan = pan.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a_ = np.asarray(pan).astype(np.float32)
    yy = np.linspace(0, 1, PH)[:, None, None]
    k = np.clip((yy - 0.75) / 0.25, 0, 1) + np.clip((0.3 - yy) / 0.3, 0, 1) ** 0.8
    a_ = a_ * (1 - k) + np.array(DARK) * k
    im.paste(Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8)), (i * W // 2, SHIFT))
d = ImageDraw.Draw(im)
d.rectangle([W // 2 - 4, SHIFT, W // 2 + 4, SPLIT], fill=DARK + (255,))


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
