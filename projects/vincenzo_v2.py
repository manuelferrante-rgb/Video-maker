#!/usr/bin/env python3
"""Reel "Vincenzo" V2 (05/12/2026): dal montato V1 (vincenzo.py) cambia solo quello che chiede projects/vincenzo_v2.md.
Gancio uguale (160 KG + 57 KG DI PESO grande); su "un anno e mezzo di streetlifting" le alzate belle della Street 4
(muscle up + trazione); split cresceva/calendario come V1; squat su "record personale di totale"; nuova frase 5 e nuova
CTA da IMG_9616 (salvalo + programmazione in caption); "Il risultato:" e loop come V1. Voce 1,1x."""
import math, sys
import numpy as np
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_04dic"
P = f"{S}/IMG_9584.MOV"
P2 = f"{S}/IMG_9616.MOV"          # nuovo parlato 05/12: inquadratura piu' larga -> zoom 1,3
TRJ = {P: f"{S}/tr_parlato.json", P2: f"{S}/tr_9616.json"}
STACCO, MU, CHIN, SQUAT = (f"{S}/{n}.MOV" for n in ("IMG_5763", "IMG_5702", "IMG_5711", "IMG_5720"))
OUT = "/home/user/Video-maker/out/vincenzo"
SPV = 1.12                 # a 1,1x 21,25 s (il brief chiede 19-21)

PIECES = [
    (P, 14.0, 16.8, "A 16 anni | stacca tre volte / il suo peso corporeo.", "fix_a"),
    (P, 23.5, 25.27, "Un anno e mezzo / di streetlifting:", "fix_b"),
    (P, 25.74, 27.25, "lo stacco era solo / un complementare.", "fix_a", "fix_b"),
    (P, 71.24, 74.05, "Cresceva più del resto, | quindi abbiamo deciso / di testarlo in gara.", "fix_a"),
    (P, 85.75, 87.8, "Ma era due settimane dopo / quella di street."),
    (P, 136.6, 138.9, "Record personale / di totale.", "fix_a"),
    (P2, 3.1, 5.35, "Poi due settimane / solo per lo stacco:", "fix_a"),
    (P2, 5.55, 7.65, "volume giù, / intensità uguale.", "fix_a"),
    (P2, 27.6, 29.05, "160 chili.", "fix_a"),
    (P2, 50.75, 52.29, "Se anche tu hai / due gare vicine,", "fix_a", "fix_b", "nosplit"),
    (P2, 53.62, 54.32, "salvalo:", "fix_a", "fix_b", "nosplit"),
    (P2, 61.55, 63.95, "in caption ti ho scritto / tutta la programmazione.", "fix_a", "nosplit"),
    (P, 180.25, 181.2, "Il risultato:"),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.14)
G = vo.groups(VOICE)
(T_HOOK, T_ANNO, T_COMPL, T_CRESC, T_DUE, T_RECORD, T_POI, T_VOL, T_160, T_SEANCHE, T_SALVA, T_CAPT,
 T_RIS) = [g[0] for g in G]
T_END = TOTAL
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_57 = rt(15.4)              # "tre volte": compare "57 KG DI PESO"
T_DUESETT = rt(86.4)         # "due settimane": 14 GIORNI
T_TOT = rt(137.6)            # "di totale"
T_MUEND = (T_ANNO + T_CRESC) / 2          # muscle up | trazione, ~1,4 s l'una
SQ_EXTRA = 0.6               # lo squat arriva in piedi: sfora un po' su "Poi due settimane"
T_SQEND = T_POI + SQ_EXTRA

STACCO_SS = 26.3             # bilanciere gia' in salita
MU_SS, CHIN_SS = 17.3, 12.4  # muscle up: tirata, transizione e chiusura; trazione: tirata fino al mento sopra
SQUAT_SS = 40.65 - (T_SQEND - T_RECORD)   # squat che finisce in piedi (40,65)
LOCK_SS = 27.3               # stacco: solo la chiusura su "160 chili"
ST_Z, ST_C = 1.45, (500, 0)  # stacco zoomato e in alto: niente prato verde, gambe in basso
CAM_Y0 = 300                 # viso intero con la bocca nella meta' bassa
SQ_Z, SQ_C = 1.5, (470, 1000)
Z2, C2_SPLIT, C2_FULL = 1.3, (540, 1077), (540, 1000)   # IMG_9616 come IMG_9584


# ------------------------------------------------------------------ split
def dark_top():
    im = Image.new("RGB", (k.W, 960), (12, 14, 19))
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 10 * (1 - abs(y - 560) / 560))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_top()


def split_pre(fr, t):
    im = Image.new("RGB", (k.W, k.H))
    im.paste(DARK, (0, 0))
    im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
    ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return im


def cams(i0, i1, t_end, pre=None, z=(1.0, 1.0), c=(540, 860)):
    out = []
    for i in range(i0, i1 + 1):
        te = min(G[i + 1][0] if i + 1 < len(G) else t_end, t_end)
        for s in vo.cam_shots(G[i], te, sp=SPV, z0=z[0], z1=z[1], c=c):
            if pre:
                s["pre"] = pre
            out.append(s)
    return out


def trim(x, a, b):
    """Accorcia una ripresa in camera tenendo il labiale a tempo."""
    t0 = max(x["t0"], a)
    return dict(x, t0=t0, t1=min(x["t1"], b), ss=x["ss"] + (t0 - x["t0"]) * x.get("sp", SPV))


def shots():
    st = dict(z0=ST_Z, z1=ST_Z, c=ST_C)
    return ([dict(t0=0, t1=T_ANNO, src=STACCO, ss=STACCO_SS, **st),
             dict(t0=T_ANNO, t1=T_MUEND, src=MU, ss=MU_SS),
             dict(t0=T_MUEND, t1=T_CRESC, src=CHIN, ss=CHIN_SS)] +
            cams(3, 4, T_RECORD, pre=split_pre) +
            [dict(t0=T_RECORD, t1=T_SQEND, src=SQUAT, ss=SQUAT_SS, z0=SQ_Z, z1=SQ_Z, c=SQ_C)] +
            [trim(x, T_SQEND, T_160) for x in cams(6, 7, T_160, pre=split_pre, z=(Z2, Z2), c=C2_SPLIT)
             if x["t1"] > T_SQEND] +
            [dict(t0=T_160, t1=T_SEANCHE, src=STACCO, ss=LOCK_SS, **st)] +
            cams(9, 11, T_RIS, z=(Z2, Z2 * 1.04), c=C2_FULL) +
            [dict(t0=T_RIS, t1=T_END, src=STACCO, ss=STACCO_SS - (T_END - T_RIS), **st)])  # loop: riparte dal gancio


# ------------------------------------------------------------------ grafiche
F_BI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


def lab(txt, bg=k.BLACK, size=56, padx=24):
    return k.label_img(txt, bg, size=size, padx=padx)


def fixed(img, t0, t1, cx, cy, pop=True):
    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, cx, cy, k.pop((t - t0) / 0.28) if pop else 1)
    return fn


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109),
                            embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def with_emoji(lbl, ch):
    s = int(lbl.height * 0.72)
    e = emoji(ch, s)
    img = Image.new("RGBA", (lbl.width + 14 + s, lbl.height), (0, 0, 0, 0))
    img.alpha_composite(lbl, (0, 0)); img.alpha_composite(e, (lbl.width + 14, (lbl.height - s) // 2))
    return img


def hook_numbers():
    """160 KG dal primo fotogramma; sotto, su "tre volte", 57 KG DI PESO grande e leggibile."""
    big = lab("160 KG", k.ORANGE, size=96, padx=36)
    peso = lab("57 KG DI PESO", k.BLACK, size=66, padx=28)

    def fn(im, t):
        if t >= T_ANNO:
            return
        k.put(im, big, 540, 250)
        if t >= T_57:
            k.put(im, peso, 540, 250 + big.height / 2 + peso.height / 2 + 8, k.pop((t - T_57) / 0.28))
    return fn


def street_tags():
    top = lab("STREETLIFTING", k.BLACK, size=60)
    mu = lab("+3,75 KG MUSCLE UP", k.ORANGE, size=64, padx=26)
    ch = lab("+32,5 KG TRAZIONE", k.ORANGE, size=64, padx=26)

    def fn(im, t):
        if not (T_ANNO <= t < T_CRESC):
            return
        k.put(im, top, 540, 300, k.pop((t - T_ANNO) / 0.28))
        if t < T_MUEND:
            k.put(im, mu, 540, 1300, k.pop((t - T_ANNO) / 0.28))
        else:
            k.put(im, ch, 540, 1300, k.pop((t - T_MUEND) / 0.28))
    return fn


def squat_tags():
    sq = lab("110 KG SQUAT", k.ORANGE, size=64, padx=26)
    tot = lab("TOTALE 206,25 KG · PR", k.ORANGE, size=64, padx=26)

    def fn(im, t):
        if not (T_RECORD <= t < T_SQEND):
            return
        k.put(im, sq, 540, 1300, k.pop((t - T_RECORD) / 0.28))
        if t >= T_TOT:
            k.put(im, tot, 540, 330, k.pop((t - T_TOT) / 0.3))
    return fn


def lifts_chart(t0, t1, t_up):
    """5 righe: MUSCLE UP / TRAZIONE / DIP / SQUAT crescono piano (bianche), STACCO tratteggiata "complementare";
    da "Cresceva piu' del resto" la riga STACCO diventa arancio e corre oltre tutte le altre."""
    names = ["MUSCLE UP", "TRAZIONE", "DIP", "SQUAT", "STACCO"]
    ft = ImageFont.truetype(F_BI, 40)
    fts = ImageFont.truetype(F_BI, 30)
    full = lambda t: t >= t_up                 # nella seconda fase il grafico usa tutta la larghezza
    rows_y = [300 + 105 * i for i in range(5)]
    lens = [0.42, 0.48, 0.45, 0.5]

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.25)            # niente dissolvenza in uscita: il calendario entra subito (no buco)
        al = int(255 * a)
        xl = 70 if full(t) else 385
        xr = 1020
        L = xr - (xl + 235)

        def draw(d, P_, ss):
            for i, y in enumerate(rows_y):
                gx = xl + 235
                if i < 4:
                    g = k.ease_out((t - t0 - 0.1 - 0.08 * i) / 0.5)
                    d.line([P_(gx, y), P_(gx + L * lens[i] * g, y)], fill=(255, 255, 255, al), width=8 * ss)
                else:
                    if t < t_up:
                        g = k.ease_out((t - t0 - 0.45) / 0.4)
                        e = gx + L * 0.2 * g
                        x = gx
                        while x < e:
                            d.line([P_(x, y), P_(min(x + 16, e), y)], fill=(160, 166, 178, al), width=8 * ss)
                            x += 28
                    else:
                        g = k.ease_out((t - t_up) / 0.7)
                        e = gx + L * (0.2 + 0.76 * g)
                        d.line([P_(gx, y), P_(e, y)], fill=k.ORANGE + (al,), width=10 * ss)
                        d.polygon([P_(e + 26, y), P_(e, y - 16), P_(e, y + 16)], fill=k.ORANGE + (al,))
        k.aa(im, (xl, rows_y[0] - 40, xr + 40, rows_y[-1] + 40), draw)
        txt = Image.new("RGBA", (k.W, 600), (0, 0, 0, 0))
        dt = ImageDraw.Draw(txt)
        for i, (n, y) in enumerate(zip(names, rows_y)):
            col = k.ORANGE if (i == 4 and t >= t_up) else (255, 255, 255)
            dt.text((xl, y - 300 - 24 + 40), n, font=ft, fill=col + (al,))
        if t < t_up:
            dt.text((xl + 235 + L * 0.2 + 18, rows_y[4] - 300 - 17 + 40), "complementare", font=fts,
                    fill=(160, 166, 178, al))
        im.alpha_composite(txt, (0, 260))
    return fn

def calendario(t0, t1, t14):
    """Segno da ricordare: 27/06 GARA DI STREETLIFTING -> arco -> 11/07 GARA DI STACCO, "14 GIORNI" su "due settimane"."""
    l1 = lab("27/06", k.BLACK, size=84, padx=30)
    s1 = lab("GARA DI STREETLIFTING", k.BLACK, size=40, padx=18)
    l2 = lab("11/07", k.ORANGE, size=84, padx=30)
    s2 = lab("GARA DI STACCO", k.ORANGE, size=40, padx=18)
    g14 = lab("14 GIORNI", k.ORANGE, size=84, padx=34)
    xa, xb, y = 260, 820, 660

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = 1.0
        k.put(im, l1, xa, y, k.pop((t - t0) / 0.2), a)
        k.put(im, s1, xa, y + 100, k.pop((t - t0 - 0.05) / 0.2), a)
        pr = k.ease((t - t0 - 0.2) / 0.5)
        if pr > 0:
            def draw(d, P_, ss):
                n = 40
                pts = []
                for i in range(int(n * pr) + 1):
                    u = i / n
                    x = xa + (xb - xa) * u
                    yy = y - 60 - 230 * math.sin(math.pi * u)
                    pts.append(P_(x, yy))
                if len(pts) > 1:
                    d.line(pts, fill=(255, 255, 255, int(255 * a)), width=6 * ss, joint="curve")
            k.aa(im, (xa - 20, y - 320, xb + 20, y - 30), draw)
        if t >= t0 + 0.6:
            k.put(im, l2, xb, y, k.pop((t - t0 - 0.6) / 0.28), a)
            k.put(im, s2, xb, y + 100, k.pop((t - t0 - 0.65) / 0.28), a)
        if t >= t14:
            k.put(im, g14, (xa + xb) / 2, y - 340, k.pop((t - t14) / 0.3), a)
    return fn

def due_settimane(t0, t1, t_rule):
    """2 SETTIMANE -> STACCO e la regola da salvare, grande: VOLUME ↓ (barra bianca che scende) | INTENSITA' =
    (barra arancio ferma)."""
    head = lab("2 SETTIMANE → STACCO", k.BLACK, size=60)
    vol = k.label_img("VOLUME ↓", (255, 255, 255), size=66, padx=24, fg=(18, 18, 22))
    inten = lab("INTENSITÀ =", k.ORANGE, size=66, padx=24)
    xv, xi = 255, 790

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.2)
        k.put(im, head, 540, 300, k.pop((t - t0) / 0.28), a)
        if t >= t_rule:
            k.put(im, vol, xv, 440, k.pop((t - t_rule) / 0.3))
            k.put(im, inten, xi, 440, k.pop((t - t_rule - 0.25) / 0.3))
        g = k.ease((t - t0 - 0.1) / 0.6)
        by, bh, bw = 790, 260, 170

        def draw(d, P_, ss):
            v = bh * (0.95 - 0.6 * k.ease((t - t_rule) / 0.8)) * g if t >= t_rule else bh * 0.95 * g
            i = bh * 0.95 * g
            d.rounded_rectangle([P_(xv - bw / 2, by - v), P_(xv + bw / 2, by)], radius=int(10 * ss),
                                fill=(255, 255, 255, 230))
            d.rounded_rectangle([P_(xi - bw / 2, by - i), P_(xi + bw / 2, by)], radius=int(10 * ss),
                                fill=k.ORANGE + (255,))
        k.aa(im, (xv - bw, by - bh - 10, xi + bw, by + 4), draw)
    return fn



def big160(t0, t1):
    img = lab("160 KG", k.ORANGE, size=120, padx=44)
    return fixed(img, t0, t1, 540, 280)


def cta(t0, t1):
    a = with_emoji(lab("SALVALO", k.ORANGE, size=96, padx=36), "📌")
    sz = 46
    while True:                       # la riga piccola deve stare nella safe zone (x 60-1020)
        b = with_emoji(lab("PROGRAMMAZIONE COMPLETA IN CAPTION", k.BLACK, size=sz, padx=18), "👇")
        if b.width <= 940:
            break
        sz -= 1

    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, a, 540, 270, k.pop((t - t0) / 0.28))
            k.put(im, b, 540, 270 + a.height / 2 + b.height / 2 + 10, k.pop((t - t0 - 0.15) / 0.28))
    return fn


def sub_y(t):
    if (T_CRESC <= t < T_RECORD) or (T_SQEND <= t < T_160):
        return 885
    return 1480


def build():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    L = [hook_numbers(),
         street_tags(),
         lifts_chart(T_CRESC, T_DUE, T_CRESC),
         calendario(T_DUE, T_RECORD, T_DUESETT),
         squat_tags(),
         due_settimane(T_SQEND, T_160, T_VOL),
         big160(T_160, T_SEANCHE),
         cta(T_SEANCHE, T_RIS),
         vo.kara_layer(pages, y=sub_y, size=64, end=T_END, first_from=0.0)]
    sfx = [(0.0, "pop", 0.12), (T_57, "pop", 0.16), (T_ANNO, "swoosh", 0.1), (T_MUEND, "pop", 0.14),
           (T_CRESC, "comparsa", 0.15), (T_CRESC + 0.3, "trascina", 0.16), (T_DUE, "disegno", 0.18),
           (T_DUESETT, "pop", 0.2), (T_RECORD, "pop", 0.15), (T_TOT, "hit", 0.12), (T_SQEND, "comparsa", 0.15),
           (T_VOL, "pop", 0.18), (T_160, "pop", 0.22), (T_SEANCHE, "pop", 0.2)]
    out = f"{OUT}/vincenzo_v2.mp4"
    print("durata", round(TOTAL, 2), {n: round(x, 2) for n, x in zip(
        ["anno", "mu_end", "cresc", "due", "record", "sq_end", "poi", "vol", "160", "seanche", "salva", "capt", "ris"],
        [T_ANNO, T_MUEND, T_CRESC, T_DUE, T_RECORD, T_SQEND, T_POI, T_VOL, T_160, T_SEANCHE, T_SALVA, T_CAPT, T_RIS])})
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)


if __name__ == "__main__":
    build()
