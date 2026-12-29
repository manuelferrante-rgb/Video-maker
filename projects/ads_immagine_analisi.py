#!/usr/bin/env python3
"""Immagine offerta per la campagna CALDO delle ads di gennaio 2027 (29/12/2026).
Foto vera di Manuel (squat 200, IMG_6947 da Drive) sopra, pannello navy sotto con l'offerta ANALISI, logo in alto a
sinistra. Due formati: feed 4:5 (1080x1350) e storie/reels 9:16 (1080x1920, testi nella safe zone 250-1580).
Uso: python3 projects/ads_immagine_analisi.py <foto.png> [uscita_dir]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = "/home/user/video-maker"
SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/out/ads/immagini"
os.makedirs(OUT, exist_ok=True)
NAVY, ARANCIO, AVORIO, NERO = (20, 48, 79), (232, 102, 44), (242, 238, 227), (12, 12, 12)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
LOGO = Image.open(f"{ROOT}/assets/brand/logo_mf_trasparente.png").convert("RGBA")


def box(d, cx, y, testo, size, fondo, colore="white", pad=(30, 16)):
    f = ImageFont.truetype(FB, size)
    l, t, r, b = d.textbbox((0, 0), testo, font=f)
    x0 = int(cx - (r - l) / 2 - pad[0])
    d.rectangle((x0, y, x0 + r - l + 2 * pad[0], y + b - t + 2 * pad[1]), fill=fondo)
    d.text((x0 + pad[0] - l, y + pad[1] - t), testo, font=f, fill=colore)
    return y + b - t + 2 * pad[1]


def crea(W, H, foto_h, y_logo, nome, alto=0.06):
    foto = Image.open(SRC).convert("RGB")
    s = W / foto.width
    foto = foto.resize((W, int(foto.height * s)))
    top = int(foto.height * alto)  # testa e bilanciere dentro, titolo sotto il mento
    foto = foto.crop((0, top, W, top + foto_h))
    img = Image.new("RGB", (W, H), NAVY)
    img.paste(ImageEnhance.Brightness(foto).enhance(0.95), (0, 0))
    # sfumatura foto -> navy
    g = Image.new("L", (1, 220))
    for i in range(220):
        g.putpixel((0, i), int(255 * i / 219))
    g = g.resize((W, 220))
    img.paste(Image.new("RGB", (W, 220), NAVY), (0, foto_h - 220), g)
    lw = 170
    logo = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)))
    img.paste(logo, (56, y_logo), logo)
    d = ImageDraw.Draw(img)
    y = foto_h - 120
    y = box(d, W / 2, y, "TI GUARDO L'ALZATA", 74, NERO)
    y = box(d, W / 2, y - 2, "E TI DICO COSA CAMBIARE", 58, ARANCIO)
    fs = ImageFont.truetype(FS, 44)
    y += 44
    for riga in ["Mandami un video di lato di squat, panca,", "stacco, trazioni o dip. Gratis."]:
        d.text((W / 2, y), riga, font=fs, fill=AVORIO, anchor="ma")
        y += 58
    y += 26
    box(d, W / 2, y, "SCRIVIMI ANALISI IN DM", 50, ARANCIO, pad=(28, 14))
    img.save(f"{OUT}/{nome}.jpg", quality=93)
    return f"{OUT}/{nome}.jpg"


print(crea(1080, 1350, 900, 40, "analisi_feed_4x5", alto=0.17))
print(crea(1080, 1920, 1150, 262, "analisi_storie_9x16"))
