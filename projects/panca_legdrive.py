#!/usr/bin/env python3
"""Reel PANCA "Spingi come se fosse una leg extension" (14/12/2026, brief projects/brief_editor_panca_legdrive.md).
Girato in `src_panca_ld/` (Drive): IMG_9897 parlato (4K verticale), panche di Manuel IMG_9430 (palestra chiara),
IMG_9326 (palestra scura, 2 ripetizioni pesanti), IMG_9690 (maglia rosa). Le panche sono verticali una volta ruotate:
riempiono lo schermo/il riquadro senza bande.
Layout: 1) hook solo panca (9430) zoomata su gambe/piedi, freccia arancio piedi -> testa, titolo I PIEDI IN PANCA;
2) split 9326 con freccia lungo il corpo verso la testa; 3) split animazione leg extension; 4) split 9690 con spalle
incastrate + petto verso il mento; 5) 9326 a tutto schermo, ripetizione intera; 6-7) Manuel a tutto schermo, taglio
dopo "drive" e la panca del gancio rientra qualche fotogramma prima (loop). CTA fissa dal 7 s a y 1450."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import numpy as np
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_panca_ld"
P = f"{S}/IMG_9897.MOV"
B30, B26, B90 = f"{S}/IMG_9430.MOV", f"{S}/IMG_9326.MOV", f"{S}/IMG_9690.MOV"
OUT = "/home/user/Video-maker/out/panca_legdrive"
TRJ = {P: f"{OUT}/tr_parlato.json"}
DARKC = (14, 16, 20)

PIECES = [
    (P, 11.08, 13.59, "Usa i piedi | in questo modo | e la tua panca / migliorerà."),
    (P, 24.37, 28.28, "Trova un assetto / corretto di piedi | che ti permette / di spingere", 1.2),   # Manuel: piu' veloce
    (P, 29.41, 30.49, "in avanti.", 1.2),
    (P, 47.83, 49.77, "Spingi come se fosse / una leg extension."),
    (P, 64.55, 67.85, "Incastrando le spalle | ti permetterà di puntare / il petto verso il mento."),
    (P, 73.72, 75.37, "Migliorerà / la tua stabilità"),
    (P, 81.64, 84.11, "e utilizzerai al 100% / i muscoli coinvolti."),
    (P, 102.36, 104.54, "Link in bio | e mandami la tua panca."),
    (P, 106.08, 108.45, "Ti dirò se stai usando / un ottimo leg drive."),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_CTA = 7.0
T_BR = T[8]                    # Manuel 14/12: su "Ti diro'..." gia' la panca del gancio (fotogrammi prima del 1o)
HOOK_SS = 4.2                  # 9430: a meta' discesa, tocca a ~5,1, spinge fino a ~6,4
BR_SS = HOOK_SS - (T_END - T_BR)

FULL_BENCH = lambda t: t < T[1] or T[5] <= t < T[7] or t >= T_BR
MAN_FULL = lambda t: T[7] <= t < T_BR
SPLIT = lambda t: not FULL_BENCH(t) and not MAN_FULL(t)

# ------------------------------------------------------------------ Manuel nella meta' bassa (scala 1,1)
# fotogramma 1080x1920: occhi y ~985, bocca ~1205, barba ~1426. Scala 1,1 e MT 900: occhi ~1144, bocca ~1386,
# la CTA (1420-1480) sta sulla barba sotto la bocca.
MS = 1.1
MW, MH = round(1080 * MS), round(1920 * MS)
MX0 = (MW - 1080) // 2
MT = 900


def split_pre(fr, t):
    sc = np.asarray(fr.resize((MW, MH), Image.LANCZOS))[MT:MT + 960, MX0:MX0 + 1080]
    im = Image.new("RGB", (k.W, k.H), DARKC)
    im.paste(Image.fromarray(np.ascontiguousarray(sc)), (0, 960))
    return im


def dark_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), DARKC)


def shots():
    out = []
    for i, g in enumerate(G):
        man_full = i in (7, 8)
        if man_full:   # faccia alzata: barba ~1210, sottotitoli sotto il mento, CTA sul petto
            sh = vo.cam_shots(g, T[i + 1], z0=1.1, z1=1.1, c=(540, 1200))
        else:
            sh = vo.cam_shots(g, T[i + 1], z0=1, z1=1, c=(540, 960))
        for s in sh:
            s["pre"] = None if man_full else (split_pre if i in (1, 2, 3, 4) else dark_pre)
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

# ------------------------------------------------------------------ geometrie (fotogramma 1080x1920 delle panche)
HOOK_Z0, HOOK_Z1, HOOK_C = 1.05, 1.3, (400, 1240)
# 9430: piede (150,1530), ginocchio (120,1270), anca (430,1050), petto (600,950), testa (715,870)
HOOK_PATH = [(180, 1475), (650, 940)]   # Manuel 14/12: freccia DRITTA piedi -> spalle; quella sul corpo e' nello split
# 9326 meta' alta = righe 760-1720: piede (960,790), ginocchio (930,480), anca (640,330), testa (380,250)
P2_Y0 = 660
P2_PATH = [(985, 860), (950, 570), (650, 420), (430, 350)]
# 9690 zoom: rettangolo sorgente x 150-981, y 800-1538 -> 1080x960 (scala 1,3)
P4_BOX = (150, 800, 981, 1538)


def bench_hook(t, t0, ss, key):
    fr = TOP.frame(key, B30, ss, t0)
    u = min(max((t - t0) / max(T[1] - t0, 1e-3), 0), 1)
    z = HOOK_Z0 + (HOOK_Z1 - HOOK_Z0) * k.ease(u)
    return k.zoom(fr, z, HOOK_C), z


def point_at(pts, prog):
    L = sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])) * prog
    for a, b in zip(pts[:-1], pts[1:]):
        l = math.dist(a, b)
        if L <= l:
            f = L / max(l, 1e-6)
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        L -= l
    return pts[-1]


def draw_path_arrow(im, pts, prog, width=12, head=40):
    """Freccia che si disegna: mentre cresce ha la punta luminosa (penna) che la traccia."""
    if prog <= 0:
        return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]

    def fn(d, P_, ss):
        k.arrow(d, P_, ss, pts, prog, color=k.ORANGE, width=width + 6, head=head + 6, accent=(0, 0, 0))
        k.arrow(d, P_, ss, pts, prog, color=k.ORANGE, width=width, head=head, accent=k.ORANGE)
        if prog < 1:
            x, y = point_at(pts, prog)
            for r, a in ((30, 60), (20, 120), (11, 255)):
                d.ellipse([P_(x - r, y - r), P_(x + r, y + r)], fill=(255, 255, 255, a))
    k.aa(im, (min(xs) - 70, min(ys) - 70, max(xs) + 70, max(ys) + 70), fn)


def smooth(pts, n=10):
    """Polilinea arrotondata (Catmull-Rom)."""
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        for j in range(n):
            u = j / n
            out.append(tuple(0.5 * ((2 * p[i][d]) + (-p[i - 1][d] + p[i + 1][d]) * u +
                                    (2 * p[i - 1][d] - 5 * p[i][d] + 4 * p[i + 1][d] - p[i + 2][d]) * u * u +
                                    (-p[i - 1][d] + 3 * p[i][d] - 3 * p[i + 1][d] + p[i + 2][d]) * u ** 3)
                       for d in (0, 1)))
    out.append(pts[-1])
    return out


def title_img():
    f = k.font(k.F_BI, 74)
    parts = [("I PIEDI ", k.ORANGE), ("IN PANCA", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 64), 110), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 32
    for p, c in parts:
        d.text((x, 56), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


# ------------------------------------------------------------------ animazione leg extension (meta' alta)
def anim_legext(im, t):
    u = t - T[3]
    W_ = (255, 255, 255)
    # ciclo: 0,25 s fermo piegato, 0,7 s estende, 0,3 s fermo, 0,45 s torna
    cyc = (u - 0.25) % 1.7 if u > 0.25 else 0
    if u <= 0.25:
        e = 0
    elif cyc < 0.7:
        e = k.ease(cyc / 0.7)
    elif cyc < 1.0:
        e = 1
    elif cyc < 1.45:
        e = 1 - k.ease((cyc - 1.0) / 0.45)
    else:
        e = 0
    hip, knee = (395, 650), (615, 660)
    shin = 160
    ang = math.radians(75 - 71 * e)             # 82 gradi (piegata) -> 4 gradi (estesa)
    foot = (knee[0] + shin * math.cos(ang), knee[1] + shin * math.sin(ang))
    sh_ = (355, 455)
    head = (338, 395)
    a_in = k.ease(u / 0.3)

    def fn(d, P_, ss):
        al = int(255 * a_in)
        wl = lambda pts, w, c=W_: d.line([P_(*p) for p in pts], fill=c + (al,), width=w * ss, joint="curve")
        # macchina: sedile, schienale, base, perno
        d.rounded_rectangle([P_(330, 682), P_(640, 706)], radius=8 * ss, outline=W_ + (al,), width=4 * ss)
        wl([(338, 682), (300, 430)], 5)
        wl([(470, 706), (470, 800), (380, 800), (560, 800)], 4)
        d.ellipse([P_(knee[0] - 12, knee[1] - 12), P_(knee[0] + 12, knee[1] + 12)], outline=W_ + (al,),
                  width=4 * ss)
        # omino
        wl([hip, sh_], 13)
        wl([sh_, (420, 560), (430, 640)], 9)              # braccio alle maniglie
        d.ellipse([P_(head[0] - 34, head[1] - 34), P_(head[0] + 34, head[1] + 34)], outline=W_ + (al,),
                  width=9 * ss)
        wl([hip, knee], 14)
        wl([knee, foot], 14, k.ORANGE)
        r = 20
        d.rounded_rectangle([P_(foot[0] - r, foot[1] - r), P_(foot[0] + r, foot[1] + r)], radius=10 * ss,
                            fill=k.ORANGE + (al,))
        # arco tratteggiato del movimento + freccia in avanti
        R = shin + 55
        for a0 in range(4, 82, 9):
            a1 = a0 + 5
            d.arc([P_(knee[0] - R, knee[1] - R), P_(knee[0] + R, knee[1] + R)], start=a0, end=a1,
                  fill=W_ + (int(al * 0.55),), width=4 * ss)
    k.aa(im, (220, 330, 900, 860), fn)
    pa = k.ease((u - 0.35) / 0.5)
    if pa > 0:
        def fa(d, P_, ss):
            k.arrow(d, P_, ss, [(830, 672), (950, 672)], pa, color=k.ORANGE, width=12, head=36, accent=k.ORANGE)
        k.aa(im, (780, 610, 1010, 730), fa)


# ------------------------------------------------------------------ meta' alta / tutto schermo
def top_layer():
    title = title_img()
    lab_le = k.label_img("COME UNA LEG EXTENSION", k.ORANGE, size=40, padx=22)
    lab_pm = k.label_img("PETTO VERSO IL MENTO", k.ORANGE, size=46, padx=24)

    def fn(im, t):
        if t < T[1]:                                     # 1) gancio: 9430 a tutto schermo, zoom su gambe/piedi
            fr, z = bench_hook(t, 0.0, HOOK_SS, "hook")
            im.paste(fr, (0, 0))
            pts = [k.map_pt(p, z, HOOK_C) for p in HOOK_PATH]
            draw_path_arrow(im, smooth(pts), k.ease((t - 0.15) / 0.9))
            k.put(im, title, 540, 330, 1)
        elif t < T[3]:                                   # 2) split: 9326 ripetizione 1 + freccia verso la testa
            fr = TOP.frame("p2", B26, 2.4, T[1])
            u = (t - T[1]) / (T[3] - T[1])
            tz = 1.0 + 0.07 * u                          # micro zoom continuo verso il corpo
            c2 = (650, 470)
            w2, h2 = 1080 / tz, 960 / tz
            x0, y0 = c2[0] - w2 * c2[0] / 1080, c2[1] - h2 * c2[1] / 960
            top = fr.crop((0, P2_Y0, 1080, P2_Y0 + 960)).resize((1080, 960), Image.BICUBIC,
                                                                 box=(x0, y0, x0 + w2, y0 + h2))
            im.paste(top, (0, 0))
            pts = [((x - x0) * tz, (y - y0) * tz) for x, y in smooth(P2_PATH)]
            draw_path_arrow(im, pts, k.ease((t - T[1] - 0.15) / 1.1))
            if t >= T[2]:                                # "in avanti": la freccia ripassa piu' spessa
                draw_path_arrow(im, pts, k.ease((t - T[2]) / 0.35), width=17, head=50)
        elif t < T[4]:                                   # 3) split: animazione leg extension
            ImageDraw.Draw(im).rectangle([0, 0, 1080, 960], fill=DARKC)
            lay = Image.new("RGBA", (1080, 960), (0, 0, 0, 0))
            anim_legext(lay, t)
            sc = 1.0
            big = lay.resize((round(1080 * sc), round(960 * sc)), Image.LANCZOS)
            im.alpha_composite(big.crop((round(590 * sc - 590), round(600 * sc - 560), round(590 * sc - 590) + 1080,
                                         round(600 * sc - 560) + 960)), (0, 0))
            k.put(im, lab_le, 700, 320, k.pop((t - T[3] - 0.1) / 0.28))
        elif t < T[5]:                                   # 4) split: 9690 spalle incastrate, petto verso il mento
            fr = TOP.frame("p4", B90, 2.6, T[4])
            im.paste(fr.crop(P4_BOX).resize((1080, 960), Image.LANCZOS), (0, 0))
            u = t - T[4]
            # spalle: freccia che spinge in giu' dentro la panca; petto: freccia curva verso il mento
            sh_pts = [(470, 380), (495, 495)]
            ch_pts = smooth([(240, 345), (380, 268), (520, 318)])
            draw_path_arrow(im, sh_pts, k.ease((u - 0.15) / 0.4), width=11, head=34)
            draw_path_arrow(im, ch_pts, k.ease((u - 1.0) / 0.6), width=11, head=34)
            if u > 1.1:
                k.put(im, lab_pm, 540, 760, k.pop((u - 1.1) / 0.28))
        elif t < T[7]:                                   # 5) 9326 a tutto schermo: ripetizione intera
            fr = TOP.frame("p5", B26, 12.9, T[5])
            im.paste(k.zoom(fr, 1.2, (620, 1250)), (0, 0))
        elif t < T_BR:                                   # 6-7) Manuel a tutto schermo
            pass
        else:                                            # ponte: la panca del gancio rientra (loop)
            fr = TOP.frame("loop", B30, BR_SS, T_BR)
            u = (t - T_BR) / max(T_END - T_BR, 1e-3)
            im.paste(k.zoom(fr, 1.0 + (HOOK_Z0 - 1.0) * u, HOOK_C), (0, 0))   # zoom lento fino al 1o fotogramma
            if t >= T_END - 0.4:
                k.put(im, title, 540, 330, k.pop((t - (T_END - 0.4)) / 0.25))
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def cta_img():
    f = k.font(k.F_BI, 35)
    parts = [("LINK IN BIO: ", k.ORANGE), ("MANDAMI LA TUA PANCA", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 44), 60), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 22
    for p, c in parts:
        d.text((x, 31), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


def cta():
    img = cta_img()
    assert img.width <= 780, img.width

    def fn(im, t):
        if T_CTA <= t:
            k.put(im, img, 510, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def sub_y(t):
    if SPLIT(t):
        return 880
    if MAN_FULL(t):
        return 1320
    if t < T[1]:
        return 1450
    if t >= T_BR:
        return 1290
    return 620


def build():
    pages = vo.kara_pages(VOICE, TRJ)
    for gt in T[1:-1]:      # la prima pagina di ogni frase parte con la voce
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    L = [top_layer(), cta(), vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=980, first_from=0.0)]
    sw = 0.06
    sfx = [(0.1, "disegno", 0.08), (T[1] - 0.05, "swoosh", sw), (T[1] + 0.2, "disegno", 0.07),
           (T[3] - 0.05, "swoosh", sw), (T[3] + 0.1, "pop", 0.14), (T[4] - 0.05, "swoosh", sw),
           (T[4] + 0.2, "pop", 0.12), (T[4] + 1.1, "pop", 0.12), (T[5] - 0.05, "swoosh", sw),
           (T_CTA, "pop", 0.16), (T[7] - 0.05, "swoosh", sw), (T_BR - 0.05, "swoosh", sw)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "ponte", round(T_BR, 2))
    out = f"{OUT}/panca_legdrive.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2]),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    if sys.argv[1:] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)})
    else:
        build()
