#!/usr/bin/env python3
"""Carosello "Nico, 70 kg: i suoi 3 punti deboli e cosa abbiamo usato" (23/12). Spunto di formato: carosello
"punti deboli" di giussiiii (problema -> 3 esercizi), reso caso vero di Manuel + parola chiave. Brand navy/arancio/avorio.
Solo fatti detti da Manuel (dip: fermi in buca, loop in overloading, panca; muscle up: trazioni modalita' MU, loop,
gesto completo a frequenza bassa; squat: good morning, box squat Westside, core). 1080x1350, 5 slide."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np

R, W, H = "/home/user/Video-maker", 1080, 1350
D = f"{R}/out/carosello_nico"
NAVY, ORANGE, IVORY, WHITE, DARK = (20, 48, 79), (232, 102, 44), (242, 238, 227), (255, 255, 255), (14, 20, 30)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
ANTON = f"{R}/models/Anton-Regular.ttf"
SERIF_I = f"{R}/assets/fonts/InstrumentSerif-Italic.ttf"
LOGO = f"{R}/assets/brand/logo_mf_trasparente.png"


def F(p, s):
    return ImageFont.truetype(p, s)


def cover_crop(img, w, h, cx, cy, z=1.0):
    cw, ch = w / z, h / z
    s = max(cw / img.width, ch / img.height, 1.0)
    if s > 1:
        img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS); cx *= s; cy *= s
    x0 = min(max(cx - cw / 2, 0), img.width - cw); y0 = min(max(cy - ch / 2, 0), img.height - ch)
    out = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=3))


def fade(img, start, end, col=NAVY):
    a = np.asarray(img).astype(np.float32)
    k = np.clip((np.linspace(0, 1, img.height)[:, None, None] - start) / (end - start), 0, 1)
    return Image.fromarray(np.clip(a * (1 - k) + np.array(col) * k, 0, 255).astype(np.uint8))


def box(d, txt, x, y, font, bg, fg=WHITE, pad=(22, 12), anchor="l"):
    l, t, r, b = font.getbbox(txt); w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    x0 = x - w / 2 if anchor == "c" else x
    d.rectangle([x0, y, x0 + w, y + h], fill=bg); d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=font, fill=fg)
    return y + h


def footer(im, n, tot=5, light=False):
    d = ImageDraw.Draw(im)
    for i in range(tot):
        cx = W / 2 - (tot - 1) * 14 + i * 28
        d.ellipse([cx - 6, 1300 - 6, cx + 6, 1300 + 6], fill=ORANGE if i == n else (120, 130, 150))
    d.text((W - 50, 1300), "@_manuelferrante", font=F(FR, 26), fill=(190, 198, 210), anchor="rm")
    if light:
        return
    lg = Image.open(LOGO).convert("RGBA"); lg = lg.resize((130, int(130 * lg.height / lg.width)))
    im.alpha_composite(lg, (40, 1300 - lg.height // 2))


def slide_problem(photo, cx, cy, z, n, eserc, problema_a, problema_b, cards, risultato, name):
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    top = fade(cover_crop(photo, W, 720, cx, cy, z), 0.7, 1.0)
    im.paste(top, (0, 0))
    d = ImageDraw.Draw(im)
    box(d, f"PUNTO DEBOLE {n}", 50, 50, F(FB, 34), ORANGE)
    y = box(d, problema_a, 50, 560, F(FB, 58), DARK)
    box(d, problema_b, 50, y, F(FB, 58), ORANGE)
    d.text((50, 790), "COSA ABBIAMO USATO", font=F(FX, 30), fill=(190, 198, 210))
    cw, gap = 316, 16
    for i, (t, s) in enumerate(cards):
        x0 = 50 + i * (cw + gap); y0 = 840
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + 300], 22, fill=IVORY)
        tf = F(FB, 40 if len(t) < 14 else 32)
        yy = y0 + 26
        for line in t.split("\n"):
            d.text((x0 + 24, yy), line, font=tf, fill=NAVY); yy += tf.size + 6
        sf = F(FR, 27); yy = y0 + 300 - 26 - 3 * 34
        for line in s.split("\n"):
            d.text((x0 + 24, yy), line, font=sf, fill=(60, 70, 85)); yy += 34
    d.text((50, 1205), "RISULTATO", font=F(FX, 28), fill=(190, 198, 210))
    d.text((240, 1224), risultato, font=F(ANTON, 64), fill=ORANGE, anchor="lm")
    footer(im, n)
    im.convert("RGB").save(f"{D}/{name}.png")


dip = Image.open(f"{R}/out/cover_dip_nico/k_16.0.png").convert("RGB")
mu = Image.open(f"{D}/mu_35.png").convert("RGB")
sq = Image.open(f"{D}/sq_8.png").convert("RGB")

# 1 copertina
im = Image.new("RGBA", (W, H), NAVY + (255,))
im.paste(fade(cover_crop(dip, W, 1000, 540, 640, 1.05), 0.45, 0.8), (0, 0))
d = ImageDraw.Draw(im)
d.text((50, 690), "NICO, 70 KG", font=F(ANTON, 150), fill=ORANGE)
y = box(d, "I SUOI 3 PUNTI DEBOLI", 50, 880, F(FB, 62), DARK)
box(d, "E COSA ABBIAMO USATO", 50, y, F(FB, 62), WHITE, fg=NAVY)
d.text((50, 1130), "Dip, muscle up e squat. Scorri e cerca il tuo.", font=F(SERIF_I, 52), fill=IVORY)
d.text((W - 50, 1210), "SCORRI \u2192", font=F(FB, 34), fill=ORANGE, anchor="rm")
footer(im, 0)
im.convert("RGB").save(f"{D}/1_copertina.png")

slide_problem(dip, 540, 820, 1.15, 1, "DIP", "NEL DIP NON RESTAVA", "COMPATTO IN BUCA",
              [("FERMO\nIN BUCA", "per stare compatto\nnel punto piu'\ndifficile"),
               ("LOOP IN\nOVERLOADING", "resistenza che\ncresce verso\nla chiusura"),
               ("PANCA\nPESANTE", "spinta che passa\nal dip, poi scarico\nvicino alla gara")],
              "87 \u2192 95 \u2192 97,5 KG", "2_dip")
slide_problem(mu, 740, 470, 1.25, 2, "MU", "NEL MUSCLE UP GLI", "SERVIVA PIU' TIRATA",
              [("TRAZIONI\nMODALITA' MU", "per imparare\ntirata e\ntiming"),
               ("TRAZIONI\nCON LOOP", "per tirare\nsempre di\npiu'"),
               ("TRAZIONI\nZAVORRATE", "la forza di\ntirata alla\nbase")],
              "28,75 KG IN GARA", "3_muscleup")
slide_problem(sq, 1070, 620, 1.3, 3, "SQUAT", "NELLO SQUAT ERA", "TROPPO VERTICALE",
              [("GOOD\nMORNING", "per schiena\ne anca"),
               ("BOX SQUAT\nWESTSIDE", "per costruire\nla spinta di\nschiena e anca"),
               ("CORE A\n360\u00b0", "per uno squat\npiu' solido e\ngrindabile")],
              "130 \u2192 180 KG", "4_squat")

# 5 chiusura
im = Image.new("RGBA", (W, H), IVORY + (255,))
d = ImageDraw.Draw(im)
y = box(d, "TI SEI RITROVATO", 50, 250, F(FB, 80), NAVY)
box(d, "IN UNO DI QUESTI?", 50, y, F(FB, 80), ORANGE)
d.text((50, 560), "Commenta il tuo punto debole:", font=F(FX, 44), fill=NAVY)
xk = 50
for k in ["DIP", "MUSCLE UP", "SQUAT"]:
    f64 = F(FB, 60); l, t, r, b = f64.getbbox(k)
    box(d, k, xk, 640, f64, NAVY); xk += r - l + 44 + 24
d.text((50, 820), "Ti dico da dove ripartirei nel tuo caso.", font=F(SERIF_I, 58), fill=NAVY)
d.text((50, 1000), "Ogni atleta e' un caso a parte: questi sono gli esercizi\nche abbiamo usato con Nico, prendili come spunto.",
       font=F(FR, 32), fill=(80, 88, 100), spacing=10)
footer(im, 4, light=True)
im.convert("RGB").save(f"{D}/5_chiusura.png")
