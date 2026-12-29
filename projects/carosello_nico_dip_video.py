#!/usr/bin/env python3
"""Carosello FEED Nico "97,5 kg di dip" in VIDEO (V2, feedback di Manuel 29/12): 7 slide 1080x1350, ognuna un mp4 in
loop (Instagram accetta video nei caroselli). Fondo = tavola da disegno (carta + quadretti), video veri in cornice,
scritte come nel reel, grafici animati, poche parole. Collab con Nico.
Struttura (Manuel): 1 copertina che fa scorrere | 2 PRIMA (video maglia viola, spalle che salgono, si apre in risalita,
core poco stabile) | 3 PRIMA/OGGI in loop affiancati | 4 programmazione: grafico animato fino a STREET 4 97,5 +
settimana (lunedi' pesante, giovedi' leggero, a volte un terzo) | 5 focus panca (video + progressione/scarico) |
6 varianti: fermo in buca (linea tratteggiata sul gomito, spalla sotto) + loop in overloading | 7 IN GARA + CTA.
Clip (src_nico/b): i0134 gara 97,5 (14,3-16,7 s), n09 dip vecchio viola 256x480 (1,6-3,7), n03 fermo (25,5-28,9),
n05 loop (17,3-19,3), n02 panca (4,8-7,8). Uscita: out/carosello_nico_dip_video/slide_N.mp4 + slide_N.png (anteprima)."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/user/Video-maker"
SRC = f"{R}/src_nico/b"
OUT = f"{R}/out/carosello_nico_dip_video"
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1350, 30
NAVY, ARANCIO, INK, CARTA, GRIGIO = (20, 48, 79), (232, 102, 44), (38, 42, 50), (246, 244, 238), (120, 128, 140)
ANTON = f"{R}/models/Anton-Regular.ttf"
SERIF_I = f"{R}/assets/fonts/InstrumentSerif-Italic.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
BLACKI = INTER.format("BlackItalic")
F = lambda p, s: ImageFont.truetype(p, s)
N = 7
ONLY = [int(x) for x in sys.argv[1:]]          # es. "python3 ... 2 6" rifa solo le slide 2 e 6

CLIP = {  # nome: (file, inizio, durata, (cx, cy, zoom) sul fotogramma verticale 1080x1920)
    "gara": ("i0134.mov", 14.3, 2.4, (560, 960, 1.25)),
    "gara_cta": ("i0134.mov", 14.3, 2.4, (560, 900, 1.5)),
    "prima": ("n09.mp4", 1.6, 2.1, (600, 1000, 1.15)),
    "fermo": ("n03.mp4", 25.5, 3.4, (600, 880, 1.25)),
    "loop": ("n05.mp4", 17.3, 2.0, (560, 980, 1.2)),
    "panca": ("n02.mp4", 4.8, 3.0, (560, 760, 1.15)),
}
_cache = {}


def frames(name, w, h):
    """fotogrammi della clip ritagliati e scalati a w x h (lista di array RGB)"""
    key = (name, w, h)
    if key in _cache:
        return _cache[key]
    f, ss, dur, (cx, cy, z) = CLIP[name]
    s = max(w / 1080, h / 1920) * z
    cw, ch = w / s, h / s
    x0 = int(min(max(cx - cw / 2, 0), 1080 - cw)); y0 = int(min(max(cy - ch / 2, 0), 1920 - ch))
    vf = f"scale=1080:1920,crop={int(cw)}:{int(ch)}:{x0}:{y0},scale={w}:{h}:flags=lanczos,fps={FPS},unsharp=5:5:0.6"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", f"{SRC}/{f}", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    _cache[key] = [Image.fromarray(a) for a in arr]
    return _cache[key]


def carta():
    im = Image.new("RGB", (W, H), CARTA)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(0, W, 30)):
        d.line((x, 0, x, H), fill=(214, 222, 232) if i % 5 else (190, 202, 218), width=1)
    for i, y in enumerate(range(0, H, 30)):
        d.line((0, y, W, y), fill=(214, 222, 232) if i % 5 else (190, 202, 218), width=1)
    a = np.asarray(im).astype(np.int16) + np.random.default_rng(3).integers(-5, 6, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def testata(d, i, etichetta):
    d.text((60, 52), etichetta, font=F(INTER.format("Bold"), 26), fill=ARANCIO)
    d.text((W - 60, 52), f"{i}/{N}", font=F(INTER.format("SemiBold"), 26), fill=GRIGIO, anchor="ra")
    d.text((60, H - 70), "@_manuelferrante", font=F(INTER.format("SemiBold"), 26), fill=(110, 118, 130))
    for k in range(N):
        cx = W - 60 - (N - 1 - k) * 22
        r = 7 if k == i - 1 else 5
        d.ellipse((cx - r, H - 57 - r, cx + r, H - 57 + r), fill=ARANCIO if k == i - 1 else (190, 196, 205))


def cornice(sl, x, y, w, h, b=12):
    """cornice bianca con ombra (statica) per un riquadro video"""
    sh = Image.new("RGBA", (w + 2 * b + 40, h + 2 * b + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((20, 26, sh.width - 20, sh.height - 12), fill=(0, 0, 0, 75))
    sh = sh.filter(ImageFilter.GaussianBlur(11))
    sl.paste(sh, (x - b - 20, y - b - 20), sh)
    ImageDraw.Draw(sl).rectangle((x - b, y - b, x + w + b, y + h + b), fill="white")


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def freccia(d, p0, p1, curva=0.25, col=ARANCIO, w=5, frac=1.0):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cx, cy = mx - (y1 - y0) * curva, my + (x1 - x0) * curva
    n = max(2, int(40 * frac))
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
           for t in [k / 40 for k in range(n + 1)]]
    d.line(pts, fill=col, width=w, joint="curve")
    if frac >= 1:
        a = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
        for da in (2.6, -2.6):
            d.line((x1, y1, x1 + 26 * math.cos(a + da), y1 + 26 * math.sin(a + da)), fill=col, width=w)


def tratteggio(d, p0, p1, col=(255, 255, 255), w=5, step=16):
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


def etichetta_reel(d, xy, testo, fondo, size=34, alpha=1.0):
    """riquadro come le scritte del reel (Inter Black Italic, nero/arancio)"""
    if alpha <= 0:
        return
    f = F(BLACKI, size)
    bb = d.textbbox((0, 0), testo, font=f)
    x, y = xy
    off = int((1 - alpha) * 30)
    d.rectangle((x - off, y, x - off + bb[2] - bb[0] + 28, y + bb[3] - bb[1] + 22), fill=fondo)
    d.text((x - off + 14 - bb[0], y + 11 - bb[1]), testo, font=f, fill="white")


def render(i, base, dur, draw):
    """base: PIL statico; draw(img, d, t) aggiunge video e animazioni; salva mp4 + png a meta'"""
    n = int(round(dur * FPS))
    out = f"{OUT}/slide_{i}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(n):
        im = base.copy()
        draw(im, ImageDraw.Draw(im), k / FPS, k)
        p.stdin.write(im.tobytes())
        if k == int(n * 0.7):
            im.save(f"{OUT}/slide_{i}.png")
    p.stdin.close(); p.wait()
    print("slide", i, f"{dur:.1f}s")


def vid(name, w, h, k):
    fr = frames(name, w, h)
    return fr[k % len(fr)]


# ---------- 1. COPERTINA ----------
def s1():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 1, "CASO STUDIO  ·  DIP ZAVORRATO")
    y = titolo(d, (60, 120), [("97,5 KG", ARANCIO), ("DI DIP.", NAVY)], 150)
    d.text((64, y + 40), "Nico pesa 70 kg.", font=F(INTER.format("Bold"), 44), fill=INK)
    bx, by, bw, bh = 470, 470, 540, 720
    cornice(base, bx, by, bw, bh)
    nota(d, (64, 640), "Un anno e mezzo fa\nin buca non stava\nfermo.", 50, NAVY)
    nota(d, (64, 880), "Ti faccio vedere\ncosa abbiamo\ncambiato.", 50, ARANCIO)

    def draw(im, d, t, k):
        im.paste(vid("gara", bw, bh, k), (bx, by))
        freccia(d, (330, 1060), (450, 1000), -0.3, ARANCIO, 5, ease(t / 0.8))
        dx = 12 * math.sin(t * 2 * math.pi / 1.2)       # "scorri" che pulsa verso destra
        d.text((bx + bw - 10 + dx, by + bh + 24), "scorri  →", font=F(ANTON, 52), fill=NAVY, anchor="ra")
    render(1, base, 4.8, draw)


# ---------- 2. PRIMA ----------
def s2():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 2, "IL PUNTO DI PARTENZA")
    titolo(d, (60, 120), [("1 ANNO E MEZZO FA.", NAVY)], 92)
    d.text((64, 238), "Poco stabile: spalle e core.", font=F(INTER.format("SemiBold"), 38), fill=INK)
    bx, by, bw, bh = 110, 330, 640, 900
    cornice(base, bx, by, bw, bh)
    labels = [("SPALLE CHE SALGONO", ARANCIO, 0.3), ("SI APRE IN RISALITA", "black", 1.1), ("CORE POCO STABILE", ARANCIO, 1.9)]

    def draw(im, d, t, k):
        im.paste(vid("prima", bw, bh, k), (bx, by))
        etichetta_reel(d, (bx + 24, by + 24), "1 ANNO E MEZZO FA", "black", 30)
        for j, (lab, col, t0) in enumerate(labels):
            etichetta_reel(d, (bx + 24, by + bh - 230 + j * 72), lab, col, 34, ease((t - t0) / 0.35))
        nota(d, (790, 420), "le spalle\nsi alzano", 46)
        freccia(d, (820, 560), (bx + bw - 40, by + 300), 0.25, ARANCIO, 5, ease((t - 0.3) / 0.5))
        nota(d, (790, 760), "il busto\nsi apre\nmentre sale", 46)
        freccia(d, (820, 930), (bx + bw - 60, by + 520), -0.25, NAVY, 5, ease((t - 1.1) / 0.5))
    render(2, base, 4.2, draw)


# ---------- 3. PRIMA / OGGI ----------
def s3():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 3, "STESSA BUCA")
    titolo(d, (60, 120), [("ALTRO DIP.", NAVY)], 110)
    bw, bh, by = 450, 760, 320
    xs = [70, 560]
    for x in xs:
        cornice(base, x, by, bw, bh)
    for x, lab, col in [(xs[0], "PRIMA", GRIGIO), (xs[1], "OGGI", ARANCIO)]:
        d.rectangle((x, by + bh + 22, x + 190, by + bh + 88), fill=col)
        d.text((x + 95, by + bh + 55), lab, font=F(ANTON, 44), fill="white", anchor="mm")
    nota(d, (xs[0], by + bh + 108), "aperto e instabile", 44, GRIGIO)
    nota(d, (xs[1], by + bh + 108), "compatto, solidità\nscapolare", 44, NAVY)

    def draw(im, d, t, k):
        im.paste(vid("prima", bw, bh, k), (xs[0], by))
        im.paste(vid("gara", bw, bh, k), (xs[1], by))
    render(3, base, 4.8, draw)


# ---------- 4. PROGRAMMAZIONE ----------
def s4():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 4, "LA PROGRAMMAZIONE")
    titolo(d, (60, 120), [("DAI CARICHI LEGGERI", NAVY), ("ALLA GARA.", ARANCIO)], 86)
    ox, oy, gw, gh = 130, 760, 840, 380
    d.line((ox, oy, ox + gw, oy), fill=INK, width=4); d.line((ox, oy, ox, oy - gh), fill=INK, width=4)
    d.text((ox + gw, oy + 14), "mesi", font=F(INTER.format("SemiBold"), 28), fill=INK, anchor="ra")
    d.text((ox + 10, oy - gh - 40), "carico", font=F(INTER.format("SemiBold"), 28), fill=INK)
    d.rectangle((ox + 4, oy - gh, ox + 250, oy - 2), fill=(232, 238, 245))
    nota(d, (ox + 127, oy - 250), "carichi\nleggeri,\ntecnica", 38, NAVY, "ma")
    pts = [(ox, oy - 70), (ox + 250, oy - 85)]
    pts += [(ox + 250 + u * (gw - 290), oy - 85 - (u ** 1.5) * (gh - 120)) for u in [q / 40 for q in range(41)]]
    gg = ["L", "M", "M", "G", "V", "S", "D"]
    gy = 960
    tipi = {0: ("PESANTE", NAVY, 2.4), 3: ("LEGGERO", ARANCIO, 3.0), 5: ("A VOLTE", GRIGIO, 3.6)}

    def draw(im, d, t, k):
        f = ease(t / 2.0)
        m = max(2, int(len(pts) * f))
        d.line(pts[:m], fill=ARANCIO, width=8, joint="curve")
        x, y = pts[m - 1]
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=ARANCIO)
        if f >= 1:
            d.rounded_rectangle((x - 300, y - 92, x - 20, y - 28), 12, fill=NAVY)
            d.text((x - 160, y - 60), "STREET 4 · 97,5", font=F(ANTON, 40), fill="white", anchor="mm")
        for j, g in enumerate(gg):
            gx = 70 + j * 136
            on = j in tipi and t >= tipi[j][2]
            col = tipi[j][1] if on else "white"
            if j == 5 and on:
                d.rounded_rectangle((gx, gy, gx + 116, gy + 150), 18, outline=GRIGIO, width=4, fill=(236, 238, 242))
                tratteggio(d, (gx + 10, gy + 6), (gx + 106, gy + 6), GRIGIO, 3, 8)
            else:
                d.rounded_rectangle((gx, gy, gx + 116, gy + 150), 18, outline=INK, width=3, fill=col)
            d.text((gx + 58, gy + 22), g, font=F(ANTON, 58), fill="white" if on and j != 5 else INK, anchor="ma")
            if on:
                d.text((gx + 58, gy + 120), tipi[j][0], font=F(INTER.format("Bold"), 17),
                       fill="white" if j != 5 else GRIGIO, anchor="mm")
        if t >= 2.4:
            nota(d, (70, gy + 175), "un dip pesante e uno leggero, a volte anche un terzo", 42, NAVY)
    render(4, base, 6.0, draw)


# ---------- 5. PANCA ----------
def s5():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 5, "IL TRANSFER")
    titolo(d, (60, 120), [("FOCUS SULLA PANCA.", NAVY)], 92)
    d.text((64, 238), "Fino a 3 panche a settimana, anche con la board.", font=F(INTER.format("SemiBold"), 34), fill=INK)
    bx, by, bw, bh = 70, 330, 520, 760
    cornice(base, bx, by, bw, bh)
    cx0, cy0 = 640, 1060                      # mini grafico settimane
    d.line((cx0, cy0, cx0 + 380, cy0), fill=INK, width=3)
    nota(d, (cx0, 360), "progressione\nnelle settimane,", 44, NAVY)
    nota(d, (cx0, 470), "poi scarico\nvicino alla gara", 44, ARANCIO)
    hs = [150, 190, 230, 270, 310, 150]

    def draw(im, d, t, k):
        im.paste(vid("panca", bw, bh, k), (bx, by))
        for j, hh in enumerate(hs):
            f = ease((t - 0.3 - j * 0.35) / 0.4)
            if f <= 0:
                continue
            x = cx0 + 10 + j * 62
            col = ARANCIO if j == 5 else NAVY
            d.rectangle((x, cy0 - hh * f, x + 44, cy0), fill=col)
        if t > 2.6:
            d.text((cx0 + 10 + 5 * 62 + 22, cy0 + 14), "scarico", font=F(INTER.format("Bold"), 20), fill=ARANCIO, anchor="ma")
            nota(d, (cx0, 640), "per il transfer\nsul dip", 50, NAVY)
    render(5, base, 6.0, draw)


# ---------- 6. VARIANTI ----------
def s6():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 6, "LE VARIANTI")
    titolo(d, (60, 120), [("DOVE FACEVA PIÙ FATICA.", NAVY)], 80)
    bw, bh, by = 450, 720, 300
    xs = [70, 560]
    for x in xs:
        cornice(base, x, by, bw, bh)
    for x, lab in [(xs[0], "FERMO IN BUCA"), (xs[1], "LOOP IN OVERLOADING")]:
        d.text((x, by + bh + 26), lab, font=F(ANTON, 46), fill=NAVY)
    nota(d, (xs[0], by + bh + 90), "fermo, niente rimbalzo:\nla spalla sotto il gomito", 40, NAVY)
    nota(d, (xs[1], by + bh + 90), "migliora la parte\nfinale della chiusura", 40, NAVY)
    EY = 0.21      # altezza del gomito in buca nel riquadro del fermo (frazione), verificata sul fotogramma

    def draw(im, d, t, k):
        im.paste(vid("fermo", bw, bh, k), (xs[0], by))
        im.paste(vid("loop", bw, bh, k), (xs[1], by))
        tc = (k % len(frames("fermo", bw, bh))) / FPS
        if 0.55 < tc < 3.0:                    # durante il fermo: linea tratteggiata all'altezza del gomito
            y = by + bh * EY
            tratteggio(d, (xs[0] + 10, y), (xs[0] + bw - 10, y), (255, 255, 255), 5)
            etichetta_reel(d, (xs[0] + 16, by + 20), "FERMO", ARANCIO, 32)
            d.text((xs[0] + bw - 16, y - 12), "gomito", font=F(INTER.format("Bold"), 24), fill="white", anchor="rb")
    render(6, base, 6.8, draw)


# ---------- 7. GARA + CTA ----------
def s7():
    base = carta(); d = ImageDraw.Draw(base)
    testata(d, 7, "IN GARA")
    titolo(d, (60, 120), [("IN GARA.", NAVY)], 110)
    nota(d, (64, 262), "Salvalo e usalo per la tua programmazione.", 46, ARANCIO)
    bx, by, bw, bh = 300, 360, 480, 600
    cornice(base, bx, by, bw, bh)

    def draw(im, d, t, k):
        im.paste(vid("gara_cta", bw, bh, k), (bx, by))
        s = 1 + 0.03 * math.sin(t * 2 * math.pi / 1.2)
        bw2, bh2 = 760 * s, 110 * s
        cx, cy = W / 2, 1105
        d.rounded_rectangle((cx - bw2 / 2, cy - bh2 / 2, cx + bw2 / 2, cy + bh2 / 2), 26, fill=NAVY)
        d.text((cx, cy), "COMMENTA  DIP", font=F(ANTON, int(58 * s)), fill="white", anchor="mm")
        dy = 10 * math.sin(t * 2 * math.pi / 0.9)
        freccia(d, (900, 1010 + dy - 40), (cx + bw2 / 2 - 20, cy - bh2 / 2 - 8 + dy / 2), 0.3)
        nota(d, (cx, 1185), "e ti mando le varianti che abbiamo usato", 42, INK, "ma")
    render(7, base, 4.8, draw)


for i, fn in enumerate([s1, s2, s3, s4, s5, s6, s7], 1):
    if not ONLY or i in ONLY:
        fn()
ims = [Image.open(f"{OUT}/slide_{i}.png") for i in range(1, N + 1) if os.path.exists(f"{OUT}/slide_{i}.png")]
sheet = Image.new("RGB", (4 * 432 + 50, 2 * 540 + 30), (60, 60, 60))
for k, s in enumerate(ims):
    sheet.paste(s.resize((432, 540)), (10 + (k % 4) * 442, 10 + (k // 4) * 550))
sheet.save(f"{OUT}/anteprima.png")
