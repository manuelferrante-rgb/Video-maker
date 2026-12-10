#!/usr/bin/env python3
"""Reel "Infortunio V2: 3 esercizi che non tolgo piu'" (10/12/2026). Brief: projects/brief_editor_9dic.md + stile di Manuel
(09/12): caduta rallentata e ingrandita all'inizio, poi i 3 esercizi interi e ben inquadrati col nome, a meta' schermo
una piccola animazione di cosa fa ogni esercizio (sopra), l'esercizio sotto; titoli tra y 300 e 1580.
Girato (`src_9dic/`, Drive "Broll IG"): inf_caduta (= IMG_7840: si piega 5,8, a terra con le mani sulla testa 8,8);
inf_estensione (flesso-estensione della schiena da seduto con manubrio); inf_sidebend (obliqui); inf_goodmorning;
inf_180x4 (squat 180 x 4 dopo l'infortunio). Voce IMG_9708 (in camera, ma qui solo voce).
PAROLA CHIAVE: l'ultima detta nella clip e' RINFORZO (prima MOBILITA', ROUTINE): da confermare con Manuel."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/home/user/Video-maker/src_9dic"
P = f"{S}/IMG_9708.MOV"
TRJ = {P: "/home/user/Video-maker/out/9dic/tr_9708.json"}
CAD, EST, SID, GM, SQ = (f"{S}/inf_caduta.MOV", f"{S}/inf_estensione.MOV", f"{S}/inf_sidebend.MOV",
                         f"{S}/inf_goodmorning.MOV", f"{S}/inf_180x4.MOV")
OUT = "/home/user/Video-maker/out/infortunio_v2"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
KEYWORD = "RINFORZO"

PIECES = [
    (P, 2.62, 4.47, "Ho sottovalutato 180 kg.", "fix_b"),
    (P, 7.05, 9.82, "Sembrava una seduta leggera, | invece la schiena / si è bloccata.", "fix_b"),
    (P, 33.7, 36.2, "Non mi sono fermato, | ma ho cambiato cosa allenare.", "fix_b"),
    (P, 39.28, 40.68, "Flesso-estensione / della schiena,", "fix_a", "fix_b"),
    (P, 86.12, 87.72, "per diminuire la rigidità.", "fix_b"),
    (P, 109.42, 111.14, "Lavoro specifico / per gli obliqui.", "fix_b"),
    (P, 131.88, 133.9, "Tollerabilità del carico / sulla schiena.", "fix_b"),
    (P, 173.66, 176.22, "Adesso 180 kg sono tornati / in una seduta leggera.", "fix_b"),
    (P, 221.6, 224.15, "Se vuoi capire cosa può essere utile | alla tua situazione,", "fix_b"),
    (P, 239.52, 241.14, f"commenta con {KEYWORD.lower()}.", "fix_b"),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.2)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_SEMB, T_FERMO, T_EX1, T_EX1B, T_EX2, T_EX3, T_180, T_CTAV, T_CTAV2, T_END = T
T_CTA = 6.0

CAD_SS, CAD_SP = 5.9, 0.8            # caduta rallentata: 5,8 -> ~8,8 (a terra, mani sulla testa), poi fermo
T_FREEZE = T_SEMB + 1.6               # "Sembrava una seduta leggera" -> fermo su "la schiena si e' bloccata"
SQ_END = 21.2                         # 180x4: il reel finisce in buca (21,2) e riparte dalla caduta (loop)
DARKC = (12, 14, 19)


# ------------------------------------------------------------------ split: animazione sopra, esercizio sotto
def dark_panel():
    im = Image.new("RGB", (k.W, 960), DARKC)
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 12 * (1 - abs(y - 640) / 640))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_panel()


def fit_half(fr, y0, y1):
    """Righe y0..y1 del sorgente portate a 960 di altezza (intere, niente ritaglio del corpo); ai lati lo stesso
    fotogramma ingrandito e sfocato."""
    src = fr.crop((0, y0, k.W, y1))
    s = 960 / (y1 - y0)
    w = int(k.W * s)
    fg = src.resize((w, 960), Image.LANCZOS)
    bg = src.resize((k.W, int((y1 - y0) * k.W / k.W)), Image.BILINEAR).resize((k.W, 960)).filter(
        ImageFilter.GaussianBlur(28))
    bg = Image.eval(bg, lambda v: int(v * 0.55))
    bg.paste(fg, ((k.W - w) // 2, 0))
    return bg


def split_pre(y0, y1):
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(DARK, (0, 0))
        im.paste(fit_half(fr, y0, y1), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


NEW_HOOK = "/home/user/Video-maker/src_10dic/IMG_7840.mov"   # Manuel 10/12: la risalita in cui la schiena si spezza
T_A = 2.5                                                    # 2,0 s del nuovo video a 0,8x, poi la caduta sul bilanciere


def shots():
    return [dict(t0=0, t1=T_A, src=NEW_HOOK, ss=0.0, sp=CAD_SP, mi=True, z0=1.15, z1=1.25, c=(720, 1150), ez=True),
            dict(t0=T_A, t1=T_FERMO, src=CAD, ss=6.0, sp=CAD_SP, mi=True, live=T_FERMO - T_A - 0.15, z0=1.25,
                 z1=1.38, c=(700, 1250), ez=True),
            dict(t0=T_FERMO, t1=T_EX1, src=EST, ss=19.2),
            dict(t0=T_EX1, t1=T_EX2, src=EST, ss=40.2, pre=split_pre(430, 1690)),
            dict(t0=T_EX2, t1=T_EX3, src=SID, ss=6.6, pre=split_pre(330, 1690)),
            dict(t0=T_EX3, t1=T_180, src=GM, ss=8.6, pre=split_pre(260, 1700)),
            dict(t0=T_180, t1=T_CTAV, src=SQ, ss=2.4)] + cam_cta() + \
           [dict(t0=T_PONV, t1=T_END, src=CAD, ss=0.0, sp=CAD_SP, mi=True, z0=1.15, z1=1.15, c=(720, 1150))]


# Manuel 10/12: 180x4 solo la prima ripetizione; sulla CTA lui in camera a tutto schermo; ponte = la clip lunga 0,0-0,68
# (in buca, subito prima del nuovo IMG_7840 che parte da 0,68): il loop riparte senza stacco
T_PONV = T_END - 0.68 / CAD_SP


def cam_cta():
    out = []
    for gi, te in ((8, T_CTAV2), (9, T_END)):
        for s in vo.cam_shots(G[gi], te, z0=1, z1=1, c=(540, 960)):
            if s["t0"] < T_PONV:
                out.append(dict(s, t1=min(s["t1"], T_PONV)))
    return out


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def hook_labels():
    big = k.label_img("180 KG", k.ORANGE, size=110, padx=36)

    def fn(im, t):
        if t >= T_FERMO:
            return
        a = 1 - k.ease((t - (T_FERMO - 0.12)) / 0.12)
        k.put(im, big, 540, 340, 1, a)    # sopra (Manuel 10/12: in basso copriva la schiena che si spezza)
    return fn


def title_3():
    r1 = k.label_img("3 ESERCIZI", k.BLACK, size=64)
    r2 = k.label_img("CHE NON TOLGO PIÙ", k.ORANGE, size=64)
    w = max(r1.width, r2.width)
    img = Image.new("RGBA", (w, r1.height + r2.height + 8), (0, 0, 0, 0))
    img.alpha_composite(r1, ((w - r1.width) // 2, 0))
    img.alpha_composite(r2, ((w - r2.width) // 2, r1.height + 8))
    t0 = T_FERMO + 0.1

    def fn(im, t):
        if t0 <= t < T_CTA:
            k.put(im, img, 540, 300 + img.height / 2, k.pop((t - t0) / 0.3), 1 - k.ease((t - T_CTA + 0.12) / 0.12))
    return fn


def cta():
    f = k.font(k.F_BI, 58)
    pre = "COMMENTA "
    r1 = Image.new("RGBA", (int(f.getlength(pre + KEYWORD) + 60), 84), k.BLACK + (255,))
    d = ImageDraw.Draw(r1)
    d.text((30, 42), pre, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((30 + f.getlength(pre), 42), KEYWORD, font=f, fill=k.ORANGE + (255,), anchor="lm")
    r2 = k.label_img("TI MANDO LA GUIDA CON GLI ESERCIZI", k.ORANGE, size=40)
    em = emoji("📩", 46)
    r3 = k.text_img("sempre con il via libera del tuo fisioterapista", size=30, stroke=4, maxw=1000)
    w = max(r1.width, r2.width + 58, r3.width)
    img = Image.new("RGBA", (w, r1.height + r2.height + r3.height + 10), (0, 0, 0, 0))
    img.alpha_composite(r1, ((w - r1.width) // 2, 0))
    x2 = (w - r2.width - 58) // 2
    img.alpha_composite(r2, (x2, r1.height + 6))
    img.alpha_composite(em, (x2 + r2.width + 10, r1.height + 6 + (r2.height - 46) // 2))
    img.alpha_composite(r3, ((w - r3.width) // 2, r1.height + r2.height + 8))

    def fn(im, t):
        if T_CTA <= t < T_END:
            k.put(im, img, 540, 300 + img.height / 2, k.pop((t - T_CTA) / 0.3))
    return fn


NAMES = [(T_EX1, T_EX2, "1 · FLESSO-ESTENSIONE"), (T_EX2, T_EX3, "2 · SIDE BEND"), (T_EX3, T_180, "3 · GOOD MORNING")]


def names():
    imgs = [k.label_img(n, k.WHITE, size=54, padx=24, fg=k.BLACK) for _, _, n in NAMES]

    def fn(im, t):
        for (a, b, _), img in zip(NAMES, imgs):
            if a <= t < b:
                k.put(im, img, 540, 610, k.pop((t - a) / 0.25))
    return fn


AY = 830      # centro delle animazioni nella meta' alta (sopra: CTA fino a ~560, nome a 615; sotto: sottotitoli 885)


def vertebra_chain(d, P_, ss, cx, cy, n, bend, col=(255, 255, 255), hi=None):
    """Colonna di n vertebre su un arco: bend = curvatura (-1..1)."""
    L = 190
    for i in range(n):
        u = i / (n - 1) - 0.5
        ang = bend * u * 1.6
        x = cx + math.sin(ang) * L * 0.6 * bend + bend * 60 * (u * u * 4)
        y = cy + u * L
        c = hi if hi and i in (n // 2 - 1, n // 2, n // 2 + 1) else col
        w, h = 46, 22
        rot = ang
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [(x + px * math.cos(rot) - py * math.sin(rot), y + px * math.sin(rot) + py * math.cos(rot)) for px, py in pts]
        d.polygon([P_(*p) for p in pts], fill=c + (255,))


def anim_ex1():
    """Flesso-estensione: la colonna si piega e si raddrizza; "RIGIDITA'" che scende."""
    lab = k.label_img("RIGIDITÀ", k.BLACK, size=40, padx=16)

    def fn(im, t):
        if not (T_EX1 <= t < T_EX2):
            return
        bend = math.sin((t - T_EX1) * 2.2) * 0.9

        def draw(d, P_, ss):
            vertebra_chain(d, P_, ss, 420, AY, 8, bend, hi=k.ORANGE)
            # freccia che scende accanto a RIGIDITA'
            g = k.ease((t - vo.src_to_reel(VOICE, P, 86.6)) / 0.4)
            if g > 0:
                k.arrow(d, P_, ss, [(760, AY - 20), (760, AY - 20 + 100 * g)], 1.0, width=9, head=30)
        k.aa(im, (250, AY - 130, 840, AY + 130), draw)
        if t >= vo.src_to_reel(VOICE, P, 86.6):
            k.put(im, lab, 760, AY - 60, k.pop((t - vo.src_to_reel(VOICE, P, 86.6)) / 0.25))
    return fn


def anim_ex2():
    """Obliqui: busto stilizzato che si inclina, le due linee oblique arancio si accendono a turno."""
    def fn(im, t):
        if not (T_EX2 <= t < T_EX3):
            return
        tilt = math.sin((t - T_EX2) * 3.0) * 0.22

        def draw(d, P_, ss):
            cx, cy = 540, AY + 20
            def R(px, py):
                px, py = px * 0.62, py * 0.62
                return (cx + px * math.cos(tilt) - py * math.sin(tilt), cy + px * math.sin(tilt) + py * math.cos(tilt))
            sh = [R(-120, -120), R(120, -120), R(85, 110), R(-85, 110)]
            d.line([P_(*p) for p in sh + [sh[0]]], fill=(255, 255, 255, 255), width=7 * ss, joint="curve")
            hx, hy = R(0, -175)
            d.ellipse([P_(hx - 22, hy - 22), P_(hx + 22, hy + 22)], outline=(255, 255, 255, 255), width=7 * ss)
            on_l = tilt > 0
            for side, on in ((-1, on_l), (1, not on_l)):
                a, b = R(side * 105, -60), R(side * 30, 95)
                d.line([P_(*a), P_(*b)], fill=(k.ORANGE if on else (120, 120, 130)) + (255,), width=11 * ss)
        k.aa(im, (300, AY - 180, 780, AY + 120), draw)
    return fn


def anim_ex3():
    """Good morning: il carico torna sulla schiena: bilanciere sopra la colonna, frecce giu', barra CARICO che sale."""
    lab = k.label_img("CARICO", k.ORANGE, size=40, padx=16)

    def fn(im, t):
        if not (T_EX3 <= t < T_180):
            return
        u = k.ease((t - T_EX3 - 0.1) / (T_180 - T_EX3 - 0.3))

        def draw(d, P_, ss):
            vertebra_chain(d, P_, ss, 380, AY + 30, 7, 0.0)
            d.line([P_(240, AY - 90), P_(520, AY - 90)], fill=(255, 255, 255, 255), width=12 * ss)
            for x in (250, 510):
                d.rounded_rectangle([P_(x - 14, AY - 140), P_(x + 14, AY - 40)], radius=6 * ss,
                                    fill=k.ORANGE + (255,))
            for i, x in enumerate((330, 430)):
                g = k.ease((t - T_EX3 - 0.2 - i * 0.15) / 0.35)
                if g > 0:
                    k.arrow(d, P_, ss, [(x, AY - 75), (x, AY - 75 + 60 * g)], 1.0, width=7, head=22)
            # barra di carico
            x0, x1, yb = 640, 900, AY + 60
            d.rounded_rectangle([P_(x0, yb - 26), P_(x1, yb + 26)], radius=12 * ss, outline=(255, 255, 255, 255),
                                width=5 * ss)
            if u > 0.02:
                d.rounded_rectangle([P_(x0 + 6, yb - 20), P_(x0 + 6 + (x1 - x0 - 12) * u, yb + 20)], radius=9 * ss,
                                    fill=k.ORANGE + (255,))
        k.aa(im, (200, AY - 160, 930, AY + 140), draw)
        k.put(im, lab, 770, AY - 10, 1)
    return fn


def sq_label():
    big = k.label_img("180 KG", k.ORANGE, size=90, padx=30)

    def fn(im, t):
        if T_180 <= t < T_CTAV:
            k.put(im, big, 250, 650, k.pop((t - T_180) / 0.3))
    return fn


def sub_y(t):
    return 1045 if T_EX1 <= t < T_180 else 1430


def build(test=None):
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ)
    for tg, _ in G:      # la prima pagina di ogni frase parte esattamente con la voce
        for p in pages:
            i0 = next(j for j, (w, tt) in enumerate(p) if tt is not None)
            if tg - 0.05 <= p[i0][1] <= tg + 0.6:
                p[i0] = (p[i0][0], tg)
                break
    L = [hook_labels(), title_3(), names(), anim_ex1(), anim_ex2(), anim_ex3(), sq_label(), cta(),
         vo.kara_layer(pages, y=sub_y, size=66, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(T_FERMO + 0.1, "pop", 0.2), (T_CTA, "pop", 0.22),
           (T_EX1, "punto_1", 0.18), (T_EX2, "punto_2", 0.18), (T_EX3, "punto_3", 0.18), (T_180, "pop", 0.2)]
    print({n: round(x, 2) for n, x in zip(["hook", "semb", "fermo", "ex1", "ex1b", "ex2", "ex3", "180", "ctav", "ctav2", "end"], T)},
          "freeze", round(T_FREEZE, 2))
    if test is not None:
        return sh, L
    out = f"{OUT}/infortunio_v2.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE])
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
