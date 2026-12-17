#!/usr/bin/env python3
"""Copertina reel ELIA "180 kg di stacco: ecco perche' non sono saliti" (17/12/2026), stile 10/12 (meta' foto + meta'
grafico, titoli entro y 1550 perche' in griglia il numero delle views copre il fondo).
Sopra: il setup del 180 nullo (IMG_6528 14,6 s) con le stesse linee del reel (tibia bianca, bilanciere arancio,
distanza); sotto, su fondo scuro, il titolo nero/arancio e l'omino con il baricentro davanti al piede (si vede il
problema, non la soluzione). Anteprima del ritaglio 3:4 della griglia."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tl_kit as k
import elia_stacco as e

W, H = 1080, 1920
D = "/home/user/Video-maker/out/elia_stacco"
DARK = (18, 20, 24)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(34, 18)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    assert w <= 1000, (txt, w)
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


fr = e.TOP.still(e.G28, e.FRZ_SS).convert("RGBA")
X0, Y0, X1, Y1 = 150, 900, 810, 1640            # dalla testa al pavimento, tibia e bilanciere ben visibili
sc = W / (X1 - X0)
e.pen_line(fr, e.SHIN[0], e.SHIN[1], 1, e.WH, 6, glow=False)
e.pen_line(fr, e.BARV[0], e.BARV[1], 1, k.ORANGE, 6, glow=False, dash=14)
e.gap_arrow(fr, (323, 1440), (458, 1440), 1, width=5, head=15)
photo = fr.crop((X0, Y0, X1, Y1)).resize((W, round((Y1 - Y0) * sc)), Image.LANCZOS)
split = photo.height
a = np.asarray(photo.convert("RGB")).astype(np.float32)
yy = np.linspace(0, 1, split)[:, None, None]
m = np.clip((yy - 0.86) / 0.13, 0, 1)
a = a * (1 - m) + np.array(DARK) * m
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
y = box(im, "180 KG DI STACCO", W / 2, 1110, 92, (0, 0, 0))
box(im, "PERCHÉ NON SONO SALITI?", W / 2, y, 64, k.ORANGE)
e.draw_fig(im, (540, 1545), 0.42, e.POSES["bad"], com=95)   # omino: spalle avanti, baricentro davanti al piede
im = im.convert("RGB")
im.save(f"{D}/copertina_elia_stacco.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_elia_stacco_griglia.jpg", quality=92)
print("ok")
