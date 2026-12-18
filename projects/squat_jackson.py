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
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

S = "/home/user/Video-maker/src_squat"
P = f"{S}/IMG_9945.MOV"
GARA, LATO = f"{S}/IMG_4930.MOV", f"{S}/IMG_7646.MOV"
PIEDE = f"{S}/IMG_7178.MOV"   # squat di lato con il piede ben visibile (Drive "nuova" id 1eTUvxQ8f5vcClfToD3nTrgak-Uhn-6ta)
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
MJ_DUR = 1.05                         # split sagoma | squat di lato su "Michael Jackson"

SPLIT_I = (1, 5)                     # revisione 18/12: frasi 3-5 sullo squat di lato a tutto schermo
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

    def frame(self, key, src, ss, t0, sp=1.0):
        if self.cur is None or self.cur[0] != key:
            if self.cur:
                self.cur[1].close()
            n = round((T_END - t0) * k.FPS) + 3
            self.cur = (key, k.Clip(src, ss, n, sp))
        return self.cur[1].read()

    def still(self, src, ss):
        if not hasattr(self, "frz"):
            self.frz = {}
        if (src, ss) not in self.frz:
            c = k.Clip(src, ss, 1)
            self.frz[(src, ss)] = c.read().copy()
            c.close()
        return self.frz[(src, ss)]


TOP = Top()
MJ_CACHE = {}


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
MJ_ANG = 37          # Revisione 18/12: corpo dritto inclinato ~45 gradi, come il busto di Manuel in buca (IMG_7646 6,4 s)


def mj_silhouette(w=540, h=1920, ang=MJ_ANG, big=False):
    """Sagoma nera su fondo chiaro: piedi uniti a terra, corpo dritto inclinato in avanti (a destra) dai piedi, braccia
    lungo i fianchi, cappello a tesa. Ritorna (sfondo, punto dell'anca, punto della cima del cappello)."""
    bg = Image.new("RGB", (w, h), (226, 222, 214))
    g = Image.new("L", (w, h), 0)
    ImageDraw.Draw(g).ellipse([w * 0.5 - 330, 600, w * 0.5 + 330, 1900], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGB", (w, h), (246, 243, 236)), bg, g)
    d = ImageDraw.Draw(bg)
    fy = 1500 if big else 1510
    d.line([(0, fy + 4), (w, fy + 4)], fill=(150, 146, 138), width=3)
    px, py = (120, fy) if big else (95, fy)   # perno: punta dei piedi (restano ferme sulla linea del pavimento)
    a = math.radians(ang)
    s = 0.66 if big else 0.5

    def R(x, y):                         # coordinate locali (x avanti, y in su dal perno) -> ruotate in avanti
        x, y = x * s, y * s
        return (px + x * math.cos(a) + y * math.sin(a), py - (y * math.cos(a) - x * math.sin(a)))
    BK = (10, 10, 12)
    poly = lambda pts, c=BK: d.polygon([R(x, y) for x, y in pts], fill=c)

    def disc(x, y, r, c=BK):
        cc = R(x, y)
        d.ellipse([cc[0] - r * s, cc[1] - r * s, cc[0] + r * s, cc[1] + r * s], fill=c)
    poly([(-92, 0), (40, 0), (46, 14), (30, 30), (-92, 34)])                    # scarpe (piedi uniti)
    poly([(-80, 30), (-14, 30), (-14, 64), (-80, 64)], (245, 245, 245))        # calze bianche
    poly([(-88, 60), (-6, 60), (-2, 500), (-100, 506)])                         # pantaloni
    poly([(-112, 470), (10, 470), (26, 800), (-128, 808)])                      # giacca
    disc(-52, 800, 80)                                                          # spalle
    poly([(-44, 830), (-4, 830), (-2, 880), (-42, 880)])                        # collo
    disc(-20, 930, 60)                                                          # testa
    poly([(-160, 975), (128, 962), (132, 988), (-156, 1000)])                   # tesa larga del cappello
    poly([(-92, 986), (60, 980), (52, 1086), (-84, 1092)])                      # cupola
    poly([(-6, 520), (26, 520), (30, 790), (-2, 800)], (32, 32, 36))           # braccio lungo il fianco
    poly([(-6, 470), (26, 470), (28, 524), (-4, 524)], (32, 32, 36))           # mano
    return bg, R(-30, 40), R(-20, 1092)


# ------------------------------------------------------------------ squat di lato (IMG_7646, 1080x1920)
HEEL, MIDF, TOE = (556, 1690), (620, 1705), (695, 1712)      # IMG_7178 (tallone = dietro, Manuel guarda a destra)      # piede davanti, fermo per tutto il video
F_SRC, F_SCR = (620, 1705), (540, 1330)                      # il piede va a y 1330 (sopra l'interfaccia di Instagram)
TORSO = [(0.3, (540, 1100), (560, 660)), (4.5, (520, 1080), (562, 640)), (5.3, (515, 1085), (575, 650))]   # IMG_7178
MJ_HIP, MJ_SH = (175, 1445), (420, 1215)                     # (vecchio: busto in buca IMG_7646 6,3 s)
LW, RX0 = 620, 400                                           # split: sagoma 620 px | setup IMG_7178 460 px
SET_FOOT, SET_BAR = (620, 1680), (750, 770)                  # IMG_7178 5,2 s: meta' piede e bilanciere (~8 gradi)
L34_SS, L34_SP = 0.3, 0.8                                   # setup rallentato sotto le frasi 3-4


def torso_at(st):
    if st <= TORSO[0][0]:
        return TORSO[0][1:]
    for (t0, a0, b0), (t1, a1, b1) in zip(TORSO[:-1], TORSO[1:]):
        if st <= t1:
            u = (st - t0) / (t1 - t0)
            return lerp_pt(a0, a1, u), lerp_pt(b0, b1, u)
    return TORSO[-1][1:]


def floor_ext(a, n=700):
    """Il pavimento continua sotto il fotogramma (Manuel 18/12: niente vuoto): gomma del pavimento vero (zona libera a
    destra dei piedi) ripetuta, portata alla luminosita' delle ultime righe e raccordata senza riga."""
    patch = a[1835:1915, 660:1080].astype(np.float32)               # 80 x 420 di gomma
    row = np.concatenate([patch, patch[:, ::-1], patch, patch[:, ::-1]], axis=1)[:, :1080]
    tile = np.concatenate([row, row[::-1]] * ((n // 160) + 1), axis=0)[:n]
    last = a[-24:].astype(np.float32).mean(axis=0)                  # ultime righe (1080 x 3)
    lb = np.asarray(Image.fromarray(np.repeat(last[None], 8, 0).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(30))).astype(np.float32)[4]        # luminosita' per colonna, morbida
    tm = np.asarray(Image.fromarray(tile.mean(axis=0)[None].repeat(8, 0).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(30))).astype(np.float32)[4]
    gain = np.clip(lb / np.maximum(tm, 1), 0.6, 1.6)
    yy = np.arange(n)[:, None, None]
    g = 1 + (gain[None] - 1) * np.clip(1 - yy / 400.0, 0, 1)           # colori uguali all'attacco, poi la gomma
    ext = tile * g
    w = np.clip(yy / 22.0, 0, 1)                                      # i primi px sfumano dall'ultima riga
    ext = ext * w + np.repeat(a[-1:].astype(np.float32), n, 0) * (1 - w)
    ext = np.asarray(Image.fromarray(ext.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    return ext


def lato_view(fr, z):
    """Inquadratura sui piedi con il piede a F_SCR: sotto il fotogramma il pavimento continua (riflesso sfocato e
    scurito: e' la zona coperta dall'interfaccia). Ritorna immagine e funzione sorgente -> schermo."""
    a = np.asarray(fr)
    ext = floor_ext(a)
    big = Image.fromarray(np.vstack([a, ext]))
    band = big.crop((0, 1880, 1080, 2000)).filter(ImageFilter.GaussianBlur(9))   # giunzione invisibile
    msk = Image.fromarray((np.sin(np.linspace(0, np.pi, 120))[:, None].repeat(1080, 1) * 255).astype(np.uint8))
    big.paste(band, (0, 1880), msk)
    w, h = 1080 / z, 1920 / z
    x0 = min(max(F_SRC[0] - F_SCR[0] / z, 0), 1080 - w)
    y0 = min(max(F_SRC[1] - F_SCR[1] / z, 0), 2620 - h)
    img = big.resize((1080, 1920), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    return img, (lambda p: ((p[0] - x0) * z, (p[1] - y0) * z))


def heel_dot(im, c, r, col, a=255):
    def fn(d, P_, ss):
        d.ellipse([P_(c[0] - r - 6, c[1] - r - 6), P_(c[0] + r + 6, c[1] + r + 6)], fill=WH + (a,))
        d.ellipse([P_(c[0] - r, c[1] - r), P_(c[0] + r, c[1] + r)], fill=col + (a,))
    k.aa(im, (c[0] - r - 10, c[1] - r - 10, c[0] + r + 10, c[1] + r + 10), fn)


def pressure_map(im, M, z, spread, dot_x):
    """Mappa di pressione arancio lungo la pianta (dal tallone alle punte), sul piede vero."""
    if spread <= 0:
        return
    pts = [(lerp(dot_x, x, spread), lerp(HEEL[1], TOE[1], (x - HEEL[0]) / (TOE[0] - HEEL[0])))
           for x in (HEEL[0] - 4, 588, MIDF[0], 655, TOE[0] - 6)]

    def fn(d, P_, ss):
        for x, y in pts:
            cx, cy = M((x, y))
            rr = 22 * z * (0.5 + 0.5 * spread)
            for f, a2 in ((1.0, 70), (0.7, 140), (0.42, 235)):
                d.ellipse([P_(cx - rr * f * 1.5, cy - rr * f * 0.6), P_(cx + rr * f * 1.5, cy + rr * f * 0.6)],
                          fill=k.ORANGE + (int(a2 * spread),))
    c = M(MIDF)
    k.aa(im, (c[0] - 150 * z, c[1] - 60 * z, c[0] + 150 * z, c[1] + 60 * z), fn)


def title_230():
    f = k.font(k.F_BI, 120)
    im = Image.new("RGBA", (int(f.getlength("230 KG") + 70), 170), k.ORANGE + (255,))
    ImageDraw.Draw(im).text((im.width / 2, 88), "230 KG", font=f, fill=WH + (255,), anchor="mm")
    return im


def top_layer(KW):
    t230 = title_230()
    mj_bg, mj_hip, mj_top = mj_silhouette()
    lab_vert = [k.label_img("TROPPO", k.BLACK, size=70, padx=24), k.label_img("VERTICALE", k.BLACK, size=70, padx=24)]
    lab_tutto = [k.label_img("PESO SU", k.BLACK, size=70, padx=24), k.label_img("TUTTO", k.ORANGE, size=70, padx=24),
                 k.label_img("IL PIEDE", k.ORANGE, size=70, padx=24)]
    lab_om = k.label_img("PRESSIONE OMOGENEA", k.ORANGE, size=70, padx=24)
    lab_terra = k.label_img("PESO A TERRA", k.BLACK, size=76, padx=26)
    MJ_T = T[1] - MJ_DUR
    L5_SS = L34_SS + (T[4] - T[2]) * L34_SP

    def fn(im, t):
        if t < MJ_T:                                       # 1) gara a tutto schermo, gia' in discesa
            fr = TOP.frame("gara", GARA, HOOK_SS, 0.0)
            im.paste(k.zoom(fr, GZ, GC), (0, 0))
            k.put(im, t230, 540, 330, 1)
        elif t < T[1]:                                     # 1b) "Michael Jackson": la sagoma ruota sui piedi
            u = t - MJ_T
            ang = MJ_ANG * k.ease((u - 0.05) / 0.6)
            key = round(ang, 1)
            if key not in MJ_CACHE:
                MJ_CACHE[key] = mj_silhouette(w=LW, ang=key, big=True)
            bg_, mj_f, mj_t = MJ_CACHE[key]
            im.paste(bg_, (0, 0))
            fr = TOP.still(PIEDE, 5.2)                     # il setup: in piedi, poco prima della discesa
            im.paste(fr.crop((RX0, 0, RX0 + 1080 - LW, 1920)), (LW, 0))
            ImageDraw.Draw(im).rectangle([LW - 3, 0, LW + 2, 1920], fill=k.ORANGE)
            pr = k.ease((u - 0.68) / 0.3)
            if pr > 0:
                pen_line(im, mj_f, mj_t, pr, k.ORANGE, 10)            # lungo il corpo della sagoma
                f2, b2 = (SET_FOOT[0] - RX0 + LW, SET_FOOT[1]), (SET_BAR[0] - RX0 + LW, SET_BAR[1])
                pen_line(im, f2, lerp_pt(f2, b2, 1.12), pr, k.ORANGE, 10)   # dal piede al bilanciere (la sua)
        elif t < T[2]:                                     # 2) split: squat di lato che si sbilancia
            fr = TOP.frame("lato2", LATO, 3.4, T[1])
            im.paste(fr.crop((0, 560, 1080, 1520)), (0, 0))
            u = t - T[1]
            arrow(im, (560, 470), (720, 470), k.ease((u - 0.35) / 0.4))
        elif t < T[4]:                                     # 3-4) squat di lato (setup rallentato) con le linee
            fr = TOP.frame("lato34", PIEDE, L34_SS, T[2], L34_SP)
            st = L34_SS + (t - T[2]) * L34_SP
            if t < T[3]:
                z = lerp(1.0, 1.05, (t - T[2]) / (T[3] - T[2]))
            else:
                z = lerp(1.05, 1.15, k.ease((t - T[3]) / (T[4] - T[3])))
            img, M = lato_view(fr, z)
            im.paste(img, (0, 0))
            hip, sh = torso_at(st)
            hs, ss_ = M(hip), M(sh)
            ext = lerp_pt(hs, ss_, 1.18)
            if t < T[3]:                                   # 3) TROPPO VERTICALE: busto + pallino grigio sul tallone
                u = t - T[2]
                pen_line(im, hs, ext, k.ease((u - 0.1) / 0.45), WH, 9)
                if u > 0.45:
                    c_ = M(HEEL)
                    ph = ((u - 0.75) % 0.7) / 0.7 if u > 0.75 else -1      # anello che pulsa: il peso "schiaccia" il tallone
                    if ph >= 0:
                        rr, al = 26 + 34 * k.ease_out(ph), int(220 * (1 - ph))

                        def fr_(d, P_, ss, rr=rr, al=al):
                            d.ellipse([P_(c_[0] - rr, c_[1] - rr), P_(c_[0] + rr, c_[1] + rr)], outline=WH + (al,),
                                      width=5 * ss)
                        k.aa(im, (c_[0] - 70, c_[1] - 70, c_[0] + 70, c_[1] + 70), fr_)
                    heel_dot(im, c_, 24 * k.pop((u - 0.45) / 0.3), GREY)
                    sv = k.pop((u - 0.55) / 0.28)
                    k.put(im, lab_vert[0], 740, 830, sv)
                    k.put(im, lab_vert[1], 740, 934, sv)
            else:                                          # 4) il pallino va avanti e si allarga su tutto il piede
                pen_line(im, hs, ext, 1, WH, 9, glow=False)
                mv = k.ease((t - KW["intenzione"]) / 0.6)
                sp = k.ease((t - KW["distribuito"]) / 0.7)
                dx = lerp(HEEL[0], MIDF[0], mv)
                pressure_map(im, M, z, sp, dx)
                if sp < 1:
                    heel_dot(im, M((dx, lerp(HEEL[1], MIDF[1], mv))), 24 * z / 1.05, GREY if mv < 0.5 else k.ORANGE, int(255 * (1 - sp)))
                if sp > 0.2:
                    s2 = k.pop((t - KW["distribuito"] - 0.15) / 0.28)
                    for j_, lb in enumerate(lab_tutto):
                        k.put(im, lb, 740, 760 + j_ * 100, s2)
        elif t < T[5]:                                     # 5) stesso video, zoom sui piedi con la mappa
            fr = TOP.frame("lato5", PIEDE, L5_SS, T[4])
            z = lerp(1.15, 1.0, k.ease((t - T[4]) / (T[5] - T[4])))   # zoom leggero: testa nel quadro, nitido
            img, M = lato_view(fr, z)
            im.paste(img, (0, 0))
            pressure_map(im, M, z, 1, MIDF[0])
            k.put(im, lab_om, 540, 305, k.pop((t - KW["sento"]) / 0.28))
        elif t < T[6]:                                     # 6) split: la risalita, frecce verso terra
            fr = TOP.frame("lato6", PIEDE, L5_SS + (T[5] - T[4]), T[5])
            im.paste(fr.crop((0, 760, 1080, 1720)), (0, 0))
            u = t - T[5]
            for j, x in enumerate((470, 650)):
                arrow(im, (x, 620), (x, 840), k.ease((u - 0.25 - j * 0.12) / 0.45), width=14, head=42)
            k.put(im, lab_terra, 540, 548, k.pop((u - 0.2) / 0.28))
        else:                                              # 7) gara: parte la discesa (rientra il 1o fotogramma)
            fr = TOP.frame("loop", GARA, HOOK_SS - (T_END - T[6]), T[6])
            im.paste(k.zoom(fr, GZ, GC), (0, 0))
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


T_SAVE = None        # inizio del titolo SALVALO = ultima frase tecnica (frase 6)


def save_title():
    """Dall'ultima frase tecnica alla fine: riquadro arancio x 90-990, y 300-470, 2 righe + segnalibro che entra vuoto
    e si riempie con un tap (come Elia); il tap si ripete 1,5 s prima della fine."""
    t0 = T[5]
    f = k.font(k.F_BI, 54)
    box = Image.new("RGBA", (900, 170), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(("SALVALO: TI SERVIRÀ", "AL PROSSIMO SQUAT")):
        d.text((540, 54 + i * 64), ln, font=f, fill=WH + (255,), anchor="mm")
    taps = [t0 + 0.4, T_END - 1.5]
    BM = (125, 85)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 30 * sc, 44 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 22 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(8 * sc) * ss, joint="curve")
        return fn

    def fn(im, t):
        if not (t0 <= t):
            return
        lay = box.copy()
        sc = 1.0
        for tp in taps:
            v = t - tp
            if 0 <= v < 0.35:
                sc = 1 + 0.18 * math.sin(math.pi * v / 0.35)
        k.aa(lay, (BM[0] - 70, BM[1] - 80, BM[0] + 70, BM[1] + 80), mark(t >= taps[0], sc))
        for tp in taps:
            v = t - tp
            if 0 <= v < 0.45:
                r = 20 + 70 * k.ease_out(v / 0.45)
                al = int(230 * (1 - v / 0.45))

                def fc(d2, P_, ss, r=r, al=al):
                    d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,),
                               width=6 * ss)
                k.aa(lay, (BM[0] - 95, BM[1] - 95, BM[0] + 95, BM[1] + 95), fc)
        k.put(im, lay, 540, 385, k.pop((t - t0) / 0.28))
    return fn, taps


def sub_y(t):
    if T[1] - MJ_DUR <= t < T[1]:
        return 345                    # split sagoma | setup: sopra la testa di Manuel
    if SPLIT(t):
        return 870
    if T[2] <= t < T[5]:
        return 1160                   # squat di lato: piede e mappa a ~1330, etichette piu' in alto a destra
    return 1450


def word_t(pages, w0):
    for p in pages:
        for w, tt in p:
            if tt is not None and vo.norm(w).startswith(w0):
                return tt
    raise KeyError(w0)


def build():
    pages = vo.kara_pages(VOICE, TRJ)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    KW = {"intenzione": word_t(pages, "lintenz"), "distribuito": word_t(pages, "distrib"),
          "sento": word_t(pages, "sento")}
    # Manuel 18/12: sottotitoli dal primo fotogramma anche qui ("230 kg di squat" resta, insieme a 230 KG)
    st, taps = save_title()
    L = [top_layer(KW), st, vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=980, first_from=0.0)]
    sw = 0.06
    MJ_T = T[1] - MJ_DUR
    sfx = [(MJ_T - 0.05, "whoosh", 0.08), (MJ_T + 0.12, "disegno", 0.07), (T[1] - 0.05, "swoosh", sw),
           (T[2] - 0.05, "swoosh", sw), (T[2] + 0.1, "disegno", 0.06), (T[2] + 0.5, "pop", 0.08),
           (KW["distribuito"], "comparsa", 0.09), (T[4] - 0.05, "swoosh", sw), (KW["sento"], "pop", 0.08),
           (T[5] - 0.05, "swoosh", sw), (T[5] + 0.02, "pop", 0.12), (taps[0], "pop", 0.05),
           (taps[0] + 0.01, "click", 0.06), (taps[1], "pop", 0.05), (T[5] + 0.25, "trascina", 0.06),
           (T[6] - 0.05, "swoosh", sw)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "MJ", round(MJ_T, 2), KW)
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
