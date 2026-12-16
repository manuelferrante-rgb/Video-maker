#!/usr/bin/env python3
"""Copertina reel ADDOME (16/12), uguale per V1 e V2: foto dell'addome (Live salvata come video, 1440x1920) ritagliata
dalla testa alla vita, titolo nero/arancio sotto la vita entro y 1550. Anteprima del ritaglio 3:4."""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_addome"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", f"{R}/src_addome/live.mov", "-frames:v", "1",
                f"{D}/raw.png"], check=True)
src = Image.open(f"{D}/raw.png").convert("RGB")                     # 1440x1920
X0, Y0, CW = 510, 707, 560                                           # zoom: addome al centro, titolo sulla vita
im = src.crop((X0, Y0, X0 + CW, Y0 + int(CW * H / W))).resize((W, H), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)).convert("RGBA")
d = ImageDraw.Draw(im)


def box(txt, y, size, bg):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 64, b - t + 34
    x0 = (W - w) / 2
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + 32 - l, y + 17 - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


y = box("NON SOLO ESTETICA", 1330, 72, (0, 0, 0))
box("LA MIA ROUTINE ADDOME", y, 64, ORANGE)
out = im.convert("RGB")
out.save(f"{D}/cover_addome.jpg", quality=95)
out.crop((0, 240, W, 1680)).save(f"{D}/preview_3x4.jpg", quality=90)
