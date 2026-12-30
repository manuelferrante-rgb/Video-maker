#!/usr/bin/env python3
"""Reel "Road to 200" (Nico, 30/12/2026). Brief: projects/brief_editor_elia_road200.md, sez. 5. Parlato IMG_0144
(`src_30dic/p_road.mov`). nico180 = gara 180 (diretta ritagliata senza banner: discesa 3,3-4,6, risalita 4,9-6,9);
nico180b = stessa alzata con Nico a destra (sfondo dello split); v4 = Nico all'inizio (256x480: SOLO in riquadro);
v5 = altro squat dell'inizio (anche lui solo in riquadro);
v1 = good morning; v2 = box squat; new_a = landmine twist. Apre sulla risalita (4,9) e chiude sulla discesa fino a 4,9: loop continuo."""
import os, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
import numpy as np
from elia_squat import S, WH, OR, SPEED, track, big_number, number, cta_layer
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

P = f"{S}/p_road.mov"
OUT = "/home/user/Video-maker/out/road_200"
TRJ = {P: f"{OUT}/tr.json"}
N180, N180B = f"{S}/nico180.mp4", f"{S}/nico180b.mp4"
INI, GM, BOX = f"{S}/v4.mp4", f"{S}/v1.mp4", f"{S}/v2.mp4"
INI2, TWIST = f"{S}/v5.mp4", f"{S}/new_a.mov"      # altro squat dell'inizio (solo in riquadro) | landmine twist


def prepare():
    for x, out in ((1005, N180), (880, N180B)):
        if not os.path.exists(out):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "10", "-i", f"{S}/sq180.mp4", "-vf",
                            f"mpdecimate,fps=30,crop=450:800:{x}:215,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
                            "setsar=1", "-c:v", "libx264", "-crf", "15", "-an", out], check=True)


PIECES = [
    (P, 19.40, 21.43, "Oggi 180 kg | confermati in gara."),
    (P, 16.04, 17.98, "Se penso da dove | siamo partiti con Nico..."),
    (P, 25.64, 27.40, "Ora l'obiettivo | è 200 kg."),
    (P, 30.73, 34.08, "Lo squat non era | il suo punto forte: | estremamente verticale"),
    (P, 43.35, 44.82, "e pochissimo grindabile."),
    (P, 68.20, 70.51, "Good morning, | box squat Westside"),
    (P, 72.35, 73.82, "e tanto lavoro | sul core."),
    (P, 93.57, 96.51, "Secondo te | ci arriva ai 200? | Commenta con | sì o no."),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12)
T = [g[0] for g in vo.groups(VOICE)] + [TOTAL]
T1, T2, T3, T4, T4b, T5, T5b, T6, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s + 0.25, SPEED)
T_200, T_VERT, T_GRIND, T_BOX, T_SI = rt(26.55), rt(32.6), rt(43.54), rt(68.80), rt(95.77)
T_CORE = rt(73.18) + 0.1
BUCA = 4.9
INI_SP = 1.2                            # una ripetizione: scende, buca ~6,8 s, risale e finisce a gambe tese (36,65)
INI_SS = 36.65 - (T5 - T4) * INI_SP
T_ESTR = 6.98
TW_SS = 1.72
T_TW, T_GARA = 12.47, 13.50              # "sul core" | "ci arriva ai 200?"
T_BOX -= 0.1
# box squat intero (da, a, velocita'): scende | seduto, va indietro | spinge fino a gambe tese
BOX_CUTS = [(12.35, 13.40, 1.2), (13.40, 14.20, 1.72), (14.20, 15.45, 1.2)]
BX = (60, 300, 550, 1171)               # riquadro di Nico all'inizio
KB = (BX[2] - BX[0]) / 1080


def box_dx(t):
    """Nel punto 4 il riquadro parte al centro e scivola a sinistra quando entrano le etichette."""
    return round(235 * (1 - k.ease((t - T_VERT + 0.45) / 0.4))) if t >= T4 else 0


def boxed(fr_box, bg, dx=0):
    """Video dell'inizio in riquadro arrotondato con bordo arancio, sopra lo sfondo."""
    w, h = BX[2] - BX[0], BX[3] - BX[1]
    x0, y0, x1, y1 = BX[0] + dx, BX[1], BX[2] + dx, BX[3]
    sm = fr_box.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 2 * w - 1, 2 * h - 1], radius=56, fill=255)
    bg.paste(sm, (x0, y0), mask.resize((w, h), Image.LANCZOS))
    im = bg.convert("RGBA")

    def border(d, Q, ss):
        d.rounded_rectangle([Q(x0, y0), Q(x1, y1)], radius=28 * ss, outline=OR + (255,), width=7 * ss)
    k.aa(im, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), border)
    return im.convert("RGB")


def lift(fr):
    """L'altro squat dell'inizio e' molto scuro: gamma 1,35."""
    return fr.point([round(255 * (v / 255) ** (1 / 1.35)) for v in range(256)] * 3)


def split_pre():
    st = {}

    def pre(fr, t):
        if "c" not in st:
            st["c"] = k.Clip(INI, 14.0, round((T3 - T2) * 30) + 4)
        return boxed(st["c"].read(), fr.copy())
    return pre


def solo_pre(fr, t):
    fr = lift(fr)
    bg = fr.resize((270, 480)).filter(ImageFilter.GaussianBlur(9)).resize((k.W, k.H), Image.BICUBIC)
    return boxed(fr, ImageEnhance.Brightness(bg).enhance(0.38), box_dx(t))


def box_pre(fr, t):
    """Alzato di 180 px (si vede la seduta sul box sopra i sottotitoli); sotto y 1400 il pavimento si allunga
    gradualmente fino al bordo: niente fascia vuota ne' specchiata."""
    y = np.arange(k.H, dtype=np.float32)
    u = np.maximum(y - 1400, 0)
    ys = np.minimum(y + 180 - 180 * (u / 520) ** 2, k.H - 1)
    a = np.asarray(fr, np.float32)
    i = np.minimum(ys.astype(int), k.H - 2)
    f = (ys - i)[:, None, None]
    return Image.fromarray((a[i] * (1 - f) + a[i + 1] * f).astype(np.uint8))


def box_shots():
    out, t = [], T_BOX
    for i, (a, b, sp) in enumerate(BOX_CUTS):
        t1 = T_TW if i == 2 else round((t + (b - a) / sp) * 30) / 30
        out.append(dict(t0=t, t1=t1, src=BOX, ss=a, sp=sp, pre=box_pre, nosw=i > 0))
        t = t1
    return out


def twist_pre(fr, t):
    """Nico e' a sinistra e piccolo: inquadratura un po' piu' stretta su di lui."""
    return fr.crop((0, 330, 864, 1866)).resize((k.W, k.H), Image.LANCZOS)


def shots():
    return [dict(t0=0, t1=T2, src=N180, ss=BUCA),
            dict(t0=T2, t1=T3, src=N180B, ss=3.35, pre=split_pre()),
            dict(t0=T3, t1=T4, src=N180, ss=5.0),
            dict(t0=T4, t1=T5, src=INI2, ss=INI_SS, sp=INI_SP, pre=solo_pre),   # una ripetizione sola
            dict(t0=T5, t1=T_BOX, src=GM, ss=15.05),
            *box_shots(),
            dict(t0=T_TW, t1=T_GARA, src=TWIST, ss=TW_SS, sp=1.3, pre=twist_pre),
            dict(t0=T_GARA, t1=T_END, src=N180, ss=BUCA - (T_END - T_GARA))]


chip = lambda s, bg=k.BLACK, size=54: k.label_img(s, bg, size=size, padx=24)


def inizio():
    a, b = chip("INIZIO", OR, 56), big_number("130 KG", 98)
    o, c = chip("OGGI", OR, 56), big_number("180 KG", 98)      # 130 contro 180: il margine si deve capire

    def fn(im, t):
        if T2 <= t < T3:
            p = k.pop((t - T2) / 0.25)
            k.put(im, a, 305, 355, p)
            k.put(im, b, 305, 458, p)
            k.put(im, o, 795, 355, k.pop((t - T2 - 0.12) / 0.25))
            k.put(im, c, 795, 458, k.pop((t - T2 - 0.45) / 0.25))
        elif T4 <= t < T5:
            k.put(im, a, 305 + box_dx(t), 355, 1)
    return fn


def road():
    """Barra a linee ROAD TO 200: 130 -> 180 pieni, 200 tratteggiato."""
    title = chip("ROAD TO 200", OR, 66)
    f, y = k.font(k.F_BI, 80), 560
    plus = k.text_img("+50 KG", size=80, fpath=k.F_BI, color=OR, stroke=8)
    xs = (140, 675, 900)                 # scala vera: 130, 180, 200

    def fn(im, t):
        if not (T3 <= t < T4):
            return
        u = t - T3
        pan = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(pan).rectangle([60, 300, 1020, 715], fill=(12, 12, 12, 215))
        im.alpha_composite(pan)
        k.put(im, title, 540, 362, k.pop(u / 0.25))
        e = k.ease(u / 0.55)
        e2 = k.ease((t - T_200 + 0.15) / 0.4)
        on200 = t >= T_200

        def draw(d, Q, ss):
            d.line([Q(xs[0], y), Q(xs[0] + (xs[1] - xs[0]) * e, y)], fill=WH + (255,), width=10 * ss)
            x = xs[1] + 26
            while x < xs[1] + (xs[2] - 30 - xs[1]) * e2:
                d.line([Q(x, y), Q(min(x + 20, xs[2] - 26), y)], fill=OR + (255,), width=10 * ss)
                x += 36
            for i, x in enumerate(xs[:2]):
                if e >= (0, 0.97)[i]:
                    d.ellipse([Q(x - 20, y - 20), Q(x + 20, y + 20)], fill=WH + (255,))
            if on200:
                for q in range(10):
                    d.arc([Q(xs[2] - 27, y - 27), Q(xs[2] + 27, y + 27)], q * 36, q * 36 + 22, fill=OR + (255,),
                          width=8 * ss)
        k.aa(im, (100, 510, 960, 610), draw)
        k.put(im, plus, (xs[0] + xs[1]) / 2, 480, k.pop((u - 0.45) / 0.25))
        d = ImageDraw.Draw(im)
        for i, (x, n) in enumerate(zip(xs, ("130", "180", "200"))):
            if (True, e >= 0.97, on200)[i]:
                d.text((x + (15, 0, 10)[i], 650), n, font=f, fill=(OR if i == 2 else WH) + (255,), anchor="mm")
    return fn


# petto e vita di Nico (squat di lato), misurati su un ritaglio ingrandito e riportati a 1080x1920
_T = [(33.50, 280, 445, 245, 545), (33.86, 282, 420, 243, 520), (34.23, 280, 392, 235, 490), (34.63, 278, 362, 228, 465),
      (35.00, 280, 347, 225, 450), (35.36, 280, 310, 225, 425), (35.73, 275, 285, 220, 410), (36.0, 272, 268, 215, 398),
      (36.3, 275, 255, 224, 396), (36.65, 274, 247, 238, 398)]
SHO = [(s, (a * 1.793, b * 1.793 + 411.6)) for s, a, b, _, _ in _T]
HIP = [(s, (c * 1.793, d * 1.793 + 411.6)) for s, _, _, c, d in _T]


def grezzo():
    v1, v2 = chip("BUSTO", k.BLACK, 58), chip("VERTICALE", OR, 58)
    g1, g2 = chip("GRIND", k.BLACK, 58), chip("QUASI ZERO", OR, 54)
    cx = 790

    def fn(im, t):
        if not (T4 <= t < T5):
            return
        s = INI_SS + (t - T4) * INI_SP
        dx = box_dx(t)
        m = lambda p: (BX[0] + dx + p[0] * KB, BX[1] + p[1] * KB)
        if t >= T_VERT:
            p = k.pop((t - T_VERT) / 0.25)
            k.put(im, v1, cx, 480, p)
            k.put(im, v2, cx, 566, p)
        if t >= T_ESTR:
            u = k.ease_out((t - T_ESTR) / 0.35)
            h, sh = m(track(HIP, s)), m(track(SHO, s))
            e = (h[0] + (sh[0] - h[0]) * u, h[1] + (sh[1] - h[1]) * u)

            def ln(d, Q, ss):
                d.line([Q(*h), Q(*e)], fill=OR + (255,), width=10 * ss)
                for x, yy in (h, e):
                    d.ellipse([Q(x - 11, yy - 11), Q(x + 11, yy + 11)], fill=OR + (255,), outline=WH + (255,),
                              width=3 * ss)
            k.aa(im, (BX[0], BX[1], BX[2] + dx, BX[3]), ln)
        if t >= T_GRIND:
            u = (t - T_GRIND)
            k.put(im, g1, cx, 760, k.pop(u / 0.25))

            def bars(d, Q, ss):
                for i in range(6):
                    x0 = 620 + i * 58
                    q = [Q(x0, 830), Q(x0 + 46, 900)]
                    if i == 0:
                        d.rounded_rectangle(q, radius=8 * ss, fill=OR + (255,))
                    else:
                        d.rounded_rectangle(q, radius=8 * ss, outline=WH + (220,), width=5 * ss)
            if u > 0.1:
                k.aa(im, (600, 810, 980, 920), bars)
            k.put(im, g2, cx, 970, k.pop((u - 0.2) / 0.25))
    return fn



def lavori():
    names = [("GOOD MORNING", T5), ("BOX SQUAT", T_BOX), ("LANDMINE TWIST", T_TW)]
    ims = [(chip(n, OR), chip(n, k.BLACK)) for n, _ in names]

    def fn(im, t):
        if not (T5 <= t < T_GARA):
            return
        for i, ((n, t0), (on, off)) in enumerate(zip(names, ims)):
            if t >= t0:
                act = i == 2 or t < names[i + 1][1]
                lab = on if act else off
                k.put(im, lab, 1000 - lab.width / 2, 345 + 88 * i, k.pop((t - t0) / 0.25))
        if t >= T_CORE:
            c = (220, 875)                   # addome
            r = 125 * k.pop((t - T_CORE) / 0.3)

            def ring(d, Q, ss):
                d.ellipse([Q(c[0] - r, c[1] - r * .62), Q(c[0] + r, c[1] + r * .62)], outline=OR + (255,), width=9 * ss)
            if r > 5:
                k.aa(im, (c[0] - 150, c[1] - 100, c[0] + 150, c[1] + 100), ring)
    return fn


def cta_img():
    f1, f2 = k.font(k.F_BI, 58), k.font(k.F_BI, 60)
    w = int(f1.getlength("CI ARRIVA A 200?") + 80)
    im = Image.new("RGBA", (w, 146), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 41), "CI ARRIVA A 200?", font=f1, fill=WH + (255,), anchor="mm")
    d.text((w / 2, 107), "SÌ o NO", font=f2, fill=OR + (255,), anchor="mm")
    return im


def pages():
    pg = vo.kara_pages(VOICE, TRJ, SPEED)
    for p in pg:
        i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= p[i0][1] - g0 <= 0.4:
                p[i0] = (p[i0][0], g0)
    return pg


def build():
    prepare()
    L = [inizio(), road(), grezzo(), lavori(), number(big_number("180 KG"), T2, TOTAL),
         cta_layer(cta_img(), T3 + 0.1, TOTAL, pulse=T_SI),
         vo.kara_layer(pages(), y=1265, size=74, end=T_END, maxw=940, first_from=0.0)]
    sfx = [(T2, "whoosh", 0.07), (T3, "whoosh", 0.07), (T3 + 0.1, "disegno", 0.12), (T_200, "pop", 0.16),
           (T4, "swoosh", 0.07), (T_VERT, "punto_1", 0.12), (T_GRIND, "punto_2", 0.12), (T5, "whoosh", 0.07),
           (T_BOX, "swoosh", 0.08), (T_TW, "swoosh", 0.08), (T_GARA, "whoosh", 0.07), (T_SI, "pop", 0.12)]
    print("core", round(T_CORE, 2), [round(x, 2) for x in T], "vert", round(T_VERT, 2), "grind", round(T_GRIND, 2), "box", round(T_BOX, 2))
    out = f"{OUT}/road_to_200.mp4"
    k.build(out, round(TOTAL * 30) / 30, shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE],
            cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
