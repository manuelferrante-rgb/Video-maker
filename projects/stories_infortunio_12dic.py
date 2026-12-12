#!/usr/bin/env python3
"""Storie per il reel INFORTUNIO nel feed (12/12): storia 1 (sondaggio), storia 2 (curiosita'), [reel], storia 4 (CTA).
Fotogrammi: montato infortunio_v2 (0,9 s sotto il bilanciere, 3,6 s schiena bloccata) e good morning IMG_9454 (Drive).
Helper e stile da projects/stories_set2.py."""
import os
from PIL import ImageDraw

R = "/home/user/Video-maker"
src = open(f"{R}/projects/stories_set2.py").read()
exec(src[:src.index("# ===================== SET A")])
D = f"{R}/out/infortunio_12dic"
os.makedirs(D, exist_ok=True)
S = f"{R}/src_12dic"


def dots(im, n, tot=3):
    d = ImageDraw.Draw(im)
    ft = f(FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, 1528), txt, font=ft, fill=IVORY + (170,))
    for k in range(tot):
        x = W / 2 - (tot - 1) * 17 + k * 34
        r = 8 if k == n else 6
        d.ellipse([x - r, 1495 - r, x + r, 1495 + r], fill=(ORANGE if k == n else IVORY) + ((255,) if k == n else (120,)))


# STORIA 1: ti sei mai infortunato? (sondaggio) - foto piu' piccola per lasciare ~330 px allo sticker
im = background(f"{S}/f_0.9.png", crop_y=0.4, dark=0.72, blur=14)
y = label(im, "TI SEI MAI INFORTUNATO", 380, 70)
y = label(im, "ALLENANDOTI?", y + 6, 86, box=ORANGE)
photo_card(im, f"{S}/f_0.9.png", (0, 260, 1080, 1260), 230, y + 30, 620, 380)
y = text_block(im, ["Io sì, sotto 180 kg."], y + 30 + 380 + 24, 44, font=FX, color=(255, 255, 255), hl={"180", "KG."})
sticker_zone(im, 1180, 1460, "RISPONDI QUI")
dots(im, 0)
save(im, "S1_sondaggio")

# STORIA 2: questo e' quello che e' successo a me
im = background(f"{S}/f_3.6.png", crop_y=0.4, dark=0.72, blur=14)
y = label(im, "QUESTO È QUELLO", 380, 80)
y = label(im, "CHE È SUCCESSO A ME", y + 6, 74, box=ORANGE)
photo_card(im, f"{S}/f_3.6.png", (0, 400, 1000, 1360), 190, y + 30, 700, 580)  # piu' alto: si vede Manuel intero
y = text_block(im, ["La schiena si è bloccata sotto 180 kg.", "Non mi sono fermato:",
                    "ho cambiato cosa allenare."], y + 30 + 580 + 20, 38, font=FS, color=IVORY,
               hl={"BLOCCATA", "CAMBIATO"})
label(im, "TI SPIEGO TUTTO NEL PROSSIMO REEL", y + 14, 42)
dots(im, 1)
save(im, "S2_curiosita")

# STORIA 4: scrivimi RINFORZO, con flesso-estensione da seduto (IMG_9464 2 s) e addome laterale (side bend IMG_9461 2 s)
im = background(f"{S}/fe_4.png", crop_y=0.5, dark=0.72, blur=14)
y = label(im, "VUOI LA MIA ROUTINE", 380, 76)
y = label(im, "PER LA SCHIENA?", y + 6, 88, box=ORANGE)
cy = y + 30
photo_card(im, f"{S}/fe_2.png", (0, 700, 1080, 1900), 60, cy, 470, 580)
photo_card(im, f"{S}/sb61_2.png", (60, 460, 1040, 1730), 550, cy, 470, 580)  # side bend IMG_9461 2 s
y = text_block(im, ["Scrivimi"], cy + 580 + 24, 54, font=FX, color=(255, 255, 255))
y = label(im, "RINFORZO", y + 2, 104, box=ORANGE)
text_block(im, ["e te la mando in DM"], y + 14, 40, font=FS, color=IVORY)
dots(im, 2)
save(im, "S4_rinforzo")
print("ok")
