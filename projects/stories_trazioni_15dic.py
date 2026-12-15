#!/usr/bin/env python3
"""Storie per il reel TRAZIONI "Ti allontani dalla sbarra" (15/12): S1 sondaggio A/B (Arianna nel punto piu' lontano |
Stefano vicino alla sbarra), poi il REEL, poi S3 varianti + zona per lo sticker link (Manuel 15/12).
Fotogrammi dai file originali (src_broll14): a2429 0,87 s, m5074 4,2 s, a6625 2,6 s (Nicolo' da rialzo)."""
import os
from PIL import ImageDraw

R = "/home/user/Video-maker"
src = open(f"{R}/projects/stories_set2.py").read()
exec(src[:src.index("# ===================== SET A")])
D = f"{R}/out/stories_trazioni_15dic"
os.makedirs(D, exist_ok=True)


def dots(im, n, tot=3, yd=1495):
    d = ImageDraw.Draw(im)
    ft = f(FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, yd + 33), txt, font=ft, fill=IVORY + (170,))
    for k in range(tot):
        x = W / 2 - (tot - 1) * 17 + k * 34
        r = 8 if k == n else 6
        d.ellipse([x - r, yd - r, x + r, yd + r], fill=(ORANGE if k == n else IVORY) + ((255,) if k == n else (120,)))


def link_zone_low(im, zy, title, side_dy=70, side_x=455):
    """come link_zone, ma con le frecce laterali piu' in basso (Manuel 15/12)."""
    d = ImageDraw.Draw(im)
    ft = f(FB, 60)
    d.text(((W - ft.getlength(title)) / 2, zy - 190), title, font=ft, fill=(255, 255, 255))
    chevrons_down(im, W / 2, zy - 100, n=3, size=40)
    zy2 = zy + side_dy
    for side in (-1, 1):
        x = W / 2 + side * side_x                 # frecce laterali piu' larghe: lo sticker (~700 px) ci sta in mezzo
        for k in range(3):
            xx = x - side * k * 30
            d.line([(xx, zy2 - 26), (xx - side * 30, zy2 + 10), (xx, zy2 + 46)],
                   fill=ORANGE + (int(255 * (0.4 + 0.2 * k)),), width=11, joint="curve")


A, M, N = f"{D}/arianna_lontana.png", f"{D}/matteo.png", f"{D}/rialzo.png"   # A: Arianna nel punto piu' lontano (0,6 s); B: Stefano vicino alla sbarra

# STORIA 1: la tua trazione e' la A o la B? (sondaggio)
im = background(M, crop_y=0.3, dark=0.75, blur=16)
y = label(im, "COM'È LA TUA", 380, 88)
y = label(im, "TRAZIONE?", y + 6, 96, box=ORANGE)
cy = y + 34
photo_card(im, A, (60, 0, 660, 820), 70, cy, 455, 500)
photo_card(im, M, (90, 0, 690, 660), 555, cy, 455, 500)   # da y 0: si vedono sbarra e fronte
label(im, "TI ALLONTANI", cy + 500 - 34, 44, cx=70 + 455 / 2)       # etichette sotto le foto: le teste restano libere
label(im, "RIMANI VICINO", cy + 500 - 34, 44, box=ORANGE, cx=555 + 455 / 2)
sticker_zone(im, 1270, 1460, "RISPONDI QUI")
dots(im, 0, yd=1600)              # puntini e tag piu' in basso: piu' spazio per il sondaggio
save(im, "S1_sondaggio")

# STORIA 3 (dopo il reel): se ti allontani dalla sbarra, le varianti + link (puntini piu' in basso per lo sticker)
im = background(N, crop_y=0.3, dark=0.75, blur=16)
y = label(im, "TI ALLONTANI DALLA SBARRA?", 380, 64)
y = label(im, "USA LE VARIANTI DEL REEL", y + 6, 64, box=ORANGE)
cy = y + 40
photo_card(im, f"{D}/matteo_fronte.png", (170, 70, 570, 490), 70, cy, 455, 440)   # Matteo (m8547, 1,0 s) fronte alla sbarra
photo_card(im, N, (60, 200, 1010, 1040), 555, cy, 455, 440)
label(im, "FERMI ALLA FRONTE", cy + 440 - 34, 36, cx=70 + 455 / 2)
label(im, "DA RIALZO", cy + 440 - 34, 36, box=ORANGE, cx=555 + 455 / 2)
text_block(im, ["Analizzo la tua trazione e ti dico", "quale variante userei con te."], cy + 440 + 70, 40,
           font=FS, color=IVORY, hl={"ANALIZZO", "VARIANTE"})       # il motivo per compilare (Manuel 15/12)
link_zone_low(im, 1430, "COMPILA IL FORM")
dots(im, 2, yd=1600)
save(im, "S3_varianti_link")
print("ok")
