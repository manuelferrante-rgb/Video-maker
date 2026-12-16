#!/usr/bin/env python3
"""Storie per il reel PANCA "Spingi come se fosse una leg extension" (16/12): S1 sondaggio (dove spingi con i piedi:
GIU' o IN AVANTI) -> REEL -> S2 la soluzione in due foto + motivo per compilare il form + zona sticker link.
Fotogrammi dalla panca di Manuel (src_broll14/IMG_9430, 3,85 s). Stesso schema delle storie trazioni del 15/12."""
import os
import numpy as np
from PIL import Image, ImageDraw

R = "/home/user/Video-maker"
src = open(f"{R}/projects/stories_set2.py").read()
exec(src[:src.index("# ===================== SET A")])
D = f"{R}/out/stories_panca_16dic"
os.makedirs(D, exist_ok=True)
P = f"{D}/p9430.png"


def dots(im, n, tot=3, yd=1600):
    d = ImageDraw.Draw(im)
    ft = f(FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, yd + 33), txt, font=ft, fill=IVORY + (170,))
    for k in range(tot):
        x = W / 2 - (tot - 1) * 17 + k * 34
        r = 8 if k == n else 6
        d.ellipse([x - r, yd - r, x + r, yd + r], fill=(ORANGE if k == n else IVORY) + ((255,) if k == n else (120,)))


def link_zone_low(im, zy, title, side_dy=70, side_x=455):
    d = ImageDraw.Draw(im)
    ft = f(FB, 60)
    d.text(((W - ft.getlength(title)) / 2, zy - 190), title, font=ft, fill=(255, 255, 255))
    chevrons_down(im, W / 2, zy - 100, n=3, size=40)
    zy2 = zy + side_dy
    for side in (-1, 1):
        x = W / 2 + side * side_x
        for k in range(3):
            xx = x - side * k * 30
            d.line([(xx, zy2 - 26), (xx - side * 30, zy2 + 10), (xx, zy2 + 46)],
                   fill=ORANGE + (int(255 * (0.4 + 0.2 * k)),), width=11, joint="curve")


def arrow(d, p0, p1, col, w=16, head=46):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    v = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-v[1], v[0]])
    base = p1 - v * head
    for c, extra in (((255, 255, 255, 255), 6), (col + (255,), 0)):
        d.line([tuple(p0), tuple(base)], fill=c, width=w + extra)
        d.polygon([tuple(p1 + v * extra * 0.8), tuple(base + n * (head * 0.62 + extra)),
                   tuple(base - n * (head * 0.62 + extra))], fill=c)


# foto con le due frecce disegnate sopra (coordinate del fotogramma 1080x1920)
ph = Image.open(P).convert("RGBA")
d = ImageDraw.Draw(ph)
arrow(d, (150, 1470), (470, 1170), ORANGE)                       # in avanti, verso la testa
arrow(d, (230, 1470), (230, 1700), (150, 150, 158))              # giu', verso il pavimento
ph.convert("RGB").save(f"{D}/p9430_frecce.png")
ph2 = Image.open(P).convert("RGBA")                                # per la soluzione: solo la freccia giusta + petto
d2 = ImageDraw.Draw(ph2)
arrow(d2, (150, 1470), (470, 1170), ORANGE)
arrow(d2, (640, 900), (760, 760), ORANGE, w=12, head=38)
ph2.convert("RGB").save(f"{D}/p9430_avanti.png")

# STORIA 1: dove spingi con i piedi? (sondaggio GIU' / IN AVANTI)
im = background(P, crop_y=0.4, dark=0.75, blur=16)
y = label(im, "IN PANCA, CON I PIEDI", 380, 70)
y = label(im, "DOVE SPINGI?", y + 6, 96, box=ORANGE)
cy = y + 34
photo_card(im, f"{D}/p9430_frecce.png", (0, 1060, 1080, 1704), 70, cy, 940, 560)   # dal bacino ai piedi
label(im, "IN AVANTI", cy + 30, 50, box=ORANGE, cx=600)            # vicino alla punta della freccia arancio
label(im, "GIÙ", cy + 430, 50, cx=400)                             # accanto alla freccia grigia
sticker_zone(im, 1290, 1460, "RISPONDI QUI")
dots(im, 0)
save(im, "S1_sondaggio")

# STORIA 2 (dopo il reel): la soluzione + form
im = background(P, crop_y=0.4, dark=0.75, blur=16)
y = label(im, "SPINGI IN AVANTI", 380, 74)
y = label(im, "COME UNA LEG EXTENSION", y + 6, 60, box=ORANGE)
cy = y + 40
photo_card(im, f"{D}/p9430_avanti.png", (0, 1060, 640, 1702), 70, cy, 455, 440)
photo_card(im, f"{D}/p9430_avanti.png", (380, 520, 1080, 1196), 555, cy, 455, 440)
label(im, "PIEDI IN AVANTI", cy + 440 - 34, 36, cx=70 + 455 / 2)
label(im, "PETTO VERSO IL MENTO", cy + 440 - 34, 34, box=ORANGE, cx=555 + 455 / 2)
text_block(im, ["Analizzo la tua panca e ti dico", "come usare bene le gambe."], cy + 440 + 70, 40,
           font=FS, color=IVORY, hl={"ANALIZZO", "GAMBE."})
link_zone_low(im, 1430, "COMPILA IL FORM")
dots(im, 2)
save(im, "S2_soluzione_link")
print("ok")
