#!/usr/bin/env python3
"""Reel "L'aria in pancia" (squat 200 kg, 01/12/2026). Copy e scaletta: projects/squat_aria_pancia.md.
UNA versione, voce 1,1x senza pause. Girato (Drive parlati 01/12, `src_01dic/`): S1 squat 200 kg luci rosa (buca
24,0 per l'apertura, rep 17,8-21,5), S2 squat 200 kg palestra beige (rep 17,0-20,5), S3 ripresa frontale (aria in
cima 20,6, riparte ~22,2), parlato IMG_9439 (voce + busta che si gonfia 102,5-104,6, "prendi l'ultima parte")."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_01dic"
P = f"{S}/parlato.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
S1, S2, S3 = f"{S}/S1.mov", f"{S}/S2.mov", f"{S}/S3.mov"
OUT = "/home/user/Video-maker/out/aria_pancia"
SPV = 1.1

PIECES = [
    (P, 6.76, 9.6, "Faccio 200 kg di squat | e l'aria non la metto / nel petto,", "fix_b"),
    (P, 9.6, 10.51, "ma nella pancia,", "fix_a"),
    (P, 11.51, 13.08, "come se gonfiassi / questa busta."),
    (P, 40.19, 41.99, "Spingi fortissimo / contro la cintura."),
    (P, 42.29, 43.69, "Il core diventa / un blocco."),
    (P, 52.51, 56.14, "Così proteggi la schiena | e la forza delle gambe | la indirizzi / sul bilanciere."),
    (P, 70.71, 73.77, "E tu lo sapevi? | Salvalo e usalo / nei tuoi prossimi allenamenti."),
    (P, 75.54, 76.23, "Ed è così"),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.07)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_PANCIA, T_BUSTA, T_SPINGI, T_CORE, T_COSI, T_SAPEVI, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s, sp=SPV)
T_CINT = rt(41.47)            # "cintura"
T_GAMBE = rt(53.95)           # "forza delle gambe"
T_SALVA = rt(71.59)           # "Salvalo"

S1_0 = 23.95                  # buca piu' profonda: il reel si apre in risalita (e ci torna nel loop)
WAIST, Z3 = (425, 968), 1.7   # S3: cintura nel fotogramma 1080x1920


def shots():
    # Manuel 01/12: busta gia' gonfia (105,3) fino alle botte che fanno vedere che e' compatta (fine ~107,5);
    # S3: zoom sulla cintura mentre prende aria (anello), torna all'inquadratura normale, poi zoom fluido sulla rep.
    t_in = T_SPINGI + 0.45            # zoom dentro sulla cintura
    t_back = T_CINT + 0.5             # torna larga
    ss3 = 22.0 - (t_back + 0.35 - T_SPINGI)      # riparte (22,0) subito dopo il taglio      # riparte (22,0 nel file) subito dopo essere tornata larga
    d = T_END - T_PON
    return [dict(t0=0, t1=T_PANCIA, src=S1, ss=S1_0),
            dict(t0=T_PANCIA, t1=T_SPINGI, src=P, ss=107.5 - (T_SPINGI - T_PANCIA), z0=1.0, z1=1.04, c=(500, 900)),
            dict(t0=T_SPINGI, t1=t_in, src=S3, ss=ss3, z0=1.0, z1=Z3, c=WAIST, ez=True),
            dict(t0=t_in, t1=t_back, src=S3, ss=ss3 + (t_in - T_SPINGI), z0=Z3, z1=Z3 + 0.05, c=WAIST),
            # Manuel: dallo zoom sulla cintura si torna larghi con un TAGLIO NETTO (niente zoom indietro), poi zoom
            # lieve verso di lui mentre parte la ripetizione
            dict(t0=t_back, t1=T_COSI, src=S3, ss=ss3 + (t_back - T_SPINGI), z0=1.0, z1=1.2, c=(430, 1000), ez=True,
                 nosw=True),
            dict(t0=T_COSI, t1=T_SAPEVI, src=S2, ss=17.0),
        ] + vo.cam_shots(G[6], T_PON, sp=SPV, z0=1.0, z1=1.05, c=(540, 900)) + [   # Manuel in camera: tu lo sapevi?
            dict(t0=T_PON, t1=T_END, src=S1, ss=S1_0 - d)]       # finisce sul primo fotogramma


# ------------------------------------------------------------------ grafiche
def ring(shs, t_on, t_off):
    """Anello arancio intorno alla cintura che si allarga (si gonfia) + 4 frecce, solo nello zoom sulla cintura."""
    def fn(im, t):
        if not (t_on <= t < t_off):
            return
        sh = next(x for x in shs if x["t0"] <= t < x["t1"])
        z = k.shot_z(sh, t)
        cx, cy = k.map_pt(WAIST, z, sh["c"])
        g = k.ease_out((t - t_on) / 0.6)
        a = k.ease((t - t_on) / 0.2) * (1 - k.ease((t - (t_off - 0.2)) / 0.2))
        rx, ry = (75 + 35 * g) * z, (24 + 12 * g) * z
        arr = k.ease_out((t - t_on - 0.3) / 0.5)

        def draw(d, P_, ss):
            al = int(255 * a)
            d.ellipse([P_(cx - rx, cy - ry), P_(cx + rx, cy + ry)], outline=(255, 255, 255, al), width=9 * ss)
            d.ellipse([P_(cx - rx, cy - ry), P_(cx + rx, cy + ry)], outline=k.ORANGE + (al,), width=5 * ss)
            if arr > 0 and a > 0.05:
                for dx, dy in ((-1, 0), (1, 0), (-0.7, 0.7), (0.7, 0.7)):
                    p0 = (cx + dx * (rx + 8), cy + dy * (ry + 8))
                    p1 = (p0[0] + dx * 70 * z * 0.5, p0[1] + dy * 70 * z * 0.5)
                    k.arrow(d, P_, ss, [p0, p1], arr, width=5, head=18)
        k.aa(im, (cx - rx - 120, cy - ry - 120, cx + rx + 120, cy + ry + 120), draw)
    return fn


def force_gauge(t_on, t_full, t_off):
    """Manuel 01/12: niente linea sul corpo. Indicatore di FORZA a lato (fuori dal corpo): una capsula verticale che si
    riempie di arancio dal basso con frecce che salgono, mentre risale dallo squat; piena -> in cima si accende un
    piccolo bilanciere con un pop (la forza arriva al bilanciere)."""
    X, Y0, Y1, Wd = 95, 1360, 790, 54
    lab = k.label_img("FORZA", k.ORANGE, size=40, padx=14, h=58)

    def bar_icon(d, P_, ss, cx, cy, s, al):
        w, h = 70 * s, 12 * s
        d.rounded_rectangle([P_(cx - w, cy - h / 2), P_(cx + w, cy + h / 2)], radius=int(4 * ss),
                            fill=(255, 255, 255, al))
        for sx in (-1, 1):
            px = cx + sx * (w - 14 * s)
            d.rounded_rectangle([P_(px - 9 * s, cy - 34 * s), P_(px + 9 * s, cy + 34 * s)], radius=int(4 * ss),
                                fill=k.ORANGE + (al,), outline=(255, 255, 255, al), width=3 * ss)

    def fn(im, t):
        if not (t_on <= t < t_off):
            return
        a = k.ease((t - t_on) / 0.25) * (1 - k.ease((t - (t_off - 0.15)) / 0.15))
        al = int(255 * a)
        fill = k.ease((t - t_on - 0.15) / (t_full - t_on - 0.15))
        yf = Y0 - (Y0 - Y1) * fill
        s_icon = k.pop((t - t_full) / 0.3) if t >= t_full else 0

        def draw(d, P_, ss):
            d.rounded_rectangle([P_(X - Wd / 2 - 5, Y1 - 5), P_(X + Wd / 2 + 5, Y0 + 5)], radius=int(32 * ss),
                                fill=(10, 10, 12, int(170 * a)), outline=(255, 255, 255, al), width=4 * ss)
            if fill > 0.01:
                d.rounded_rectangle([P_(X - Wd / 2 + 4, yf), P_(X + Wd / 2 - 4, Y0 - 4)], radius=int(22 * ss),
                                    fill=k.ORANGE + (al,))
                for j in range(4):           # frecce che salgono dentro la parte piena
                    cy = Y0 - ((t * 420 + j * 140) % (Y0 - Y1))
                    if cy < yf + 20:
                        continue
                    d.line([P_(X - 14, cy + 10), P_(X, cy - 4), P_(X + 14, cy + 10)],
                           fill=(255, 255, 255, int(200 * a)), width=5 * ss, joint="curve")
            if s_icon > 0:
                bar_icon(d, P_, ss, X + 10, Y1 - 70, s_icon, al)
        k.aa(im, (X - 100, Y1 - 130, X + 120, Y0 + 30), draw)
        k.put(im, lab, X + 30, Y0 + 60, 1, a)
    return fn


def scheda(times, end):
    items = ["ARIA IN PANCIA", "SPINGI CONTRO LA CINTURA", "CORE BLOCCATO"]
    imgs = []
    for i, txt in enumerate(items):
        num = k.label_img(str(i + 1), k.ORANGE, size=36, padx=16, h=58)
        lab = k.label_img(txt, k.BLACK, size=36, padx=18, h=58)
        im = Image.new("RGBA", (num.width + lab.width, 58), (0, 0, 0, 0))
        im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
        imgs.append(im)

    wmax = max(i.width for i in imgs)

    def fn(im, t):
        cam = T_SAPEVI <= t < T_PON          # Manuel in camera: scheda al centro, un po' a sinistra, sotto la faccia
        for i, (img, t0) in enumerate(zip(imgs, times)):
            if t0 <= t < end:
                if cam:
                    x0, y0, tp = 540 - wmax / 2 - 60, 1225, T_SAPEVI + 0.08 * i
                else:
                    x0, y0, tp = 30, 470, t0
                k.put(im, img, x0 + img.width / 2, y0 + i * 68, k.pop((t - tp) / 0.28))
    return fn


def domanda(t0, end):
    r = k.label_img("TU LO SAPEVI?", k.BLACK, size=56)
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "👇", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                                                                  109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((62, 62), Image.LANCZOS)
    img = Image.new("RGBA", (r.width + 74, r.height), (0, 0, 0, 0))
    img.alpha_composite(r, (0, 0)); img.alpha_composite(em, (r.width + 12, (r.height - 62) // 2))

    def fn(im, t):
        if t0 <= t < end:
            k.put(im, img, 540, 330, k.pop((t - t0) / 0.3))
    return fn


def salva_icon(t0, t1):
    def fn(im, t):
        if not (t0 <= t < t1):
            return
        s = k.pop((t - t0) / 0.3) * (1 - k.ease((t - (t1 - 0.12)) / 0.12))
        if s <= 0:
            return
        cx, cy, w, h = 930, 1260, 64 * s, 88 * s

        def draw(d, P_, ss):
            pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx, cy + h / 4),
                   (cx - w / 2, cy + h / 2)]
            d.polygon([P_(*p) for p in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=4 * ss)
        k.aa(im, (cx - 60, cy - 70, cx + 60, cy + 70), draw)
    return fn


def build():
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    big200 = lambda: k.label_img("200 KG", k.ORANGE, size=100, padx=38)
    L = [k.popped(big200, 0, T_PANCIA, 270, 520, still=True),
         ring(sh[2:5], sh[2]['t1'] - 0.1, sh[3]['t1']),
         force_gauge(T_GAMBE, T_SAPEVI - 0.35, T_SAPEVI),
         scheda([T_SPINGI + 0.15, T_CINT, T_COSI + 0.15], T_PON),
         domanda(7.0, T_PON),
         salva_icon(T_SALVA, T_PON),
         vo.kara_layer(pages, y=1480, size=68, end=T_END, first_from=0.0)]
    sfx = [(0.0, "hit", 0.15), (T_PANCIA, "whoosh", 0.15), (sh[2]["t1"] - 0.1, "disegno", 0.22),
           (T_SPINGI + 0.15, "pop", 0.3), (T_CINT, "pop", 0.3), (T_COSI + 0.15, "pop", 0.3),
           (T_GAMBE, "trascina", 0.18), (T_SAPEVI - 0.35, "hit", 0.2), (7.0, "pop", 0.25), (T_SALVA, "pop", 0.25)]
    out = f"{OUT}/aria_pancia.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)
    print({n: round(x, 2) for n, x in zip(["hook", "pancia", "busta", "spingi", "core", "cosi", "sapevi", "pon", "end"],
                                          T)})


if __name__ == "__main__":
    build()
