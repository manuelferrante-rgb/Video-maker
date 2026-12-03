#!/usr/bin/env python3
"""Reel "Dalla palestra allo streetlifting" (03/12/2026). Piano: projects/palestra_streetlifting.md, MONTAGGIO DEFINITIVO.
Girato `src_03dic/` (Drive parlati 03/12). IMG_5235: a = _1pzl (si toglie la maglia 0-2,2), b = _1te2 (frontale caldo),
c = _1Z4F (di schiena), d = _1r2L (non usato). IMG_6935: a = _1J3Q (tirata 3,9-4,9), b = _1a6e.
Voce 1,2x (a 1,1x il parlato era 21 s): tolti "ben specifico" e "ti diverti molto di piu'"; take buone dopo "ripeto"."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_03dic"
P = f"{S}/IMG_9512.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
MU_GARA, CHIN, DIP, PUSH, CURL, SQUAT = (f"{S}/{n}" for n in ("IMG_5622.MOV", "IMG_5912.MOV", "IMG_5894.MOV",
                                                               "IMG_9197.MOV", "IMG_8643.MOV", "copyA042.MOV"))
SHIRT, FRONT, BACK = f"{S}/IMG_5235_1pzl.MOV", f"{S}/IMG_5235_1te2.MOV", f"{S}/IMG_5235_1Z4F.MOV"
CHIN_NUDO, MU_NUDO = f"{S}/IMG_6935_1J3Q.MOV", f"{S}/IMG_6930.MOV"
OUT = "/home/user/Video-maker/out/palestra_street"
SPV = 1.2

PIECES = [
    (P, 9.9, 12.6, "Perché dovresti passare | dalla palestra / allo streetlifting?"),
    (P, 19.1, 21.7, "Perché qui ogni settimana | hai un numero da battere."),
    (P, 31.7, 35.28, "In palestra ripeti / sempre gli stessi esercizi, | qui hai un obiettivo.", "fix_b"),
    (P, 62.8, 64.7, "Segui una programmazione / precisa"),
    (P, 75.9, 77.46, "e ogni allenamento / è una sfida.", "fix_b"),
    (P, 96.7, 99.8, "E l'estetica | arriva di conseguenza, | non è più il fine."),
    (P, 112.8, 118.4, "Fai palestra | e vuoi provare lo streetlifting? | Scrivimi STREET in DM | "
                      "e ti dico da dove partire / con te."),
    (P, 124.3, 125.5, "Allora te lo chiedo:"),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.07)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_NUM, T_PAL, T_PROG0, T_SFIDA, T_EST, T_FAI, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_CUT_DIP = (T_NUM + T_PAL) / 2          # chin up | dip, circa 1 s l'uno
T_NUMERO = rt(20.81)                     # "numero": contatore
T_QUI = rt(34.37)                        # "qui hai un obiettivo": split squat
T_OBIET = rt(34.95)
T_PROG = rt(63.65)                       # "programmazione": split animazione
T_ARRIVA = rt(97.86)
T_FLASH2 = (T_ARRIVA + rt(99.06)) / 2
T_NONE = rt(99.06)                       # "non e' piu' il fine"
T_EVUOI = rt(113.77)                     # "e vuoi provare lo streetlifting?"
T_SCRIV = rt(115.53)                     # "Scrivimi STREET in DM": in camera
T_STREET = rt(116.17)
T_BANNER = rt(63.65)   # Manuel: "dal 7 s"; parte a fine squat (7,7) per non coprirgli la faccia in risalita

MU_SS = 5.7                              # IMG_5622: gia' in tirata (mai il tratto fermo appeso)
CAM_Y0 = 280                             # camera nella meta' bassa: dai ricci alla barba, bocca visibile
SQ_Y0 = 470                              # squat nella meta' alta: risalita col bilanciere (Manuel 03/12)


# ------------------------------------------------------------------ split
def dark_top():
    im = Image.new("RGB", (k.W, 960), (12, 14, 19))
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 10 * (1 - abs(y - 560) / 560))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_top()


def split_pre(top):
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top(t), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def trim(shots, t0, t1=None):
    out = []
    for s in shots:
        if s["t1"] <= t0 or (t1 is not None and s["t0"] >= t1):
            continue
        if s["t0"] < t0:
            s = dict(s, ss=s["ss"] + (t0 - s["t0"]) * s.get("sp", 1.0), t0=t0, nosw=False)
        if t1 is not None and s["t1"] > t1:
            s = dict(s, t1=t1)
        out.append(s)
    return out


def shots():
    sq = {}

    def squat_top(t):
        if "c" not in sq:
            sq["c"] = k.Clip(SQUAT, 4.0, round((T_PROG - T_QUI) * k.FPS) + 4)
        return sq["c"].read().crop((0, SQ_Y0, k.W, SQ_Y0 + 960))

    cam3 = vo.cam_shots(G[2], T_PROG0, sp=SPV, z0=1, z1=1, c=(540, 960))
    cam4 = vo.cam_shots(G[3], T_SFIDA, sp=SPV, z0=1, z1=1, c=(540, 960))
    cam_sq = trim(cam3, T_QUI) + trim(cam4, T_PROG0, T_PROG)     # split squat fino a "programmazione"
    for s in cam_sq:
        s["pre"] = split_pre(squat_top)
    cam_an = trim(cam4, T_PROG) + \
        vo.cam_shots(G[4], T_EST, sp=SPV, z0=1, z1=1, c=(540, 960))
    for s in cam_an:
        s["pre"] = split_pre(lambda t: DARK)
    cam_end = trim(vo.cam_shots(G[6], T_PON, sp=SPV, z0=1, z1=1.04, c=(540, 820)), T_SCRIV)
    return ([dict(t0=0, t1=T_NUM, src=MU_GARA, ss=MU_SS),
             dict(t0=T_NUM, t1=T_CUT_DIP, src=CHIN, ss=0.4),
             dict(t0=T_CUT_DIP, t1=T_PAL, src=DIP, ss=8.3),
             dict(t0=T_PAL, t1=T_QUI, src=PUSH, ss=0.0)] + cam_sq +
            cam_an +
            [dict(t0=T_EST, t1=T_ARRIVA, src=SHIRT, ss=0.6),
             dict(t0=T_ARRIVA, t1=T_FLASH2, src=FRONT, ss=4.8),
             dict(t0=T_FLASH2, t1=T_NONE, src=BACK, ss=3.6),
             dict(t0=T_NONE, t1=T_FAI, src=MU_NUDO, ss=5.35),
             dict(t0=T_FAI, t1=T_EVUOI, src=CURL, ss=2.2),
             dict(t0=T_EVUOI, t1=T_SCRIV, src=CHIN_NUDO, ss=3.85)] + cam_end +
            [dict(t0=T_PON, t1=T_END, src=MU_GARA, ss=MU_SS - (T_END - T_PON))])


# ------------------------------------------------------------------ grafiche
def title(txt, t0, t1, y, bg=None, x=540):
    img = k.label_img(txt, bg or k.BLACK, size=64, padx=26)

    def fn(im, t):
        if t0 <= t < t1:
            yy = y(t) if callable(y) else y
            k.put(im, img, x, yy, k.pop((t - t0) / 0.28))
    return fn


def lift_y(t):            # sotto la scritta fissa quando c'e'
    return 410 if t >= T_BANNER else 300


def counter(t0, t1):
    """Contatore arancio sul dip (Manuel 03/12): sale veloce da 50 a 100 KG, piccolo pop quando arriva a 100."""
    cache = {}

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        u = k.ease_out((t - t0) / 0.75)
        v = int(round(50 + 50 * u))
        if v not in cache:
            cache[v] = k.label_img(f"{v} KG", k.ORANGE, size=80, padx=30)
        t100 = t0 + 0.75
        sc = k.pop((t - t0) / 0.25) if t < t100 else 1 + 0.12 * math.sin(math.pi * min((t - t100) / 0.22, 1))
        k.put(im, cache[v], 540, 430, sc)
    return fn


def target(t0, t1):
    """Obiettivo arancio (bersaglio con spunta) nella meta' alta, a lato dello squat."""
    def fn(im, t):
        if not (t0 <= t < t1):
            return
        s = k.pop((t - t0) / 0.3) * 0.62
        cx, cy = 395, lift_y(t)          # piccolo, a destra del titolo SQUAT (sui dischi, fuori dal corpo)

        def draw(d, P_, ss):
            for r, col in ((70, k.ORANGE), (48, (255, 255, 255)), (26, k.ORANGE)):
                rr = r * s
                d.ellipse([P_(cx - rr, cy - rr), P_(cx + rr, cy + rr)], outline=col + (255,), width=7 * ss)
            pr = k.ease_out((t - t0 - 0.2) / 0.3)
            if pr > 0:
                pts = [(cx - 14, cy + 1), (cx - 3, cy + 12), (cx + 17, cy - 14)]
                n = 2 if pr > 0.5 else 1
                seg = pts[:n] + [tuple(pts[n - 1][j] + (pts[n][j] - pts[n - 1][j]) * min((pr * 2) - (n - 1), 1)
                                       for j in range(2))]
                d.line([P_(*p) for p in seg], fill=(255, 255, 255, 255), width=7 * ss, joint="curve")
        k.aa(im, (cx - 90, cy - 90, cx + 90, cy + 90), draw)
    return fn


F_BI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


def programma(t0, t1):
    """Animazione della programmazione (stile dei modelli della panca: linee sottili bianche + arancio): 4 settimane,
    barre che salgono una dopo l'altra con spunta arancio, linea arancio che collega le cime; sull'ultima "sfida"."""
    ft = ImageFont.truetype(F_BI, 38)
    xs = [225, 435, 645, 855]
    hs = [140, 192, 246, 300]
    base = 745
    occh = k.label_img("PROGRAMMAZIONE", k.ORANGE, size=50, padx=24)

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.2) * (1 - k.ease((t - (t1 - 0.12)) / 0.12))
        al = int(255 * a)
        times = [t0 + 0.15 + 0.32 * i for i in range(4)]

        def draw(d, P_, ss):
            d.line([P_(120, base), P_(960, base)], fill=(150, 156, 168, al), width=4 * ss)
            tops = []
            for i, (x, h, ti) in enumerate(zip(xs, hs, times)):
                g = k.ease_out((t - ti) / 0.35)
                if g <= 0:
                    continue
                top = base - h * g
                tops.append((x, top))
                last = i == 3 and t >= T_SFIDA
                d.rounded_rectangle([P_(x - 62, top), P_(x + 62, base)], radius=int(8 * ss),
                                    fill=(k.ORANGE + (al,)) if last else (255, 255, 255, int(28 * a)),
                                    outline=(255, 255, 255, al), width=4 * ss)
                if g >= 0.98:      # spunta arancio sopra la barra
                    cx, cy = x, top - 42
                    d.ellipse([P_(cx - 24, cy - 24), P_(cx + 24, cy + 24)], fill=k.ORANGE + (al,))
                    d.line([P_(cx - 11, cy), P_(cx - 3, cy + 9), P_(cx + 12, cy - 9)], fill=(255, 255, 255, al),
                           width=5 * ss, joint="curve")
            done = [(x, base - h) for x, h, ti in zip(xs, hs, times) if t >= ti + 0.35]
            if len(done) >= 2:     # linea arancio che sale, solo tra le settimane gia' "fatte"
                d.line([P_(x, y - 42) for x, y in done], fill=k.ORANGE + (al,), width=5 * ss, joint="curve")

        k.aa(im, (100, 300, 980, base + 20), draw)
        lab = Image.new("RGBA", (k.W, 60), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lab)
        for i, x in enumerate(xs):
            if t >= times[i]:
                tx = f"SETT {i + 1}"
                w = dl.textlength(tx, font=ft)
                dl.text((x - w / 2, 6), tx, font=ft, fill=(255, 255, 255, al))
        im.alpha_composite(lab, (0, base + 10))
    return fn


def flashes(times):
    """Lampo bianco leggero sugli stacchi delle pose."""
    def fn(im, t):
        for t0 in times:
            if t0 <= t < t0 + 0.12:
                a = 0.55 * (1 - (t - t0) / 0.12)
                im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(255 * a))))
    return fn


def banner(t0, t1):
    r = k.label_img("VUOI PROVARE? SCRIVIMI STREET IN DM", k.BLACK, size=44, padx=22)
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "📩", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                                                                  109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((52, 52), Image.LANCZOS)
    img = Image.new("RGBA", (r.width + 62, r.height), (0, 0, 0, 0))
    img.alpha_composite(r, (0, 0)); img.alpha_composite(em, (r.width + 10, (r.height - 52) // 2))

    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, 540, 300, k.pop((t - t0) / 0.3))
    return fn


def sub_y(t):
    split = T_QUI <= t < T_EST
    return 880 if split else 1480


def build():
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    street = lambda: k.label_img("STREET", k.ORANGE, size=150, padx=44)
    L = [title("MUSCLE UP", 0, T_NUM, 300),
         title("TRAZIONI", T_NUM, T_CUT_DIP, 300),
         title("DIP", T_CUT_DIP, T_PAL, 300),
         counter(T_CUT_DIP + 0.05, T_PAL),
         title("SEMPRE UGUALE", T_PAL + 0.15, T_QUI, 430),
         title("SQUAT", T_QUI, T_PROG, lift_y, x=215),
         target(T_OBIET, T_PROG),
         programma(T_PROG, T_EST),
         flashes([T_ARRIVA, T_FLASH2]),
         # Manuel 03/12: niente titolo sul pezzo finale a petto nudo (li' si sistema, non fa trazioni)
         k.popped(street, T_STREET, T_PON, 540, 1310),
         banner(T_BANNER, T_PON),
         vo.kara_layer(pages, y=sub_y, size=66, end=T_END, first_from=0.0)]
    sfx = [(0.0, "pop", 0.15), (T_NUM, "pop", 0.2), (T_CUT_DIP, "pop", 0.2), (T_CUT_DIP + 0.05, "trascina", 0.15),
           (T_PAL + 0.15, "pop", 0.2), (T_QUI, "pop", 0.2), (T_OBIET, "punto_1", 0.2), (T_PROG, "comparsa", 0.18)] + \
          [(T_PROG + 0.15 + 0.32 * i, "pop", 0.16) for i in range(4)] + \
          [(T_ARRIVA, "whoosh", 0.12), (T_FLASH2, "whoosh", 0.12), (T_EVUOI, "pop", 0.2),
           (T_BANNER, "pop", 0.22), (T_STREET, "hit", 0.14)]
    out = f"{OUT}/palestra_street.mp4"
    print({n: round(x, 2) for n, x in zip(["hook", "num", "pal", "prog0", "sfida", "est", "fai", "pon", "end"], T)},
          "qui", round(T_QUI, 2), "prog", round(T_PROG, 2), "arriva", round(T_ARRIVA, 2), "none", round(T_NONE, 2),
          "evuoi", round(T_EVUOI, 2), "scriv", round(T_SCRIV, 2), "street", round(T_STREET, 2))
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
