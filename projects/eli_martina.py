#!/usr/bin/env python3
"""Reel "Ogni corpo ha la sua alzata" (Elisabetta | Martina, 30/11/2026). Copy e scaletta: projects/confronto_eli_martina.md.
UNA sola versione. Voce: parlato.MOV (Drive parlati 30/11, l'ultimo caricato), frasi come le ha dette Manuel.
Pezzi video ESATTI scelti da Manuel (secondi del file), a tempo reale e senza zoom (le alzate non si rallentano):
E1 (Elisabetta trazioni, palestra arancio) 24,0 / 18,5 / 28,5; E2 (trazioni palestra viola) 12,5; E4 (squat di tre
quarti) 32,0; M1 (Martina squat) 26,3 (=26,5 anticipato per riempire lo split) / 20,0 / 33,0; M2 (stacco) 34,5."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_30nov"
P = f"{S}/parlato.MOV"
TRJ = {P: f"{S}/tr_parlato.json"}
E1, E2, E4, M1, M2 = (f"{S}/{n}" for n in ("E1.mp4", "E2.mp4", "E4.mp4", "M1.MOV", "M2.MOV"))
OUT = "/home/user/Video-maker/out/eli_martina"
ECX, MCX = 486, 605          # centri x (in 1080) per le meta' dello split
E1_0, M1_0 = 24.0, 26.3      # primo fotogramma dello split (anche ultimo: loop)

PIECES = [
    (P, 10.41, 12.95, "Elisabetta vola alla sbarra. | Martina, allo squat."),
    (P, 39.73, 41.82, "Le alleno tutte e due io | e decide il corpo."),
    (P, 71.77, 74.52, "Elisabetta è longilinea | ed è leggera alla sbarra."),
    (P, 102.99, 103.45, "Martina ha delle leve / più favorevoli | e un'ottima mobilità.", "fix_b"),
    (P, 103.71, 106.36, None, "fix_a"),                                      # tolto "invece"
    (P, 126.0, 127.52, "Scende e resta compatta."),
    (P, 134.96, 139.04, "Sullo squat di Elisabetta | cerchiamo più verticalità | e un appoggio migliore in buca."),
    (P, 154.43, 158.14, "Il punto forte lo sfrutti, | il punto debole lo curi, | senza mollarlo."),
    (P, 169.43, 171.99, "Con tutte e due | ci toglieremo / grandi soddisfazioni."),
    (P, 182.95, 184.76, "Perché ogni corpo / ha la sua alzata:"),
]
SPV = 1.2    # Manuel 30/11: "un pochino lento" a 1,15x -> 1,2x (pause gia' tutte tagliate)
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.07)   # via tutte le pause, anche le piu' corte
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
(T_HOOK, T_ALL, T_ELI, T_MAR, T_SCE, T_SQE, T_PF, T_SOD, T_PON, T_END) = T


def split(t0, t1, e_ss, m_ss):
    return dict(t0=t0, t1=t1, split=[(E1, e_ss, ECX), (M1, m_ss, MCX)])


def cam_part(i, t_from, t_to, z0=1.0, z1=1.04):
    """Manuel in camera sul pezzo [t_from, t_to] della frase i (jump cut a tempo con la voce)."""
    out = []
    for s_ in vo.cam_shots(G[i], T[i + 1], sp=SPV, z0=z0, z1=z1, c=(540, 900)):
        if s_["t1"] <= t_from or s_["t0"] >= t_to:
            continue
        if s_["t0"] < t_from:
            s_["ss"] += (t_from - s_["t0"]) * SPV
            s_["t0"] = t_from
        s_["t1"] = min(s_["t1"], t_to)
        out.append(s_)
    out[0]["nosw"] = False
    return out


T_MCAM = T_MAR + 1.0          # Manuel 30/11: dopo Elisabetta, lui in camera ~1 s, poi Martina


def shots():
    d = T_END - T_PON
    h2 = T_ALL                                  # "Le alleno tutte e due": stacco di zoom sullo stesso split
    return [dict(split(0, h2, E1_0, M1_0), z0=1.0, z1=1.03, c=(540, 900)),
            dict(split(h2, T_ELI, E1_0 + h2, M1_0 + h2), z0=1.08, z1=1.11, c=(540, 820)),
            dict(t0=T_ELI, t1=T_MAR, src=E2, ss=12.5, z0=1.0, z1=1.1, c=(340, 760))]          \
        + cam_part(3, T_MAR, T_MCAM) + [
            dict(t0=T_MCAM, t1=T_SCE, src=M1, ss=20.0, z0=1.0, z1=1.08, c=(700, 1000)),        # focus sul busto
            dict(t0=T_SCE, t1=T_SQE, src=M1, ss=20.0 + (T_SCE - T_MCAM), z0=1.14, z1=1.18, c=(700, 1050)),
            dict(t0=T_SQE, t1=T_PF, src=E4, ss=31.37, z0=1.0, z1=1.16, c=(720, 1350), ez=True),  # buca su "appoggio"
            dict(split(T_PF, T_SOD, 18.5, 33.0), z0=1.04, z1=1.0, c=(540, 900))] \
        + cam_part(7, T_SOD, T_PON) + [                                                      # tutta la frase in camera
            split(T_PON, T_END, E1_0 - d, M1_0 - d)]              # finisce sul primo fotogramma


# ------------------------------------------------------------------ grafiche
def tag(txt, bg):
    return k.label_img(txt, bg, size=60)


def line_layer(t_on, t_off, keys, color=k.ORANGE, width=9, src0=None):
    """Linea che si disegna e segue il corpo: keys = [(t_reel, (x0,y0), (x1,y1))] interpolati."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1], keys[0][2]
        for (ta, a0, a1), (tb, b0, b1) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = (t - ta) / max(tb - ta, 1e-3)
                return ((a0[0] + (b0[0] - a0[0]) * u, a0[1] + (b0[1] - a0[1]) * u),
                        (a1[0] + (b1[0] - a1[0]) * u, a1[1] + (b1[1] - a1[1]) * u))
        return keys[-1][1], keys[-1][2]

    def fn(im, t):
        if not (t_on <= t < t_off):
            return
        a, b = at(t)
        pr = k.ease_out((t - t_on) / 0.5)
        e = (a[0] + (b[0] - a[0]) * pr, a[1] + (b[1] - a[1]) * pr)

        def draw(d, P_, ss):
            d.line([P_(*a), P_(*e)], fill=(255, 255, 255, 255), width=(width + 6) * ss)
            d.line([P_(*a), P_(*e)], fill=color + (255,), width=width * ss)
        k.aa(im, (min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 40, max(a[1], b[1]) + 40), draw)
    return fn


# busto di Elisabetta in E4 (secondo del file -> anca dietro, spalla dietro), preso fotogramma per fotogramma
TORSO = [(32.4, (845, 1110), (790, 800)), (32.7, (790, 1225), (715, 880)), (33.0, (835, 1265), (755, 955)),
         (33.3, (845, 1320), (775, 1040)), (33.6, (848, 1335), (765, 1060)), (33.9, (848, 1320), (770, 1050)),
         (34.2, (845, 1270), (760, 990)), (34.5, (845, 1200), (770, 880))]   # (secondo, bassa schiena, alta schiena)


def torso_at(ts):
    if ts <= TORSO[0][0]:
        return TORSO[0][1:]
    for (ta, a0, a1), (tb, b0, b1) in zip(TORSO, TORSO[1:]):
        if ta <= ts <= tb:
            u = (ts - ta) / (tb - ta)
            return ((a0[0] + (b0[0] - a0[0]) * u, a0[1] + (b0[1] - a0[1]) * u),
                    (a1[0] + (b1[0] - a1[0]) * u, a1[1] + (b1[1] - a1[1]) * u))
    return TORSO[-1][1:]


def squat_eli(t0, sh):
    """E4 (Manuel 30/11): UNA linea arancio che entra piano e segue la schiena mentre scende (si inclina con lei);
    su "appoggio" due puntini: piede e fianco (tra anca e cintura)."""
    foot = (705, 1712)
    lab = k.label_img("APPOGGIO", k.ORANGE, size=40, padx=18)
    src = lambda t: sh["ss"] + (t - sh["t0"])
    t_line = sh["t0"] + (32.4 - sh["ss"])              # inizio della discesa
    t_end = sh["t0"] + (34.6 - sh["ss"])               # fine della risalita
    t_app = vo.src_to_reel(VOICE, P, 137.84, sp=SPV)    # parola "appoggio"

    def fn(im, t):
        if not (t_line <= t < t_end):
            return
        out = 1 - k.ease((t - (t_end - 0.3)) / 0.3)
        a_ = k.ease((t - t_line) / 0.45) * out          # dissolvenza morbida, niente comparsa secca
        z = k.shot_z(sh, t)
        hip_s, shd_s = torso_at(src(t))
        hip, shd = (k.map_pt(p_, z, sh["c"]) for p_ in (hip_s, shd_s))
        pr = k.ease((t - t_line) / 0.7)                 # la linea si allunga dall'anca verso le spalle
        e = (hip[0] + (shd[0] - hip[0]) * pr, hip[1] + (shd[1] - hip[1]) * pr)
        fx, fy = k.map_pt(foot, z, sh["c"])
        hx, hy = k.map_pt((hip_s[0] - 45, hip_s[1] - 10), z, sh["c"])   # fianco, tra anca e cintura
        sd = k.pop((t - t_app) / 0.25) * out if t >= t_app else 0
        sd2 = k.pop((t - t_app - 0.15) / 0.25) * out if t >= t_app + 0.15 else 0

        def draw(d, P_, ss):
            if a_ > 0.01:
                d.line([P_(*hip), P_(*e)], fill=(255, 255, 255, int(255 * a_)), width=15 * ss)
                d.line([P_(*hip), P_(*e)], fill=k.ORANGE + (int(255 * a_),), width=9 * ss)
            if sd > 0:
                k.dot(d, P_, ss, fx, fy, 16, sd)
            if sd2 > 0:
                k.dot(d, P_, ss, hx, hy, 16, sd2)
        k.aa(im, (min(fx, hx, hip[0], shd[0]) - 60, min(shd[1], hy) - 60, max(fx, hip[0], shd[0]) + 60, fy + 60),
             draw)
        if sd > 0:
            k.put(im, lab, fx - 230, fy - 120, sd)
    return fn


def scheda(times, end, pos):
    items = ["SFRUTTA IL PUNTO FORTE", "CURA IL PUNTO DEBOLE", "SENZA MOLLARLO"]
    imgs = []
    for i, txt in enumerate(items):
        num = k.label_img(str(i + 1), k.ORANGE, size=36, padx=16, h=58)
        lab = k.label_img(txt, k.BLACK, size=36, padx=18, h=58)
        im = Image.new("RGBA", (num.width + lab.width, 58), (0, 0, 0, 0))
        im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
        imgs.append(im)
    wmax = max(i.width for i in imgs)

    def fn(im, t):
        x0, y0 = pos(t, wmax)
        for i, (img, t0) in enumerate(zip(imgs, times)):
            if t0 <= t < end:
                tp = T_SOD + 0.08 * i if T_SOD <= t < T_PON else t0     # rientrano con un pop quando compare Manuel
                k.put(im, img, x0 + img.width / 2, y0 + i * 68, k.pop((t - tp) / 0.28))
    return fn


def scheda_pos(t, w):
    if T_SOD <= t < T_PON:
        return 540 - w / 2 - 60, 1225         # finale in camera: al centro, un po' a sinistra, sotto la faccia
    if T_MAR <= t < T_MCAM:
        return 30, 480                        # Manuel in camera: in alto a sinistra, sotto la domanda
    if T_ELI <= t < T_MAR:
        return 1050 - w, 1190                 # E2: Elisabetta a sinistra -> scheda a destra
    if T_SQE <= t < T_PF:
        return 30, 470                        # squat di Elisabetta: in alto a sinistra, sotto la domanda
    if T_PF <= t < T_SOD:
        return 540 - w / 2, 1290              # split: al centro, tra le due atlete
    return 30, 1190                           # Martina / squat di Elisabetta / stacco / camera: a sinistra


def domanda(t0, end):
    r1 = k.label_img("IL TUO PUNTO FORTE?", k.BLACK, size=52)
    r2 = k.label_img("SBARRA O BILANCIERE", k.ORANGE, size=52)
    from PIL import ImageFont
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "👇", font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
                                                                  109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((60, 60), Image.LANCZOS)
    w = max(r1.width, r2.width + 72)
    img = Image.new("RGBA", (w, r1.height + r2.height + 10), (0, 0, 0, 0))
    img.alpha_composite(r1, ((w - r1.width) // 2, 0))
    x2 = (w - r2.width - 72) // 2
    img.alpha_composite(r2, (x2, r1.height + 10))
    img.alpha_composite(em, (x2 + r2.width + 12, r1.height + 10 + (r2.height - 60) // 2))

    def fn(im, t):
        if t0 <= t < end:
            k.put(im, img, 540, 330, k.pop((t - t0) / 0.3))
    return fn


def build():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    t_line = T_ALL + 0.15
    L = [k.popped(lambda: tag("SBARRA", k.BLACK), 0, T_ALL, 270, 1180, still=True),
         k.popped(lambda: tag("SQUAT", k.ORANGE), 0, T_ALL, 810, 1180, still=True),
         squat_eli(T_SQE, next(x for x in shots() if x["t0"] == T_SQE)),
         scheda([T_ELI + 0.3, T_SQE + 0.3, vo.src_to_reel(VOICE, P, 157.31, sp=SPV)], T_PON, scheda_pos),
         domanda(7.0, T_PON),
         vo.kara_layer(pages, y=lambda t: 1300 if T_SQE <= t < T_PF else 1480, size=68, end=T_END, first_from=0.0)]
    sfx = [(0.12, "whoosh", 0.12), (T_ALL, "whoosh", 0.12), (T_ELI + 0.3, "pop", 0.3), (T_MCAM, "whoosh", 0.1),
           (T_SQE + 0.55, "disegno", 0.18), (vo.src_to_reel(VOICE, P, 137.84, sp=SPV), "pop", 0.3), (vo.src_to_reel(VOICE, P, 137.84, sp=SPV) + 0.15, "pop", 0.3), (T_SOD, "pop", 0.25), (T_SQE + 0.3, "pop", 0.3),
           (vo.src_to_reel(VOICE, P, 157.31, sp=SPV), "pop", 0.3), (7.0, "pop", 0.25)]
    out = f"{OUT}/ogni_corpo.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] for x in VOICE], voice_sp=SPV)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)
    print({n: round(x, 2) for n, x in zip(["hook", "all", "eli", "mar", "sce", "sqe", "pf", "sod", "pon", "end"], T)})


if __name__ == "__main__":
    build()
