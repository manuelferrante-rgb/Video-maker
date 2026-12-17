#!/usr/bin/env python3
"""Copertina reel SQUAT "230 kg e mi sbilancio in avanti come Michael Jackson" (17/12/2026), titoli entro y 1550.
Lo stesso split del gancio: SAGOMA disegnata con cappello (niente immagini vere di MJ) | Manuel nello squat di lato
(IMG_7646 3,9 s) con la linea arancio inclinata su tutti e due; tutto alzato di 380 px, "230 KG" in alto sulla sagoma,
titolo nero/arancio sotto i piedi. Anteprima del ritaglio 3:4 della griglia."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
from PIL import Image, ImageDraw, ImageFont
import tl_kit as k
import squat_jackson as q

W, H = 1080, 1920
D = "/home/user/Video-maker/out/squat_jackson"
DARK = (18, 20, 24)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
UP = 380


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(30, 16)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    assert w <= 1000, (txt, w)
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


mj_bg, mj_foot, mj_top = q.mj_silhouette()
c = k.Clip(q.LATO, 3.9, 1)
fr = c.read().copy()
c.close()
full = Image.new("RGBA", (W, H), DARK + (255,))
full.paste(mj_bg, (0, 0))
x0 = 300
full.paste(fr.crop((x0, 0, x0 + 540, 1920)), (540, 0))
q.pen_line(full, mj_foot, mj_top, 1, k.ORANGE, 10, glow=False)
q.pen_line(full, (q.LATO_FOOT[0] - x0 + 540, q.LATO_FOOT[1]), (q.LATO_BAR[0] - x0 + 540, q.LATO_BAR[1] - 120), 1,
           k.ORANGE, 10, glow=False)
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(full.crop((0, UP, W, H)), (0, 0))
ImageDraw.Draw(im).rectangle([537, 0, 542, H - UP], fill=k.ORANGE)
# sotto i piedi: fondo scuro
ImageDraw.Draw(im).rectangle([0, 1395, W, H], fill=DARK + (255,))
box(im, "230 KG", 270, 250, 92, k.ORANGE, pad=(30, 18))
y = box(im, "MI SBILANCIO IN AVANTI", W / 2, 1400, 66, (0, 0, 0))
box(im, "COME MICHAEL JACKSON", W / 2, y, 66, k.ORANGE)
im = im.convert("RGB")
im.save(f"{D}/copertina_squat_jackson.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_squat_jackson_griglia.jpg", quality=92)
print("ok", y)
