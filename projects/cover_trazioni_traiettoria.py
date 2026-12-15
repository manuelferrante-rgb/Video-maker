#!/usr/bin/env python3
"""Copertina reel trazioni "Ti allontani dalla sbarra" (14/12). Meta' alta: Arianna in cima alla trazione con la C
arancio gia' disegnata (fotogramma 110 del montato, sopra i sottotitoli). Meta' bassa: pannello scuro con titolo
nero/arancio (V4 15/12: niente schema, foto piu' grandi con TI ALLONTANI / RIMANI VICINO). Testi entro y 1550; anteprima 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_trazioni_traiettoria"
REEL = "/root/.claude/uploads/fc334cfc-ccc5-55d3-bf36-4f8a698c84fd/b488678b-trazioni_traiettoria.mp4"
ORANGE, DARK = (232, 102, 44), (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
SPLIT = 1330                                  # V4 (15/12): foto piu' grandi, niente schema sotto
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




def tag(txt, cx, y, bg):
    ft = ImageFont.truetype(FB, 40)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 40, b - t + 24
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=bg + (255,))
    d.text((cx - w / 2 + 20 - l, y + 12 - t), txt, font=ft, fill=(255, 255, 255))


tag("TI ALLONTANI", W / 4, 1150, (0, 0, 0))                     # come nelle storie
tag("RIMANI VICINO", 3 * W / 4, 1150, ORANGE)
y = box("L'ERRORE CHE NON TI FA", 1300, 62, (0, 0, 0))
box("MIGLIORARE NELLE TRAZIONI", y, 62, ORANGE)

out = im.convert("RGB")
out.save(f"{D}/cover_trazioni_traiettoria.jpg", quality=95)
prev = out.copy()
pd = ImageDraw.Draw(prev)
for yl in (240, 1680):
    pd.line([(0, yl), (W, yl)], fill=(0, 255, 0), width=4)
pd.line([(0, 1550), (W, 1550)], fill=(255, 255, 0), width=3)
prev.save(f"{D}/preview_lines.jpg", quality=85)
out.crop((0, 240, W, 1680)).save(f"{D}/preview_3x4.jpg", quality=90)
