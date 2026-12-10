#!/usr/bin/env python3
"""Reel fissato "INIZIA QUI" (10/12/2026), il piu' animato dei tre. Brief: projects/brief_editor_9dic.md + stile di Manuel
(09/12): animazioni solo a meta' schermo, B-roll intero/meta' alternati, titoli tra y 300 e 1580, max 20 s, niente loop.
Voce IMG_9701 (take buone: 18,76 "oltre cento persone"; scartate "800" e "10 persone"). Atleti SENZA nomi e SENZA kg
(i kg solo se Manuel li conferma clip per clip: KG qui sotto, vuoto = niente numero).
Girato (`src_9dic/`): atleti at_*/IMG_5416/5770/6079/6371/6375, IMG_9172 (Manuel al pc), scheda_screen (riferimento per
la scheda animata, rifatta nello stile del brand), inizi_parco, up3 (palestra, un atleta)."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/home/user/Video-maker/src_9dic"
P = f"{S}/IMG_9701.MOV"
TRJ = {P: "/home/user/Video-maker/out/9dic/tr_9701.json"}
OUT = "/home/user/Video-maker/out/inizia_qui"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
PARCO_V = "/home/user/Video-maker/src_10dic/up2.mov"   # parco (mandato da Manuel 10/12)
PALE_V = "/home/user/Video-maker/src_10dic/up3.mov"   # palestra: atleta al muscle up zavorrato (Manuel 10/12: non io)
CASA_V = "/home/user/Video-maker/src_10dic/up1.mov"    # casa: panca in garage (mandato da Manuel 10/12)
A = {n: f"{S}/{f}" for n, f in [("stacco", "at_9104836.mov"), ("mu_nudo", "at_7919076.mp4"), ("traz_d", "IMG_5416.mov"),
                                ("mu_gara", "IMG_6079.mov"), ("squat", "at_1030673.mp4"), ("dip_d", "IMG_5770.mov"),
                                ("traz_d2", "at_2628203.mp4"), ("mu_zav", "IMG_6371.mov"), ("dip_g", "IMG_6375.mov"),
                                ("panca", "at_m8681201.mov")]}
KG = {}   # es. {"squat": "120 KG"}: solo i numeri confermati da Manuel

PIECES = [
    (P, 18.76, 23.6, "Ho allenato oltre 100 persone, | da chi non sapeva fare / una trazione | fino ad atleti / portati in pedana.", "fix_b", "nosplit"),
    (P, 50.02, 54.6, "Il metodo è lo stesso, | cambia dove ti alleni: | in palestra, in parco / o in casa.", "fix_b"),
    (P, 66.6, 70.3, "Prima guardo / come ti muovi, | poi costruisco / la programmazione | sul tuo obiettivo.", "fix_b"),
    (P, 89.29, 90.45, "Correzione video", "fix_a", "fix_b"),   # tagli stretti: niente buco dopo "obiettivo" (Manuel 10/12)
    (P, 98.2, 100.5, "e aggiornamento / della programmazione | in base ai progressi.", "fix_a", "fix_b"),
    (P, 112.69, 114.78, "Quelli che vedi | sono atleti e atlete / che alleno,", "fix_b"),
    (P, 119.48, 121.93, "ognuno con il suo / punto di partenza | e il suo obiettivo.", "fix_b"),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.2)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_DOVE, T_GUARDO, T_CORR, T_AGG, T_QUELLI, T_OGNUNO, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s)
T_DACHI = rt(20.15)
T_FINO = rt(21.7)
T_PAL, T_PAR, T_CASA = rt(52.5), rt(53.3), rt(54.15)
T_CAMBIA = rt(51.15)          # "cambia dove ti alleni": da qui lo split con i 3 riquadri (prima Manuel a tutto schermo)
T_POI = rt(67.95)              # "poi costruisco la programmazione"
T_CTA = 12.0
CAM_Y0 = 300
DARKC = (12, 14, 19)
TAN = (196, 160, 104)          # le intestazioni dorate della scheda vera, rese nel brand


# ------------------------------------------------------------------ pannello scuro e split
def dark_panel():
    im = Image.new("RGB", (k.W, 960), DARKC)
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 12 * (1 - abs(y - 640) / 640))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_panel()


def split_pre(y0):
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(DARK, (0, 0))
        im.paste(fr.crop((0, y0, k.W, y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def cam_split(gi, t0, t_end):
    shots = [s for s in vo.cam_shots(G[gi], t_end, z0=1, z1=1, c=(540, 960)) if s["t1"] > t0]
    shots = [dict(s, t0=t0, ss=s["ss"] + (t0 - s["t0"]) * s["sp"]) if s["t0"] < t0 else s for s in shots]
    pre = split_pre(CAM_Y0)
    for s in shots:
        s["pre"] = pre
    return shots


def cam_full(gi, t0, t1):
    """Manuel a tutto schermo (jump cut a tempo con la voce) tra t0 e t1."""
    out = []
    for s in vo.cam_shots(G[gi], 99, z0=1, z1=1, c=(540, 960)):
        if s["t0"] >= t1:
            continue
        out.append(dict(s, t1=min(s["t1"], t1)))
    return out


def raffica(t0, t1, clips):
    """clips: [(nome, ss)] divisi in parti uguali tra t0 e t1."""
    n = len(clips)
    out = []
    for i, (nm, ss) in enumerate(clips):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
        out.append(dict(t0=a, t1=b, src=A[nm], ss=ss, nm=nm))
    return out


SH1 = (raffica(0, T_DACHI, [("stacco", 0.6), ("mu_nudo", 1.7)]) + raffica(T_DACHI, T_FINO, [("traz_d", 1.2)]) +
       raffica(T_FINO, T_DOVE, [("mu_gara", 1.0)]))
SH5 = raffica(T_QUELLI, T_END, [("dip_d", 1.0), ("traz_d2", 1.4), ("mu_zav", 0.6), ("dip_g", 0.4), ("panca", 0.6)])


def shots():
    return (SH1 + cam_full(1, T_DOVE, T_CAMBIA) + cam_split(1, T_CAMBIA, T_GUARDO) +
            [dict(t0=T_GUARDO, t1=T_POI, src=A["squat"], ss=0.9)] +
            cam_split(2, T_POI, T_CORR) +
            [dict(t0=T_CORR, t1=T_QUELLI, src=f"{S}/IMG_9172.MOV", ss=0.0, pre=split_pre(500))] + SH5)


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def atleti_label():
    big = k.label_img("100+ ATLETI", k.ORANGE, size=130, padx=44)
    lab = k.label_img("IN PEDANA", k.BLACK, size=60, padx=24)

    def fn(im, t):
        if t < T_DOVE:
            k.put(im, big, 540, 420, 1, 1 - k.ease((t - (T_DOVE - 0.12)) / 0.12))
            if t >= T_FINO + 0.5:
                k.put(im, lab, 540, 570, k.pop((t - T_FINO - 0.5) / 0.25), 1 - k.ease((t - (T_DOVE - 0.12)) / 0.12))
        for s in SH1 + SH5:
            if s["t0"] <= t < s["t1"] and s["nm"] in KG:
                k.put(im, k.label_img(KG[s["nm"]], k.ORANGE, size=80, padx=28), 540, 700 if t < T_DOVE else 420)
    return fn


class Mini:
    """Clip piccola letta in sequenza per i riquadri."""

    def __init__(self, path, ss, n, box, size):
        self.c, self.box, self.size, self.last = k.Clip(path, ss, n), box, size, None

    def get(self):
        fr = self.c.read()
        if fr is not None:
            self.last = fr.crop(self.box).resize(self.size, Image.LANCZOS)
        return self.last


def tre_luoghi():
    """PALESTRA / PARCO / CASA: tre riquadri che si accendono sulle parole (meta' alta dello split)."""
    st = {}
    W_, H_ = 300, 360
    xs = [210, 540, 870]
    y0 = 520
    labs = [k.label_img(n, k.BLACK, size=36, padx=16) for n in ("PALESTRA", "PARCO", "CASA")]
    labs_on = [k.label_img(n, k.ORANGE, size=36, padx=16) for n in ("PALESTRA", "PARCO", "CASA")]
    title = k.label_img("CAMBIA DOVE TI ALLENI", k.WHITE, size=50, padx=22, fg=k.BLACK)
    ton = [T_PAL, T_PAR, T_CASA]
    n = round((T_GUARDO - T_CAMBIA) * k.FPS) + 4

    def house(prog):
        im = Image.new("RGBA", (W_, H_), (24, 27, 36, 255))
        d = ImageDraw.Draw(im)
        pts = [(70, 200), (150, 120), (230, 200), (230, 300), (70, 300), (70, 200)]
        tot = sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])) * prog
        for a, b in zip(pts[:-1], pts[1:]):
            l = math.dist(a, b)
            if tot <= 0:
                break
            f = min(tot / l, 1)
            d.line([a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)], fill=(255, 255, 255, 255), width=8)
            tot -= l
        if prog >= 1:
            d.rectangle([132, 240, 168, 300], fill=k.ORANGE + (255,))
        return im

    def fn(im, t):
        if not (T_CAMBIA <= t < T_GUARDO):
            return
        if "m" not in st:
            st["m"] = [Mini(PALE_V, 0.2, n, (0, 500, 1072, 1786), (W_, H_)),
                       Mini(PARCO_V, 0.6, n, (200, 0, 880, 816), (W_, H_)),
                       Mini(CASA_V, 0.0, n, (90, 700, 990, 1780), (W_, H_))]
        frames = [m.get() for m in st["m"]]
        k.put(im, title, 540, 400, k.pop((t - T_CAMBIA) / 0.3))
        for i, x in enumerate(xs):
            on = t >= ton[i]
            card = frames[i].convert("RGBA")
            fr = Image.new("RGBA", (W_ + 12, H_ + 12), (k.ORANGE if on else (70, 70, 78)) + (255,))
            fr.paste(card, (6, 6))
            a = 1.0 if on else 0.35
            s = k.pop((t - ton[i]) / 0.3) if on else 1.0
            k.put(im, fr, x, y0 + H_ / 2, s, a)
            k.put(im, labs_on[i] if on else labs[i], x, y0 + H_ + 40, 1, 1.0 if on else 0.5)
    return fn


# squat dell'atleta (side): centro del disco nel tempo del sorgente, misurato sui fotogrammi
BAR = [(0.5, (500, 520)), (1.5, (520, 700)), (2.5, (520, 1000)), (3.5, (480, 950))]


def bar_at(s):
    for (t0, p0), (t1, p1) in zip(BAR[:-1], BAR[1:]):
        if t0 <= s <= t1:
            u = (s - t0) / (t1 - t0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return BAR[0][1] if s < BAR[0][0] else BAR[-1][1]


def analisi():
    """"Prima guardo come ti muovi": linee di analisi sopra lo squat (traiettoria del bilanciere, linea della profondita')."""
    chip = k.label_img("1 · ANALISI", k.ORANGE, size=54, padx=24)
    lab = k.label_img("TRAIETTORIA", k.BLACK, size=36, padx=14)
    lab2 = k.label_img("PROFONDITÀ", k.BLACK, size=36, padx=14)

    def fn(im, t):
        if not (T_GUARDO <= t < T_POI):
            return
        s = 0.9 + (t - T_GUARDO)
        cx, cy = bar_at(s)
        g = k.ease((t - T_GUARDO) / 0.5)

        def draw(d, P_, ss):
            y = 360
            while y < 360 + 900 * g:
                d.line([P_(510, y), P_(510, min(y + 24, 1260))], fill=(255, 255, 255, 230), width=5 * ss)
                y += 40
            x = 120
            while x < 120 + 860 * g:
                d.line([P_(x, 1290), P_(min(x + 24, 980), 1290)], fill=k.ORANGE + (255,), width=5 * ss)
                x += 40
            r = 46
            d.ellipse([P_(cx - r, cy - r), P_(cx + r, cy + r)], outline=k.ORANGE + (255,), width=7 * ss)
            d.ellipse([P_(cx - 9, cy - 9), P_(cx + 9, cy + 9)], fill=k.ORANGE + (255,))
        k.aa(im, (90, 340, 1000, 1310), draw)
        k.put(im, chip, 540, 340, k.pop((t - T_GUARDO) / 0.25))
        if g >= 1:
            k.put(im, lab, 300, 440, 1)
            k.put(im, lab2, 860, 1240, 1)
    return fn


STEPS = ["ANALISI", "PROGRAMMAZIONE", "CORREZIONE VIDEO"]


def steps_bar():
    f = k.font(k.F_BI, 30)

    def chip(txt, on):
        return k.label_img(txt, k.ORANGE if on else (45, 48, 58), size=30, padx=14, fg=k.WHITE)

    def fn(im, t):
        if not (T_POI <= t < T_QUELLI):
            return
        lit = 2 if t < T_CORR else 3
        imgs = [chip(f"{i + 1} {s}", i < lit) for i, s in enumerate(STEPS)]
        gap = 46
        w = sum(i.width for i in imgs) + gap * 2
        x = 540 - w / 2
        d = ImageDraw.Draw(im)
        for i, img in enumerate(imgs):
            pop_t = T_POI if i < 2 else T_CORR
            s = k.pop((t - pop_t) / 0.25) if (i == 1 and t < T_POI + 0.3) or (i == 2 and t < T_CORR + 0.3 and lit == 3) else 1
            k.put(im, img, x + img.width / 2, 470, s)
            x += img.width
            if i < 2:
                d.polygon([(x + 14, 458), (x + 32, 470), (x + 14, 482)], fill=(255, 255, 255, 200))
                x += gap
    return fn


ROWS = [("SQUAT LB", "WEEK 1", "7@8 + 2rir2", "8"), ("LARSEN PRESS", "WEEK 1", "7@8 + 2rir2 -10%", "8"),
        ("STACCO REGULAR", "WEEK 1", "8@8 + 2rir2 -10%", "8"), ("HIP THRUST", "ALL", "3x15/10", "10")]
UPD = ("SQUAT LB", "WEEK 2", "5@9 + 1rir1", "9")      # dalla scheda vera (settimana 2 dello squat)


def scheda():
    """La scheda vera (registrazione schermo) rifatta pulita: righe che si compilano su "costruisco la programmazione",
    poi su "aggiornamento... in base ai progressi" la prima riga passa a WEEK 2 con il segno PROGRESSO."""
    fT = k.font(k.F_BI, 33)
    fH = k.font("/usr/share/fonts/opentype/inter/Inter-Black.otf", 22)
    fR = k.font(k.F_EB, 26)
    x0, x1, y0 = 60, 1020, 530
    cols = [x0 + 20, x0 + 330, x0 + 520, x0 + 860]
    prog_t = rt(99.5)          # "progressi"
    upd_t = T_AGG + 0.15

    def fn(im, t):
        if not (T_POI <= t < T_QUELLI):
            return
        a_in = k.ease((t - T_POI) / 0.3)
        lay = Image.new("RGBA", (k.W, 960), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([x0, y0, x1, 935], radius=22, fill=(8, 9, 12, 245), outline=(70, 72, 84, 255), width=3)
        d.text((x0 + 28, y0 + 22), "SCHEDA DI ALLENAMENTO", font=fT, fill=k.WHITE + (255,))
        if t < prog_t:   # sui "progressi" al posto di GIORNO 1 entra il segno PROGRESSO
            d.rounded_rectangle([x1 - 210, y0 + 22, x1 - 26, y0 + 68], radius=8, fill=k.ORANGE + (255,))
            d.text((x1 - 118, y0 + 45), "GIORNO 1", font=fH, fill=k.WHITE + (255,), anchor="mm")
        hy = y0 + 92
        d.rectangle([x0 + 16, hy, x1 - 16, hy + 40], fill=TAN + (255,))
        for cx, h in zip(cols, ("ESERCIZIO", "SETTIMANA", "METODO", "RPE")):
            d.text((cx, hy + 20), h, font=fH, fill=(15, 15, 15, 255), anchor="lm")
        for i, row in enumerate(ROWS):
            ry = hy + 52 + i * 62
            tr = T_POI + 0.35 + i * 0.28
            g = k.ease((t - tr) / 0.25)
            if g <= 0:
                continue
            upd = i == 0 and t >= upd_t
            vals = UPD if upd else row
            if upd:
                gu = k.ease((t - upd_t) / 0.3)
                d.rounded_rectangle([x0 + 12, ry - 6, x1 - 12, ry + 50], radius=10,
                                    outline=k.ORANGE + (int(255 * gu),), width=4, fill=(232, 102, 44, int(40 * gu)))
            d.line([(x0 + 16, ry + 54), (x1 - 16, ry + 54)], fill=(60, 62, 72, 255), width=2)
            for j, (cx, v) in enumerate(zip(cols, vals)):
                n_ch = len(v) if j == 0 else int(len(v) * min(1, max(0, (t - tr - 0.08 * j) / 0.25)))
                col = k.ORANGE if (upd and j in (1, 2, 3)) else k.WHITE
                d.text((cx, ry + 22), v[:n_ch], font=fR, fill=col + (int(255 * g),), anchor="lm")
        lay.putalpha(lay.split()[3].point(lambda v: int(v * a_in)))
        im.alpha_composite(lay, (0, 0))
        if t >= prog_t:
            badge = k.label_img("▲ PROGRESSO", k.ORANGE, size=34, padx=14)
            k.put(im, badge, x1 - 150, y0 + 45, k.pop((t - prog_t) / 0.3))
    return fn


def stesso_metodo():
    """Manuel a tutto schermo su "Il metodo e' lo stesso": titolo grande che sparisce su "cambia dove ti alleni"."""
    f = k.font(k.F_BI, 104)
    a_, b_ = "STESSO ", "METODO"
    img = Image.new("RGBA", (int(f.getlength(a_ + b_) + 80), 150), k.BLACK + (255,))
    d = ImageDraw.Draw(img)
    d.text((40, 75), a_, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((40 + f.getlength(a_), 75), b_, font=f, fill=k.ORANGE + (255,), anchor="lm")

    def fn(im, t):
        if T_DOVE <= t < T_CAMBIA:
            k.put(im, img, 540, 1255, k.pop((t - T_DOVE) / 0.3), 1 - k.ease((t - T_CAMBIA + 0.12) / 0.12))   # sul petto, sotto la barba
    return fn


def cta():
    f = k.font(k.F_BI, 70)
    pre, kw = "SCRIVIMI ", "ANALISI"
    r1 = Image.new("RGBA", (int(f.getlength(pre + kw) + 70), 100), k.BLACK + (255,))
    d = ImageDraw.Draw(r1)
    d.text((35, 50), pre, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((35 + f.getlength(pre), 50), kw, font=f, fill=k.ORANGE + (255,), anchor="lm")
    em = emoji("📩", 70)
    img = Image.new("RGBA", (r1.width + 86, r1.height), (0, 0, 0, 0))
    img.alpha_composite(r1, (0, 0))
    img.alpha_composite(em, (r1.width + 14, 15))

    q = k.label_img("VUOI CAPIRE DA DOVE PARTIRE?", k.WHITE, size=52, padx=24, fg=k.BLACK)
    big = img.resize((int(img.width * 1.1), int(img.height * 1.1)), Image.LANCZOS)

    def fn(im, t):
        if T_CTA <= t < T_OGNUNO:
            k.put(im, img, 540, 360, k.pop((t - T_CTA) / 0.3), 1 - k.ease((t - T_OGNUNO + 0.1) / 0.1))
        elif t >= T_OGNUNO:     # chiusura: la CTA diventa grande al centro con la promessa
            s = k.pop((t - T_OGNUNO) / 0.35)
            k.put(im, q, 540, 335, s)
            k.put(im, big, 540, 335 + q.height / 2 + 14 + big.height / 2, s)
    return fn


def split_now(t):
    return (T_CAMBIA <= t < T_GUARDO) or (T_POI <= t < T_QUELLI)


def sub_y(t):
    return 1040 if split_now(t) else 1430


def build(test=None):
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ)
    # la prima pagina di ogni frase parte esattamente con la voce (i tempi parola dell'ASR qui erano in ritardo e la
    # pagina vecchia restava sullo stacco: il "buco" tra "obiettivo" e "correzione video" segnalato da Manuel)
    for tg, _ in G:
        for p in pages:
            i0 = next(j for j, (w, tt) in enumerate(p) if tt is not None)
            if tg - 0.05 <= p[i0][1] <= tg + 0.6:
                p[i0] = (p[i0][0], tg)
                break
    L = [atleti_label(), stesso_metodo(), tre_luoghi(), analisi(), steps_bar(), scheda(), cta(),
         vo.kara_layer(pages, y=sub_y, size=66, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(T_FINO + 0.5, "pop", 0.18), (T_DOVE, "pop", 0.18), (T_CAMBIA, "comparsa", 0.15), (T_PAL, "punto_1", 0.16), (T_PAR, "punto_2", 0.16),
           (T_CASA, "punto_3", 0.16), (T_GUARDO, "disegno", 0.16), (T_POI, "comparsa", 0.15),
           (T_POI + 0.35, "click", 0.12), (T_POI + 0.63, "click", 0.12), (T_POI + 0.91, "click", 0.12),
           (T_POI + 1.19, "click", 0.12), (T_AGG + 0.15, "pop", 0.18), (rt(99.5), "ding", 0.12), (T_CTA, "pop", 0.22)]
    print({n: round(x, 2) for n, x in zip(["hook", "dove", "guardo", "corr", "agg", "quelli", "ognuno", "end"], T)},
          "dachi", round(T_DACHI, 2), "fino", round(T_FINO, 2), "pal/par/casa", round(T_PAL, 2), round(T_PAR, 2),
          round(T_CASA, 2), "poi", round(T_POI, 2))
    if test is not None:
        return sh, L
    out = f"{OUT}/inizia_qui.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE])
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
