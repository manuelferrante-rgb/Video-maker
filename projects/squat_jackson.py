#!/usr/bin/env python3
"""Reel SQUAT "230 kg e mi sbilancio in avanti come Michael Jackson" (17/12/2026, brief
projects/brief_editor_squat_jackson.md). Girato in `src_squat/` (Drive): parlato IMG_9945 (cartella parlati, id
1awOayctcvtpIVl8DJIzRSzeoZ7Vx7UjD), cartella "nuova": IMG_4930 = 230 in gara di fronte (id
1nkIZ6J7oCzatQd4VM_y5XjHlxHNJIaPK, 1080p HLG; discesa ~30,3, buca ~32, in piedi ~35,7), IMG_7646 = squat di lato in
allenamento (id 1HbkHCobf6Ct7WW7-0OLfPXQdKzN3CqG3; sbilanciamento in avanti ~3,5-5, discesa 5-6,5).
Layout: gancio gara a tutto schermo (230 KG) -> su "Michael Jackson" split 1 s SAGOMA disegnata | squat di lato con la
linea arancio inclinata -> split squat di lato / Manuel -> split piede "troppo verticale" -> piede a tutto schermo
(peso su tutto il piede) -> split pianta del piede (pressione omogenea) -> split squat con frecce verso terra -> gara a
tutto schermo che parte (loop sul primo fotogramma). Niente immagini vere di Michael Jackson."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import numpy as np
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFilter

S = "/home/user/Video-maker/src_squat"
P = f"{S}/IMG_9945.MOV"
GARA, LATO = f"{S}/IMG_4930.MOV", f"{S}/IMG_7646.MOV"
OUT = "/home/user/Video-maker/out/squat_jackson"
TRJ = {P: f"{OUT}/tr_parlato.json"}
DARKC = (14, 16, 20)
WH, GREY = (255, 255, 255), (150, 150, 150)

PIECES = [
    (P, 18.86, 22.40, "230 kg di squat | e mi sbilancio in avanti / come Michael Jackson.", 1.15),
    (P, 29.51, 31.35, "No, non è un errore: / lo faccio apposta.", 1.15),
    (P, 32.60, 36.15, "Se parti troppo verticale, | rimani con il peso / sul tallone.", 1.28),
    (P, 43.08, 46.86, "Dopo che prendi aria, | l'intenzione è avere il peso / distribuito su tutto il piede.", "fix_a", 1.12),   # "Do" parte a 43,1
    (P, 57.98, 60.12, "Quello che sento / è una pressione omogenea.", 1.17),
    (P, 79.65, 81.77, "Concentrati a sentire / il peso a terra", 1.22),
    (P, 89.75, 90.95, "e solo dopo parti.", 1.25),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_CTA = 7.0
HOOK_SS = 30.25                       # gara: inizio della discesa (il reel parte gia' in movimento)
GZ, GC = 2.2, (840, 1460)             # ritaglio stretto su Manuel, dalla testa ai piedi
MJ_DUR = 0.85                         # split sagoma | squat di lato su "Michael Jackson"

SPLIT_I = (1, 2, 4, 5)
SPLIT = lambda t: any(T[i] <= t < T[i + 1] for i in SPLIT_I)

# Manuel nella meta' bassa: IMG_9945 occhi ~1000, bocca ~1240 -> da y 860 fronte intera, CTA sulla barba
MT = 860


def split_pre(fr, t):
    im = Image.new("RGB", (k.W, k.H), DARKC)
    im.paste(fr.crop((0, MT, 1080, MT + 960)), (0, 960))
    return im


def dark_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), DARKC)


def shots():
    out = []
    for i, g in enumerate(G):
        sh = vo.cam_shots(g, T[i + 1], z0=1, z1=1, c=(540, 960))
        for s in sh:
            s["pre"] = split_pre if i in SPLIT_I else dark_pre
            s["nosw"] = True
        out += sh
    return out


class Top:
    def __init__(self):
        self.cur = None

    def frame(self, key, src, ss, t0):
        if self.cur is None or self.cur[0] != key:
            if self.cur:
                self.cur[1].close()
            n = round((T_END - t0) * k.FPS) + 3
            self.cur = (key, k.Clip(src, ss, n))
        return self.cur[1].read()


TOP = Top()


def lerp(a, b, u):
    return a + (b - a) * u


def lerp_pt(p, q, u):
    return (lerp(p[0], q[0], u), lerp(p[1], q[1], u))


def pen_line(im, a, b, prog, color, width, glow=True):
    if prog <= 0:
        return
    e = lerp_pt(a, b, min(prog, 1))
    box = (min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 40, max(a[1], b[1]) + 40)

    def fn(d, P_, ss):
        d.line([P_(*a), P_(*e)], fill=(0, 0, 0, 150), width=(width + 5) * ss)
        d.line([P_(*a), P_(*e)], fill=color + (255,), width=width * ss)
        if glow and prog < 1:
            for r, al in ((24, 60), (15, 120), (8, 255)):
                d.ellipse([P_(e[0] - r, e[1] - r), P_(e[0] + r, e[1] + r)], fill=(255, 255, 255, al))
    k.aa(im, box, fn)


def arrow(im, a, b, prog, width=12, head=36, color=k.ORANGE):
    if prog <= 0:
        return

    def fn(d, P_, ss):
        k.arrow(d, P_, ss, [a, b], prog, color=(0, 0, 0), width=width + 5, head=head + 5, accent=(0, 0, 0))
        k.arrow(d, P_, ss, [a, b], prog, color=color, width=width, head=head, accent=color)
    k.aa(im, (min(a[0], b[0]) - 60, min(a[1], b[1]) - 60, max(a[0], b[0]) + 60, max(a[1], b[1]) + 60), fn)


# ------------------------------------------------------------------ sagoma (silhouette con cappello, Smooth Criminal)
MJ_ANG = 20          # gradi di inclinazione in avanti (la stessa della linea arancio su Manuel nello split)


def mj_silhouette(w=540, h=1920):
    """Sagoma nera su fondo chiaro con luce a cono: corpo dritto che si inclina in avanti dai piedi (a destra)."""
    bg = Image.new("RGB", (w, h), (226, 222, 214))
    g = Image.new("L", (w, h), 0)
    ImageDraw.Draw(g).ellipse([w * 0.5 - 330, 300, w * 0.5 + 330, 1700], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGB", (w, h), (246, 243, 236)), bg, g)
    d = ImageDraw.Draw(bg)
    fy = 1640
    d.line([(0, fy + 4), (w, fy + 4)], fill=(150, 146, 138), width=3)
    px, py = 150, fy                    # perno: punta dei piedi
    a = math.radians(MJ_ANG)

    def R(x, y):                         # coordinate locali (x avanti, y in su dal perno) -> ruotate in avanti
        return (px + x * math.cos(a) + y * math.sin(a), py - (y * math.cos(a) - x * math.sin(a)))
    s = 0.8
    BK = (10, 10, 12)
    poly = lambda pts, c=BK: d.polygon([R(x * s, y * s) for x, y in pts], fill=c)

    def disc(x, y, r, c=BK):
        cc = R(x * s, y * s)
        d.ellipse([cc[0] - r * s, cc[1] - r * s, cc[0] + r * s, cc[1] + r * s], fill=c)
    poly([(-118, 0), (40, 0), (46, 14), (30, 30), (-118, 34)])                  # scarpe
    poly([(-104, 30), (-22, 30), (-22, 62), (-104, 62)], (245, 245, 245))      # calze bianche
    poly([(-112, 60), (-14, 60), (-4, 500), (-124, 506)])                       # pantaloni
    poly([(-132, 470), (8, 470), (26, 800), (-150, 808)])                       # giacca
    disc(-62, 800, 88)                                                          # spalle arrotondate
    poly([(-50, 830), (-4, 830), (-2, 880), (-48, 880)])                        # collo
    disc(-22, 930, 62)                                                          # testa
    poly([(-150, 972), (120, 960), (124, 984), (-146, 996)])                    # tesa del cappello
    poly([(-92, 984), (60, 978), (52, 1080), (-84, 1086)])                      # cupola
    poly([(-58, 600), (-2, 600), (6, 790), (-50, 800)], (30, 30, 34))          # braccio lungo il fianco
    poly([(-50, 560), (2, 560), (0, 610), (-48, 612)], (30, 30, 34))           # mano
    top = R(-40 * s, 1060 * s)
    return bg, (px - 40, py), top


# ------------------------------------------------------------------ piede di lato (animazioni)
FOOT = [(-170, 0), (205, 0), (232, -16), (215, -48), (120, -62), (35, -92), (-45, -170), (-120, -172),
        (-168, -110), (-182, -40)]


def draw_foot(im, o, s, dot, spread=0.0, body_ang=0.0, dot_col=GREY, alpha=1.0):
    """Piede di lato (punte a destra) con la gamba che sale dalla caviglia; dot = x locale del pallino del peso;
    spread 0..1 = il pallino si allarga in una mappa di pressione su tutta la pianta."""
    X = lambda p: (o[0] + p[0] * s, o[1] + p[1] * s)
    al = int(255 * alpha)
    ankle = (-80, -160)
    L = 760
    top = (ankle[0] + L * math.sin(math.radians(body_ang)), ankle[1] - L * math.cos(math.radians(body_ang)))
    box = (o[0] - 260 * s, o[1] - 980 * s, o[0] + 320 * s, o[1] + 80 * s)

    def fn(d, P_, ss):
        d.line([P_(*X((-330, 2))), P_(*X((380, 2)))], fill=WH + (int(al * 0.45),), width=4 * ss)
        if spread > 0:      # mappa di pressione: macchie arancio lungo la pianta
            for x, r in ((-120, 52), (-40, 46), (40, 46), (120, 50), (190, 36)):
                rr = r * s * (0.4 + 0.6 * spread)
                cx, cy = X((lerp(dot, x, spread), -14))
                for f, a2 in ((1.0, 70), (0.7, 140), (0.42, 230)):
                    d.ellipse([P_(cx - rr * f * 1.5, cy - rr * f * 0.55), P_(cx + rr * f * 1.5, cy + rr * f * 0.55)],
                              fill=k.ORANGE + (int(a2 * spread * alpha),))
        d.polygon([P_(*X(p)) for p in FOOT], outline=WH + (al,), width=6 * ss)
        d.line([P_(*X(ankle)), P_(*X(top))], fill=WH + (al,), width=int(14 * s) * ss)
        if spread < 1:
            cx, cy = X((dot, -14))
            r = 24 * s
            a2 = int(al * (1 - spread))
            d.ellipse([P_(cx - r - 5, cy - r - 5), P_(cx + r + 5, cy + r + 5)], fill=WH + (a2,))
            d.ellipse([P_(cx - r, cy - r), P_(cx + r, cy + r)], fill=dot_col + (a2,))
    k.aa(im, box, fn)


def footprint(im, c, s, fill_u):
    """Pianta del piede vista da sotto (due impronte) che si riempie di arancio in modo uniforme."""
    def fn(d, P_, ss):
        for sx in (-1, 1):
            cx = c[0] + sx * 120 * s
            pts = []
            for j in range(40):
                th = 2 * math.pi * j / 40
                rx = 68 * s * (1.0 if math.sin(th) < 0 else 0.82)
                ry = 190 * s
                x = math.cos(th) * rx * (1 + 0.12 * math.sin(th)) * (-sx if False else 1)
                y = -math.sin(th) * ry
                pts.append((cx + x - sx * 0.12 * (y), c[1] + y))
            if fill_u > 0:
                d.polygon([P_(*p) for p in pts], fill=k.ORANGE + (int(200 * fill_u),))
            d.polygon([P_(*p) for p in pts], outline=WH + (255,), width=5 * ss)
            for t_ in range(5):     # dita
                tx = cx + sx * (-46 + t_ * 23) * s * 1.0
                ty = c[1] - 222 * s + abs(t_ - 1.5) * 9 * s
                r = (17 - t_ * 2) * s
                if fill_u > 0:
                    d.ellipse([P_(tx - r, ty - r), P_(tx + r, ty + r)], fill=k.ORANGE + (int(200 * fill_u),))
                d.ellipse([P_(tx - r, ty - r), P_(tx + r, ty + r)], outline=WH + (255,), width=4 * ss)
    k.aa(im, (c[0] - 260 * s, c[1] - 260 * s, c[0] + 260 * s, c[1] + 220 * s), fn)


# ------------------------------------------------------------------ squat di lato (IMG_7646, 1080x1920)
# a ~4 s: piede (meta') 540,1780, bilanciere 665,905 -> la linea arancio dal piede al bilanciere
LATO_FOOT, LATO_BAR = (540, 1782), (665, 905)


def title_230():
    f = k.font(k.F_BI, 120)
    im = Image.new("RGBA", (int(f.getlength("230 KG") + 70), 170), k.ORANGE + (255,))
    ImageDraw.Draw(im).text((im.width / 2, 88), "230 KG", font=f, fill=WH + (255,), anchor="mm")
    return im


def top_layer():
    t230 = title_230()
    mj_bg, mj_foot, mj_top = mj_silhouette()
    lab_vert = k.label_img("TROPPO VERTICALE", k.BLACK, size=48, padx=24)
    lab_tutto = [k.label_img("PESO SU", k.BLACK, size=56, padx=26), k.label_img("TUTTO IL PIEDE", k.ORANGE, size=56,
                                                                                padx=26)]
    lab_om = k.label_img("PRESSIONE OMOGENEA", k.ORANGE, size=48, padx=24)
    lab_terra = k.label_img("PESO A TERRA", k.BLACK, size=48, padx=24)
    MJ_T = T[1] - MJ_DUR

    def fn(im, t):
        if t < MJ_T:                                       # 1) gara a tutto schermo, gia' in discesa
            fr = TOP.frame("gara", GARA, HOOK_SS, 0.0)
            im.paste(k.zoom(fr, GZ, GC), (0, 0))
            k.put(im, t230, 540, 330, 1)
        elif t < T[1]:                                     # 1b) "Michael Jackson": sagoma | squat di lato
            u = t - MJ_T
            im.paste(mj_bg, (0, 0))
            fr = TOP.frame("lato_mj", LATO, 3.9, MJ_T)
            x0 = 300
            im.paste(fr.crop((x0, 0, x0 + 540, 1920)), (540, 0))
            ImageDraw.Draw(im).rectangle([537, 0, 542, 1920], fill=k.ORANGE)
            pr = k.ease((u - 0.15) / 0.4)
            pen_line(im, mj_foot, mj_top, pr, k.ORANGE, 10)
            # su Manuel la stessa linea arancio: dal piede al bilanciere (la sua inclinazione vera, ~8 gradi)
            pen_line(im, (LATO_FOOT[0] - x0 + 540, LATO_FOOT[1]), (LATO_BAR[0] - x0 + 540, LATO_BAR[1] - 120), pr,
                     k.ORANGE, 10)
        elif t < T[2]:                                     # 2) split: squat di lato che si sbilancia
            fr = TOP.frame("lato2", LATO, 3.4, T[1])
            im.paste(fr.crop((0, 560, 1080, 1520)), (0, 0))
            u = t - T[1]
            arrow(im, (560, 470), (720, 470), k.ease((u - 0.35) / 0.4))
        elif t < T[3]:                                     # 3) split: troppo verticale, peso sul tallone
            ImageDraw.Draw(im).rectangle([0, 0, 1080, 960], fill=DARKC)
            u = t - T[2]
            draw_foot(im, (470, 820), 0.72, dot=-125, body_ang=-1.5, dot_col=GREY)
            if u > 0.6:     # il pallino "pesa" sul tallone
                pass
            k.put(im, lab_vert, 770, 420, k.pop((u - 0.1) / 0.28))
        elif t < T[4]:                                     # 4) piede a tutto schermo: peso su tutto il piede
            u = t - T[3]
            mv = k.ease((u - 0.9) / 0.8)                   # "l'intenzione": il pallino va avanti
            sp = k.ease((u - 2.1) / 0.8)                   # "distribuito su tutto il piede": si allarga
            draw_foot(im, (420, 1150), 1.0, dot=lerp(-125, 30, mv), spread=sp, body_ang=lerp(-1.5, 6, mv),
                      dot_col=GREY if mv < 0.5 else k.ORANGE)
            if sp > 0.3:
                s2 = k.pop((u - 2.2) / 0.28)
                k.put(im, lab_tutto[0], 790, 560, s2)
                k.put(im, lab_tutto[1], 790, 646, s2)
        elif t < T[5]:                                     # 5) split: pianta del piede, pressione omogenea
            ImageDraw.Draw(im).rectangle([0, 0, 1080, 960], fill=DARKC)
            u = t - T[4]
            footprint(im, (540, 560), 1.05, k.ease((u - 0.15) / 0.6))
            k.put(im, lab_om, 540, 270, k.pop((u - 0.6) / 0.28))
        elif t < T[6]:                                     # 6) split: squat di lato, frecce verso terra
            fr = TOP.frame("lato6", LATO, 4.0, T[5])
            im.paste(fr.crop((0, 760, 1080, 1720)), (0, 0))
            u = t - T[5]
            for j, x in enumerate((470, 650)):
                arrow(im, (x, 560), (x, 840), k.ease((u - 0.25 - j * 0.12) / 0.45), width=14, head=42)
            k.put(im, lab_terra, 540, 300, k.pop((u - 0.2) / 0.28))
        else:                                              # 7) gara: parte la discesa (rientra il 1o fotogramma)
            fr = TOP.frame("loop", GARA, HOOK_SS - (T_END - T[6]), T[6])
            im.paste(k.zoom(fr, GZ, GC), (0, 0))
            k.put(im, t230, 540, 330, 1)
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def cta():
    """CTA dal 7 s (Manuel 17/12: dinamica come Elia): riquadro arancio a 2 righe con il segnalibro a sinistra; entra
    con pop + suono, dopo 0,7 s un tap (cerchio che si allarga + rimbalzo) lo riempie di bianco, con suono."""
    f = k.font(k.F_BI, 46)
    lines = ("SALVALO PER IL", "PROSSIMO SQUAT")
    tw = max(f.getlength(x) for x in lines)
    bw, bh = int(tw + 150), 116
    box = Image.new("RGBA", (bw, bh), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(lines):
        d.text((118 + tw / 2, 33 + i * 50), ln, font=f, fill=WH + (255,), anchor="mm")
    BM = (62, 58)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 22 * sc, 33 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 16 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(7 * sc) * ss, joint="curve")
        return fn

    def fn(im, t):
        if not (T_CTA <= t < T[6]):
            return
        lay = box.copy()
        v = t - TAP
        sc = 1 + 0.2 * math.sin(math.pi * v / 0.35) if 0 <= v < 0.35 else 1.0
        k.aa(lay, (BM[0] - 50, BM[1] - 56, BM[0] + 50, BM[1] + 56), mark(t >= TAP, sc))
        if 0 <= v < 0.45:
            r = 16 + 52 * k.ease_out(v / 0.45)
            al = int(230 * (1 - v / 0.45))

            def fc(d2, P_, ss):
                d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=5 * ss)
            k.aa(lay, (0, 0, 130, bh), fc)
        k.put(im, lay, 510, 1441, k.pop((t - T_CTA) / 0.28))
    assert bw <= 780, bw
    return fn


TAP = T_CTA + 0.7


def sub_y(t):
    if SPLIT(t):
        return 870
    if t < T[1] or t >= T[6]:
        return 1450 if t < T_CTA else 1270
    return 1270


def build():
    pages = vo.kara_pages(VOICE, TRJ)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    L = [top_layer(), cta(), vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=980, first_from=0.0)]
    sw = 0.06
    MJ_T = T[1] - MJ_DUR
    sfx = [(MJ_T - 0.05, "whoosh", 0.08), (MJ_T + 0.15, "disegno", 0.07), (T[1] - 0.05, "swoosh", sw),
           (T[2] - 0.05, "swoosh", sw), (T[2] + 0.1, "pop", 0.10), (T[3] - 0.05, "swoosh", sw),
           (T[3] + 1.8, "comparsa", 0.09), (T[4] - 0.05, "swoosh", sw), (T[4] + 0.6, "pop", 0.10),
           (T[5] - 0.05, "swoosh", sw), (T[5] + 0.25, "trascina", 0.07), (T_CTA, "pop", 0.14), (TAP, "click", 0.10), (TAP + 0.02, "pop", 0.07),
           (T[6] - 0.05, "swoosh", sw)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "MJ", round(MJ_T, 2))
    out = f"{OUT}/squat_jackson.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2]),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    if sys.argv[1:] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)})
        for p in vo.kara_pages(VOICE, TRJ):
            print([(w, round(t, 2)) for w, t in p if t is not None])
    else:
        build()
