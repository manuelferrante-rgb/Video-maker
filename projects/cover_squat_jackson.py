#!/usr/bin/env python3
"""Copertina reel SQUAT "230 kg e mi sbilancio in avanti come Michael Jackson" (17/12/2026), titoli entro y 1550.
Lo stesso split del gancio: SAGOMA disegnata con cappello (niente immagini vere di MJ) | Manuel nello squat di lato
(nuovo squat IMG_7178 6,7 s, busto a ~45 gradi) con la linea arancio inclinata su tutti e due; alzato di 300 px, "230 KG" sopra la sagoma, abbassato a y 560 (Manuel 18/12),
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


mj_bg, mj_hip, mj_top = q.mj_silhouette()          # sagoma a 45 gradi (come nel reel)
c = k.Clip(q.PIEDE, 6.7, 1)                         # nuovo squat IMG_7178 in buca: busto a ~45 gradi
fr = c.read().copy()
c.close()
HIP, SH = (330, 1390), (600, 1110)
full = Image.new("RGBA", (W, H), DARK + (255,))
full.paste(mj_bg, (0, 0))
x0 = 270
full.paste(fr.crop((x0, 0, x0 + 540, 1920)), (540, 0))
import math
a = math.radians(q.MJ_ANG)
L = 455
q.pen_line(full, (mj_top[0] - L * math.sin(a), mj_top[1] + L * math.cos(a)), mj_top, 1, k.ORANGE, 10, glow=False)
h2 = (HIP[0] - x0 + 540, HIP[1])
L2 = math.dist(HIP, SH) * 1.25
ang2 = math.atan2(SH[0] - HIP[0], HIP[1] - SH[1])
q.pen_line(full, h2, (h2[0] + L2 * math.sin(ang2), h2[1] - L2 * math.cos(ang2)), 1, k.ORANGE, 10, glow=False)
UP = 300
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(full.crop((0, UP, W, H)), (0, 0))
ImageDraw.Draw(im).rectangle([537, 0, 542, H - UP], fill=k.ORANGE)
ImageDraw.Draw(im).rectangle([0, 1395, W, H], fill=DARK + (255,))
box(im, "230 KG", 270, 560, 92, k.ORANGE, pad=(30, 18))
y = box(im, "MI SBILANCIO IN AVANTI", W / 2, 1400, 66, (0, 0, 0))
box(im, "COME MICHAEL JACKSON", W / 2, y, 66, k.ORANGE)
im = im.convert("RGB")
im.save(f"{D}/copertina_squat_jackson.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_squat_jackson_griglia.jpg", quality=92)
print("ok", y)
