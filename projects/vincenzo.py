#!/usr/bin/env python3
"""Reel "Vincenzo: 16 anni, 160 kg di stacco" (04/12/2026). Brief: projects/vincenzo_editor.md (dati:
projects/vincenzo_stacco.md, copertina gia' fatta: cover_vincenzo.py). Girato `src_04dic/` (Drive parlati 04/12).
Voce IMG_9584 a 1,12x (a 1,1x 21,2 s; il brief chiede max 21): tolti "all'inizio", "per divertirsi", "Undici settimane",
"gestendo l'intensita'", "per il tuo caso" e tutti i "ripeto"; prese le seconde take dove ripete."""
import math, sys
import numpy as np
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_04dic"
P = f"{S}/IMG_9584.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
STACCO, MU, CHIN, SQUAT, ELASTICO, SQ_INIZI = (f"{S}/{n}.MOV" for n in ("IMG_5763", "IMG_5702", "IMG_5711", "IMG_5720",
                                                                        "IMG_3113", "IMG_2994"))
OUT = "/home/user/Video-maker/out/vincenzo"
SPV = 1.1

PIECES = [
    (P, 14.0, 16.8, "A 16 anni | stacca tre volte / il suo peso corporeo.", "fix_a"),
    (P, 23.5, 25.27, "Un anno e mezzo / di streetlifting:", "fix_b"),
    (P, 25.74, 27.25, "lo stacco era solo / un complementare.", "fix_a", "fix_b"),
    (P, 71.24, 74.05, "Cresceva più del resto, | quindi abbiamo deciso / di testarlo in gara.", "fix_a"),
    (P, 85.75, 87.8, "Ma era due settimane dopo / quella di street."),
    (P, 136.6, 138.9, "record personale / di totale.", "fix_a"),
    (P, 146.85, 149.42, "E dopo solo / due settimane, | gestendo / l'intensità,", "fix_b"),
    (P, 149.53, 151.5, "160 kg di stacco.", "fix_a"),
    (P, 175.41, 179.6, "Se vuoi una programmazione / così, per il tuo caso, | scrivi PROGRAMMAZIONE / in DM.", "fix_a", "nosplit"),
    (P, 180.25, 181.2, "Il risultato:"),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.14)
G = vo.groups(VOICE)
(T_HOOK, T_ANNO, T_COMPL, T_CRESC, T_DUE, T_RECORD, T_DOPO, T_160, T_SEVUOI, T_RIS) = [g[0] for g in G]
T_END = TOTAL
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_57 = rt(15.4)              # "tre volte": compare "57 KG DI PESO"
T_DUESETT = rt(86.4)         # "due settimane": 14 GIORNI
T_STREET4 = rt(87.45)        # "di street": partono subito le alzate della gara (Manuel 04/12)
CHIN_D, SQUAT_D = 0.9, 1.25  # trazione fino alla chiusura, squat fino in piedi (Manuel 04/12)
T_LEND = T_STREET4 + CHIN_D + SQUAT_D   # le alzate sforano un po' su "E dopo solo..."
T_DROP = T_160 + 0.45        # lo stacco entra un po' dopo "160" (la scheda 2 settimane resta di piu')
T_CAM2 = rt(177.47)          # Manuel torna in camera solo su "scrivi PROGRAMMAZIONE in DM"
T_TOT = rt(137.6)            # "di totale": TOTALE 206,25 KG PR

STACCO_SS = 26.3             # bilanciere gia' in salita
ELASTICO_SS = 21.9               # gia' in tirata (Manuel: sempre movimento)
SQ_INIZI_SS = 30.7           # squat degli inizi (rack, 256x480)
CHIN_SS = 12.85              # trazione: fine della tirata e mento sopra (Manuel 04/12: solo la parte finale)
SQUAT_SS = 39.6              # squat: la grindata in salita
DROP_SS = 28.2               # stacco: chiusura e bilanciere buttato giu' su "160 kg di stacco"
ST_Z, ST_C = 1.45, (500, 0)  # stacco zoomato e in alto: niente prato verde, gambe in basso
CAM_Y0 = 300                 # viso intero con la bocca nella meta' bassa
SQ_Z, SQ_C = 1.5, (470, 1000)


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


def cams(i0, i1, t_end, pre=None, z1=1.0):
    out = []
    for i in range(i0, i1 + 1):
        te = G[i + 1][0] if i + 1 < len(G) else t_end
        te = min(te, t_end)
        for s in vo.cam_shots(G[i], te, sp=SPV, z0=1.0, z1=z1, c=(540, 860)):
            if pre:
                s["pre"] = pre
            out.append(s)
    return out


def trim(x, a, b):
    """Accorcia una ripresa in camera tenendo il labiale a tempo: se l'inizio slitta, slitta anche il punto nel file."""
    t0 = max(x["t0"], a)
    return dict(x, t0=t0, t1=min(x["t1"], b), ss=x["ss"] + (t0 - x["t0"]) * x.get("sp", SPV))


def shots():
    d5 = CHIN_D
    tm = (T_ANNO + T_CRESC) / 2
    st = dict(z0=ST_Z, z1=ST_Z, c=ST_C)
    return ([dict(t0=0, t1=T_ANNO, src=STACCO, ss=STACCO_SS, **st),
             dict(t0=T_ANNO, t1=tm, src=SQ_INIZI, ss=SQ_INIZI_SS, z0=1.35, z1=1.35, c=(600, 700)),           # gli inizi: squat
             dict(t0=tm, t1=T_CRESC, src=ELASTICO, ss=ELASTICO_SS)] +        # gli inizi: trazioni con l'elastico
            cams(3, 4, T_STREET4, pre=split_pre) +
            [dict(t0=T_STREET4, t1=T_STREET4 + d5, src=CHIN, ss=CHIN_SS),
             dict(t0=T_STREET4 + d5, t1=T_LEND, src=SQUAT, ss=SQUAT_SS, z0=SQ_Z, z1=SQ_Z, c=SQ_C)] +
            [trim(x, T_LEND, T_DROP) for x in cams(6, 7, T_DROP, pre=split_pre) if x["t1"] > T_LEND and x["t0"] < T_DROP] +
            [dict(t0=T_DROP, t1=T_CAM2, src=STACCO, ss=DROP_SS, **st)] +
            [trim(x, T_CAM2, T_RIS) for x in cams(8, 8, T_RIS, z1=1.05) if x["t1"] > T_CAM2] +
            [dict(t0=T_RIS, t1=T_END, src=STACCO, ss=STACCO_SS - (T_END - T_RIS), **st)])  # loop: riparte dal gancio


# ------------------------------------------------------------------ grafiche
F_BI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
F_SERIF_I = "/home/user/Video-maker/assets/fonts/InstrumentSerif-Italic.ttf"


def lab(txt, bg=k.BLACK, size=56, padx=24):
    return k.label_img(txt, bg, size=size, padx=padx)


def fixed(img, t0, t1, cx, cy, pop=True):
    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, cx, cy, k.pop((t - t0) / 0.28) if pop else 1)
    return fn


def hook_numbers():
    """Centrati sopra la testa (stacco zoomato e spostato in basso): 160 KG dal primo fotogramma, poi
    "3 VOLTE IL PESO CORPOREO" su "tre volte"."""
    big = lab("160 KG", k.ORANGE, size=HOOK_SIZE, padx=34)
    l1, l2 = lab("3 VOLTE IL", k.BLACK, size=40, padx=16), lab("PESO CORPOREO", k.BLACK, size=40, padx=16)
    pw = max(l1.width, l2.width)
    peso = Image.new("RGBA", (pw, big.height), (0, 0, 0, 255))
    peso.alpha_composite(l1, (0, big.height // 2 - l1.height + 4)); peso.alpha_composite(l2, (0, big.height // 2 - 4))
    gap = 10
    x_big = 540 - (big.width + gap + pw) / 2 + big.width / 2      # i due blocchi affiancati, centrati, sopra la testa
    x_peso = x_big + big.width / 2 + gap + pw / 2

    def fn(im, t):
        if t >= T_ANNO:
            return
        k.put(im, big, x_big, HOOK_Y)
        if t >= T_57:
            k.put(im, peso, x_peso, HOOK_Y, k.pop((t - T_57) / 0.28))
    return fn


HOOK_SIZE, HOOK_Y = 92, 258


def inizi_label(t0, t1):
    img = lab("GLI INIZI", k.BLACK, size=52)
    return fixed(img, t0, t1, 540, 330)


def elastico_box(t0, t1):
    """Riquadro arrotondato con le trazioni con l'elastico di maggio 2025 (video piccolo 256x480), didascalia corsiva."""
    st = {}
    bw, bh, x0, y0 = 300, 534, 50, 260
    try:
        ft = ImageFont.truetype(F_SERIF_I, 44)
    except OSError:
        ft = ImageFont.truetype(F_BI, 34)

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        if "c" not in st:
            st["c"] = k.Clip(ELASTICO, ELASTICO_SS, round((t1 - t0) * k.FPS) + 4, fit="cover")
        fr = st["c"].read().resize((bw, bh), Image.LANCZOS)
        a = k.ease((t - t0) / 0.2) * (1 - k.ease((t - (t1 - 0.15)) / 0.15))
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=26, fill=int(255 * a))
        box = fr.convert("RGBA"); box.putalpha(m)
        im.alpha_composite(box, (x0, y0))
        # cornice, fascia e didascalia su un livello a parte: sfumano insieme al video (niente cornice vuota)
        ov = Image.new("RGBA", (bw + 4, bh + 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([2, bh + 2 - 90, bw + 2, bh + 2], fill=(0, 0, 0, 120))
        cm = Image.new("L", ov.size, 0)
        ImageDraw.Draw(cm).rounded_rectangle([2, 2, bw + 1, bh + 1], radius=26, fill=255)
        ov.putalpha(Image.fromarray((np.asarray(ov.split()[3]) * (np.asarray(cm) > 0)).astype(np.uint8)))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle([2, 2, bw + 2, bh + 2], radius=26, outline=(255, 255, 255, 255), width=3)
        d.text((24, bh + 2 - 74), "maggio 2025", font=ft, fill=(255, 255, 255, 255))
        ov.putalpha(ov.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(ov, (x0 - 2, y0 - 2))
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


def street4_overlay(t0, t1):
    """Sulle alzate della gara: barra fissa "9 SETTIMANE -> GARA DI STREETLIFTING" con VOLUME | INTENSITA' e una riga
    STACCO bassa (dosato). Messa a meta' schermo perche' il muscle up occupa la parte alta."""
    head = lab("9 SETTIMANE → GARA DI STREETLIFTING", k.BLACK, size=38, padx=18)
    ft = ImageFont.truetype(F_BI, 26)
    y = 1110

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.2)
        k.put(im, head, 540, y, k.pop((t - t0) / 0.28), a)
        x0, x1, yb = 190, 890, y + 58

        def draw(d, P_, ss):
            g = k.ease_out((t - t0 - 0.15) / 0.5)
            xm = x0 + (x1 - x0) * 0.6
            d.rounded_rectangle([P_(x0, yb), P_(x0 + (xm - x0) * min(g * 1.6, 1), yb + 22)], radius=int(6 * ss),
                                fill=(255, 255, 255, int(230 * a)))
            if g > 0.6:
                d.rounded_rectangle([P_(xm + 6, yb), P_(xm + 6 + (x1 - xm - 6) * (g - 0.6) / 0.4, yb + 22)],
                                    radius=int(6 * ss), fill=k.ORANGE + (int(255 * a),))
            yl = yb + 50   # riga STACCO bassa e piatta: dosato
            d.line([P_(x0, yl), P_(x0 + (x1 - x0) * g, yl)], fill=(170, 176, 188, int(230 * a)), width=4 * ss)
        k.aa(im, (x0 - 10, yb - 10, x1 + 10, yb + 70), draw)
        txt = Image.new("RGBA", (k.W, 120), (0, 0, 0, 0))
        dt = ImageDraw.Draw(txt)
        dt.text((x0, 4), "VOLUME", font=ft, fill=(20, 20, 20, int(255 * a)))
        dt.text((x0 + (x1 - x0) * 0.6 + 14, 4), "INTENSITÀ", font=ft, fill=(255, 255, 255, int(255 * a)))
        dt.text((x1 + 14, 40), "STACCO", font=ft, fill=(200, 206, 218, int(255 * a)))
        im.alpha_composite(txt, (0, int(yb - 6)))
    return fn


def kg_tags(d5):
    """Solo il banner dei chili, centrato (Manuel 04/12: niente volume/intensita' sulle alzate di gara)."""
    items = [("+32,5 KG TRAZIONE", T_STREET4, T_STREET4 + d5), ("110 KG SQUAT", T_STREET4 + d5, T_LEND)]
    imgs = [(lab(txt, k.ORANGE, size=64, padx=26), a, b) for txt, a, b in items]
    tot = lab("TOTALE 206,25 KG · PR", k.ORANGE, size=64, padx=26)

    def fn(im, t):
        for img, a, b in imgs:
            if a <= t < b:
                k.put(im, img, 540, 1290, k.pop((t - a) / 0.28))
        if T_TOT <= t < T_LEND:
            k.put(im, tot, 540, 330, k.pop((t - T_TOT) / 0.3))
    return fn


def due_settimane(t0, t1, t160):
    """2 SETTIMANE -> STACCO: 1 SINGOLA @8 + 5x2 all'87%, volume che scende, intensita' che resta alta, indicatore
    SISTEMA NERVOSO sotto il rosso; su "160 kg" -> "160 KG" in riquadro arancio."""
    head = lab("2 SETTIMANE → STACCO", k.BLACK, size=58)
    sch = lab("1 SINGOLA @8 + 5×2 ALL'87%", k.BLACK, size=44, padx=20)
    big = lab("160 KG", k.ORANGE, size=110, padx=40)
    ft = ImageFont.truetype(F_BI, 34)

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.2)
        k.put(im, head, 540, 300, k.pop((t - t0) / 0.28), a)
        k.put(im, sch, 540, 395, k.pop((t - t0 - 0.15) / 0.28), a)
        g = k.ease((t - t0 - 0.3) / 0.9)
        bx, by, bh = 110, 720, 270

        def draw(d, P_, ss):
            vol = bh * (0.9 - 0.55 * g)          # volume che scende
            inten = bh * 0.85                    # intensita' alta
            d.rounded_rectangle([P_(bx, by - vol), P_(bx + 120, by)], radius=int(8 * ss),
                                fill=(255, 255, 255, int(220 * a)))
            d.rounded_rectangle([P_(bx + 190, by - inten), P_(bx + 310, by)], radius=int(8 * ss),
                                fill=k.ORANGE + (int(255 * a),))
            # sistema nervoso: indicatore orizzontale che si ferma prima della zona rossa
            gx0, gx1, gy = 540, 990, 540
            d.rounded_rectangle([P_(gx0, gy), P_(gx1, gy + 36)], radius=int(18 * ss), outline=(255, 255, 255, int(220 * a)),
                                width=3 * ss)
            d.rounded_rectangle([P_(gx0 + (gx1 - gx0) * 0.8, gy + 3), P_(gx1 - 3, gy + 33)], radius=int(14 * ss),
                                fill=(200, 40, 40, int(150 * a)))
            fill = (gx1 - gx0) * 0.68 * k.ease_out((t - t0 - 0.4) / 0.8)
            d.rounded_rectangle([P_(gx0 + 3, gy + 3), P_(gx0 + 3 + fill, gy + 33)], radius=int(14 * ss),
                                fill=(255, 255, 255, int(235 * a)))
        k.aa(im, (bx - 10, by - bh - 20, 980, by + 10), draw)
        txt = Image.new("RGBA", (k.W, 260), (0, 0, 0, 0))
        dt = ImageDraw.Draw(txt)
        dt.text((bx - 6, 20), "VOLUME", font=ft, fill=(255, 255, 255, int(255 * a)))
        dt.text((bx + 180, 20), "INTENSITÀ", font=ft, fill=k.ORANGE + (int(255 * a),))
        im.alpha_composite(txt, (0, by))
        tx = Image.new("RGBA", (k.W, 60), (0, 0, 0, 0))
        ImageDraw.Draw(tx).text((540, 0), "SISTEMA NERVOSO", font=ft, fill=(255, 255, 255, int(255 * a)))
        im.alpha_composite(tx, (0, 486))
    return fn


def cta(t0, t1):
    r = lab("PROGRAMMAZIONE →", k.ORANGE, size=70, padx=30)
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "📩", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                                                                  109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((76, 76), Image.LANCZOS)
    img = Image.new("RGBA", (r.width + 92, r.height), (0, 0, 0, 0))
    img.alpha_composite(r, (0, 0)); img.alpha_composite(em, (r.width + 14, (r.height - 76) // 2))
    return fixed(img, t0, t1, 540, 300)


def sub_y(t):
    split = (T_CRESC <= t < T_STREET4) or (T_LEND <= t < T_DROP)
    if split:
        return 885
    if T_STREET4 <= t < T_LEND:
        return 1490
    return 1480


def build():
    sh = shots()
    d5 = CHIN_D
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    L = [hook_numbers(),
         inizi_label(T_ANNO, T_CRESC),
         lifts_chart(T_CRESC, T_DUE, T_CRESC),
         calendario(T_DUE, T_STREET4, T_DUESETT),
         kg_tags(d5),
         due_settimane(T_LEND, T_DROP, T_DROP),
         cta(T_CAM2, T_RIS),
         vo.kara_layer(pages, y=sub_y, size=64, end=T_END, first_from=0.0)]
    sfx = [(0.0, "pop", 0.12), (T_57, "pop", 0.16), (T_ANNO, "swoosh", 0.1), (T_CRESC, "comparsa", 0.15),
           (T_CRESC + 0.3, "trascina", 0.16), (T_DUE, "disegno", 0.18), (T_DUESETT, "pop", 0.2), (T_STREET4, "pop", 0.15),
           (T_STREET4 + d5, "pop", 0.15), (T_TOT, "hit", 0.12),
           (T_LEND, "comparsa", 0.15), (T_DROP, "whoosh", 0.12), (T_CAM2, "pop", 0.2)]
    out = f"{OUT}/vincenzo.mp4"
    print("durata", round(TOTAL, 2), {n: round(x, 2) for n, x in zip(
        ["anno", "cresc", "due", "lift", "record", "dopo", "160", "sevuoi", "ris"],
        [T_ANNO, T_CRESC, T_DUE, T_STREET4, T_RECORD, T_DOPO, T_160, T_SEVUOI, T_RIS])})
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
