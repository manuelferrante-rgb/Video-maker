#!/usr/bin/env python3
"""Copertina del reel "Infortunio": IMG_7840 a 9,0 s (seduto a terra, mano sulla testa, bilanciere carico nel rack
sopra), titolo nero + arancio (Inter Black Italic) nella fascia y ~1060-1300 con 💔 (Noto Color Emoji).
Salva anche l'anteprima del ritaglio 3:4 della griglia."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_infortunio"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "9.0", "-i", f"{R}/src_infortunio/IMG_7840.MOV", "-frames:v", "1",
                "-vf", f"scale={W}:{H}:flags=lanczos", f"{D}/frame.png"], check=True)


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(34, 18)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    d = ImageDraw.Draw(im)
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=bg + (255,))
    d.text((cx - w / 2 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h, cx + w / 2


def emoji(im, ch, x, y, size):
    ft = ImageFont.truetype(EMOJI, 109)                      # la Color Emoji esiste solo a 109 px
    tile = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((6, 6), ch, font=ft, embedded_color=True)
    tile = tile.crop(tile.getbbox()).resize((size, size), Image.LANCZOS)
    im.alpha_composite(tile, (int(x), int(y)))


im = Image.open(f"{D}/frame.png").convert("RGB")
a = np.asarray(im).astype(np.float32)
yy = np.linspace(0, 1, H)[:, None, None]
a *= 1 - 0.45 * np.clip((yy - 0.62) / 0.22, 0, 1)          # piu' scuro sotto, dove va il titolo
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

Y = 1330                                                   # sotto la barba, dentro il ritaglio 3:4
y, right = box(im, "180 KG", W / 2 - 50, Y, 104, (0, 0, 0))
box(im, "LA SCHIENA SI BLOCCA", W / 2, y + 4, 76, ORANGE)
emoji(im, "💔", right + 16, Y + 14, 100)
im = im.convert("RGB")
im.save(f"{D}/copertina_infortunio.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/anteprima_griglia.jpg", quality=92)
print("ok")
