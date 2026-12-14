#!/usr/bin/env python3
"""Copertina del reel solo testo "Non ti serve una scheda nuova" (14/12). Fotogramma 0,3 s del montato dell'editor;
la fascia alta (dove c'e' il testo del video) e' coperta da un pannello scuro con il titolo. Titoli entro y 1550."""
from PIL import Image, ImageDraw
R = "/home/user/Video-maker"
src = open(f"{R}/projects/stories_set2.py").read()
exec(src[:src.index("# ===================== SET A")])  # helper: label, f, ORANGE ...
im = Image.open(f"{R}/src_14dic/scheda_0.3.png").convert("RGBA")
ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
for y in range(0, 860):
    a = 255 if y < 650 else int(250 * (870 - y) / 220)
    d.line([(0, y), (W, y)], fill=(14, 16, 20, a))
im.alpha_composite(ov)
y = label(im, "NON TI SERVE", 300, 104)
y = label(im, "UNA SCHEDA NUOVA", y + 8, 84, box=ORANGE)
ft = f(FX, 52); d = ImageDraw.Draw(im)
t = "Ti serve finire quella che hai."
d.text(((W - ft.getlength(t)) / 2, y + 34), t, font=ft, fill=(255, 255, 255))
os_ = f"{R}/out/scheda"; import os; os.makedirs(os_, exist_ok=True)
im.convert("RGB").save(f"{os_}/cover_scheda.jpg", quality=95)
pv = im.copy(); dv = ImageDraw.Draw(pv)
dv.rectangle([0, 0, W, 240], outline=(255, 0, 0), width=6); dv.rectangle([0, 1680, W, H], outline=(255, 0, 0), width=6)
dv.line([(0, 1550), (W, 1550)], fill=(255, 0, 0), width=4)
pv.convert("RGB").resize((540, 960)).save(f"{os_}/_check_cover.jpg")
print("ok")
