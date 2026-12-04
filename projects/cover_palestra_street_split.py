#!/usr/bin/env python3
"""Copertina split (04/12) per "Dalla palestra allo streetlifting" rimontato: a sinistra il push down (palestra, testa
bassa, un po' spento), a destra il dip con +85 KG (street), taglio diagonale arancio come la copertina di Manuel del
03/12. Titolo su 2 righe al centro (nero + arancio). Salva anche l'anteprima 3:4 della griglia."""
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

D = "/home/user/Video-maker/out/cover_palestra_street"
W, H = 1080, 1920
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


def place(img, scale, cx_src, cy_src, cx_dst, cy_dst):
    im = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    out = Image.new("RGB", (W, H))
    out.paste(im, (round(cx_dst - cx_src * scale), round(cy_dst - cy_src * scale)))
    return out


def label(d, txt, cx, y, size, box, fg=(255, 255, 255)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    pw, ph = 30, 16
    w, h = r - l + 2 * pw, b - t + 2 * ph
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=box)
    d.text((cx - w / 2 + pw - l, y + ph - t), txt, font=ft, fill=fg)
    return y + h


left = Image.open(f"{D}/pd_1.0.png").convert("RGB")      # push down, testa bassa
right = Image.open(f"{D}/dip_8.6.png").convert("RGB")    # dip in chiusura col disco
L = place(left, 1.15, 430, 900, 300, 900)
L = ImageEnhance.Color(L).enhance(0.55)
L = ImageEnhance.Brightness(L).enhance(0.8)
R = place(right, 1.2, 560, 900, 800, 880)
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon([(650, 0), (W, 0), (W, H), (450, H)], fill=255)
im = Image.composite(R, L, mask)
d = ImageDraw.Draw(im)
d.line([(650, 0), (450, H)], fill=ORANGE, width=12)
label(d, "PALESTRA", 260, 330, 52, (0, 0, 0))
label(d, "+85 KG", 840, 330, 64, ORANGE)
y = label(d, "TI ANNOI IN PALESTRA?", W / 2, 1110, 78, (0, 0, 0))
label(d, "QUI HAI UN NUMERO", W / 2, y + 8, 78, ORANGE)
im.save(f"{D}/copertina_split.jpg", quality=95)
im.crop((0, 240, 1080, 1680)).resize((540, 720)).save(f"{D}/_check_griglia_split.jpg", quality=85)
print("ok")
