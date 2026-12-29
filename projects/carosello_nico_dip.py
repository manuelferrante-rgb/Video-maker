#!/usr/bin/env python3
"""Carosello FEED "97,5 kg di dip pesandone 70" (Nico, caso studio, 29/12/2026): 8 slide 1080x1350, collab con Nico.
Stile richiesto da Manuel: pagina bianca come una tavola da disegno (carta + quadretti), foto vere in riquadri con
linee tecniche e annotazioni "a mano", grafici, poche parole. Spunto di impaginazione: carosello di filippo_dalbero
(DXMp4d0CN6w): carta chiara, foto incorniciate, frecce scritte a mano.
Fotogrammi: gara 97,5 (out/cover_dip_nico/k_16.0 chiusura, b_15.1 buca), dip vecchio (o_4.8), fermo in buca
(src_nico/b/n03.mp4 ~26 s), loop in overloading (src_nico/b/n05.mp4 21 s). Fatti dallo script di Manuel
(projects/script_gara_nico_elia.md, sez. 1). Uscita: out/carosello_nico_dip/slide_1..8.png + anteprima.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/user/Video-maker"
OUT = f"{R}/out/carosello_nico_dip"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
NAVY, ARANCIO, INK, CARTA = (20, 48, 79), (232, 102, 44), (38, 42, 50), (246, 244, 238)
ANTON = f"{R}/models/Anton-Regular.ttf"
SERIF_I = f"{R}/assets/fonts/InstrumentSerif-Italic.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
F = lambda p, s: ImageFont.truetype(p, s)
N = 8
FR = {
    "gara": f"{R}/out/cover_dip_nico/k_16.0.png",
    "buca": f"{R}/out/cover_dip_nico/b_15.1.png",
    "prima": f"{R}/out/cover_dip_nico/o_4.8.png",
    "fermo": f"{OUT}/fr/fermo.png",
    "loop": f"{OUT}/fr/loop.png",
}


def carta():
    """foglio da disegno: carta chiara, quadretti fini, linee maestre ogni 5, grana leggera"""
    im = Image.new("RGB", (W, H), CARTA)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(0, W, 30)):
        d.line((x, 0, x, H), fill=(214, 222, 232) if i % 5 else (190, 202, 218), width=1)
    for i, y in enumerate(range(0, H, 30)):
        d.line((0, y, W, y), fill=(214, 222, 232) if i % 5 else (190, 202, 218), width=1)
    rng = np.random.default_rng(3)
    a = np.asarray(im).astype(np.int16) + rng.integers(-5, 6, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def testata(d, i, etichetta):
    d.text((60, 52), etichetta, font=F(INTER.format("Bold"), 26), fill=ARANCIO)
    d.text((W - 60, 52), f"{i}/{N}", font=F(INTER.format("SemiBold"), 26), fill=(120, 128, 140), anchor="ra")
    d.text((60, H - 70), "@_manuelferrante", font=F(INTER.format("SemiBold"), 26), fill=(110, 118, 130))
    for k in range(N):
        cx = W - 60 - (N - 1 - k) * 22
        r = 7 if k == i - 1 else 5
        d.ellipse((cx - r, H - 57 - r, cx + r, H - 57 + r), fill=ARANCIO if k == i - 1 else (190, 196, 205))


def foto(name, box, crop=None, bw=False):
    """riquadro foto con cornice bianca e ombra: box=(x,y,w,h); crop=(cx,cy,zoom) sul fotogramma 1080x1920"""
    x, y, w, h = box
    im = Image.open(FR[name]).convert("RGB")
    if im.size != (1080, 1920):
        im = im.resize((1080, 1920), Image.LANCZOS)
    cx, cy, z = crop or (540, 960, 1.0)
    s = max(w / 1080, h / 1920) * z
    cw, ch = w / s, h / s
    x0 = min(max(cx - cw / 2, 0), 1080 - cw)
    y0 = min(max(cy - ch / 2, 0), 1920 - ch)
    ph = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    ph = ph.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    if bw:
        ph = ph.convert("L").convert("RGB")
    mapf = lambda px, py: (x + (px - x0) * s, y + (py - y0) * s)   # coordinate fotogramma -> slide
    return ph, mapf


def incolla(sl, ph, x, y, bordo=12):
    sh = Image.new("RGBA", (ph.width + 2 * bordo + 30, ph.height + 2 * bordo + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((15, 20, sh.width - 15, sh.height - 10), fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    sl.paste(sh, (x - bordo - 15, y - bordo - 15), sh)
    ImageDraw.Draw(sl).rectangle((x - bordo, y - bordo, x + ph.width + bordo, y + ph.height + bordo), fill="white")
    sl.paste(ph, (x, y))


def freccia(d, p0, p1, curva=0.25, col=ARANCIO, w=5):
    """freccia a mano: curva di Bezier quadratica + punta"""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cx, cy = mx - (y1 - y0) * curva, my + (x1 - x0) * curva
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
           for t in [k / 40 for k in range(41)]]
    d.line(pts, fill=col, width=w, joint="curve")
    a = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
    for da in (2.6, -2.6):
        d.line((x1, y1, x1 + 26 * math.cos(a + da), y1 + 26 * math.sin(a + da)), fill=col, width=w)


def cerchio(d, c, r, col=ARANCIO, w=5):
    """cerchio tracciato a mano (un po' irregolare, chiude oltre l'inizio)"""
    random.seed(int(c[0] + c[1]))
    pts = []
    for k in range(70):
        t = k / 60 * 2 * math.pi - 0.4
        rr = r * (1 + 0.04 * math.sin(3 * t) + random.uniform(-0.01, 0.01))
        pts.append((c[0] + rr * math.cos(t), c[1] + rr * 0.9 * math.sin(t)))
    d.line(pts, fill=col, width=w, joint="curve")


def tratteggio(d, p0, p1, col=(255, 255, 255), w=4, step=16):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    for k in range(0, int(L), step * 2):
        a, b = k / L, min(1, (k + step) / L)
        d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=col, width=w)


def nota(d, xy, testo, size=46, col=NAVY, anchor="la"):
    d.multiline_text(xy, testo, font=F(SERIF_I, size), fill=col, spacing=4, anchor=anchor)


def titolo(d, xy, righe, size=96):
    x, y = xy
    for testo, col in righe:
        d.text((x, y), testo, font=F(ANTON, size), fill=col)
        y += int(size * 1.08)
    return y


slides = []

# 1. COPERTINA
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 1, "CASO STUDIO  ·  DIP ZAVORRATO")
y = titolo(d, (60, 120), [("97,5 KG", ARANCIO), ("DI DIP.", NAVY)], 150)
d.text((64, y + 40), "Nico pesa 70 kg.", font=F(INTER.format("Bold"), 44), fill=INK)
ph, mp = foto("gara", (430, 560, 560, 660), crop=(560, 980, 1.25))
incolla(sl, ph, 470, 560)
d = ImageDraw.Draw(sl)
nota(d, (70, 760), "in gara,\ncon\nmargine", 56)
freccia(d, (190, 960), (450, 1010), 0.3)
nota(d, (70, 1150), "come ci siamo\narrivati", 50, ARANCIO)
freccia(d, (250, 1262), (400, 1262), -0.2)
slides.append(sl)

# 2. IL PRIMA
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 2, "IL PUNTO DI PARTENZA")
titolo(d, (60, 120), [("1 ANNO E MEZZO FA.", NAVY)], 92)
d.text((64, 238), "Il carico c'era. La posizione no.", font=F(INTER.format("SemiBold"), 38), fill=INK)
ph, mp = foto("prima", (110, 330, 700, 860), crop=(470, 900, 1.35))
incolla(sl, ph, 110, 330)
d = ImageDraw.Draw(sl)
cerchio(d, mp(760, 960), 120)
freccia(d, (880, 560), (mp(760, 960)[0] + 60, mp(760, 960)[1] - 100), -0.3)
nota(d, (838, 430), "gomiti\naperti", 52)
freccia(d, (880, 1010), (mp(640, 800)[0] + 40, mp(640, 800)[1] + 10), 0.3, NAVY)
nota(d, (830, 1040), "spalle\ninstabili", 52)
slides.append(sl)

# 3. PRIMA / OGGI nella stessa buca
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 3, "STESSA BUCA")
titolo(d, (60, 120), [("ALTRO DIP.", NAVY)], 110)
for k, (nm, crop, lab, col) in enumerate([("prima", (470, 880, 1.45), "PRIMA", (120, 128, 140)),
                                          ("buca", (610, 880, 1.45), "OGGI", ARANCIO)]):
    x = 60 + k * 500
    ph, mp = foto(nm, (x + 10, 330, 460, 760), crop=crop)
    incolla(sl, ph, x + 10, 330)
    d = ImageDraw.Draw(sl)
    d.rectangle((x + 10, 1112, x + 10 + 190, 1178), fill=col)
    d.text((x + 105, 1145), lab, font=F(ANTON, 44), fill="white", anchor="mm")
nota(d, (290, 1196), "aperto e instabile", 44, (110, 118, 130), "ma")
nota(d, (790, 1196), "compatto, spalle ferme", 44, NAVY, "ma")
slides.append(sl)

# 4. STEP 01: prima la tecnica (grafico carico/tempo)
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 4, "STEP 01")
titolo(d, (60, 120), [("PRIMA LA TECNICA.", NAVY), ("POI IL CARICO.", ARANCIO)], 92)
ox, oy, gw, gh = 140, 1080, 820, 560          # assi del grafico
d.line((ox, oy, ox + gw, oy), fill=INK, width=4); d.line((ox, oy, ox, oy - gh), fill=INK, width=4)
d.text((ox + gw, oy + 16), "mesi", font=F(INTER.format("SemiBold"), 30), fill=INK, anchor="ra")
d.text((ox - 20, oy - gh - 10), "carico", font=F(INTER.format("SemiBold"), 30), fill=INK, anchor="rb")
pts = [(ox, oy - 120), (ox + 300, oy - 140)]
pts += [(ox + 300 + t * (gw - 330), oy - 140 - (t ** 1.4) * (gh - 190)) for t in [k / 20 for k in range(21)]]
d.rectangle((ox + 4, oy - gh, ox + 300, oy - 2), fill=(232, 238, 245))
d.line(pts, fill=ARANCIO, width=8, joint="curve")
d.ellipse((pts[-1][0] - 14, pts[-1][1] - 14, pts[-1][0] + 14, pts[-1][1] + 14), fill=ARANCIO)
nota(d, (ox + 150, oy - 330), "carichi\nleggeri,\nsolo\nesecuzione", 44, NAVY, "ma")
nota(d, (pts[-1][0] - 20, pts[-1][1] - 70), "97,5", 64, ARANCIO, "ra")
slides.append(sl)

# 5. STEP 02: fermo in buca
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 5, "STEP 02")
titolo(d, (60, 120), [("FERMO IN BUCA.", NAVY)], 100)
d.text((64, 244), "Dove faceva più fatica a restare compatto.", font=F(INTER.format("SemiBold"), 36), fill=INK)
ph, mp = foto("fermo", (110, 330, 640, 860), crop=(640, 900, 1.3))
incolla(sl, ph, 110, 330)
d = ImageDraw.Draw(sl)
tratteggio(d, mp(520, 860), mp(1000, 860))
cerchio(d, mp(760, 780), 120)
freccia(d, (880, 560), (mp(760, 780)[0] + 110, mp(760, 780)[1] - 60), -0.35)
nota(d, (800, 420), "fermo,\nniente\nrimbalzo", 52)
nota(d, (790, 1000), "gomiti\nvicini\nal corpo", 50, NAVY)
slides.append(sl)

# 6. STEP 03: loop in overloading
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 6, "STEP 03")
titolo(d, (60, 120), [("LOOP IN OVERLOADING.", NAVY)], 88)
d.text((64, 232), "Più carico in chiusura, dove serviva.", font=F(INTER.format("SemiBold"), 36), fill=INK)
ph, mp = foto("loop", (110, 330, 640, 860), crop=(560, 1000, 1.2))
incolla(sl, ph, 110, 330)
d = ImageDraw.Draw(sl)
cerchio(d, mp(560, 1000), 130)
freccia(d, (880, 600), (mp(560, 1000)[0] + 120, mp(560, 1000)[1] - 70), -0.3)
nota(d, (800, 470), "elastico\nsul collo", 52)
nota(d, (790, 1000), "ti aiuta\nin chiusura:\nabitui il corpo\na pesi più alti", 44, NAVY)
slides.append(sl)

# 7. LA SETTIMANA
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 7, "LA SETTIMANA")
titolo(d, (60, 120), [("UN DIP PESANTE.", NAVY), ("UNO LEGGERO.", ARANCIO)], 96)
gg = ["L", "M", "M", "G", "V", "S", "D"]
tipo = {0: ("PESANTE", NAVY), 3: ("LEGGERO", ARANCIO)}
for k, g in enumerate(gg):
    x = 70 + k * 136
    d.rounded_rectangle((x, 470, x + 116, 640), 18, outline=INK, width=3, fill="white")
    d.text((x + 58, 500), g, font=F(ANTON, 60), fill=INK, anchor="ma")
    if k in tipo:
        lab, col = tipo[k]
        d.rounded_rectangle((x + 8, 590, x + 108, 628), 10, fill=col)
        d.text((x + 58, 609), lab, font=F(INTER.format("Bold"), 17), fill="white", anchor="mm")
nota(d, (70, 700), "a volte anche un terzo", 44, (110, 118, 130))
d.line((70, 820, W - 70, 820), fill=(190, 202, 218), width=3)
d.text((70, 860), "E IL PETTORALE?", font=F(ANTON, 60), fill=NAVY)
nota(d, (70, 950), "dava fastidio: niente forzature.\npanca con la board e volume leggero,\npoi panca più pesante vicino alla gara.", 46, INK)
slides.append(sl)

# 8. LA GARA + CTA
sl = carta(); d = ImageDraw.Draw(sl)
testata(d, 8, "IL RISULTATO")
titolo(d, (60, 120), [("IN GARA.", NAVY)], 110)
for k, (kg, ok) in enumerate([("87", True), ("95", True), ("97,5", True)]):
    x = 70 + k * 330
    d.rounded_rectangle((x, 300, x + 290, 470), 20, fill=ARANCIO if k == 2 else "white", outline=INK, width=3)
    d.text((x + 145, 330), kg, font=F(ANTON, 96), fill="white" if k == 2 else NAVY, anchor="ma")
    if k < 2:
        d.line((x + 296, 385, x + 334, 385), fill=INK, width=4)
        d.line((x + 322, 373, x + 334, 385, x + 322, 397), fill=INK, width=4)
nota(d, (W / 2, 500), "ogni prova meglio della precedente", 48, NAVY, "ma")
ph, mp = foto("gara", (330, 590, 420, 440), crop=(560, 900, 1.6))
incolla(sl, ph, 330, 590)
d = ImageDraw.Draw(sl)
d.rounded_rectangle((90, 1080, W - 90, 1180), 24, fill=NAVY)
d.text((W / 2, 1103), "COMMENTA  DIP", font=F(ANTON, 56), fill="white", anchor="ma")
nota(d, (W / 2, 1196), "e ti mando le varianti che abbiamo usato  ·  salvalo", 36, INK, "ma")
slides.append(sl)

for k, s in enumerate(slides):
    s.save(f"{OUT}/slide_{k + 1}.png")
sheet = Image.new("RGB", (4 * 432 + 50, 2 * 540 + 30), (60, 60, 60))
for k, s in enumerate(slides):
    sheet.paste(s.resize((432, 540)), (10 + (k % 4) * 442, 10 + (k // 4) * 550))
sheet.save(f"{OUT}/anteprima.png")
print(OUT)
