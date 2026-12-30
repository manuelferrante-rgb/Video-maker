#!/usr/bin/env python3
"""Reel DIP "Hai fastidio alla spalla?" (esce il 4/1/2027). Brief: projects/brief_editor_dip_spalla.md.
Parlato IMG_0311 (`src_dipspalla/p.mov`, solo voce). B-roll in `src_dipspalla/`: rosa = IMG_0218 (di lato, anche nel trial
"massimale di dip": qui 2a ripetizione e inquadratura stretta sul tricipite), bianca = IMG_0030 (fermo in buca), verde =
IMG_0292 (di fronte), elastico = IMG_8485, routine = esercizi di estensione (ritagliata sopra le scritte bruciate).
Alzate a tempo reale. Loop: si chiude sull'inizio della stessa discesa con cui si apre."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from elia_squat import track, cta_layer, emoji
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

S = "/home/user/Video-maker/src_dipspalla"
OUT = "/home/user/Video-maker/out/dip_spalla"
P = f"{S}/p.mov"
ROSA, BIANCA, VERDE, ELA, ROU, ROUD = (f"{S}/{n}" for n in
                                 ("rosa.mov", "bianca.mov", "verde.mov", "elastico.mov", "routine.mp4", "routine_dip.mp4"))
WH, OR = k.WHITE, k.ORANGE
SPEED = 1.15

PIECES = [
    (P, 7.70, 10.05, "Hai fastidio | alla spalla nel dip | quando scendi?"),
    (P, 12.85, 14.45, "Guarda questo video | fino alla fine."),
    (P, 24.10, 26.00, "Adesso nel dip | si scende di più:"),
    (P, 27.68, 29.45, "la spalla | sotto il gomito."),
    (P, 39.73, 42.10, "Scendere così tanto | può essere dannoso | per la spalla.", "fix_a"),
    (P, 44.40, 46.05, "Ma se ci lavori | con criterio,"),
    (P, 47.75, 50.45, "gestendo le progressioni | e variando gli stimoli,"),
    (P, 52.60, 54.30, "ci arrivi | senza farti male."),
    (P, 58.45, 60.70, "Io ho lavorato tanto | sull'estensione | della spalla."),
    (P, 65.80, 67.05, "Se vuoi la mia routine,"),
    (P, 70.36, 71.50, "commenta SPALLA.", "fix_a", "nosplit"),
    (P, 79.65, 80.22, "E se…", "fix_a", "fix_b", "nosplit"),        # ponte: "E se... | hai fastidio alla spalla nel dip"
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12, sp=SPEED)
TOTAL = math.ceil(TOTAL * 30) / 30
T = [round(g[0] * 30) / 30 for g in vo.groups(VOICE)] + [TOTAL]
T1, T2, T3, T3b, T4, T5, T5b, T6, T7, T8, T8b, T9, T_END = T
T_CTA = 8.0
T_PROG, T_STIM = T5b + 0.12, vo.src_to_reel(VOICE, P, 49.35, SPEED)
T_R2, T_R3 = T6 + 1.2, T6 + 2.5        # mobilita': elastico dall'alto | dip piedi a terra | allungamento a terra
BX = (50, 300, 560, 1207)              # riquadro del dip con elastico (come lo squat di Nico in road_200)
T_SAVE = T5 - 0.55                     # ~7 s
T_SPALLA = vo.src_to_reel(VOICE, P, 71.2, SPEED)

HOOK_SS = 8.50                         # discesa della 2a ripetizione
BUCA3 = 15.80                          # buca della 3a ripetizione
T_FERMO = T3b + 0.30                   # fermo immagine in buca
VE_SS, EL_SS = 11.50, 5.25
ZH, CH = 1.7, (367, 950)               # stretto su tricipite e spalla
Z3, C3 = 1.45, (420, 1000)


def boxed(crop, y0=295):
    """Routine: 540x960 con scritte bruciate a y ~585: riquadro quadrato ritagliato sopra le scritte."""
    B = (90, y0, 990, y0 + 900)
    mask = Image.new("L", (1800, 1800), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 1799, 1799], radius=64, fill=255)
    mask = mask.resize((900, 900), Image.LANCZOS)

    def pre(fr, t):
        q = fr.crop(tuple(2 * v for v in crop))
        bg = q.resize((108, 192)).filter(ImageFilter.GaussianBlur(7)).resize((k.W, k.H), Image.BICUBIC)
        bg = ImageEnhance.Brightness(bg).enhance(0.35)
        bg.paste(q.resize((900, 900), Image.LANCZOS), B[:2], mask)
        im = bg.convert("RGBA")
        k.aa(im, (B[0] - 10, B[1] - 10, B[2] + 10, B[3] + 10),
             lambda d, Q, ss: d.rounded_rectangle([Q(*B[:2]), Q(*B[2:])], radius=32 * ss, outline=OR + (255,),
                                                  width=7 * ss), ss=2)
        return im.convert("RGB")
    return pre


def solo_pre(fr, t):
    """Dip con elastico in riquadro a sinistra, sfondo scuro: a destra l'elenco."""
    bg = fr.resize((108, 192)).filter(ImageFilter.GaussianBlur(7)).resize((k.W, k.H), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    w, h = BX[2] - BX[0], BX[3] - BX[1]
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 2 * w - 1, 2 * h - 1], radius=56, fill=255)
    bg.paste(fr.resize((w, h), Image.LANCZOS), BX[:2], m.resize((w, h), Image.LANCZOS))
    im = bg.convert("RGBA")
    k.aa(im, (BX[0] - 10, BX[1] - 10, BX[2] + 10, BX[3] + 10),
         lambda d, Q, ss: d.rounded_rectangle([Q(*BX[:2]), Q(*BX[2:])], radius=28 * ss, outline=OR + (255,),
                                              width=7 * ss), ss=2)
    return im.convert("RGB")


def shots():
    return [dict(t0=0, t1=T3, src=ROSA, ss=HOOK_SS, z0=ZH, z1=ZH, c=CH),
            dict(t0=T3, t1=T4, src=ROSA, ss=BUCA3 - (T_FERMO - T3), z0=Z3, z1=Z3, c=C3, live=T_FERMO - T3),
            dict(t0=T4, t1=T5, src=VERDE, ss=VE_SS),
            dict(t0=T5, t1=T5b, src=BIANCA, ss=10.15, z0=1.25, z1=1.25, c=(430, 1000)),
            dict(t0=T5b, t1=T6, src=ELA, ss=EL_SS, pre=solo_pre),
            dict(t0=T6, t1=T_R2, src=ROU, ss=59.95, pre=boxed((60, 95, 540, 575))),
            dict(t0=T_R2, t1=T_R3, src=ROUD, ss=37.78 - 36.3 - (T_R3 - T_R2), pre=boxed((0, 330, 480, 810)), nosw=True),
            dict(t0=T_R3, t1=T8b, src=ROU, ss=41.62, pre=boxed((0, 330, 480, 810)), nosw=True),
            dict(t0=T8b, t1=T_END, src=ROSA, ss=HOOK_SS - (T_END - T8b), z0=ZH, z1=ZH, c=CH)]


chip = lambda s, bg=k.BLACK, size=58: k.label_img(s, bg, size=size, padx=26)


def ring(im, c, t, t0, t1, r=95):
    """Cerchio arancio sulla spalla con onda che si allarga (fastidio)."""
    if not (t0 <= t < t1):
        return
    a = min(1, (t1 - t) / 0.2)
    p = k.pop((t - t0) / 0.3)
    u = ((t - t0) % 0.6) / 0.6
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))

    def draw(d, Q, ss):
        for rr, al, w, col in ((r * p + 7, 255, 4, WH), (r * p, 255, 11, OR), (r * (1 + 0.55 * u), 200 * (1 - u), 7, OR)):
            d.ellipse([Q(c[0] - rr, c[1] - rr), Q(c[0] + rr, c[1] + rr)], outline=col + (int(al * a),), width=w * ss)
    if p > 0:
        k.aa(lay, (c[0] - 170, c[1] - 170, c[0] + 170, c[1] + 170), draw)
        im.alpha_composite(lay)


SH2 = [(8.5, (308, 713)), (8.93, (352, 785)), (9.2, (425, 885)), (9.4, (440, 930)), (9.6, (442, 958)), (9.8, (442, 965)), (10.2, (440, 960)), (10.4, (430, 930)),
       (10.6, (410, 870))]
SHV = [(11.6, (600, 620)), (11.8, (587, 680)), (12.0, (573, 733)), (12.2, (560, 780)), (12.4, (547, 785)),
       (12.6, (567, 739)), (12.8, (587, 693)), (13.0, (580, 627))]


RED = (255, 38, 28)
PER = 0.60                             # un lampo ogni 0,6 s (come la sirena)
T_AL = 2.10                            # l'allarme si spegne prima che Manuel torni su
SIR = (172, 372)                       # lampeggiante, in alto a sinistra


def allarme():
    """Allarme sul gancio: lampeggiante con la luce che gira, bagliore rosso ai bordi, spalla che si accende,
    FASTIDIO / ALLA SPALLA. Rientra negli ultimi fotogrammi per il loop."""
    import numpy as np
    l1, l2 = chip("FASTIDIO", k.BLACK, 72), chip("ALLA SPALLA", (214, 24, 20), 72)
    yy, xx = np.mgrid[0:k.H, 0:k.W].astype(np.float32)
    e = np.minimum(np.minimum(xx, k.W - xx) / 330, np.minimum(yy, k.H - yy) / 520)
    vig = (np.clip(1 - e, 0, 1) ** 1.7 * 0.80 + 0.10)
    g = np.mgrid[-230:230, -230:230].astype(np.float32)
    glow = np.clip(1 - np.hypot(g[0], g[1]) / 230, 0, 1) ** 1.3

    fall = np.clip(1 - np.abs(np.arange(660, dtype=np.float32) - SIR[0]) / 400, 0, 1)[None, :]   # il fascio sfuma

    def solid(m):
        im = Image.new("RGBA", (m.shape[1], m.shape[0]), RED + (0,))
        im.putalpha(Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8)))
        return im

    def fn(im, t):
        if t < T_AL:
            u, a = t, min(1, (T_AL - t) / 0.25)
        elif t >= T9:                               # ponte verso il primo fotogramma
            u, a = t - T_END, min(1, (t - T9) / 0.15)
        else:
            return
        ph = 2 * math.pi * u / PER
        L_ = 0.5 + 0.5 * math.cos(ph)                        # 1 = lampo pieno (anche al primo fotogramma)
        im.alpha_composite(solid(vig * (0.15 + 0.60 * L_) * a))
        c = k.map_pt(track(SH2, HOOK_SS + max(u, 0)), ZH, CH)
        im.alpha_composite(solid(glow * (0.30 + 0.55 * L_) * a), (int(c[0] - 230), int(c[1] - 230)))
        x, y = SIR
        # fasci che girano
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        w = math.cos(ph / 2)
        for sg in (1, -1):
            r, h = 420 * w * sg, 40 + 95 * abs(w)
            k.aa(lay, (0, y - 160, 640, y + 160), lambda d, Q, ss: d.polygon(
                [Q(x, y - 18), Q(x + r, y - h), Q(x + r, y + h), Q(x, y + 18)], fill=(255, 70, 50, int(105 * a))), ss=2)
        lay = lay.crop((0, 150, 660, 600)).filter(ImageFilter.GaussianBlur(12))
        lay.putalpha(Image.fromarray((np.asarray(lay.getchannel("A")) * fall).astype(np.uint8)))
        im.alpha_composite(lay, (0, 150))
        # lampeggiante
        lam = Image.new("RGBA", im.size, (0, 0, 0, 0))

        def beacon(d, Q, ss):
            br = tuple(int(v0 + (v1 - v0) * L_) for v0, v1 in zip((190, 18, 16), (255, 62, 44)))
            d.rounded_rectangle([Q(x - 62, y - 82), Q(x + 62, y + 90)], radius=60 * ss, fill=br + (255,),
                                outline=WH + (255,), width=6 * ss)
            hx = x + 34 * math.sin(ph / 2)                   # la lampada dentro che gira
            d.ellipse([Q(hx - 24, y - 34), Q(hx + 24, y + 26)], fill=(255, int(120 + 110 * L_), int(95 + 100 * L_), 255))
            d.rounded_rectangle([Q(x - 84, y + 44), Q(x + 84, y + 92)], radius=12 * ss, fill=(22, 22, 24, 255),
                                outline=WH + (255,), width=6 * ss)
        k.aa(lam, (x - 95, y - 95, x + 95, y + 105), beacon)
        if a < 1:
            lam.putalpha(lam.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(lam)
        if 0.36 <= u:
            for l, yy_, d0 in ((l1, 330, 0.36), (l2, 428, 0.62)):
                p = k.pop((u - d0) / 0.25)
                if p > 0:
                    k.put(im, l, 292 + l.width / 2, yy_, p, a)
    return fn


def hook(im, t):
    s = HOOK_SS + t
    ring(im, k.map_pt(track(SH2, s), ZH, CH), t, 9.45 - HOOK_SS, 10.45 - HOOK_SS, r=105)


def dannoso(im, t):
    if T4 <= t < T5:
        s = VE_SS + t - T4
        ring(im, track(SHV, s), t, T4 + 0.42, T4 + 1.42)


def linea():
    """Fermo in buca: altezza del gomito (tratteggio bianco), linea arancio gomito-spalla, freccia: la spalla sta sotto."""
    a, b = chip("SPALLA", OR, 64), chip("SOTTO IL GOMITO", k.BLACK, 64)
    G, SP_ = k.map_pt((222, 905), Z3, C3), k.map_pt((440, 975), Z3, C3)

    def fn(im, t):
        if not (T_FERMO <= t < T4):
            return
        u = t - T_FERMO
        e, e2, e3 = k.ease_out(u / 0.25), k.ease_out((u - 0.15) / 0.3), k.ease_out((u - 0.35) / 0.25)

        def draw(d, Q, ss):
            x, xe = G[0] - 130, G[0] - 130 + (SP_[0] + 330 - G[0]) * e
            while x < xe:
                d.line([Q(x, G[1]), Q(min(x + 24, xe), G[1])], fill=WH + (255,), width=7 * ss)
                x += 40
            if e2 > 0:
                q = (G[0] + (SP_[0] - G[0]) * e2, G[1] + (SP_[1] - G[1]) * e2)
                d.line([Q(*G), Q(*q)], fill=OR + (255,), width=14 * ss)
                for p in (G, q):
                    d.ellipse([Q(p[0] - 19, p[1] - 19), Q(p[0] + 19, p[1] + 19)], fill=OR + (255,), outline=WH + (255,),
                              width=5 * ss)
            if e3 > 0:
                x, y1 = SP_[0] + 62, G[1] + 8
                y2 = y1 + (SP_[1] - y1) * e3
                d.line([Q(x, y1), Q(x, y2 - 16)], fill=WH + (255,), width=9 * ss)
                d.polygon([Q(x - 24, y2 - 24), Q(x + 24, y2 - 24), Q(x, y2 + 8)], fill=WH + (255,))
        k.aa(im, (60, G[1] - 60, 1020, SP_[1] + 60), draw)
        k.put(im, a, 540, 480, k.pop(u / 0.25))
        k.put(im, b, 540, 575, k.pop((u - 0.1) / 0.25))
    return fn


def stimoli():
    """Fermo in buca; poi elenco a destra del riquadro: PROGRESSIONI (barre che salgono con freccia) e STIMOLI
    (onda che cambia + le due varianti)."""
    f = chip("FERMO IN BUCA", OR)
    tag = k.label_img("ELASTICO", OR, size=52, padx=24)
    c1, c2 = (k.label_img(x, k.BLACK, size=50, padx=22) for x in ("PROGRESSIONI", "STIMOLI"))
    v1, v2 = (k.label_img(x, OR, size=44, padx=18) for x in ("FERMO IN BUCA", "ELASTICO"))
    CX, X0 = 800, 620
    kg = k.text_img("+ KG", size=44, fpath=k.F_BI, stroke=5)

    def fn(im, t):
        if T5 <= t < T5b:
            k.put(im, f, 540, 480, k.pop((t - T5) / 0.25))
        if not (T5b <= t < T6):
            return
        k.put(im, tag, (BX[0] + BX[2]) / 2, 352, k.pop((t - T5b) / 0.25))
        u = t - T_PROG
        k.put(im, c1, CX, 352, k.pop(u / 0.25))

        def bars(d, Q, ss):                                  # progressione: ogni blocco un po' piu' alto
            y1 = 690
            d.line([Q(X0 - 10, y1), Q(X0 + 370, y1)], fill=WH + (255,), width=6 * ss)
            for i, h in enumerate((70, 115, 165, 220)):
                e = k.ease_out((u - 0.12 - 0.17 * i) / 0.3)
                if e > 0:
                    x = X0 + 8 + 88 * i
                    d.rounded_rectangle([Q(x, y1 - 4 - h * e), Q(x + 66, y1 - 4)], radius=8 * ss,
                                        fill=(OR if i == 3 else WH) + (255,))
        if u > 0.1:
            k.aa(im, (X0 - 20, 440, X0 + 390, 700), bars)
            k.put(im, kg, X0 + 90, 480, k.pop((u - 0.7) / 0.25))
        w = t - T_STIM
        if w < 0:
            return
        k.put(im, c2, CX, 790, k.pop(w / 0.25))
        e = k.ease_out((w - 0.08) / 0.55)

        def wave(d, Q, ss):                                  # stimoli: intensita' che varia
            y0, n = 910, max(int(90 * e), 2)
            q = [(X0 + 8 + 350 * i / 90, y0 - 42 * math.sin(i / 90 * 5 * math.pi)) for i in range(n)]
            d.line([Q(*p) for p in q], fill=WH + (255,), width=9 * ss, joint="curve")
            for i in range(5):
                j = 9 + 18 * i
                if j < n:
                    x, y = X0 + 8 + 350 * j / 90, y0 - 42 * math.sin(j / 90 * 5 * math.pi)
                    d.ellipse([Q(x - 15, y - 15), Q(x + 15, y + 15)], fill=OR + (255,), outline=WH + (255,), width=4 * ss)
        k.aa(im, (X0 - 20, 840, X0 + 390, 980), wave)
        k.put(im, v1, CX, 1035, k.pop((w - 0.3) / 0.25))
        k.put(im, v2, CX, 1113, k.pop((w - 0.5) / 0.25))
    return fn


def salvalo():
    """SALVALO scritto in alto, segnalibro che si riempie con un tap."""
    f = k.font(k.F_BI, 70)
    w = int(f.getlength("SALVALO") + 180)
    box = Image.new("RGBA", (w, 128), OR + (255,))
    ImageDraw.Draw(box).text((w / 2 + 42, 65), "SALVALO", font=f, fill=WH + (255,), anchor="mm")
    tap, BM, t1 = T_SAVE + 0.45, (64, 64), T5b

    def fn(im, t):
        if not (T_SAVE <= t < t1):
            return
        lay = box.copy()
        v = t - tap
        sc = 1 + 0.18 * math.sin(math.pi * v / 0.35) if 0 <= v < 0.35 else 1.0

        def mark(d, Q, ss):
            hw, h, (cx, cy) = 25 * sc, 37 * sc, BM
            pts = [(cx - hw, cy - h), (cx + hw, cy - h), (cx + hw, cy + h), (cx, cy + h - 17 * sc), (cx - hw, cy + h)]
            if v >= 0:
                d.polygon([Q(*p) for p in pts], fill=WH + (255,))
            d.line([Q(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(8 * sc) * ss, joint="curve")
        k.aa(lay, (4, 4, 124, 124), mark)
        if 0 <= v < 0.45:
            r, al = 20 + 42 * k.ease_out(v / 0.45), int(230 * (1 - v / 0.45))
            tmp = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            k.aa(tmp, (0, 0, 128, 128), lambda d, Q, ss: d.ellipse([Q(BM[0] - r, BM[1] - r), Q(BM[0] + r, BM[1] + r)],
                                                                 outline=WH + (al,), width=5 * ss))
            lay.alpha_composite(tmp)
        k.put(im, lay, 540, 350, k.pop((t - T_SAVE) / 0.28))
    return fn


def estensione():
    """Etichetta fissa ESTENSIONE SPALLA + nome dell'esercizio in fondo al riquadro."""
    a, b = chip("ESTENSIONE", OR, 64), chip("SPALLA", k.BLACK, 64)
    lab = Image.new("RGBA", (a.width + b.width, a.height), (0, 0, 0, 0))
    lab.paste(a, (0, 0)); lab.paste(b, (a.width, 0))
    names = [(k.label_img(f"{i + 1}. {n}", k.BLACK, size=48, padx=24), t0) for i, (n, t0) in
             enumerate((("ELASTICO DALL'ALTO", T6), ("DIP CON PIEDI A TERRA", T_R2), ("ALLUNGAMENTO A TERRA", T_R3)))]

    def fn(im, t):
        if T6 <= t < T8b:
            k.put(im, lab, 540, 348, k.pop((t - T6) / 0.25))
            n, t0 = [x for x in names if t >= x[1] - 1e-6][-1]
            k.put(im, n, 540, 1140, k.pop((t - t0) / 0.22 + 0.15))
    return fn


def cta_img():
    f1, f2 = k.font(k.F_BI, 62), k.font(k.F_BI, 50)
    w1 = f1.getlength("COMMENTA SPALLA:") + 76
    w = int(max(w1, f2.getlength("TI MANDO LA ROUTINE")) + 70)
    im = Image.new("RGBA", (w, 144), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x0 = (w - w1) / 2
    d.text((x0, 43), "COMMENTA SPALLA:", font=f1, fill=OR + (255,), anchor="lm")
    im.alpha_composite(emoji("📩", 58), (int(x0 + w1 - 58), 14))
    d.text((w / 2, 108), "TI MANDO LA ROUTINE", font=f2, fill=WH + (255,), anchor="mm")
    return im


def pages():
    pg = vo.kara_pages(VOICE, {P: f"{OUT}/tr.json"}, SPEED)
    for p in pg:
        i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= p[i0][1] - g0 <= 0.4:
                p[i0] = (p[i0][0], g0)
    pg[-1][-1] = (pg[-1][-1][0], T9 + 0.13)                  # "se" (tempo misurato sull'energia)
    return pg


def build():
    print([round(x, 2) for x in T], "salvalo", round(T_SAVE, 2), "spalla", round(T_SPALLA, 2))
    L = [allarme(), hook, linea(), dannoso, stimoli(), estensione(), salvalo(),
         cta_layer(cta_img(), T_CTA, TOTAL, y=1412, pulse=T_SPALLA),
         vo.kara_layer(pages(), y=1270, size=78, end=T_END, maxw=960, first_from=0.0)]
    sfx = [(0.0, "allarme", 0.07), (T_END - 0.6, "allarme", 0.05), (9.45 - HOOK_SS, "pop", 0.12), (T3, "whoosh", 0.06), (T_FERMO, "disegno", 0.13), (T4, "whoosh", 0.06),
           (T4 + 0.42, "pop", 0.12), (T_SAVE + 0.45, "pop", 0.15), (T5, "swoosh", 0.06), (T_CTA, "comparsa", 0.10),
           (T5b, "whoosh", 0.06), (T_PROG + 0.1, "disegno", 0.12), (T_STIM, "punto_2", 0.12), (T6, "swoosh", 0.06), (T6, "punto_1", 0.10),
           (T_R2, "punto_2", 0.12), (T_R3, "punto_3", 0.12),
           (T8b, "swoosh", 0.06), (T_SPALLA, "pop", 0.12)]
    out = f"{OUT}/dip_spalla.mp4"
    k.build(out, TOTAL, shots(), L, sfx, [x[:4] + (SPEED,) for x in VOICE], cut_swoosh=0)


if __name__ == "__main__":
    build()
