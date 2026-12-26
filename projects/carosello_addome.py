#!/usr/bin/env python3
"""Carosello ADDOME "L'addome non e' solo la pancia" (26/12/2026, uscita 2/1/2027): 8 slide 1080x1350.
Esercizi e ordine di Manuel (davanti, rotazione, fianchi, fermo, dietro, rotazione pesante), ognuno con il "al posto
di" del reel "Questo NON e' allenare l'addome". Foto = fotogrammi piu' nitidi dei video della routine (Drive,
scaricati in src_addome/routine/). Uscita: out/carosello_addome/slide_1..8.png + anteprima.png"""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/user/Video-maker"
SRC = f"{ROOT}/src_addome/routine"
OUT = f"{ROOT}/out/carosello_addome"
TMP = f"{OUT}/frames"
os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1350
NAVY, ARANCIO, AVORIO = (20, 48, 79), (232, 102, 44), (242, 238, 227)
BLACKI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
HLG = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"

# (file, secondo, nome, zona, come, al posto di, inquadratura verticale 0=alto 1=basso)
EX = [
    ("situp", 26.2, "SIT-UP AL GHD\nCON ROTAZIONE", "DAVANTI", "Lento, senza slancio: risali e ruota il busto.", "sit-up a terra", 0.5),
    ("pallof", 34.8, "PALLOF PRESS\n+ ROTAZIONE", "ROTAZIONE", "Spingi avanti senza farti tirare, poi ruota.", "crunch laterale in piedi", 0.12),
    ("sidehyper", 11.7, "GHD LATERALE", "FIANCHI", "Scendi di lato e risali fino a corpo allineato.", "crunch laterale da seduto", 0.85),
    ("plank", 3.4, "PLANK ZAVORRATO", "STABILITÀ", "Disco sulla schiena: aumenti il carico, non i minuti.", "plank libero per minuti", 0.5),
    ("ghd", 0.3, "GHD CON MANUBRIO", "DIETRO", "Il core è anche dietro: i lombari reggono la schiena.", "superman a terra", 0.7),
    ("russian", 21.5, "RUSSIAN TWIST\nCON BILANCIERE", "ROTAZIONE PESANTE", "Da un fianco all'altro, braccia quasi tese.", "russian twist a mani vuote", 0.6),
]


def nitido(name, t):
    """fotogramma piu' nitido (varianza del laplaciano) in +-0,4 s"""
    best = None
    for k, dt in enumerate(np.linspace(-0.4, 0.4, 9)):
        f = f"{TMP}/{name}_{k}.png"
        vf = (HLG if name == "plank" else "") + "scale=-2:1350"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t + dt):.2f}", "-i", f"{SRC}/{name}.mov",
                        "-frames:v", "1", "-vf", vf, f], check=True)
        g = np.asarray(Image.open(f).convert("L"), dtype=float)
        lap = np.abs(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]).var()
        if best is None or lap > best[0]:
            best = (lap, f)
    return Image.open(best[1]).convert("RGB")


def riempi(im, w, h, fy=0.45):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def box(d, xy, testo, font, fondo, colore="white", pad=(26, 14)):
    x, y = xy
    bb = d.textbbox((0, 0), testo, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle((x, y, x + w + 2 * pad[0], y + h + 2 * pad[1]), fill=fondo)
    d.text((x + pad[0] - bb[0], y + pad[1] - bb[1]), testo, font=font, fill=colore)
    return y + h + 2 * pad[1]


def footer(d, i, n):
    for k in range(n):
        cx = 80 + k * 26
        d.ellipse((cx - 6, H - 62, cx + 6, H - 50), fill=ARANCIO if k == i else (90, 105, 125))
    d.text((W - 60, H - 56), "@_manuelferrante", font=ImageFont.truetype(SEMI, 28), fill=(200, 205, 215), anchor="rm")


N = len(EX) + 2
foto = {e[0]: nitido(e[0], e[1]) for e in EX}
foto["cover"] = nitido("pallof", 7.7)

# 1. copertina: Pallof press con il viso deciso, titolo in basso
im = riempi(foto["cover"], W, H, 0.1)
g = Image.new("L", (1, H))
for y in range(H):
    g.putpixel((0, y), int(235 * max(0, (y - 600) / 750) ** 1.3))
im.paste((10, 22, 38), (0, 0, W, H), g.resize((W, H)))
d = ImageDraw.Draw(im)
f1 = ImageFont.truetype(BLACKI, 92)
y = 930
for riga in ["L'ADDOME NON È", "SOLO LA PANCIA"]:
    bb = d.textbbox((0, 0), riga, font=f1)
    y = box(d, ((W - (bb[2] - bb[0]) - 52) // 2, y), riga, f1, "black") + 8
f2 = ImageFont.truetype(BLACKI, 58)
bb = d.textbbox((0, 0), "6 ESERCIZI PER ALLENARLO A 360°", font=f2)
box(d, ((W - (bb[2] - bb[0]) - 52) // 2, y + 10), "6 ESERCIZI PER ALLENARLO A 360°", f2, ARANCIO)
footer(d, 0, N)
slides = [im]

# 2-7. un esercizio per slide: foto in alto, pannello navy in basso
for i, (n, t, nome, zona, come, posto, fy) in enumerate(EX):
    im = Image.new("RGB", (W, H), NAVY)
    im.paste(riempi(foto[n], W, 860, fy), (0, 0))
    d = ImageDraw.Draw(im)
    box(d, (50, 50), zona, ImageFont.truetype(BLACKI, 44), ARANCIO)
    d.text((60, 890), f"0{i + 1}", font=ImageFont.truetype(BLACKI, 120), fill=ARANCIO)
    d.multiline_text((250, 900), nome, font=ImageFont.truetype(BLACKI, 62), fill="white", spacing=6)
    d.text((60, 1080), come, font=ImageFont.truetype(SEMI, 36), fill=AVORIO)
    d.line((62, 1158, 84, 1180), fill=(229, 57, 53), width=6); d.line((62, 1180, 84, 1158), fill=(229, 57, 53), width=6)
    d.text((104, 1150), f"al posto di: {posto}", font=ImageFont.truetype(SEMI, 32), fill=(170, 180, 195))
    footer(d, i + 1, N)
    slides.append(im)

# 8. CTA
im = riempi(foto["sidehyper"], W, H, 0.5).filter(ImageFilter.GaussianBlur(6))
im = Image.blend(im, Image.new("RGB", (W, H), (10, 22, 38)), 0.72)
d = ImageDraw.Draw(im)
fc = ImageFont.truetype(BLACKI, 100)
y = 400
for riga, fondo in [("COMMENTA", "black"), ("ADDOME", ARANCIO)]:
    bb = d.textbbox((0, 0), riga, font=fc)
    y = box(d, ((W - (bb[2] - bb[0]) - 52) // 2, y), riga, fc, fondo) + 10
d.multiline_text((W / 2, y + 60), "e ti mando la routine con serie,\nripetizioni e il video di ogni esercizio",
                 font=ImageFont.truetype(SEMI, 44), fill="white", anchor="ma", align="center", spacing=14)
d.text((W / 2, y + 270), "Salvalo per il prossimo allenamento", font=ImageFont.truetype(BOLD, 36),
       fill=ARANCIO, anchor="ma")
footer(d, N - 1, N)
slides.append(im)

for k, s in enumerate(slides):
    s.save(f"{OUT}/slide_{k + 1}.png")
sheet = Image.new("RGB", (4 * 432 + 50, 2 * 540 + 30), (60, 60, 60))
for k, s in enumerate(slides):
    sheet.paste(s.resize((432, 540)), (10 + (k % 4) * 442, 10 + (k // 4) * 550))
sheet.save(f"{OUT}/anteprima.png")
print(OUT)
