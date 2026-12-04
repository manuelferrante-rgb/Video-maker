#!/usr/bin/env python3
"""Rimontaggio "Dalla palestra allo streetlifting" (04/12/2026, report projects/report_palestra_street_4dic.md).
Un concetto, 12-13 s, voce 1,1x. Apre su un fatto + numero (dip in spinta, 85 KG), niente domanda iniziale e niente
frase sulla programmazione; push down solo in split di contrasto PALESTRA | STREET; tabellone a 4 caselle come segno da
ricordare; estetica = posa di schiena a lampo + muscle up a petto nudo; CTA STREET in alto solo negli ultimi ~3 s;
loop con taglio secco sul dip del primo fotogramma. Stessi file del 03/12 (`src_03dic/`)."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_03dic"
P = f"{S}/IMG_9512.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
MU_GARA, CHIN, DIP, PUSH, SQUAT = (f"{S}/{n}" for n in ("IMG_5622.MOV", "IMG_5912.MOV", "IMG_5894.MOV",
                                                        "IMG_9197.MOV", "copyA042.MOV"))
FRONT, BACK = f"{S}/IMG_5235_1te2.MOV", f"{S}/IMG_5235_1Z4F.MOV"     # 5235b frontale (il piu' nitido), 5235c schiena
MU_NUDO, DIP_NUDO = f"{S}/IMG_6930.MOV", f"{S}/IMG_5654.MOV"
OUT = "/home/user/Video-maker/out/palestra_street_v2"
SPV = 1.1
KG_DIP = 85               # DA CONFERMARE con Manuel: carico del dip IMG_5894 (dal video non si legge)

PIECES = [
    (P, 19.57, 21.7, "Qui ogni settimana | hai un numero da battere.", "fix_a"),
    (P, 31.7, 35.28, "In palestra ripeti / sempre gli stessi esercizi, | qui hai un obiettivo.", "fix_b"),
    (P, 96.7, 99.8, "E l'estetica | arriva di conseguenza, | non è più il fine."),
    (P, 112.8, 118.4, "Fai palestra | e vuoi provare lo streetlifting? | Scrivimi STREET in DM | "
                      "e ti dico da dove partire / con te."),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.07)
G = vo.groups(VOICE)
T_HOOK, T_PAL, T_EST, T_FAI, T_END = [g[0] for g in G] + [TOTAL]
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_MU = rt(20.55)            # "un numero": raffica muscle up in gara
T_CHIN = rt(21.05)          # "da battere": chin up
T_QUI = rt(34.15)           # "qui hai un obiettivo": split con Manuel + tabellone
T_CONS = rt(98.0)           # "di conseguenza": FORZA -> FISICO
T_MUN = rt(97.55)           # (riferimento del muscle up a petto nudo: il clip resta agganciato a questo punto)
POSE = 0.45                 # Manuel 04/12: doppio bicipite davanti, poi di schiena, 0,45 s l'uno
T_EVUOI = rt(113.77)        # "e vuoi provare lo streetlifting?": dip a petto nudo
T_SCRIV = rt(115.53)        # "Scrivimi STREET in DM": in camera
T_STREET = rt(116.17)
T_CTA = max(TOTAL - 3.5, T_EVUOI)   # CTA fissa solo negli ultimi ~3,5 s

DIP_SS = 8.3                # IMG_5894: gia' in spinta (buca 8,0-8,2)
CAM_Y0 = 280                # viso intero con la bocca nella meta' bassa
GRAY = 0.85                 # push down desaturato (la "palestra")


# ------------------------------------------------------------------ split
def dark_top():
    im = Image.new("RGB", (k.W, 960), (12, 14, 19))
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 10 * (1 - abs(y - 560) / 560))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_top()


def split_pre(top, bottom=None):
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top(t), (0, 0))
        im.paste(bottom(t) if bottom else fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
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
    feeds = {}

    def feed(key, path, ss, n, y0, gray=False):
        def f(t):
            if key not in feeds:
                feeds[key] = k.Clip(path, ss, n)
            im = feeds[key].read().crop((0, y0, k.W, y0 + 960))
            if gray:   # la palestra "spenta": quasi grigia e un po' scura
                g = im.convert("L").convert("RGB")
                im = Image.blend(im, g, GRAY).point(lambda v: int(v * 0.82))
            return im
        return f

    n_pal = round((T_QUI - T_PAL) * k.FPS) + 4
    contrast = dict(t0=T_PAL, t1=T_QUI, src=PUSH, ss=0.0,
                    pre=split_pre(feed("push", PUSH, 0.0, n_pal, 420, gray=True),
                                  feed("sq", SQUAT, 3.1, n_pal, 470)))
    cam_qui = trim(vo.cam_shots(G[1], T_EST, sp=SPV, z0=1, z1=1, c=(540, 960)), T_QUI)
    for s in cam_qui:
        s["pre"] = split_pre(lambda t: DARK)
    cam_end = trim(vo.cam_shots(G[3], T_END, sp=SPV, z0=1.0, z1=1.06, c=(540, 820)), T_SCRIV)
    return ([dict(t0=0, t1=T_MU, src=DIP, ss=DIP_SS),
             dict(t0=T_MU, t1=T_CHIN, src=MU_GARA, ss=5.9),
             dict(t0=T_CHIN, t1=T_PAL, src=CHIN, ss=0.5),
             contrast] + cam_qui +
            [dict(t0=T_EST, t1=T_EST + POSE, src=FRONT, ss=5.0),
             dict(t0=T_EST + POSE, t1=T_EST + 2 * POSE, src=BACK, ss=3.7),
             # il muscle up perde all'inizio il tempo dato alle pose: finisce dove finiva prima (durata invariata)
             dict(t0=T_EST + 2 * POSE, t1=T_FAI, src=MU_NUDO, ss=4.7 + (T_EST + 2 * POSE - T_MUN)),
             dict(t0=T_FAI, t1=T_EVUOI, src=MU_NUDO, ss=4.7 + (T_FAI - T_MUN)),
             dict(t0=T_EVUOI, t1=T_SCRIV, src=DIP_NUDO, ss=3.5)] + cam_end)


# ------------------------------------------------------------------ grafiche
def label(txt, bg, size=64, padx=26):
    return k.label_img(txt, bg, size=size, padx=padx)


def kg_counter(t_up, t1):
    """Manuel 04/12: "+85 KG" fisso dal primo fotogramma con sotto "ATTACCATI ALLA CINTURA" (kg in piu' del peso
    corporeo); su "un numero da battere" il numero corre veloce (0,6 s) fino a "+100 KG" e resta con "OBIETTIVO"
    (il 100 e' il numero da battere, non il carico del video)."""
    cache = {}
    sub_kg = label("ATTACCATI ALLA CINTURA", k.BLACK, size=46, padx=20)
    sub_ob = label("OBIETTIVO", k.BLACK, size=48, padx=20)

    def fn(im, t):
        if t >= t1:
            return
        u = min(max((t - t_up) / 0.6, 0), 1)
        v = int(round(KG_DIP + (100 - KG_DIP) * k.ease_out(u))) if t >= t_up else KG_DIP
        if v not in cache:
            cache[v] = label(f"+{v} KG", k.ORANGE, size=120, padx=40)
        if t < t_up:
            sc = 1 + 0.08 * math.sin(math.pi * min(max((t - 0.3) / 0.22, 0), 1))
        else:
            t100 = t_up + 0.6
            sc = 1 + 0.1 * math.sin(math.pi * min(max((t - t100) / 0.22, 0), 1)) if t >= t100 else 1.0
        k.put(im, cache[v], 540, 400, sc)
        if t < t_up:
            k.put(im, sub_kg, 540, 520)
        elif t >= t_up + 0.6:
            k.put(im, sub_ob, 540, 520, k.pop((t - t_up - 0.6) / 0.25))
    return fn


def tag(txt, bg, t0, t1, cx, cy, size=58):
    img = label(txt, bg, size=size, padx=24)

    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, cx, cy, k.pop((t - t0) / 0.28))
    return fn


F_BI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


def tabellone(t0, t1):
    """Segno da ricordare: tabellone 2x2 delle 4 alzate; ogni casella si accende (arancio + freccia su = un numero
    da battere) una dopo l'altra."""
    ft = ImageFont.truetype(F_BI, 46)
    cells = [("MUSCLE UP", 0), ("TRAZIONI", 1), ("DIP", 2), ("SQUAT", 3)]
    cw, ch, gx, gy = 430, 190, 40, 36
    x0, y0 = (k.W - (2 * cw + gx)) / 2, 330
    step = 0.17

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = k.ease((t - t0) / 0.18) * (1 - k.ease((t - (t1 - 0.1)) / 0.1))
        al = int(255 * a)

        def draw(d, P_, ss):
            for name, i in cells:
                cx = x0 + (i % 2) * (cw + gx)
                cy = y0 + (i // 2) * (ch + gy)
                on = k.ease((t - (t0 + 0.12 + step * i)) / 0.15)
                fill = tuple(int(30 + (c - 30) * on) for c in k.ORANGE)
                d.rounded_rectangle([P_(cx, cy), P_(cx + cw, cy + ch)], radius=int(22 * ss),
                                    fill=fill + (int(235 * a),), outline=(255, 255, 255, al), width=4 * ss)
                if on > 0.5:   # freccia su: il numero da battere
                    ax, ay = cx + cw - 52, cy + ch / 2
                    d.line([P_(ax, ay + 34), P_(ax, ay - 30)], fill=(255, 255, 255, al), width=8 * ss)
                    d.line([P_(ax - 20, ay - 10), P_(ax, ay - 32), P_(ax + 20, ay - 10)], fill=(255, 255, 255, al),
                           width=8 * ss, joint="curve")
        k.aa(im, (x0 - 10, y0 - 10, x0 + 2 * cw + gx + 10, y0 + 2 * ch + gy + 10), draw)
        lab = Image.new("RGBA", (k.W, 2 * ch + gy), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lab)
        for name, i in cells:
            cx = x0 + (i % 2) * (cw + gx)
            cy = (i // 2) * (ch + gy)
            dl.text((cx + 34, cy + ch / 2 - 30), name, font=ft, fill=(255, 255, 255, al))
        im.alpha_composite(lab, (0, int(y0)))
    return fn


def flash(t0):
    def fn(im, t):
        if t0 <= t < t0 + 0.12:
            a = 0.5 * (1 - (t - t0) / 0.12)
            im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(255 * a))))
    return fn


def forza_fisico(t0, t1):
    a = label("FORZA", k.BLACK, size=60)
    b = label("FISICO", k.ORANGE, size=60)
    img = Image.new("RGBA", (a.width + b.width + 90, max(a.height, b.height)), (0, 0, 0, 0))
    img.alpha_composite(a, (0, 0))
    img.alpha_composite(b, (a.width + 90, 0))
    d = ImageDraw.Draw(img)
    mx, my = a.width + 45, img.height / 2
    d.line([(mx - 28, my), (mx + 24, my)], fill=(255, 255, 255, 255), width=8)
    d.polygon([(mx + 30, my), (mx + 10, my - 18), (mx + 10, my + 18)], fill=(255, 255, 255, 255))

    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, 540, 330, k.pop((t - t0) / 0.28))
    return fn


def banner(t0, t1):
    r = label("VUOI PROVARE? SCRIVIMI STREET IN DM", k.BLACK, size=44, padx=22)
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
    if T_QUI <= t < T_EST:
        return 880            # bordo basso della meta' alta (sotto c'e' la faccia)
    return 1480


def build():
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    street = lambda: k.label_img("STREET", k.ORANGE, size=150, padx=44)
    L = [kg_counter(T_MU, T_PAL),
         # (niente titoli su muscle up e trazioni della raffica: restano meno di 1 s)
         tag("PALESTRA", k.BLACK, T_PAL + 0.05, T_QUI, 250, 300),
         tag("STREET", k.ORANGE, T_PAL + 0.2, T_QUI, 250, 1040),
         tabellone(T_QUI, T_EST),
         flash(T_EST + POSE), flash(T_EST + 2 * POSE),
         forza_fisico(T_CONS, T_FAI),
         k.popped(street, T_STREET, T_END, 540, 1310),
         banner(T_CTA, T_END),
         vo.kara_layer(pages, y=sub_y, size=66, end=T_END, first_from=0.0)]
    sfx = [(0.0, "pop", 0.15), 
           (T_PAL + 0.05, "pop", 0.18), (T_PAL + 0.2, "pop", 0.18), (T_QUI, "comparsa", 0.16)] + \
          [(T_QUI + 0.12 + 0.17 * i, "punto_1", 0.14) for i in range(4)] + \
          [(T_EST + POSE, "whoosh", 0.1), (T_EST + 2 * POSE, "whoosh", 0.1), (T_MU, "trascina", 0.16), (T_CONS, "pop", 0.18), (T_EVUOI, "pop", 0.12), (T_CTA, "pop", 0.2),
           (T_STREET, "hit", 0.14)]
    out = f"{OUT}/palestra_street_v2.mp4"
    print({n: round(x, 2) for n, x in zip(["hook", "pal", "est", "fai", "end"], [T_HOOK, T_PAL, T_EST, T_FAI, T_END])},
          "mu", round(T_MU, 2), "chin", round(T_CHIN, 2), "qui", round(T_QUI, 2), "mun", round(T_MUN, 2),
          "cons", round(T_CONS, 2), "evuoi", round(T_EVUOI, 2), "scriv", round(T_SCRIV, 2))
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
