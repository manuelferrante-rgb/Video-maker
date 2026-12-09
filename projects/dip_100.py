#!/usr/bin/env python3
"""Reel "+100 kg di dip: non spingo me stesso" (serie UN DETTAGLIO, 09/12/2026). Brief: projects/brief_editor_9dic.md.
Girato (Drive, `src_9dic/`): IMG_9705 parlato in camera (casa); "Dip 100 kg gara" (HLG, rep 35,9-38,8: apertura e
ponte); IMG_6841 (spinta 13,75-15,45: frecce che spingono le parallele giu'); IMG_7834 (discesa 15,9: spalle avanti /
addome duro); IMG_9693 (rep 9,6-12,0: contorno del busto = BLOCCO UNICO, segno da ricordare).
Voce 1,1x, take scelte: 20,0 (3a take del gancio), 28,8, 36,2, 45,4 ("Resta un blocco unico"), 61,6, ponte 72,8."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_9dic"
P = f"{S}/IMG_9705.MOV"
TRJ = {P: "/home/user/Video-maker/out/9dic/tr_9705.json"}
GARA, D41, D34, D93 = f"{S}/dip_gara100.MOV", f"{S}/IMG_6841.MOV", f"{S}/IMG_7834.MOV", f"{S}/IMG_9693.MOV"
OUT = "/home/user/Video-maker/out/dip_100"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

PIECES = [
    (P, 19.95, 23.12, "Faccio 100 kg / di dip zavorrati | e non penso / a spingermi su,", "nosplit"),
    (P, 28.7, 30.75, "ma spingere le parallele / verso il basso."),
    (P, 36.1, 38.1, "Spalle in avanti / e addome duro."),
    (P, 45.3, 46.51, "Resta un blocco unico", "fix_b"),   # 46,51: fine di "unico" (dopo inizia "dalla")
    (P, 54.74, 56.5, "dalla discesa / fino alla chiusura.", "fix_a"),   # 2a take: "chiusura" intera a fine frase (Manuel 09/12)
    (P, 61.5, 63.75, "Salvalo e provalo / nella prossima serie."),
    (P, 72.7, 73.45, "Perché?"),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
# stacco tra le due take ("unico" | "dalla"): 50 ms di respiro, cosi' "unico" si chiude e non si attacca a "dalla"
_j = next(i for i, v in enumerate(VOICE) if v[2] >= 54.7)
VOICE = VOICE[:_j] + [(v[0] + 0.05,) + tuple(v[1:]) for v in VOICE[_j:]]
TOTAL += 0.05
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_PAR, T_SPA, T_BLO, T_BLO2, T_SAL, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s)
T_BASSO = rt(30.0)       # "verso il basso": frecce
T_ADD = rt(37.2)         # "addome duro"
T_CTA = max(6.0, T_BLO)  # domanda fissa dal 6° secondo

GARA_SS = 37.4           # in buca: il reel parte con la risalita (spinta fino al blocco a ~38,8)
PON_SS = 36.3            # ponte: ultimi gradi della discesa sotto "Perche'?", arriva in buca a 37,4 = primo fotogramma
T_PONV = T_END - (GARA_SS - PON_SS)   # il video del ponte parte prima della voce "Perche'?"
T_SU = 2.0               # gancio a tutto schermo fino a 39,4 (in alto, fermo prima che entrino i giudici)
CAM_Y0 = 300             # ritaglio della camera nella meta' bassa (viso intero, bocca visibile)


# ------------------------------------------------------------------ split
class Feed:
    def __init__(self, path, ss, n):
        self.c = k.Clip(path, ss, n)

    def frame(self):
        return self.c.read()


def split_pre(path, ss, y0, dur):
    st = {}

    def pre(fr, t):
        if "f" not in st:
            st["f"] = Feed(path, ss, round(dur * k.FPS) + 4)
        top = st["f"].frame()
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top.crop((0, y0, k.W, y0 + 960)), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


Y41, Y34 = 600, 400      # ritaglio della meta' alta: 6841 (parallele a y 660), 7834 (testa sotto le etichette)


def shots():
    # split da "e non penso..." (T_SU) a fine "verso il basso": sopra 6841 discesa -> spinta, sotto Manuel
    cam0 = [dict(s, t0=T_SU, ss=s["ss"] + (T_SU - s["t0"]) * s["sp"]) for s in vo.cam_shots(G[0], T_PAR, z0=1, z1=1)
            if s["t1"] > T_SU]
    cam_par = cam0 + vo.cam_shots(G[1], T_SPA, z0=1, z1=1, c=(540, 960))
    pre_par = split_pre(D41, 13.75 - (T_PAR - T_SU), Y41, T_SPA - T_SU)   # una sola lettura (jump cut sotto)
    for s in cam_par:
        s["pre"] = pre_par
        s["c"] = (540, 960)
    return ([dict(t0=0, t1=T_SU, src=GARA, ss=GARA_SS)] + cam_par +
            [dict(t0=T_SPA, t1=T_BLO, src=D34, ss=15.85),
             dict(t0=T_BLO, t1=T_SAL, src=D93, ss=9.7),
             dict(t0=T_SAL, t1=T_PONV, src=D34, ss=20.2),
             dict(t0=T_PONV, t1=T_END, src=GARA, ss=PON_SS)])


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def hook_labels():
    serie = k.label_img("UN DETTAGLIO", k.WHITE, size=44, padx=22, fg=k.BLACK)
    big = k.label_img("+100 KG", k.ORANGE, size=150, padx=46)

    def fn(im, t):
        if t < T_SU:
            a = 1 - k.ease((t - (T_SU - 0.12)) / 0.12)
            k.put(im, serie, 540, 340, 1, a)
            k.put(im, big, 540, 500, 1, a)
    return fn


def arrows_par():
    """Meta' alta (IMG_6841 ritagliata da y 600): mano a (370, 660), parallela a y ~665-680. Tre frecce che spingono
    la parallela giu' (stessa famiglia di "Tira giu' la sbarra")."""
    xs = [(370, 700), (640, 708), (900, 716)]

    def fn(im, t):
        if not (T_PAR + 0.1 <= t < T_SPA):
            return
        for i, (x, y) in enumerate(xs):
            u = (t - (T_PAR + 0.15 + 0.12 * i)) / 0.35
            if u <= 0:
                continue
            bob = 10 * max(0.0, math.sin((t - T_BASSO) * 7)) if t >= T_BASSO else 0

            def draw(d, P_, ss, x=x, y=y, u=u, bob=bob):
                k.arrow(d, P_, ss, [(x, y - 10 + bob), (x, y + 170 + bob)], min(u, 1), width=10, head=34)
            k.aa(im, (x - 60, y - 40, x + 60, y + 260), draw)
    return fn


def chips_spa():
    a = k.label_img("SPALLE IN AVANTI", k.BLACK, size=56, padx=24)
    b = k.label_img("ADDOME DURO", k.ORANGE, size=56, padx=24)

    def fn(im, t):
        if not (T_SPA <= t < T_BLO):
            return
        k.put(im, a, 540, 340, k.pop((t - T_SPA) / 0.25))
        if t >= T_ADD:
            k.put(im, b, 540, 440, k.pop((t - T_ADD) / 0.25))
    return fn


# IMG_9693 (rep 9,6-12,0): asse del busto (centro alto della maglia -> centro della cintura), coordinate 1080x1920
TORSO = [(9.7, (820, 770), (850, 1150)), (9.9, (820, 770), (850, 1150)), (10.1, (830, 790), (860, 1160)),
         (10.3, (815, 830), (860, 1200)), (10.5, (800, 800), (870, 1240)), (10.7, (770, 870), (920, 1280)),
         (10.9, (760, 915), (960, 1300)), (11.1, (780, 955), (960, 1340)), (11.3, (790, 940), (940, 1340)),
         (11.5, (810, 900), (880, 1300)), (11.7, (820, 870), (860, 1260)), (11.9, (810, 820), (840, 1220)),
         (12.1, (830, 775), (860, 1200)), (12.4, (840, 745), (860, 1195))]


def torso_at(s):
    for (t0, a0, b0), (t1, a1, b1) in zip(TORSO[:-1], TORSO[1:]):
        if t0 <= s <= t1:
            u = (s - t0) / (t1 - t0)
            L = lambda p, q: (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            return L(a0, a1), L(b0, b1)
    return TORSO[-1][1], TORSO[-1][2]


def blocco():
    chip = k.label_img("BLOCCO UNICO", k.ORANGE, size=60, padx=26)

    def fn(im, t):
        if not (T_BLO <= t < T_SAL):
            return
        s = 9.7 + (t - T_BLO)
        top, bot = torso_at(s)
        ang = math.atan2(bot[1] - top[1], bot[0] - top[0])
        L = math.dist(top, bot)
        hw = 130                       # mezza larghezza del blocco
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        ext = 40
        p0 = (top[0] - ux * ext, top[1] - uy * ext)
        p1 = (bot[0] + ux * ext * 0.6, bot[1] + uy * ext * 0.6)
        corners = [(p0[0] + nx * hw, p0[1] + ny * hw), (p1[0] + nx * hw, p1[1] + ny * hw),
                   (p1[0] - nx * hw, p1[1] - ny * hw), (p0[0] - nx * hw, p0[1] - ny * hw)]
        prog = k.ease((t - T_BLO - 0.05) / 0.4)
        if prog <= 0:
            return
        xs = [c[0] for c in corners]; ys = [c[1] for c in corners]

        def draw(d, P_, ss):
            per = corners + [corners[0]]
            segs = list(zip(per[:-1], per[1:]))
            tot = sum(math.dist(a, b) for a, b in segs) * prog
            for a, b in segs:
                l = math.dist(a, b)
                if tot <= 0:
                    break
                f = min(tot / l, 1)
                e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                d.line([P_(*a), P_(*e)], fill=(255, 255, 255, 255), width=8 * ss)
                tot -= l
            if prog >= 1:  # angoli arancio
                for i, c in enumerate(corners):
                    for q in (corners[i - 1], corners[(i + 1) % 4]):
                        v = (q[0] - c[0], q[1] - c[1]); n = math.hypot(*v)
                        e = (c[0] + v[0] / n * 60, c[1] + v[1] / n * 60)
                        d.line([P_(*c), P_(*e)], fill=k.ORANGE + (255,), width=12 * ss)
        k.aa(im, (min(xs) - 20, min(ys) - 20, max(xs) + 20, max(ys) + 20), draw)
        k.put(im, chip, 540, 580, k.pop((t - T_BLO - 0.25) / 0.3))
    return fn


def domanda():
    r1 = k.label_img("TU DOVE TI PIANTI:", k.BLACK, size=58)
    r2 = k.label_img("BASSO O CHIUSURA?", k.ORANGE, size=58)
    em = emoji("👇", 54)
    w = max(r1.width, r2.width + 66)
    img = Image.new("RGBA", (w, r1.height + r2.height + 8), (0, 0, 0, 0))
    img.alpha_composite(r1, ((w - r1.width) // 2, 0))
    x2 = (w - r2.width - 66) // 2
    img.alpha_composite(r2, (x2, r1.height + 8))
    img.alpha_composite(em, (x2 + r2.width + 12, r1.height + 8 + (r2.height - 54) // 2))

    def fn(im, t):
        if T_CTA <= t < T_END:
            k.put(im, img, 540, 400, k.pop((t - T_CTA) / 0.3))
    return fn


def salva_icon(t0, t1):
    def fn(im, t):
        if not (t0 <= t < t1):
            return
        s = k.pop((t - t0) / 0.3) * (1 - k.ease((t - (t1 - 0.12)) / 0.12))
        if s <= 0:
            return
        cx, cy, w, h = 540, 1270, 64 * s, 88 * s

        def draw(d, P_, ss):
            pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx, cy + h / 4),
                   (cx - w / 2, cy + h / 2)]
            d.polygon([P_(*p) for p in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=4 * ss)
        k.aa(im, (cx - 60, cy - 70, cx + 60, cy + 70), draw)
    return fn


def sub_y(t):
    return 1070 if T_SU <= t < T_SPA else 1450


def build(test=None):
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ)
    L = [hook_labels(), arrows_par(), chips_spa(), blocco(), domanda(), salva_icon(rt(61.6), T_PONV),
         vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=880, first_from=0.0)]
    sfx = [(T_PAR + 0.15, "disegno", 0.18), (T_BASSO, "pop", 0.2), (T_SPA, "pop", 0.2), (T_ADD, "pop", 0.2),
           (T_BLO + 0.05, "disegno", 0.2), (T_BLO + 0.3, "pop", 0.2), (T_CTA, "pop", 0.22),
           (rt(61.6), "pop", 0.2)]
    print({n: round(x, 2) for n, x in zip(["hook", "par", "spa", "blo", "blo2", "sal", "pon", "end"], T)},
          "basso", round(T_BASSO, 2), "addome", round(T_ADD, 2), "cta", round(T_CTA, 2))
    if test is not None:
        return sh, L
    out = f"{OUT}/dip_100.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE])
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
