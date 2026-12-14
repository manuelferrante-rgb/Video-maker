#!/usr/bin/env python3
"""Reel TRAZIONI "Ti allontani dalla sbarra" (14/12/2026, brief projects/brief_editor_trazioni_traiettoria.md).
Split verticale: meta' alta = atleti + linee bianche/arancio, meta' bassa = Manuel in camera (viso intero, CTA sul petto).
Girato in `src_14dic_traz/` (Drive): parlato.mov (IMG_9895), A ragazza traiettoria a C, B fermo alla fronte (di lato),
C rialzo Lacertosus, D rialzo all'aperto, E traiettoria verticale.
Tagli controllati con l'ASR sul pezzo isolato. Hook dalla take 8,13 ("migliorare": in quella a 16,15 si sente
"migliore").
V2 (correzioni di Manuel 14/12): gancio e "traiettoria inefficiente" solo atleti a tutto schermo; "allungherai la
strada" meta' grafico / meta' Manuel; "fermi alla fronte" il ragazzo a tutto schermo; rialzo e link in bio a meta';
"Ti diro' se anche tu" Manuel a tutto schermo, su "stai facendo" ripartono A|B nei fotogrammi prima del primo del reel
e il loop completa la frase con "Quest'errore...". Tolti "allontanarti dalla sbarra" e "Perche'?"."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import numpy as np
import subprocess
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_14dic_traz"
P = f"{S}/parlato.mov"
A, B, C, D, E = (f"{S}/{x}.mov" for x in "ABCDE")
FIN = f"{S}/fin2.mov"   # IMG_9902 mandato in chat (14/12): finale nuovo, traccia AAC messa per prima
TRJ = {P: "/home/user/Video-maker/out/trazioni_traiettoria/tr_parlato.json",
       FIN: "/home/user/Video-maker/out/trazioni_traiettoria/tr_fin.json"}   # tempi gia' corretti -0,2 (qui parakeet e' a tempo)
OUT = "/home/user/Video-maker/out/trazioni_traiettoria"
DARKC = (14, 16, 20)   # #0E1014

PIECES = [
    (P, 8.05, 10.65, "Quest'errore | non ti fa migliorare / nelle trazioni."),
    (P, 35.8, 38.2, "Ti fa mantenere | una traiettoria / inefficiente."),
    (P, 56.25, 58.85, "Allungherai la strada | per arrivare / sopra la sbarra."),
    (P, 99.9, 104.5, "Inserisci dei fermi / alla fronte, | che ti obbligano / ad essere più verticale,"),
    (P, 107.45, 112.2, "e delle varianti / da rialzo, | che ti permettono / di mantenere | un'attivazione / più corretta."),
    (P, 151.3, 153.5, "Compila il link in bio | e mandami / le tue trazioni."),
    (FIN, 0.2, 2.1, "Ti dirò se anche tu | stai facendo..."),   # ripresa nuova: dopo "facendo" resta fermo
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T1, T2, T3, T4, T5, T6, T7, T_END = T
T_CTA = 7.0
T_D = T5 + 2.2            # Nicolo' (C 1,4-3,6: parte e passa col mento), poi Giacomo (D 0,0-1,7: salita intera)
T_BR = vo.src_to_reel(VOICE, FIN, 1.12)   # inizio di "stai"   # "stai facendo": ponte sulle immagini del gancio
LOOP = T_END - T_BR
A_HOOK, B_HOOK = 0.0, 0.6
A_LOOP, B_LOOP = A_HOOK + 2.21 - LOOP, max(B_HOOK - LOOP, 0.0)   # A a 2,2 ~ A a 0 (appesa, braccia tese)
FULL = lambda t: t < T3 or T4 <= t < T5 or t >= T_BR             # atleti a tutto schermo
MAN_FULL = lambda t: T7 <= t < T_BR                              # Manuel a tutto schermo
SPLIT = lambda t: not FULL(t) and not MAN_FULL(t)

# ------------------------------------------------------------------ Manuel nella meta' bassa
# faccia: sopracciglia a y ~924, barba ~1398 (fotogramma 1080x1920). Scala 0,92: sopracciglia a ~1000, barba ~1436,
# la CTA (1440-1500) sta sul petto. Piu' piccolo di cosi' mancherebbe il fondo del fotogramma. I lati (43 px) sono il
# muro/maglia del bordo del fotogramma di riferimento, levigato in verticale (niente strisce).
MS = 1.0   # Manuel 14/12: piu' zoom, niente fasce ai lati
MW, MH = round(1080 * MS), round(1920 * MS)
MX = (1080 - MW) // 2
MT = 800        # un po' piu' in basso: sopracciglia ~1084, fronte intera


def grab(path, ss):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-vf",
                          "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombuffer("RGB", (1080, 1920), raw, "raw", "RGB", 0, 1)


def man_crop(fr):
    sc = np.asarray(fr.resize((MW, MH), Image.LANCZOS))[MT:MT + 960]
    return np.pad(sc, ((0, 960 - sc.shape[0]), (0, 0), (0, 0)), mode="edge")


def smooth_col(c, sig=30):
    x = np.arange(-3 * sig, 3 * sig + 1)
    ker = np.exp(-x ** 2 / (2 * sig ** 2)); ker /= ker.sum()
    cp = np.pad(c.astype(np.float32), ((3 * sig, 3 * sig), (0, 0)), mode="edge")
    return np.stack([np.convolve(cp[:, ch], ker, mode="valid") for ch in range(3)], 1)


def make_ref(fr):
    sc = man_crop(fr)
    arr = np.zeros((960, 1080, 3), np.uint8)
    l = smooth_col(sc[:, :6].mean(1)); r = smooth_col(sc[:, -6:].mean(1))
    arr[:, :MX] = l[:, None, :].astype(np.uint8)
    arr[:, MX + MW:] = r[:, None, :].astype(np.uint8)
    return arr


REF = make_ref(grab(P, 161.0))


def split_pre(fr, t):
    arr = REF.copy()
    arr[:, MX:MX + MW] = man_crop(fr)
    im = Image.new("RGB", (k.W, k.H), DARKC)
    im.paste(Image.fromarray(arr), (0, 960))
    return im


def dark_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), DARKC)


def shots():
    out = []
    for i, g in enumerate(G):
        if i == 6:   # Manuel a tutto schermo, faccia alzata (barba a ~1270) per sottotitoli e CTA sotto il mento
            sh = vo.cam_shots(g, T[i + 1], z0=1.15, z1=1.15, c=(540, 1060))
        else:
            sh = vo.cam_shots(g, T[i + 1], z0=1, z1=1, c=(540, 960))
        for s in sh:
            s["pre"] = None if i == 6 else (split_pre if i in (2, 4, 5) else dark_pre)
            s["nosw"] = True
        out += sh
    return out


# ------------------------------------------------------------------ meta' alta: atleti
class Top:
    """Un lettore per tratto: legge un fotogramma per fotogramma del reel."""

    def __init__(self):
        self.cur = None

    def frame(self, key, src, ss, t0, t):
        if self.cur is None or self.cur[0] != key:
            if self.cur:
                for c in self.cur[1]:
                    c.close()
            n = round((T_END - t0) * k.FPS) + 3
            self.cur = (key, [k.Clip(s, x, n) for s, x in zip(src, ss)])
        return [c.read() for c in self.cur[1]]


TOP = Top()


def cover_half(fr, y0):
    return fr.crop((0, y0, 1080, y0 + 960))


def fit_half(fr, y0, y1):
    """Rettangolo verticale (atleta + sbarra + rialzo) adattato in altezza, lati neri pieni."""
    h = y1 - y0
    w = round(1080 * 960 / h)
    im = Image.new("RGB", (1080, 960), DARKC)
    im.paste(fr.crop((0, y0, 1080, y1)).resize((w, 960), Image.LANCZOS), ((1080 - w) // 2, 0))
    return im


def pair_full(fa, fb):
    """A | B a tutta altezza (540x1920 ciascuno), ritagliati attorno all'atleta."""
    im = Image.new("RGB", (1080, 1920), DARKC)
    # Arianna intera nel riquadro (scala 0,93, finestra x 130-710 che contiene tutta la C), cielo scuro in alto
    fa2 = fa.resize((round(1080 * A_S), round(1920 * A_S)), Image.LANCZOS)
    im.paste(fa2.crop((A_OX, 0, A_OX + 540, fa2.height)), (0, 1920 - fa2.height))
    im.paste(fb.crop((B_X0, 0, B_X0 + 540, 1920)), (540, 0))
    ImageDraw.Draw(im).rectangle([537, 0, 542, 1920], fill=(0, 0, 0))
    return im


A_S, B_X0 = 0.93, 290
A_OX, A_OY = round(130 * A_S), 1920 - round(1920 * A_S)


def pair(fa, fb):
    im = Image.new("RGB", (1080, 960), DARKC)
    im.paste(fa.resize((540, 960), Image.LANCZOS), (0, 0))
    im.paste(fb.resize((540, 960), Image.LANCZOS), (540, 0))
    ImageDraw.Draw(im).rectangle([537, 0, 542, 960], fill=(0, 0, 0))
    return im


# traiettoria della testa in A (fotogramma 1080x1920, A 720x1280 x1,5): (secondo di A, x, y)
A_HEAD = [(0.0, 530, 640), (0.2, 520, 622), (0.4, 440, 560), (0.6, 402, 450), (0.8, 405, 305), (1.0, 495, 200),
          (1.2, 525, 182)]
B_LINE_X, B_LINE = 455, (620, 300)        # B: linea verticale accanto alla testa (testa a x ~550, y 410-560)


def catmull(pts, n=12):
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


def a_trail(ta):
    """Punti della C fino al secondo ta di A."""
    pts = [(x, y) for s, x, y in A_HEAD if s <= ta]
    if ta < A_HEAD[-1][0]:
        i = next(i for i, h in enumerate(A_HEAD) if h[0] > ta)
        s0, x0, y0 = A_HEAD[i - 1]
        s1, x1, y1 = A_HEAD[i]
        u = (ta - s0) / (s1 - s0)
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    return pts


def draw_c(im, ta, scale=1.0, ox=0, oy=0, alpha=1.0):
    pts = a_trail(min(ta, A_HEAD[-1][0]))
    if len(pts) < 2:
        return
    sm = catmull(pts, 8)
    sm = [(ox + x * scale, oy + y * scale) for x, y in sm]
    xs, ys = [p[0] for p in sm], [p[1] for p in sm]

    def fn(d, P_, ss):
        al = int(255 * alpha)
        w = max(int(11 * scale), 6)
        d.line([P_(*p) for p in sm], fill=(0, 0, 0, int(al * 0.5)), width=(w + 6) * ss, joint="curve")
        d.line([P_(*p) for p in sm], fill=k.ORANGE + (al,), width=w * ss, joint="curve")
        x, y = sm[-1]
        r = w * 1.3
        d.ellipse([P_(x - r, y - r), P_(x + r, y + r)], fill=(255, 255, 255, al))
        r = w * 0.8
        d.ellipse([P_(x - r, y - r), P_(x + r, y + r)], fill=k.ORANGE + (al,))
    k.aa(im, (min(xs) - 40, min(ys) - 40, max(xs) + 40, max(ys) + 40), fn)


def draw_vline(im, prog, x, y0, y1, scale=1.0, ox=0, oy=0):
    if prog <= 0:
        return
    X = ox + x * scale
    Y0, Y1 = oy + y0 * scale, oy + y1 * scale

    def fn(d, P_, ss):
        k.arrow(d, P_, ss, [(X, Y0), (X, Y1)], prog, width=max(int(10 * scale), 6), head=int(36 * scale) + 8)
    k.aa(im, (X - 50, Y1 - 50, X + 50, Y0 + 20), fn)


TITLE = None


def title_img():
    f = k.font(k.F_BI, 60)
    parts = [("TI ", k.WHITE), ("ALLONTANI", k.ORANGE), (" DALLA SBARRA", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 60), 92), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 30
    for p, c in parts:
        d.text((x, 47), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


def top_layer():
    title = title_img()
    lab_fermo = k.label_img("FERMO ALLA FRONTE", k.BLACK, size=46, padx=22)
    lab_rialzo = k.label_img("DA RIALZO", k.ORANGE, size=50, padx=24)

    def fn(im, t):
        if t < T2:                          # 1) gancio: A | B a tutto schermo, C arancio contro linea dritta
            fa, fb = TOP.frame("hook", [A, B], [A_HOOK, B_HOOK], 0, t)
            im.paste(pair_full(fa, fb), (0, 0))
            draw_c(im, t + A_HOOK, A_S, ox=-A_OX, oy=A_OY)
            draw_vline(im, k.ease(t / 0.6), B_LINE_X, *B_LINE, ox=540 - B_X0)
            k.put(im, title, 540, 820, 1, 1 - k.ease((t - (T2 - 0.1)) / 0.1))
        elif t < T3:                        # 2) A a tutto schermo con la C
            fa, = TOP.frame("a2", [A], [0.0], T2, t)
            im.paste(fa, (0, 0))
            draw_c(im, t - T2)
        elif t < T4:                        # 3) animazione (meta' alta) + Manuel
            anim_strada(im, t)
        elif t < T5:                        # 4) B fermo alla fronte a tutto schermo
            fb, = TOP.frame("b4", [B], [0.3], T4, t)
            im.paste(fb, (0, 0))
            draw_vline(im, k.ease((t - T4 - 0.15) / 0.45), B_LINE_X, *B_LINE)
            k.put(im, lab_fermo, 540, 1150, k.pop((t - T4 - 0.1) / 0.28))
        elif t < T_D:                       # 5) rialzo (box) + Manuel
            fc, = TOP.frame("c5", [C], [1.4], T5, t)
            im.paste(cover_half(fc, 300), (0, 0))   # riempie il riquadro (niente bande)
            k.put(im, lab_rialzo, 760, 600, k.pop((t - T5 - 0.1) / 0.28))
        elif t < T6:                        # 5b) rialzo all'aperto
            fd, = TOP.frame("d5", [D], [0.0], T_D, t)
            im.paste(cover_half(fd, 450), (0, 0))
            k.put(im, lab_rialzo, 760, 600, 1)
        elif t < T7:                        # 6) traiettoria verticale (link in bio) + Manuel
            fe, = TOP.frame("e6", [E], [0.3], T6, t)
            im.paste(cover_half(fe, 250), (0, 0))
        elif t < T_BR:                      # 7) Manuel a tutto schermo: niente sopra
            pass
        else:                               # ponte: A | B nei fotogrammi prima del gancio (loop)
            fa, fb = TOP.frame("loop", [A, B], [A_LOOP, B_LOOP], T_BR, t)
            im.paste(pair_full(fa, fb), (0, 0))
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def anim_strada(im, t):
    """Sbarra + due percorsi dalla stessa partenza: I bianca corta, C arancio lunga ("PIU' STRADA")."""
    u = t - T3
    S_, T_ = (700, 790), (700, 330)
    c_pts = catmull([S_, (470, 700), (395, 520), (470, 375), T_], 14)
    i_pts = [S_, T_]
    lab = k.label_img("PIÙ STRADA", k.ORANGE, size=44, padx=20)
    L_i = math.dist(S_, T_)
    L_c = sum(math.dist(a, b) for a, b in zip(c_pts[:-1], c_pts[1:]))
    v = L_i / 0.75                                   # stessa velocita': la bianca arriva prima

    def along(pts, dist):
        for a, b in zip(pts[:-1], pts[1:]):
            l = math.dist(a, b)
            if dist <= l:
                f = dist / l
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            dist -= l
        return pts[-1]

    def fn(d, P_, ss):
        gb = 0.45 + 0.55 * k.ease(u / 0.25)
        # sbarra
        d.rounded_rectangle([P_(700 - 230 * gb, 248), P_(700 + 230 * gb, 268)], radius=10 * ss,
                            fill=(255, 255, 255, 255))
        # percorsi tratteggiati (guida) e tracce
        gp = 0.5 + 0.5 * k.ease(u / 0.3)
        if gp > 0:
            al = int(110 * gp)
            for pts, col in ((c_pts, k.ORANGE), (i_pts, (255, 255, 255))):
                tot = sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))
                x = 0
                while x < tot:
                    d.line([P_(*along(pts, x)), P_(*along(pts, min(x + 16, tot)))], fill=col + (al,), width=4 * ss)
                    x += 30
        dist = max(u - 0.45, 0) * v
        for pts, L, col, w in ((i_pts, L_i, (255, 255, 255), 9), (c_pts, L_c, k.ORANGE, 11)):
            dd = min(dist, L)
            if dd > 0:
                n = max(int(dd / 6), 2)
                tr = [along(pts, dd * j / n) for j in range(n + 1)]
                d.line([P_(*p) for p in tr], fill=col + (255,), width=w * ss, joint="curve")
            x, y = along(pts, dd)
            r = 26
            d.ellipse([P_(x - r, y - r), P_(x + r, y + r)], fill=col + (255,), outline=(0, 0, 0, 255), width=3 * ss)
        # partenza
        d.ellipse([P_(S_[0] - 8, S_[1] - 8), P_(S_[0] + 8, S_[1] + 8)], fill=(255, 255, 255, 200))
    k.aa(im, (300, 220, 960, 830), fn)
    ga = (u - 0.45 - L_i / v)
    if ga > 0:
        k.put(im, lab, 215, 560, k.pop(ga / 0.28))


def cta_img():
    f = k.font(k.F_BI, 35)
    parts = [("LINK IN BIO: ", k.ORANGE), ("MANDAMI LA TUA TRAZIONE", k.WHITE)]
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
        if T_CTA <= t:   # sempre nello stesso punto (strategia 14/12): sotto la bocca nello split
            k.put(im, img, 510, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def build():
    pages = vo.kara_pages(VOICE, TRJ)
    for gt in T[1:-1]:      # la prima pagina di ogni frase parte con la voce
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    for p in pages:         # "stai facendo" entra insieme al ponte sugli atleti
        if p[0][0].lower().startswith("stai"):
            p[0] = (p[0][0], T_BR)
    sub_y = lambda t: 880 if SPLIT(t) else 1340
    L = [top_layer(), cta(), vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=980, first_from=0.0)]
    sw = 0.06
    sfx = [(0.05, "disegno", 0.10), (T2 - 0.05, "swoosh", sw), (T2 + 0.1, "disegno", 0.08),
           (T3 - 0.05, "swoosh", sw), (T3 + 0.45, "trascina", 0.10), (T3 + 1.2, "pop", 0.16),
           (T4 - 0.05, "swoosh", sw), (T4 + 0.1, "pop", 0.16), (T4 + 0.2, "disegno", 0.08),
           (T5 - 0.05, "swoosh", sw), (T5 + 0.1, "pop", 0.16), (T_D - 0.05, "swoosh", sw),
           (T6 - 0.05, "swoosh", sw), (T_CTA, "pop", 0.18), (T7 - 0.05, "swoosh", sw),
           (T_BR - 0.05, "swoosh", sw)]
    print({f"T{i+1}": round(x, 2) for i, x in enumerate(T)}, "D", round(T_D, 2), "ponte", round(T_BR, 2),
          round(LOOP, 2))
    out = f"{OUT}/trazioni_traiettoria.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
