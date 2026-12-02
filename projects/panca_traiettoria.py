#!/usr/bin/env python3
"""Reel "Il bilanciere non scende dritto" (panca, serie UN DETTAGLIO, 02/12/2026). Copy e decisioni:
projects/panca_traiettoria.md (DECISIONE FINALE: gancio "Questi sono 150 kg di panca" come registrato).
Girato (Drive parlati 02/12, `src_02dic/`): IMG_9488 parlato in camera; IMG_8487 bumper neri (apertura, rep in spinta
da 14,0); IMG_9430 di lato (lockout 7,6-9,7: linea polso-spalla); IMG_9340 dai piedi (rep 23,25-25,6: traccia vera del
disco blu, `track_plate.py`); IMG_9327 bumper neri/gialli (ponte, discesa 13,4).
Voce 1,15x (le frasi registrate sono piu' lunghe del copy da 15 s); tolta la frase "In base alla tua mobilita'..."
(76-80): resta "Se fai fatica in panca, adatta la tua traiettoria in base alle tue leve"."""
import json, math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_02dic"
P = f"{S}/IMG_9488.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
B_HOOK, B_SIDE, B_FEET, B_LOOP = f"{S}/IMG_8487.MOV", f"{S}/IMG_9430.MOV", f"{S}/IMG_9340.MOV", f"{S}/IMG_9327.mov"
OUT = "/home/user/Video-maker/out/panca_traiettoria"
SPV = 1.15

PIECES = [
    (P, 2.8, 7.7, "Questi sono 150 kg / di panca. | Ci avevi mai pensato | che il bilanciere / non scende dritto?"),
    (P, 30.9, 34.5, "Parto col polso / sopra la spalla, | schiena appoggiata / e petto alto."),
    (P, 55.0, 58.4, "Scendendo l'omero / va avanti, | per le leve fa una curva / il bilanciere."),
    (P, 93.3, 96.7, "Se fai fatica in panca, | adatta la tua traiettoria / in base alle tue leve."),
    (P, 114.4, 117.3, "Salva il contenuto | e scrivimi quanto spingi / adesso."),
    (P, 123.5, 124.7, "Guarda di nuovo:"),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.07)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_POLSO, T_OMERO, T_FATICA, T_SALVA, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_SCH = rt(32.62)       # "schiena appoggiata": frecce sul fondo della panca
T_PW = rt(31.7)         # "polso": linea polso-spalla nel modello
T_DRITTO = rt(7.1)      # "dritto": X sulla verticale
T_PETTO = rt(33.7)      # "petto alto"
T_AVANTI = rt(56.45)    # fine "va avanti"
T_LEVE = rt(56.5)       # "per le leve"
T_CURVA = rt(57.45)     # "curva"
T_CI = vo.src_to_reel(VOICE, P, 5.1, sp=SPV)   # "Ci avevi mai pensato": stacco dopo la concentrica
T_Q = 7.0               # domanda a schermo

HOOK_SS = 13.9          # IMG_8487: bilanciere al petto -> il reel parte sulla spinta (Manuel 02/12)
CI_SS = 5.5             # IMG_9340: ripetizione intera (discesa 5,6-6,6, spinta fino a 7,5) su "Ci avevi mai pensato..."
SIDE_SS = 7.55          # IMG_9430: braccia tese ferme
FEET_SS = 23.25         # IMG_9340: rep 23,3-25,6
# ponte (Manuel 02/12): niente IMG_9327; la discesa di IMG_8487 che arriva al petto a 13,9, cosi' il loop riparte
# esatto sulla spinta del primo fotogramma
CAM_Y0 = 330            # ritaglio della camera nella meta' bassa (faccia intera, spazio sopra i ricci)
FEET_Y0 = 120           # ritaglio di IMG_9340 nella meta' alta (disco tra y 390 e 585)
WRIST, SHOULDER = (845, 712), (763, 955)     # IMG_9430 a 7,9: polso e spalla (da verificare sul fotogramma)


# ------------------------------------------------------------------ split
def dark_top():
    im = Image.new("RGB", (k.W, 960), (12, 14, 19))
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 10 * (1 - abs(y - 560) / 560))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_top()


class Feed:
    """Clip letta in sequenza per la meta' alta dello split."""

    def __init__(self, path, ss, n):
        self.c = k.Clip(path, ss, n)

    def frame(self):
        return self.c.read()


def split_pre(top):
    """top(t) -> immagine 1080x960 per la meta' alta; sotto la camera (faccia intera); linea arancio sul taglio."""
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top(t), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def full_dark(fr, t):
    im = Image.new("RGB", (k.W, k.H), (12, 14, 19))
    im.paste(DARK, (0, 480))
    d = ImageDraw.Draw(im)
    for y in range(480):          # sfuma verso i bordi
        c = int(12 + 10 * (y / 480) * 0.0)
        d.line([(0, y), (k.W, y)], fill=(12, 14, 19))
    return im


def trim(shots, t0):
    out = []
    for s in shots:
        if s["t1"] <= t0:
            continue
        if s["t0"] < t0:
            s = dict(s, ss=s["ss"] + (t0 - s["t0"]) * s.get("sp", 1.0), t0=t0, nosw=False)
        out.append(s)
    return out


def shots():
    feet = {}

    def feet_top(t):
        if "f" not in feet:
            feet["f"] = Feed(B_FEET, FEET_SS, round((T_PON - T_SALVA) * k.FPS) + 4)
        fr = feet["f"].frame()
        return fr.crop((0, FEET_Y0, k.W, FEET_Y0 + 960))

    # Manuel 02/12: subito dopo la spinta da 150 kg parte lo split animato (niente altre clip in mezzo)
    cam_model = vo.cam_shots(G[1], T_OMERO, sp=SPV, z0=1, z1=1, c=(540, 960)) + \
        vo.cam_shots(G[2], T_FATICA, sp=SPV, z0=1, z1=1, c=(540, 960))
    for s in cam_model:
        s["pre"] = split_pre(lambda t: DARK)
    cam_feet = vo.cam_shots(G[4], T_PON, sp=SPV, z0=1, z1=1, c=(540, 960))
    for s in cam_feet:
        s["pre"] = split_pre(feet_top)
    # Manuel 02/12: spinta da 150 kg -> la sua panca di lato con la linea polso-spalla -> subito lo split animato
    return ([dict(t0=0, t1=T_CI, src=B_HOOK, ss=HOOK_SS),
             dict(t0=T_CI, t1=T_POLSO, src=B_SIDE, ss=SIDE_SS)] + cam_model +
            [dict(t0=T_FATICA, t1=T_SALVA, src=B_SIDE, ss=30.0, pre=full_dark)] + cam_feet +
            [dict(t0=T_PON, t1=T_END, src=B_HOOK, ss=HOOK_SS - (T_END - T_PON))])


# ------------------------------------------------------------------ disegno
def dashed(d, P_, ss, p0, p1, col, width=4, dash=16, gap=11, prog=1.0):
    L = math.dist(p0, p1) * prog
    if L <= 0:
        return
    ux, uy = (p1[0] - p0[0]) / math.dist(p0, p1), (p1[1] - p0[1]) / math.dist(p0, p1)
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([P_(p0[0] + ux * s, p0[1] + uy * s), P_(p0[0] + ux * e, p0[1] + uy * e)], fill=col, width=width * ss)
        s = e + gap


def ik(S_, B, lu, lf):
    """Gomito: due segmenti dalla spalla al polso, gomito verso i piedi (sinistra) e in basso."""
    dx, dy = B[0] - S_[0], B[1] - S_[1]
    dd = min(math.hypot(dx, dy), lu + lf - 0.01)
    ux, uy = dx / max(math.hypot(dx, dy), 1e-6), dy / max(math.hypot(dx, dy), 1e-6)
    a = (lu * lu - lf * lf + dd * dd) / (2 * dd)
    h = math.sqrt(max(lu * lu - a * a, 0))
    px, py = S_[0] + a * ux, S_[1] + a * uy
    c1, c2 = (px - h * uy, py + h * ux), (px + h * uy, py - h * ux)
    return c1 if c1[0] < c2[0] else c2


class Model:
    """Modello laterale a linee: panca, busto col petto alto, testa a destra, braccio, bilanciere (disco).
    La traiettoria: dal punto sopra la spalla al petto basso, curva verso i piedi (leve)."""

    def __init__(self, ox, oy, s=1.0, lu=140, lf=140, dx=110, depth=1.0):
        self.o, self.s = (ox, oy), s
        self.S = (ox + 120 * s, oy)                    # spalla
        self.lu, self.lf = lu * s, lf * s
        self.B0 = (self.S[0], self.S[1] - (self.lu + self.lf) * 0.985)
        self.B1 = (self.S[0] - dx * s, oy - 60 * s + (1 - depth) * 40 * s)
        self.dx = dx * s

    def bar(self, u):
        y = self.B0[1] + (self.B1[1] - self.B0[1]) * u
        x = self.B0[0] - self.dx * (u ** 1.7)
        return (x, y)

    def draw(self, im, u, a=1.0, trace=1.0, vert=0.0, chest=0.0, shoulder_line=0.0, vprog=1.0, xm=0.0, back=0.0, ghost=-1.0, ga=0.0):
        """u: posizione del bilanciere (0 alto, 1 al petto); trace: quanta curva arancio e' disegnata."""
        ox, oy = self.o
        s = self.s
        S_ = self.S
        B = self.bar(u)
        E = ik(S_, B, self.lu, self.lf)
        W_, Gr = (255, 255, 255, int(255 * a)), (150, 156, 168, int(200 * a))
        hip, chest_pt = (ox - 260 * s, oy + 14 * s), (ox + 20 * s, oy - 50 * s)

        def fn(d, P_, ss):
            # panca
            d.line([P_(ox - 330 * s, oy + 95 * s), P_(ox + 240 * s, oy + 95 * s)], fill=Gr, width=int(5 * s) * ss)
            for lx in (ox - 280 * s, ox + 170 * s):
                d.line([P_(lx, oy + 95 * s), P_(lx, oy + 125 * s)], fill=Gr, width=int(5 * s) * ss)
            # verticale di riferimento (grigia) e linea polso-spalla
            if vert > 0:
                dashed(d, P_, ss, self.B0, (self.B0[0], self.B1[1] + 10 * s), (150, 156, 168, int(220 * a * vert)),
                       width=max(int(3 * s), 2), prog=vprog)
            if ghost >= 0 and ga > 0:   # "dritto": un disco fantasma grigio scende in verticale, lasciando la scia
                gy1 = oy - 95 * s                     # si ferma sopra la testa del modello
                gx, gy = self.B0[0] + 95 * s, self.B0[1] + (gy1 - self.B0[1]) * ghost
                dashed(d, P_, ss, (gx, self.B0[1]), (gx, gy1), (170, 176, 188, int(230 * ga)),
                       width=max(int(4 * s), 2), prog=max(ghost, 0.001))
                pr = 46 * s
                d.ellipse([P_(gx - pr, gy - pr), P_(gx + pr, gy + pr)], outline=(170, 176, 188, int(200 * ga)),
                          width=int(4 * s) * ss)
                if xm > 0:
                    k.xmark(d, P_, ss, gx, (self.B0[1] + gy1) / 2, 38 * s, xm, width=int(10 * s))
            if xm > 0 and ghost < 0:       # "non scende dritto": X sulla verticale
                k.xmark(d, P_, ss, self.B0[0], (self.B0[1] + self.B1[1]) / 2 + 20 * s, 34 * s, xm, width=int(10 * s))
            if back > 0:     # "schiena appoggiata": il peso scarica sulla panca
                for j, bx in enumerate((ox - 190 * s, ox - 70 * s, ox + 50 * s)):
                    pr = min(max(back * 1.6 - j * 0.3, 0), 1)
                    if pr > 0:
                        k.arrow(d, P_, ss, [(bx, oy + 20 * s), (bx, oy + 82 * s)], pr, width=max(int(4 * s), 3),
                                head=int(16 * s))
            if shoulder_line > 0:
                dashed(d, P_, ss, (S_[0], S_[1] + 30 * s), (S_[0], self.B0[1] - 50 * s), W_, width=max(int(4 * s), 2),
                       prog=shoulder_line)
            # traiettoria arancio
            if trace > 0:
                n = max(int(40 * trace), 2)
                pts = [self.bar(trace * i / n) for i in range(n + 1)]
                d.line([P_(*p) for p in pts], fill=k.ORANGE + (int(255 * a),), width=int(7 * s) * ss, joint="curve")
            # busto, gamba, testa
            d.line([P_(ox - 430 * s, oy + 125 * s), P_(ox - 400 * s, oy - 30 * s), P_(*hip)], fill=W_,
                   width=int(6 * s) * ss, joint="curve")
            d.line([P_(*hip), P_(ox - 120 * s, oy - 22 * s), P_(*chest_pt), P_(S_[0] - 40 * s, oy - 30 * s), P_(*S_)], fill=W_, width=int(6 * s) * ss,
                   joint="curve")
            hx, hy, hr = S_[0] + 78 * s, oy - 2 * s, 34 * s
            d.ellipse([P_(hx - hr, hy - hr), P_(hx + hr, hy + hr)], outline=W_, width=int(5 * s) * ss)
            # braccio
            d.line([P_(*S_), P_(*E), P_(*B)], fill=W_, width=int(6 * s) * ss, joint="curve")
            for p in (S_, E, B):
                r = 9 * s
                d.ellipse([P_(p[0] - r, p[1] - r), P_(p[0] + r, p[1] + r)], fill=W_)
            # bilanciere visto di lato: disco
            pr = 46 * s
            d.ellipse([P_(B[0] - pr, B[1] - pr), P_(B[0] + pr, B[1] + pr)], outline=W_, width=int(4 * s) * ss)
            d.ellipse([P_(B[0] - 8 * s, B[1] - 8 * s), P_(B[0] + 8 * s, B[1] + 8 * s)], fill=k.ORANGE + (int(255 * a),))
            if chest > 0:      # petto alto: freccia verso l'alto
                p0 = (chest_pt[0], chest_pt[1] - 14 * s)
                k.arrow(d, P_, ss, [p0, (p0[0], p0[1] - 95 * s)], chest, width=max(int(6 * s), 3), head=int(22 * s))
        box = (ox - 460 * s, self.B0[1] - 70 * s, S_[0] + 140 * s, oy + 140 * s)
        k.aa(im, box, fn)


M1 = Model(700, 790, s=1.3)                              # nello split (meta' alta)
M_LONG = Model(600, 760, s=1.0, lu=170, lf=165, dx=150)   # due leve diverse, a tutto schermo (una sopra l'altra)
M_SHORT = Model(600, 1250, s=1.0, lu=112, lf=110, dx=65)


def model_layer():
    def fn(im, t):
        if T_POLSO <= t < T_FATICA:
            a = k.ease((t - T_POLSO) / 0.25)
            if t < T_OMERO:
                u, tr = 0.0, 0.0
            elif t < T_AVANTI:
                u = k.ease((t - T_OMERO) / (T_AVANTI - T_OMERO)); tr = u
            elif t < T_LEVE:
                u, tr = 1.0, 1.0
            else:
                u = 1 - k.ease((t - T_LEVE) / (T_FATICA - 0.25 - T_LEVE)); tr = 1.0
            sl = k.ease((t - T_PW) / 0.4) * (1 - k.ease((t - T_OMERO) / 0.3)) if t >= T_PW else 0
            ch = k.ease_out((t - T_PETTO) / 0.4) if T_PETTO <= t < T_OMERO + 0.3 else 0
            vert = k.ease((t - T_OMERO) / 0.3) * (1 - k.ease((t - (T_FATICA - 0.5)) / 0.4))
            vp = 1.0
            gh, ga = -1.0, 0.0
            if False:   # (disco fantasma tolto: nel gancio c'e' la panca vera di lato) disco fantasma che scende dritto accanto al modello, X su "dritto"
                gh = k.ease((t - T_CI - 0.2) / (T_DRITTO - T_CI - 0.2))
                ga = k.ease((t - T_CI - 0.1) / 0.25) * (1 - k.ease((t - T_POLSO) / 0.3))
            xm = 0
            bk = k.ease_out((t - T_SCH) / 0.45) * (1 - k.ease((t - T_OMERO) / 0.25)) if t >= T_SCH else 0
            M1.draw(im, u, a=a, trace=tr, vert=vert, chest=ch, shoulder_line=sl, vprog=vp, xm=xm, back=bk, ghost=gh, ga=ga)
        elif T_FATICA <= t < T_SALVA:
            a = k.ease((t - T_FATICA) / 0.2) * (1 - k.ease((t - (T_SALVA - 0.12)) / 0.12))
            d0, d1 = T_FATICA + 0.25, T_FATICA + 1.25
            if t < d1:
                u = k.ease((t - d0) / (d1 - d0)); tr = u
            else:
                u = 1 - k.ease((t - (d1 + 0.2)) / 0.9); tr = 1.0
            for m in (M_LONG, M_SHORT):
                m.draw(im, u, a=a, trace=tr, vert=a)
            for txt, y in (("LEVE LUNGHE", 640), ("LEVE CORTE", 1130)):
                if a > 0.05:
                    k.put(im, LAB[txt], 60 + LAB[txt].width / 2, y, k.pop((t - T_FATICA - 0.1) / 0.28), a)
    return fn


LAB = {}


def feet_trace():
    """Traccia vera del disco blu (IMG_9340) nella meta' alta dello split. Manuel 02/12: piu' elegante -> percorso
    levigato (media gaussiana sui fotogrammi del tracking), linea continua sottile con ombra morbida, coda che sfuma e
    testa a pallino; avanza in modo fluido anche tra un fotogramma e l'altro."""
    import numpy as np
    trk = np.array(json.load(open(f"{S}/trk_9340.json")), float)
    tt, xy = trk[:, 0], trk[:, 1:]
    g = np.exp(-0.5 * (np.arange(-9, 10) / 3.5) ** 2); g /= g.sum()
    pad = np.pad(xy, ((9, 9), (0, 0)), mode="edge")
    sm = np.stack([np.convolve(pad[:, c], g, mode="valid") for c in range(2)], 1)
    sm[:, 1] -= FEET_Y0

    def path(st):
        n = int(np.searchsorted(tt, st))
        pts = [tuple(p) for p in sm[:max(n, 1)]]
        if 0 < n < len(tt):          # punto intermedio: niente scatti a 30 fps
            u = (st - tt[n - 1]) / (tt[n] - tt[n - 1])
            pts.append(tuple(sm[n - 1] + (sm[n] - sm[n - 1]) * min(max(u, 0), 1)))
        return pts

    def fn(im, t):
        if not (T_SALVA <= t < T_PON):
            return
        pts = path(FEET_SS + (t - T_SALVA))
        if len(pts) < 2:
            return
        a_out = 1 - k.ease((t - (T_PON - 0.15)) / 0.15)

        def draw(d, P_, ss):
            d.line([P_(*p) for p in pts], fill=(0, 0, 0, int(90 * a_out)), width=11 * ss, joint="curve")
            n = len(pts)
            for i in range(1, n):        # coda che sfuma: i tratti piu' vecchi sono piu' trasparenti
                al = int(255 * a_out * (0.45 + 0.55 * (i / (n - 1)) ** 1.5))
                d.line([P_(*pts[i - 1]), P_(*pts[i])], fill=k.ORANGE + (al,), width=6 * ss)
            x, y = pts[-1]
            al = int(255 * a_out)
            d.ellipse([P_(x - 13, y - 13), P_(x + 13, y + 13)], outline=k.ORANGE + (al,), width=3 * ss)
            d.ellipse([P_(x - 6, y - 6), P_(x + 6, y + 6)], fill=(255, 255, 255, al))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        k.aa(im, (min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30), draw)
    return fn


def side_line():
    """IMG_9430: linea tratteggiata polso-spalla sulla stessa verticale, puntini su polso e spalla."""
    def fn(im, t):
        if not (T_CI <= t < T_POLSO):
            return
        pr = k.ease((t - T_CI - 0.15) / 0.5)
        (x0, y0), (x1, y1) = SHOULDER, WRIST
        ux, uy = (x1 - x0) / math.dist(SHOULDER, WRIST), (y1 - y0) / math.dist(SHOULDER, WRIST)
        a_, b_ = (x0 - ux * 40, y0 - uy * 40), (x1 + ux * 90, y1 + uy * 90)   # la linea passa per spalla e polso

        def draw(d, P_, ss):
            dashed(d, P_, ss, a_, b_, (255, 255, 255, 255), width=5, prog=pr)
            for i, p in enumerate((SHOULDER, WRIST)):
                sc = k.pop((t - T_CI - 0.1 - 0.15 * i) / 0.25)
                if sc > 0:
                    k.dot(d, P_, ss, p[0], p[1], 13, sc)
        k.aa(im, (min(a_[0], b_[0]) - 60, b_[1] - 60, max(a_[0], b_[0]) + 60, a_[1] + 60), draw)
    return fn


def scheda():
    items = [("POLSO SOPRA LA SPALLA", T_PW), ("PETTO ALTO", T_PETTO), ("LA CURVA = LE TUE LEVE", T_CURVA)]
    imgs = []
    for i, (txt, _) in enumerate(items):
        num = k.label_img(str(i + 1), k.ORANGE, size=38, padx=15, h=62)
        lab = k.label_img(txt, k.BLACK, size=38, padx=18, h=62)
        im = Image.new("RGBA", (num.width + lab.width, 50), (0, 0, 0, 0))
        im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
        imgs.append(im)

    def fn(im, t):
        if not (T_POLSO <= t < T_SALVA):
            return
        for i, (img, (_, t0)) in enumerate(zip(imgs, items)):
            if t >= t0:
                k.put(im, img, 30 + img.width / 2, 400 + i * 74, k.pop((t - t0) / 0.28))
    return fn


def domanda():
    r = k.label_img("QUANTO SPINGI DI PANCA?", k.BLACK, size=50)
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "👇", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                                                                  109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((56, 56), Image.LANCZOS)
    img = Image.new("RGBA", (r.width + 66, r.height), (0, 0, 0, 0))
    img.alpha_composite(r, (0, 0)); img.alpha_composite(em, (r.width + 10, (r.height - 56) // 2))

    def fn(im, t):
        if T_Q <= t < T_PON:
            k.put(im, img, 540, 300, k.pop((t - T_Q) / 0.3))
    return fn


def salva_icon(t0, t1):
    def fn(im, t):
        if not (t0 <= t < t1):
            return
        s = k.pop((t - t0) / 0.3) * (1 - k.ease((t - (t1 - 0.12)) / 0.12))
        if s <= 0:
            return
        cx, cy, w, h = 950, 1250, 64 * s, 88 * s

        def draw(d, P_, ss):
            pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx, cy + h / 4),
                   (cx - w / 2, cy + h / 2)]
            d.polygon([P_(*p) for p in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=4 * ss)
        k.aa(im, (cx - 60, cy - 70, cx + 60, cy + 70), draw)
    return fn


def sub_y(t):
    split = (T_POLSO <= t < T_FATICA) or (T_SALVA <= t < T_PON)
    return 1040 if split else 1480


def build(test=None):
    for txt in ("LEVE LUNGHE", "LEVE CORTE"):
        LAB[txt] = k.label_img(txt, k.ORANGE if "LUNGHE" in txt else k.BLACK, size=44, padx=20, h=68)
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    big = lambda: k.label_img("150 KG", k.ORANGE, size=100, padx=38)
    L = [k.popped(big, 0, T_CI, 540, 420, still=True),
         side_line(), model_layer(), feet_trace(), scheda(), domanda(),
         salva_icon(rt(114.55), T_PON),
         vo.kara_layer(pages, y=sub_y, size=66, end=T_END, first_from=0.0)]
    sfx = [(0.0, "pop", 0.18), (T_CI + 0.15, "disegno", 0.2), (T_POLSO, "comparsa", 0.18),
           (T_PW, "pop", 0.25), (T_PW + 0.05, "disegno", 0.15), (T_SCH, "trascina", 0.14), (T_PETTO, "pop", 0.25), (T_OMERO, "disegno", 0.22), (T_CURVA, "pop", 0.25),
           (T_Q, "pop", 0.25), (T_FATICA, "whoosh", 0.15), (T_FATICA + 0.25, "disegno", 0.2),
           (T_SALVA, "disegno", 0.18), (rt(114.55), "pop", 0.25)]
    out = f"{OUT}/panca_traiettoria.mp4"
    print({n: round(x, 2) for n, x in zip(["hook", "polso", "omero", "fatica", "salva", "pon", "end"], T)},
          "sch", round(T_SCH, 2), "petto", round(T_PETTO, 2), "curva", round(T_CURVA, 2))
    if test is not None:   # solo un fotogramma per controllare le posizioni
        return sh, L
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
