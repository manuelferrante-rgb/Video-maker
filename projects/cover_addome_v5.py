#!/usr/bin/env python3
"""Copertine ADDOME V5 (24/12), con Manuel a torso nudo (selfie del reel, 2,5 s) + squat 200 pulito (IMG_6947 15 s).
A sopra/sotto, B torso a tutto schermo + riquadro squat, C stile standard (squat sullo sfondo + torso scontornato).
Diverse dalla copertina C gia' uscita (affiancate). Testi entro y 1550, anteprima 3:4."""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, W, H = "/home/user/Video-maker", 1080, 1920
sys.path.insert(0, R)
from make_reel import Matter
D = f"{R}/out/addome_v5"
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
ANTON = f"{R}/models/Anton-Regular.ttf"
ORANGE, DARK, WHITE = (232, 102, 44), (12, 12, 14), (255, 255, 255)
TORSO = Image.open(f"{D}/torso.png").convert("RGB")          # sottotitolo bruciato a y ~1440: si usa sopra 1360
SQ = Image.open(f"{D}/f.png").convert("RGB")                  # squat 200 in buca, pulito
SQ = SQ.resize((W, int(SQ.height * W / SQ.width)))


def crop(img, w, h, cx, cy, z):
    cw, ch = w / z, h / z
    x0 = min(max(cx - cw / 2, 0), img.width - cw); y0 = min(max(cy - ch / 2, 0), img.height - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)


def title(im, a, b, y, size=84):
    d = ImageDraw.Draw(im)
    for t, bg in ((a, DARK), (b, ORANGE)):
        f = ImageFont.truetype(FB, size); l, tp, r, bt = f.getbbox(t); w = r - l + 60
        d.rectangle([W / 2 - w / 2, y, W / 2 + w / 2, y + bt - tp + 36], fill=bg)
        d.text((W / 2 - w / 2 + 30 - l, y + 18 - tp), t, font=f, fill=WHITE); y += bt - tp + 36


def grad(im, y0, y1, up=False):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(y0, y1):
        k = (y - y0) / (y1 - y0); k = 1 - k if up else k
        od.line([(0, y), (W, y)], fill=DARK + (int(240 * k),))
    return Image.alpha_composite(im.convert("RGBA"), ov)


def save(im, name):
    im = im.convert("RGB"); im.save(f"{D}/{name}.png")
    im.crop((0, 240, W, 1680)).resize((540, 720)).save(f"{D}/{name}_griglia.png")


# A sopra/sotto: torso sopra, squat sotto, titolo sulla giunta
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(crop(TORSO, W, 1000, 540, 760, 1.0), (0, 0))
im.paste(crop(SQ, W, 920, 600, 1010, 1.45), (0, 1000))
d = ImageDraw.Draw(im); d.rectangle([0, 996, W, 1004], fill=ORANGE)
title(im, "LA ROUTINE ADDOME", "PER REGGERE 200 KG", 900)
save(im, "copA_sopra_sotto")

# B torso a tutto schermo + riquadro squat "200 KG"
im = grad(crop(TORSO, W, H, 540, 900, 1.12), 1300, 1480)
card = crop(SQ, 380, 500, 600, 950, 1.5)
c = Image.new("RGBA", (396, 516), WHITE + (255,)); c.paste(card, (8, 8))
im.alpha_composite(c, (W - 396 - 50, 560))
d = ImageDraw.Draw(im)
f = ImageFont.truetype(FB, 54); d.rectangle([W - 446, 1076, W - 50, 1150], fill=ORANGE)
d.text((W - 248, 1113), "200 KG", font=f, fill=WHITE, anchor="mm")
ImageDraw.Draw(im).rectangle([0, 1480, W, H], fill=DARK)
title(im, "NON SOLO ESTETICA", "LA ROUTINE CHE USO", 1320)
save(im, "copB_torso_riquadro")


# D affiancate (richiesta di Manuel): squat a sinistra, torso nudo a destra. Diversa dalla C: altro fotogramma dello
# squat (in buca, pulito), altro taglio del torso, titoli nuovi.
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(crop(SQ, 540, H, 620, 900, 1.05), (0, 0))
im.paste(crop(TORSO, 540, H, 560, 760, 1.0), (540, 0))
im = grad(im, 1250, 1560)
d = ImageDraw.Draw(im); d.rectangle([536, 0, 544, 1250], fill=ORANGE)
f = ImageFont.truetype(FB, 50)
for x, t, bg in ((270, "200 KG", ORANGE), (810, "L'ADDOME", DARK)):
    l, tp, r, b = f.getbbox(t); w = r - l + 40
    d.rectangle([x - w / 2, 330, x + w / 2, 330 + b - tp + 28], fill=bg); d.text((x - w / 2 + 20 - l, 344 - tp), t, font=f, fill=WHITE)
ImageDraw.Draw(im).rectangle([540, 1400, W, H], fill=DARK)
title(im, "LA ROUTINE ADDOME", "PER REGGERE 200 KG", 1300)
save(im, "copD_affiancate")
