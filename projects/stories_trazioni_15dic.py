#!/usr/bin/env python3
"""Storie per il reel TRAZIONI "Ti allontani dalla sbarra" (15/12): S1 sondaggio A/B (Arianna che va indietro | Matteo
verticale nel fermo alla fronte), S2 spiegazione + le due varianti + zona per lo sticker link, poi il reel.
Fotogrammi dai file originali (src_broll14): a2429 0,87 s, m5074 4,2 s, a6625 2,6 s (Nicolo' da rialzo)."""
import os
from PIL import ImageDraw

R = "/home/user/Video-maker"
src = open(f"{R}/projects/stories_set2.py").read()
exec(src[:src.index("# ===================== SET A")])
D = f"{R}/out/stories_trazioni_15dic"
os.makedirs(D, exist_ok=True)


def dots(im, n, tot=3):
    d = ImageDraw.Draw(im)
    ft = f(FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, 1528), txt, font=ft, fill=IVORY + (170,))
    for k in range(tot):
        x = W / 2 - (tot - 1) * 17 + k * 34
        r = 8 if k == n else 6
        d.ellipse([x - r, 1495 - r, x + r, 1495 + r], fill=(ORANGE if k == n else IVORY) + ((255,) if k == n else (120,)))


A, M, N = f"{D}/arianna.png", f"{D}/matteo.png", f"{D}/rialzo.png"

# STORIA 1: la tua trazione e' la A o la B? (sondaggio)
im = background(M, crop_y=0.3, dark=0.75, blur=16)
y = label(im, "LA TUA TRAZIONE", 380, 82)
y = label(im, "È LA A O LA B?", y + 6, 92, box=ORANGE)
cy = y + 34
photo_card(im, A, (60, 0, 660, 820), 70, cy, 455, 500)
photo_card(im, M, (130, 0, 630, 820), 555, cy, 455, 500)
label(im, "A", cy + 500 - 40, 58, cx=70 + 455 / 2)                 # etichette sotto le foto: le teste restano libere
label(im, "B", cy + 500 - 40, 58, box=ORANGE, cx=555 + 455 / 2)
sticker_zone(im, 1270, 1460, "RISPONDI QUI")
dots(im, 0)
save(im, "S1_sondaggio")

# STORIA 2: se sei la A + le due varianti + link
im = background(N, crop_y=0.3, dark=0.75, blur=16)
y = label(im, "SE SEI LA A", 380, 82)
y = label(im, "TI ALLONTANI DALLA SBARRA", y + 6, 60, box=ORANGE)
y = text_block(im, ["La trazione diventa una C:", "allunghi la strada per arrivare sopra."], y + 22, 36,
               font=FS, color=IVORY, hl={"C:", "STRADA"})
cy = y + 18
photo_card(im, M, (100, 0, 660, 560), 70, cy, 455, 400)
photo_card(im, N, (60, 200, 1010, 1040), 555, cy, 455, 400)
label(im, "FERMI ALLA FRONTE", cy + 400 - 34, 36, cx=70 + 455 / 2)
label(im, "DA RIALZO", cy + 400 - 34, 36, box=ORANGE, cx=555 + 455 / 2)
y = label(im, "IL REEL NELLA PROSSIMA STORIA", cy + 400 + 50, 36)
link_zone(im, 1450, "MANDAMI LA TUA TRAZIONE")
dots(im, 1)
save(im, "S2_varianti")
print("ok")
