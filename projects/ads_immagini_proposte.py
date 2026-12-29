#!/usr/bin/env python3
"""4 proposte per l'immagine della campagna CALDO (offerta ANALISI), 29/12/2026, richiesta di Manuel.
Formato feed 4:5 (1080x1350); la scelta poi si rifa' anche in 9:16 per storie/reels.
Fotogrammi da: montato Inizia qui (correzione video al portatile, atleti), montato panca (Manuel in camera),
squat 200 IMG_6947 (pulito). Le parti con sottotitoli bruciati sono escluse dai ritagli.
Uso: python3 projects/ads_immagini_proposte.py <cartella fotogrammi> -> out/ads/immagini/proposta_{A,B,C,D}.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = "/home/user/video-maker"
F = sys.argv[1]
OUT = f"{ROOT}/out/ads/immagini"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
NAVY, ARANCIO, AVORIO, NERO = (20, 48, 79), (232, 102, 44), (242, 238, 227), (12, 12, 12)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FSI = f"{ROOT}/assets/fonts/InstrumentSerif-Italic.ttf"
LOGO = Image.open(f"{ROOT}/assets/brand/logo_mf_trasparente.png").convert("RGBA")


def font(p, s):
    return ImageFont.truetype(p, s)


def box(d, cx, y, testo, size, fondo, colore="white", pad=(30, 16), x=None):
    f = font(FB, size)
    l, t, r, b = d.textbbox((0, 0), testo, font=f)
    x0 = int(cx - (r - l) / 2 - pad[0]) if x is None else x
    d.rectangle((x0, y, x0 + r - l + 2 * pad[0], y + b - t + 2 * pad[1]), fill=fondo)
    d.text((x0 + pad[0] - l, y + pad[1] - t), testo, font=f, fill=colore)
    return y + b - t + 2 * pad[1]


def logo(img, y=40):
    lw = 160
    lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)))
    img.paste(lg, (50, y), lg)


def sfuma(img, y, h=200, col=NAVY):
    g = Image.linear_gradient("L").resize((W, h))
    img.paste(Image.new("RGB", (W, h), col), (0, y), g)


def cta(d, y, testo="SCRIVIMI ANALISI IN DM"):
    return box(d, W / 2, y, testo, 50, ARANCIO, pad=(30, 15))


# A) Correzione video: Manuel al portatile che guarda un'alzata + 3 passi numerati
def prop_a():
    img = Image.new("RGB", (W, H), NAVY)
    ph = Image.open(f"{F}/lap_13.3.png").convert("RGB").crop((0, 1190, 1080, 1920)).resize((1170, 791)).crop((45, 0, 1125, 791))  # senza sottotitoli
    img.paste(ph, (0, 0))
    sfuma(img, 620)
    logo(img)
    d = ImageDraw.Draw(img)
    y = box(d, W / 2, 700, "MANDAMI UN VIDEO", 72, NERO)
    y = box(d, W / 2, y - 2, "TI DICO COSA CAMBIEREI", 56, ARANCIO)
    y += 40
    for i, t in enumerate(["Gira la tua alzata di lato", "La guardo io, ripetizione per ripetizione",
                           "Ti scrivo cosa cambiare dalla prossima serie"], 1):
        d.rectangle((150, y, 200, y + 50), fill=ARANCIO)
        d.text((175, y + 25), str(i), font=font(FB, 34), fill="white", anchor="mm")
        d.text((222, y + 25), t, font=font(FS, 36), fill=AVORIO, anchor="lm")
        y += 66
    cta(d, y + 24)
    return img


# B) Manuel in camera, frase in prima persona (fiducia)
def prop_b():
    img = Image.new("RGB", (W, H), NAVY)
    ph = Image.open(f"{F}/face_4.3.png").convert("RGB").crop((0, 1185, 1080, 1920))
    ph = ph.resize((int(1080 * 1.2), int(735 * 1.2))).crop((108, 0, 1188, 880))
    img.paste(ph, (0, 0))
    sfuma(img, 700, 200)
    logo(img)
    d = ImageDraw.Draw(img)
    fq = font(FSI, 92)
    y = 840
    for riga in ["\u201cMandami il video.", "Te lo guardo io.\u201d"]:
        d.text((W / 2, y), riga, font=fq, fill="white", anchor="ma")
        y += 98
    d.text((W / 2, y + 22), "Manuel Ferrante, coach di forza: 100+ atleti fino in gara", font=font(FS, 32),
           fill=AVORIO, anchor="ma")
    cta(d, y + 92)
    return img


# C) 100+ atleti: griglia 2x2 di atleti veri + offerta
def prop_c():
    img = Image.new("RGB", (W, H), NAVY)
    tiles = ["ath_1.5", "ath_15.3", "ath_17.3", "ath_18.3"]
    for i, n in enumerate(tiles):
        ph = Image.open(f"{F}/{n}.png").convert("RGB").crop((0, 540, 1080, 1290)).resize((536, 372))
        img.paste(ph, ((i % 2) * 544, (i // 2) * 380))
    sfuma(img, 560, 200)
    logo(img)
    d = ImageDraw.Draw(img)
    y = box(d, W / 2, 800, "100+ ATLETI ALLENATI", 70, NERO)
    y = box(d, W / 2, y - 2, "OGNUNO DAL SUO PUNTO DI PARTENZA", 46, ARANCIO)
    y += 40
    for riga in ["Mandami un video della tua alzata:", "ti dico da dove partirei con te."]:
        d.text((W / 2, y), riga, font=font(FS, 42), fill=AVORIO, anchor="ma")
        y += 56
    cta(d, y + 26)
    return img


# D) Cosa guardo nella tua alzata: squat vero con i punti dell'analisi (stile GoodLift)
def prop_d():
    src = Image.open(f"{F}/sq_bot.png").convert("RGB")
    oy = -650
    img = Image.new("RGB", (W, H), NAVY)
    img.paste(src.crop((0, 650, 1080, 1710)), (0, 0))  # 1060 di foto
    g = Image.linear_gradient("L").rotate(180).resize((W, 260))
    img.paste(Image.new("RGB", (W, 260), NAVY), (0, 0), g.point(lambda v: int(v * 0.8)))
    sfuma(img, 900, 160)
    d = ImageDraw.Draw(img, "RGBA")
    pts = [((794, 994 + oy), "BILANCIERE"), ((660, 1330 + oy), "PROFONDITÀ"), ((625, 1600 + oy), "APPOGGIO")]
    for y0 in range(994 + oy + 40, 1600 + oy - 30, 36):
        d.line((794, y0, 794, y0 + 18), fill=(255, 255, 255, 230), width=5)
    for (px, py), lab in pts:
        d.ellipse((px - 34, py - 34, px + 34, py + 34), outline=ARANCIO, width=7)
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=ARANCIO)
    for i, ((px, py), lab) in enumerate(pts, 1):
        lx, ly = 40, py - 23
        f = font(FB, 32)
        tw = d.textlength(lab, font=f)
        d.rectangle((lx, ly, lx + 46, ly + 46), fill=ARANCIO)
        d.text((lx + 23, ly + 23), str(i), font=font(FB, 30), fill="white", anchor="mm")
        d.rectangle((lx + 46, ly, lx + 46 + tw + 28, ly + 46), fill=NERO)
        d.text((lx + 60, ly + 23), lab, font=f, fill="white", anchor="lm")
    logo(img, 36)
    box(d, W / 2, 150, "COSA GUARDO NELLA TUA ALZATA", 54, NERO)
    y = box(d, W / 2, 1040, "TI GUARDO L'ALZATA GRATIS", 62, ARANCIO)
    d.text((W / 2, y + 20), "Mandami un video di lato: squat, panca, trazioni o dip", font=font(FS, 36),
           fill=AVORIO, anchor="ma")
    cta(d, y + 84)
    return img


for k, fn in zip("ABCD", [prop_a, prop_b, prop_c, prop_d]):
    p = f"{OUT}/proposta_{k}.jpg"
    fn().save(p, quality=93)
    print(p)
