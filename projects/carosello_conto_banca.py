#!/usr/bin/env python3
"""Carosello "La forza e' un conto in banca" (8 slide 1080x1350, stile post di testo).
Idea da un carosello di hill_3iner (25/12/2026): si prende il concetto, grafica e testi sono nostri.
Uscita: python3 projects/carosello_conto_banca.py -> out/carosello_conto_banca/slide_1..8.png + anteprima.png
Foto profilo: scaricata dall'API (profile_picture_url) in src_misc/pp.jpg."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/Video-maker"
OUT = f"{ROOT}/out/carosello_conto_banca"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
AVORIO, NAVY, ARANCIO, GRIGIO = (246, 243, 236), (20, 24, 33), (232, 102, 44), (120, 120, 120)
ANTON = f"{ROOT}/models/Anton-Regular.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
PP = f"{ROOT}/src_misc/pp.jpg"

SLIDES = [
    ("PENSA ALLA FORZA\nCOME A UN CONTO\nIN BANCA.", "Quello che versi oggi\nlo ritrovi tra un anno."),
    ("OGNI SEDUTA FATTA BENE\nÈ UN VERSAMENTO.", "Piccolo.\nOggi non lo vedi sul bilanciere."),
    ("GLI INTERESSI\nARRIVANO DOPO.", "Mesi di sedute normali.\nPoi un giorno il bilanciere\nsale come non mai."),
    ("UNO STOP NON\nTI SVUOTA IL CONTO.", "Se hai versato tanto,\nla forza torna in fretta."),
    ("NON SERVE\nVERSARE TANTO.", "Serve versare sempre.\nAnche una seduta corta conta."),
    None,  # CTA finale, scelta da CTAS
]
# CTA finale (25/12: Manuel vuole altre idee al posto di "ti rispondo a tutti"); la prima e' quella in uso
CTAS = {
    "obiettivo": ("IL TUO OBIETTIVO\nPER IL 2027?", "Scrivilo nei commenti.\nTra un anno vediamo\nquanto hai versato."),
    "bilancio": ("QUANTO HAI VERSATO\nQUEST'ANNO?", "Scrivi nei commenti\nil tuo kg di gennaio\ne quello di oggi."),
    "salvalo": ("SALVALO.", "Rileggilo la prossima volta\nche vuoi saltare una seduta."),
    "mandalo": ("MANDALO A CHI\nSI ALLENA CON TE.", "E ditevi chi ha versato\ndi più quest'anno."),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def avatar(size):
    im = Image.open(PP).convert("RGB").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size + 12, size + 12), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + 11, size + 11), fill=ARANCIO)
    ImageDraw.Draw(out).ellipse((4, 4, size + 7, size + 7), fill=AVORIO)
    out.paste(im, (6, 6), m)
    return out


def fit(text, path, size, maxw, d):
    while True:
        f = font(path, size)
        if max(d.textlength(l, font=f) for l in text.split("\n")) <= maxw:
            return f
        size -= 4


def slide(i, title, sub):
    im = Image.new("RGB", (W, H), AVORIO)
    d = ImageDraw.Draw(im)
    # testata: foto + nome (come un post di testo)
    av = avatar(120)
    nome, user = font(INTER.format("Bold"), 40), font(INTER.format("Medium"), 32)
    blocco = 132 + 24 + max(d.textlength("Manuel Ferrante", font=nome), d.textlength("@_manuelferrante", font=user))
    x0 = int((W - blocco) / 2)
    im.paste(av, (x0, 96), av)
    d.text((x0 + 156, 118), "Manuel Ferrante", font=nome, fill=NAVY)
    d.text((x0 + 156, 170), "@_manuelferrante", font=user, fill=GRIGIO)
    d.text((W - 70, 70), f"{i}/{len(SLIDES)}", font=font(INTER.format("SemiBold"), 30), fill=GRIGIO, anchor="ra")
    # titolo + riga arancio + frase, centrati nello spazio sotto la testata
    ft = fit(title, ANTON, 118, W - 140, d)
    fs = font(INTER.format("SemiBold"), 50)
    tb = d.multiline_textbbox((0, 0), title, font=ft, spacing=14, align="center")
    sb = d.multiline_textbbox((0, 0), sub, font=fs, spacing=16, align="center")
    th, sh = tb[3] - tb[1], sb[3] - sb[1]
    tot = th + 70 + 8 + 70 + sh
    y = 260 + (H - 260 - 120 - tot) / 2
    d.multiline_text((W / 2, y - tb[1]), title, font=ft, fill=NAVY, spacing=14, align="center", anchor="ma")
    y += th + 70
    d.rectangle((W / 2 - 50, y, W / 2 + 50, y + 8), fill=ARANCIO)
    y += 8 + 70
    d.multiline_text((W / 2, y - sb[1]), sub, font=fs, fill=(40, 40, 40), spacing=16, align="center", anchor="ma")
    # piede: puntini + invito a scorrere
    for k in range(len(SLIDES)):
        cx = W / 2 + (k - (len(SLIDES) - 1) / 2) * 30
        r = 8 if k == i - 1 else 6
        d.ellipse((cx - r, H - 90 - r, cx + r, H - 90 + r), fill=ARANCIO if k == i - 1 else (200, 196, 188))
    if i < len(SLIDES):
        d.text((W - 70, H - 90), "scorri  >", font=font(INTER.format("SemiBold"), 30), fill=GRIGIO, anchor="rm")
    im.save(f"{OUT}/slide_{i}.png")
    return im


import sys
scelta = sys.argv[1] if len(sys.argv) > 1 else "obiettivo"
SLIDES[-1] = CTAS[scelta]
ims = [slide(i + 1, t, s) for i, (t, s) in enumerate(SLIDES)]
for k, v in CTAS.items():  # anteprime delle altre CTA
    SLIDES[-1] = v
    slide(len(SLIDES), *v).save(f"{OUT}/cta_{k}.png")
os.replace(f"{OUT}/cta_{scelta}.png", f"{OUT}/slide_{len(SLIDES)}.png")
sheet = Image.new("RGB", (3 * 540 + 40, 2 * 675 + 30), (60, 60, 60))
for k, im in enumerate(ims):
    sheet.paste(im.resize((540, 675)), (10 + (k % 3) * 550, 10 + (k // 3) * 685))
sheet.save(f"{OUT}/anteprima.png")
print(OUT)
