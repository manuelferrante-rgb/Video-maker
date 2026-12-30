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
ROSA, BIANCA, VERDE, ELA, ROU = (f"{S}/{n}" for n in
                                 ("rosa.mov", "bianca.mov", "verde.mov", "elastico.mov", "routine.mp4"))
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
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12, sp=SPEED)
TOTAL = math.ceil(TOTAL * 30) / 30
T = [round(g[0] * 30) / 30 for g in vo.groups(VOICE)] + [TOTAL]
T1, T2, T3, T3b, T4, T5, T5b, T6, T7, T8, T8b, T_END = T
T_CTA = 8.0
T_SAVE = T5 - 0.55                     # ~7 s
T_SPALLA = vo.src_to_reel(VOICE, P, 71.2, SPEED)

HOOK_SS = 8.50                         # discesa della 2a ripetizione
BUCA3 = 15.80                          # buca della 3a ripetizione
T_FERMO = T3b + 0.30                   # fermo immagine in buca
VE_SS, EL_SS, R1_SS = 11.50, 5.25, 4.15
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


def shots():
    return [dict(t0=0, t1=T3, src=ROSA, ss=HOOK_SS, z0=ZH, z1=ZH, c=CH),
            dict(t0=T3, t1=T4, src=ROSA, ss=BUCA3 - (T_FERMO - T3), z0=Z3, z1=Z3, c=C3, live=T_FERMO - T3),
            dict(t0=T4, t1=T5, src=VERDE, ss=VE_SS),
            dict(t0=T5, t1=T5b, src=BIANCA, ss=10.15, z0=1.25, z1=1.25, c=(430, 1000)),
            dict(t0=T5b, t1=T6, src=ELA, ss=EL_SS),
            dict(t0=T6, t1=T7, src=ROSA, ss=R1_SS, z0=1.2, z1=1.2, c=(450, 960)),
            dict(t0=T7, t1=T8, src=ROU, ss=59.85, pre=boxed((60, 95, 540, 575))),
            dict(t0=T8, t1=T8b, src=ROU, ss=19.45, pre=boxed((0, 215, 360, 575)), nosw=True),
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


SH2 = [(9.2, (425, 885)), (9.4, (440, 930)), (9.6, (442, 958)), (9.8, (442, 965)), (10.2, (440, 960)), (10.4, (430, 930)),
       (10.6, (410, 870))]
SHV = [(11.6, (600, 620)), (11.8, (587, 680)), (12.0, (573, 733)), (12.2, (560, 780)), (12.4, (547, 785)),
       (12.6, (567, 739)), (12.8, (587, 693)), (13.0, (580, 627))]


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


BAND = [(5.2, (155, 140)), (5.4, (156, 139)), (5.6, (158, 135)), (5.8, (164, 137)), (6.0, (160, 149)), (6.2, (162, 152)),
        (6.4, (148, 152)), (6.6, (149, 149)), (6.8, (160, 149)), (7.0, (167, 142)), (7.2, (163, 137))]


def stimoli():
    f, e1, e2 = chip("FERMO IN BUCA", OR), chip("ELASTICO:", k.BLACK), chip("SCARICO", OR)

    def fn(im, t):
        if T5 <= t < T5b:
            k.put(im, f, 540, 480, k.pop((t - T5) / 0.25))
        elif T5b <= t < T6:
            u = t - T5b
            p = track(BAND, EL_SS + u)
            p = (p[0] * 5.174, p[1] * 5.174)
            e = k.ease_out((u - 0.1) / 0.3)
            y0 = 505
            q = (820 + (p[0] - 820) * e, y0 + (p[1] - y0) * e)

            def ln(d, Q, ss):
                d.line([Q(820, y0), Q(*q)], fill=WH + (255,), width=6 * ss)
                d.ellipse([Q(q[0] - 16, q[1] - 16), Q(q[0] + 16, q[1] + 16)], fill=OR + (255,), outline=WH + (255,),
                          width=4 * ss)
            k.aa(im, (700, y0, 960, 860), ln)
            k.put(im, e1, 820, 375, k.pop(u / 0.25))
            k.put(im, e2, 820, 463, k.pop((u - 0.08) / 0.25))
    return fn


def spunta(im, t):
    u = t - (T6 + 0.35)
    if not (0 <= u and t < T7):
        return
    p, e = k.pop(u / 0.28), k.ease_out((u - 0.12) / 0.3)
    c, r = (865, 440), 92 * p
    pts = [(c[0] - 42, c[1] + 4), (c[0] - 12, c[1] + 36), (c[0] + 46, c[1] - 34)]

    def draw(d, Q, ss):
        d.ellipse([Q(c[0] - r, c[1] - r), Q(c[0] + r, c[1] + r)], fill=OR + (255,), outline=WH + (255,), width=7 * ss)
        a, b = min(e / 0.4, 1), max((e - 0.4) / 0.6, 0)
        q = [pts[0], tuple(m + (n - m) * a for m, n in zip(pts[0], pts[1]))]
        if b > 0:
            q.append(tuple(m + (n - m) * b for m, n in zip(pts[1], pts[2])))
        if e > 0:
            d.line([Q(*x) for x in q], fill=WH + (255,), width=17 * ss, joint="curve")
    if r > 4:
        k.aa(im, (c[0] - 110, c[1] - 110, c[0] + 110, c[1] + 110), draw)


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
    a, b = chip("ESTENSIONE", OR, 64), chip("SPALLA", k.BLACK, 64)
    w = a.width + b.width
    lab = Image.new("RGBA", (w, a.height), (0, 0, 0, 0))
    lab.paste(a, (0, 0)); lab.paste(b, (a.width, 0))

    def fn(im, t):
        if T7 <= t < T8b:
            k.put(im, lab, 540, 348, k.pop((t - T7) / 0.25))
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
    return pg


def build():
    print([round(x, 2) for x in T], "salvalo", round(T_SAVE, 2), "spalla", round(T_SPALLA, 2))
    L = [hook, linea(), dannoso, stimoli(), spunta, estensione(), salvalo(),
         cta_layer(cta_img(), T_CTA, TOTAL, y=1412, pulse=T_SPALLA),
         vo.kara_layer(pages(), y=1270, size=78, end=T_END, maxw=960, first_from=0.0)]
    sfx = [(9.45 - HOOK_SS, "pop", 0.12), (T3, "whoosh", 0.06), (T_FERMO, "disegno", 0.13), (T4, "whoosh", 0.06),
           (T4 + 0.42, "pop", 0.12), (T_SAVE + 0.45, "pop", 0.15), (T5, "swoosh", 0.06), (T_CTA, "comparsa", 0.10),
           (T5b, "whoosh", 0.06), (T6, "swoosh", 0.06), (T6 + 0.4, "punto_3", 0.13), (T7, "whoosh", 0.06),
           (T8b, "swoosh", 0.06), (T_SPALLA, "pop", 0.12)]
    out = f"{OUT}/dip_spalla.mp4"
    k.build(out, TOTAL, shots(), L, sfx, [x[:4] + (SPEED,) for x in VOICE], cut_swoosh=0)


if __name__ == "__main__":
    build()
