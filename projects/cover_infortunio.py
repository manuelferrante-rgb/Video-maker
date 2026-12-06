#!/usr/bin/env python3
"""Copertina reel "Infortunio" (06/12/2026): Manuel a terra sotto il bilanciere (IMG_7840 8,0: il fotogramma piu' chiaro,
viso visibile; a 8,5 il viso e' dietro il montante del rack). Titolo "180 KG 💔" (nero) + "UN MESE DOPO" (arancio) sotto
il viso (y ~1420-1620, dentro il ritaglio 3:4 della griglia 240-1680) per non coprire la faccia. Anteprima griglia."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R, W, H = "/home/user/Video-maker", 1080, 1920
SRC = f"{R}/src_infortunio/IMG_7840.MOV"
OUT = f"{R}/out/infortunio"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw)


def shade(im, y0, y1, k=0.6):
    a = np.asarray(im).astype(np.float32)
    g = np.clip((np.arange(H) - y0) / max(y1 - y0, 1), 0, 1)[:, None, None]
    return Image.fromarray(np.clip(a * (1 - k * g), 0, 255).astype(np.uint8))


def label(im, txt, cx, y, size, box, em=None):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    pw, ph = 34, 20
    es = int(size * 1.0) if em else 0
    w, h = r - l + pw * 2 + (es + 18 if em else 0), b - t + ph * 2
    d = ImageDraw.Draw(im)
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=box)
    d.text((cx - w / 2 + pw - l, y + ph - t), txt, font=ft, fill=(255, 255, 255))
    if em:
        e = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(e).text((0, 0), em, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
        e = e.crop(e.getbbox()).resize((es, es), Image.LANCZOS)
        im.paste(e, (int(cx + w / 2 - pw - es), int(y + (h - es) / 2)), e)
    return y + h


im = shade(grab(8.0), 1250, 1700, 0.55)
y = label(im, "180 KG", 540, 1400, 104, (0, 0, 0), em="💔")
label(im, "UN MESE DOPO", 540, y + 10, 96, ORANGE)
im.save(f"{OUT}/copertina.jpg", quality=95)
im.crop((0, 240, 1080, 1680)).resize((540, 720)).save(f"{OUT}/copertina_griglia.jpg", quality=88)
print("ok")
