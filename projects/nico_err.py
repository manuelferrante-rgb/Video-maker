#!/usr/bin/env python3
"""Reel "Nico muscle up: l'errore" (seguito di "la scelta", 23/12/2026). Brief: projects/brief_editor_gara_nico_elia.md,
sez. 3. Parlato IMG_0142 (`src_nico_err/parlato_0142.mov`). Video: v_nullo_a (prova nulla 23,75 ritagliata senza banner,
da `nico_mu.py`), mu_old28 (gara vecchia, muscle up buono), elastico (trazioni modalita' MU con elastico in overloading).
Prova nulla (v_nullo_a): appeso 2,6 -> oscillazione 2,9-3,9 (bacino che va avanti) -> tirata che parte a ~3,95 con le
gambe ancora avanti -> sopra la sbarra 4,5-5,0 -> scivola giu' 5,3 -> appeso 6,0.
Voce 1,1x (frasi lente 1,15-1,25), pause tolte, "Comenta" e la prima take ("ripeto") fuori."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
import pip
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_nico_err"
P = f"{S}/parlato_0142.mov"
TRJ = {P: "/home/user/Video-maker/out/nico_err/tr_0142.json"}
NUA = f"{S}/v_nullo_a25.mp4"           # stesso ritaglio di v_nullo_a ma a 25 fps veri (rallenty e loop senza doppi)
OLD = f"{S}/old.mp4"
ELA = f"{S}/elastico.mp4"
ALL2 = "/home/user/Video-maker/src_nico_mu/mu_all2.mp4"   # trazione modalita' MU dal box: tira 2,0 -> petto alla sbarra ~2,85
OUT = "/home/user/Video-maker/out/nico_err"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
SPEED = 1.1

PIECES = [
    (P, 3.10, 4.50, "Guarda la tirata.", 1.2),
    (P, 18.28, 21.76, "Si è slanciato troppo / nell'oscillazione | e ha anticipato / la tirata.", 1.15),
    (P, 26.85, 28.90, "Di solito non lo fa, | avevamo lavorato tanto.", 1.15),
    (P, 31.60, 33.34, "Trazioni modalità / muscle up", 1.2),
    (P, 35.20, 38.38, "e loop in overloading | per imparare a tirare / sempre di più.", 1.2),
    (P, 58.25, 59.82, "Se il tuo muscle up / si pianta,", 1.2),
    (P, 63.62, 65.92, "guarda prima / quando parte la tirata.", 1.2),
    (P, 71.68, 74.12, "Commenta MUSCLE UP | e ti mando / i due esercizi.", 1.15),
    (P, 80.36, 82.30, "Per Nico quel giorno / erano troppi.", 1.2),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T1, T2, T3, T4, T4b, T5, T5b, T6, T7, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)
W_ = 0.3                                     # tempi parola di parakeet in anticipo ~0,3 s
T_ANT = rt(20.51 + W_)                       # "anticipato"
T_OVER = rt(35.76 + W_)                      # "overloading"
T_PIU = rt(37.36 + W_)                       # "tirare sempre di piu'"

# ------------------------------------------------------------------ prova nulla: tracce (secondi di v_nullo_a)
NU_SS, NU_SP = 2.6, 0.45                     # rallentatore 0,5x dal primo fotogramma
NU_PULL = 3.98                               # parte la tirata (gomiti che piegano, gambe ancora avanti)
T_FRZ = (NU_PULL - NU_SS) / NU_SP            # fermo immagine sulla tirata anticipata
FRZ = 0.5
SH = [(2.6, (640, 990)), (2.7, (645, 995)), (2.9, (640, 1010)), (3.1, (600, 1050)), (3.3, (580, 1080)),
      (3.5, (480, 1070)), (3.7, (460, 1040)), (3.9, (500, 1000)), (4.05, (600, 940))]
HP = [(2.6, (760, 1400)), (2.7, (760, 1400)), (2.9, (760, 1420)), (3.1, (600, 1500)), (3.3, (460, 1500)),
      (3.5, (360, 1460)), (3.7, (300, 1380)), (3.9, (320, 1280)), (4.05, (460, 1220))]
ELB = (400, 860)                             # gomito sinistro sul fermo (piega gia')
BAR_X = 640                                  # verticale della sbarra (mani)
END_SS = NU_SS - (T_END - T7) * NU_SP          # finale: i fotogrammi PRIMA del primo, stesso rallenty (loop continuo)


def track(tab, s):
    if s <= tab[0][0]:
        return tab[0][1]
    for (s0, p0), (s1, p1) in zip(tab, tab[1:]):
        if s0 <= s <= s1:
            u = (s - s0) / (s1 - s0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return tab[-1][1]


def nu_src(t):
    """Secondo di v_nullo_a mostrato al tempo t del reel (apertura rallentata con fermo)."""
    if t < T_FRZ:
        return NU_SS + t * NU_SP
    if t < T_FRZ + FRZ:
        return NU_PULL
    return NU_PULL + (t - T_FRZ - FRZ) * NU_SP


# ------------------------------------------------------------------ split finale "guarda quando parte la tirata"
OLD_SS = 32.0                                # gara vecchia: appeso -> tirata -> sopra la sbarra (34,0)
SPL_NU = (3.4, 0.67)                         # sinistra: prova nulla rallentata (oscillazione + tirata presto)
SPL_OLD_C, SPL_OLD_Z = (820, 700), 1.15
SPL_OLD_SP = 0.65


def cam(t0, t1):
    out = []
    for tr, path, a, b, _ in VOICE:
        q = vo.spd(path, a, SPEED)
        e = tr + (b - a) / q
        if e <= t0 or tr >= t1:
            continue
        x0 = max(t0, tr)
        out.append(dict(t0=x0, t1=min(e, t1), src=P, ss=a + (x0 - tr) * q, sp=q))
    out[-1]["t1"] = t1
    return out


def split_pre(dur):
    st = {}

    def pre(fr, t):
        if "c" not in st:
            st["c"] = k.Clip(OLD, OLD_SS, round(dur * k.FPS) + 4, sp=SPL_OLD_SP, mi=True)
        right = k.zoom(st["c"].read(), SPL_OLD_Z, SPL_OLD_C)
        im = Image.new("RGB", (k.W, k.H))
        im.paste(fr.crop((290, 0, 830, k.H)), (0, 0))
        im.paste(right.crop((270, 0, 810, k.H)), (540, 0))
        ImageDraw.Draw(im).rectangle([537, 0, 542, k.H], fill=k.ORANGE)
        return im
    return pre


def shots():
    return [
        dict(t0=0, t1=T_FRZ, src=NUA, ss=NU_SS, sp=NU_SP, mi=True),
        dict(t0=T_FRZ, t1=T_FRZ + FRZ, src=NUA, ss=NU_PULL, live=0, z0=1.0, z1=1.04, c=ELB),
        dict(t0=T_FRZ + FRZ, t1=T3, src=NUA, ss=NU_PULL, sp=NU_SP, mi=True, z0=1.04, z1=1.04, c=ELB),
        dict(t0=T3, t1=T4, src=OLD, ss=33.0, z0=1.3, z1=1.34, c=(790, 640)),
        dict(t0=T4, t1=T4b, src=ALL2, ss=1.6),                                          # dalla tirata al petto
        dict(t0=T4b, t1=T5, src=ELA, ss=15.4),                                          # loop in overloading
        # Manuel 24/12: niente Manuel a tutto schermo; lo split continua e lui e' nel riquadro piccolo al centro
        dict(t0=T5, t1=T7, src=NUA, ss=SPL_NU[0], sp=SPL_NU[1], mi=True, pre=split_pre(T7 - T5)),
        dict(t0=T7, t1=T_END, src=NUA, ss=END_SS, sp=NU_SP, mi=True),
    ]


# ------------------------------------------------------------------ grafiche
WH, OR, RED = k.WHITE, k.ORANGE, (225, 35, 35)


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def chip(txt, bg=k.BLACK, size=56, fg=WH):
    return k.label_img(txt, bg, size=size, padx=24, fg=fg)


def to_screen(p, t):
    """Punto di v_nullo_a -> schermo (lo zoom c'e' solo dal fermo in poi)."""
    if t < T_FRZ:
        return p
    z = 1.0 + 0.04 * min((t - T_FRZ) / FRZ, 1)
    return k.map_pt(p, z, ELB)


def ring(im, c, r, a, color=OR, width=9):
    def draw(d, P_, ss):
        d.ellipse([P_(c[0] - r, c[1] - r), P_(c[0] + r, c[1] + r)], outline=color + (int(255 * a),), width=width * ss)
    k.aa(im, (c[0] - r - 12, c[1] - r - 12, c[0] + r + 12, c[1] + r + 12), draw)


def apertura():
    """"Guarda la tirata": cerchi arancio su spalle e bacino che seguono Nico; poi la traccia del bacino (oscillazione
    troppo ampia) che si disegna, e sul fermo la tirata anticipata: gomito rosso, verticale della sbarra, bacino ancora
    avanti."""
    amp = chip("OSCILLAZIONE TROPPO AMPIA", RED, 50)
    early = chip("TIRATA TROPPO PRESTO", RED, 56)
    t_amp = T2 + 0.15

    def fn(im, t):
        if t >= T3:
            return
        s = nu_src(t)
        # cerchi: da 0,1 s fino a meta' della frase 2
        if t < T2 + 0.6:
            a = min(t / 0.25, 1) * (1 - k.ease((t - T2 - 0.3) / 0.3))
            if a > 0:
                ring(im, to_screen(track(SH, s), t), 140 * (0.9 + 0.1 * k.pop(t / 0.3)), a)
                ring(im, to_screen(track(HP, s), t), 105 * (0.9 + 0.1 * k.pop(t / 0.3)), a)
        # traccia del bacino dall'inizio dell'oscillazione (2,9) al punto attuale
        if t >= t_amp - 0.1:
            s_end = min(s, NU_PULL)
            pts = [track(HP, 2.9 + (s_end - 2.9) * i / 24) for i in range(25)] if s_end > 2.9 else []
            if len(pts) > 1:
                def draw(d, P_, ss, pts=pts):
                    q = [P_(*to_screen(p, t)) for p in pts]
                    d.line(q, fill=RED + (255,), width=10 * ss, joint="curve")
                    x, y = q[-1]
                    rr = 14 * ss
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=RED + (255,), outline=WH + (255,), width=3 * ss)
                k.aa(im, (200, 1100, 900, 1600), draw)
            k.put(im, amp, 540, 330, k.pop((t - t_amp) / 0.25))
        # fermo: tirata anticipata
        if t >= T_FRZ:
            u = t - T_FRZ
            bx = to_screen((BAR_X, 700), t)[0]
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))

            def dl(d, P_, ss):
                y = 720
                while y < 1480 * min(u / 0.3, 1) + 720 * (1 - min(u / 0.3, 1)):
                    d.line([P_(bx, y), P_(bx, min(y + 28, 1480))], fill=WH + (230,), width=6 * ss)
                    y += 50
            k.aa(lay, (bx - 20, 700, bx + 20, 1500), dl)
            im.alpha_composite(lay)
            ring(im, to_screen(ELB, t), 70 * k.pop(u / 0.25), 1.0, RED, 10)
            k.put(im, early, 540, 450, k.pop((u - 0.1) / 0.25))
    return fn


def solito():
    """Gara vecchia: spunta arancio quando passa sopra la sbarra."""
    ok = chip("✓ TIRATA GIUSTA", OR, 56)
    t0 = T3 + 0.9

    def fn(im, t):
        if t0 <= t < T4:
            k.put(im, ok, 540, 330, k.pop((t - t0) / 0.25))
    return fn


def elastico():
    """Trazioni modalita' MU: riquadro a due righe a destra; su "overloading" freccia che scende lungo l'elastico."""
    a1, a2 = chip("TRAZIONE", k.BLACK, 50), chip("MODALITÀ MU", OR, 50)
    ov = chip("OVERLOADING", OR, 52)
    up = chip("TIRA DI PIÙ", k.BLACK, 50)

    def fn(im, t):
        if not (T4 <= t < T5):
            return
        if t < T4b:
            p = k.pop((t - T4) / 0.25)
            k.put(im, a1, 820, 1000, p)
            k.put(im, a2, 820, 1080, p)
        elif t >= T_OVER:
            u = t - T_OVER
            k.put(im, ov, 790, 600, k.pop(u / 0.25))

            def dr(d, P_, ss):
                k.arrow(d, P_, ss, [(790, 680), (790, 900)], min(u / 0.35, 1), color=OR, width=12, head=32)
            k.aa(im, (740, 660, 840, 940), dr)
            if t >= T_PIU:
                k.put(im, up, 790, 1000, k.pop((t - T_PIU) / 0.25))
    return fn


def split_labels():
    l1, l2 = chip("TROPPO PRESTO", RED, 46), chip("AL MOMENTO GIUSTO", OR, 40)

    def fn(im, t):
        if T5 <= t < T7:
            k.put(im, l1, 270, 330, k.pop((t - T5) / 0.25))
            k.put(im, l2, 810 - 20, 330, k.pop((t - T5 - 0.15) / 0.25))
    return fn


T_SAVE = T5b - 0.2


def salvalo():
    """Sullo split: riquadro arancio SALVALO con segnalibro che entra vuoto, tap e si riempie."""
    f = k.font(k.F_BI, 54)
    bw_ = int(f.getlength("SALVALO") + 150)
    box = Image.new("RGBA", (bw_, 110), k.ORANGE + (255,))
    ImageDraw.Draw(box).text((bw_ / 2 + 36, 56), "SALVALO", font=f, fill=WH + (255,), anchor="mm")
    tap = T_SAVE + 0.45
    BM = (52, 55)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 22 * sc, 33 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 15 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(7 * sc) * ss, joint="curve")
        return fn

    def fn(im, t):
        if not (T_SAVE <= t < T6):
            return
        lay = box.copy()
        v = t - tap
        sc = 1 + 0.18 * math.sin(math.pi * v / 0.35) if 0 <= v < 0.35 else 1.0
        k.aa(lay, (BM[0] - 48, BM[1] - 52, BM[0] + 48, BM[1] + 52), mark(t >= tap, sc))
        if 0 <= v < 0.45:
            r = 18 + 46 * k.ease_out(v / 0.45)
            al = int(230 * (1 - v / 0.45))

            def fc(d2, P_, ss, r=r, al=al):
                d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=5 * ss)
            k.aa(lay, (BM[0] - 66, BM[1] - 66, BM[0] + 66, BM[1] + 66), fc)
        k.put(im, lay, 540, SAVE_Y, k.pop((t - T_SAVE) / 0.28))
    return fn


SAVE_Y = 1100
CTA_Y = 1418


def cta_img():
    f1, f2 = k.font(k.F_BI, 54), k.font(k.F_BI, 42)
    em = emoji("📩", 52)
    w1 = f1.getlength("COMMENTA MUSCLE UP") + 64
    w = int(max(w1, f2.getlength("TI MANDO I 2 ESERCIZI")) + 70)
    im = Image.new("RGBA", (w, 128), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x0 = (w - w1) / 2
    d.text((x0, 38), "COMMENTA MUSCLE UP", font=f1, fill=k.ORANGE + (255,), anchor="lm")
    im.alpha_composite(em, (int(x0 + w1 - 52), 12))
    d.text((w / 2, 96), "TI MANDO I 2 ESERCIZI", font=f2, fill=WH + (255,), anchor="mm")
    return im


def cta():
    img = cta_img()

    def fn(im, t):
        if T5 <= t < T_END:      # sfuma negli ultimi 0,3 s: nel primo fotogramma del loop non c'e'
            k.put(im, img, 540, CTA_Y, k.pop((t - T5) / 0.3), 1 - k.ease((t - (T_END - 0.3)) / 0.3))
    return fn


def nullo():
    """NULLO rosso dal primo fotogramma (fino a "Si e' slanciato") e di nuovo nel finale quando scivola giu': il loop
    riparte con la scritta gia' li'."""
    nul = k.label_img("NULLO", RED, size=80, padx=30)
    t_fall = T7 + 0.05

    def fn(im, t):
        if t < T2 + 0.15:
            k.put(im, nul, 540, 330, 1)
        elif t >= t_fall:
            k.put(im, nul, 540, 330, k.pop((t - t_fall) / 0.25))
    return fn, t_fall


def sub_y(t):
    if t < T3:                           # apertura: sopra il bacino e la traccia dell'oscillazione
        return 1170
    return 1230 if T5 <= t < T_END else 1270


def build():
    pages = vo.kara_pages(VOICE, TRJ, SPEED)
    for pg in pages:     # la prima pagina di ogni frase parte con la frase
        i0 = next(i for i, (w, tt) in enumerate(pg) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= pg[i0][1] - g0 <= 0.4:
                pg[i0] = (pg[i0][0], g0)
    nul_fn, t_fall = nullo()
    L = [apertura(), solito(), elastico(), split_labels(), salvalo(), cta(), nul_fn,
         pip.layer(VOICE, SPEED, T6, T7, box=(370, 400, 710, 815)),
         vo.kara_layer(pages, y=sub_y, size=74, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(0.05, "comparsa", 0.08), (T2 + 0.15, "disegno", 0.14), (T_FRZ, "hit", 0.08), (T_FRZ + 0.1, "pop", 0.16),
           (T3, "whoosh", 0.07), (T3 + 0.9, "pop", 0.16), (T4, "swoosh", 0.09), (T4, "pop", 0.14),
           (T_OVER, "pop", 0.16), (T_PIU, "pop", 0.12), (T5, "whoosh", 0.08), (T5 + 0.1, "punto_1", 0.12),
           (T5 + 0.25, "punto_2", 0.12), (T_SAVE + 0.45, "pop", 0.18), (T6, "swoosh", 0.07),
           (t_fall, "pop", 0.10)]
    print({n: round(x, 2) for n, x in zip(["1", "2", "3", "4", "4b", "5", "5b", "6", "7", "end"], T)})
    print("frz", round(T_FRZ, 2), "ant", round(T_ANT, 2), "over", round(T_OVER, 2), "piu", round(T_PIU, 2),
          "end_ss", round(END_SS, 2), "fall", round(t_fall, 2))
    out = f"{OUT}/nico_err.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "times":
        print({n: round(x, 2) for n, x in zip(["1", "2", "3", "4", "4b", "5", "5b", "6", "7", "end"], T)},
              "frz", round(T_FRZ, 2), "ant", round(T_ANT, 2))
    else:
        build()
