#!/usr/bin/env python3
"""Reel "97,5 kg di dip a 70 kg" (Nico, 22/12/2026). Brief: projects/brief_editor_gara_nico_elia.md, sez. 1.
Parlato IMG_0135 (cartella parlati, `src_nico/parlato_0135.mov`). Video in `src_nico/` (cartella "Gara street Nicolo'"):
dip_0134 = gara 97,5 (rep: discesa 14,7 -> buca 15,25 -> chiuso 16,0); dip_0135 = gara 95 (buca 5,6);
dip_old_sgranato (buca 2,0); dip_old_bene (buche 4,85 e 7,6); dip_fermo (fermi in buca 8,9-9,5 e 11,0-11,75);
dip_loop (elastico verde, chiusura 10,25-10,5); panca.
Il video della prova a 87 NON c'e' in Drive: nel finale solo il contatore 87 -> 95 -> 97,5 sopra la prova a 97,5.
Voce 1,1x (frasi lente 1,15-1,25), loop: il finale arriva sul primo fotogramma del gancio (0134 a 14,75)."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_nico"
P = f"{S}/parlato_0135.mov"
TRJ = {P: "/home/user/Video-maker/out/nico_dip/tr_0135.json"}
G97, G95 = f"{S}/dip_0134.mov", f"{S}/dip_0135.mov"
SGR, OLDB, FERMO, LOOP, PANCA = (f"{S}/dip_old_sgranato.mov", f"{S}/dip_old_bene.mov", f"{S}/dip_fermo.mov",
                                 f"{S}/dip_loop.mov", f"{S}/panca.mov")
OUT = "/home/user/Video-maker/out/nico_dip"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
SPEED = 1.1

PIECES = [
    (P, 108.80, 111.90, "97 kg di dip | a 70 kg / di peso corporeo."),
    (P, 116.33, 118.10, "Questo è il dip / di Nico in gara.", 1.15),
    (P, 17.60, 20.30, "Un anno e mezzo fa / era così: | aperto, instabile."),
    (P, 23.97, 27.08, "Quindi siamo partiti / a carichi leggeri, | lavorando / sulla tecnica."),
    (P, 35.30, 38.72, "Faceva fatica a stare / compatto in buca, | quindi abbiamo / inserito fermi."),
    (P, 46.57, 48.90, "E il loop in overloading, | per migliorare / la chiusura."),
    (P, 56.45, 59.78, "Un dip pesante / e uno leggero, | raramente un terzo.", 1.25),
    (P, 63.00, 64.75, "Ci siamo concentrati / molto sulla panca,"),
    (P, 68.10, 72.20, "anche pesante. | Arrivando in gara / abbiamo scaricato, | concentrandoci / più sul dip."),
    (P, 75.50, 79.02, "Commenta DIP / e ti mando le varianti | che abbiamo usato / per raggiungere", 1.15, "fix_b"),   # ponte del loop -> "97 kg di dip"
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T1, T2, T3, T4, T5, T6, T7, T8a, T8b, T9, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)
W_ = 0.3                        # i tempi parola di parakeet sono in anticipo ~0,3 s
T_APERTO, T_INST = rt(19.15 + W_), rt(19.63 + W_)
T_CAR, T_TEC = rt(24.80 + W_), rt(26.56 + W_)
T_FERMI = rt(38.13 + W_)
T_CHIUS = rt(48.44 + W_)
T_LEG, T_RAR, T_TERZO = rt(57.84 + W_), rt(58.48 + W_), rt(59.28 + W_)
T_PES = rt(68.47 + W_)
T_ARR = rt(69.03 + 0.2) + 0.5    # panca 0,5 s piu' lunga (Manuel)
T_PB = T8a + 1.42                  # secondo pezzo: ultima ripetizione dal tocco fino alla chiusura
T_CTA = rt(25.84 + W_)          # "COMMENTA DIP" fisso in basso da "lavorando" (~8,8 s): nello split andrebbe sugli occhi

# ------------------------------------------------------------------ inquadrature
HOOK_Z, HOOK_C = 1.6, (337, 760)    # stretta su Nico (testa a destra, il numero a sinistra)
HOOK_SS = 14.75                     # gia' in discesa
T_LAV = rt(25.84 + W_)              # "lavorando": dalla maglia viola al dip con la felpa nera
SG_SS = 4.08 - (T_APERTO - T3)      # maglia viola: buca (gomiti aperti 3,9-4,75) su "aperto"
OB_SS = 4.85 - (T_TEC - T_LAV)      # felpa nera: buca su "tecnica"
FE_BOT = 11.3                       # dip_fermo: buca della 2a ripetizione (11,0-11,75)
T_FRZ = T6 - 0.5                    # su "fermi": fermo immagine di 0,5 s in buca, fino allo stacco
FE_SS = FE_BOT - (T_FRZ - T5)       # (la 1a buca 8,9-9,5 cade su "compatto in buca")
LO_SS = 10.3 - (T_CHIUS - T6)       # chiusura con l'elastico teso su "chiusura"
P95_C, P95_Z = (300, 950), 1.45
T_MAN = rt(76.66 + W_)              # CTA: Manuel a tutto schermo su "Commenta DIP e ti", poi la prova a 97,5
END_SS = HOOK_SS - (T_END - T_MAN)  # il finale arriva esatto sul primo fotogramma (loop)
SG_Y0, CAM_Y0 = 340, 300            # split: meta' alta = maglia viola da y 500 (dip intero), bassa = Manuel da y 300


def cam(t0, t1):
    """Riprese in camera a labiale (stessi tagli della voce) tra t0 e t1 del reel."""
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


def split_pre(path, ss, dur):
    st = {}

    def pre(fr, t):
        if "c" not in st:
            st["c"] = k.Clip(path, ss, round(dur * k.FPS) + 4)
        top = st["c"].read()
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top.crop((0, SG_Y0, k.W, SG_Y0 + 960)), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def shots():
    return [
        dict(t0=0, t1=T2, src=G97, ss=HOOK_SS, z0=HOOK_Z, z1=HOOK_Z + 0.12, c=HOOK_C),
        dict(t0=T2, t1=T3, src=G97, ss=14.95, z0=1.25, z1=1.3, c=(420, 860)),
        *split_shots(),
        dict(t0=T_LAV, t1=T5, src=OLDB, ss=OB_SS),
        dict(t0=T5, t1=T_FRZ, src=FERMO, ss=FE_SS),
        dict(t0=T_FRZ, t1=T6, src=FERMO, ss=FE_BOT, live=0, z0=1.0, z1=1.04, c=(330, 600)),
        dict(t0=T6, t1=T7, src=LOOP, ss=LO_SS),
        dict(t0=T7, t1=T_RAR, src=FERMO, ss=12.5, z0=1.0, z1=1.03, c=(540, 900)),
        *cam(T_RAR, T8a),
        # panca: niente braccia tese ferme, solo tocco sulla board e ripartenza (tocco a 10,4; ultima rep tocca a 26,4 e chiude a ~27,8)
        dict(t0=T8a, t1=T_PB, src=PANCA, ss=10.4 - 0.55, z0=1.0, z1=1.03, c=(540, 900)),
        dict(t0=T_PB, t1=T_ARR, src=PANCA, ss=26.3, z0=1.03, z1=1.06, c=(540, 900)),   # ultima rep: concentrica faticata con lo spotter
        dict(t0=T_ARR, t1=T9, src=G95, ss=4.75, z0=P95_Z, z1=P95_Z + 0.08, c=P95_C),
        *cam(T9, T_MAN),
        dict(t0=T_MAN, t1=T_END, src=G97, ss=END_SS, z0=HOOK_Z, z1=HOOK_Z, c=HOOK_C),
    ]


def split_shots():
    """Maglia viola sopra (una sola lettura continua), Manuel sotto a labiale."""
    pre = split_pre(SGR, SG_SS, T_LAV - T3)
    out = cam(T3, T_LAV)
    for x in out:
        x["pre"] = pre
    return out


# ------------------------------------------------------------------ grafiche
WH = k.WHITE
OR = k.ORANGE


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def chip(txt, bg=k.BLACK, size=56, fg=WH):
    return k.label_img(txt, bg, size=size, padx=24, fg=fg)


def show(img, t0, t1, cx, cy):
    """Etichetta con pop d'ingresso, esce secca (niente animazioni a raffica)."""
    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, cx, cy, 1 if t0 <= 0 else k.pop((t - t0) / 0.25))
    return fn


def hook_label():
    big = k.label_img("+97,5 KG", OR, size=100, padx=32)
    return show(big, 0, T3, 540, 335)


def line_seg(d, P_, ss, a, b, prog, color=WH, width=8):
    e = (a[0] + (b[0] - a[0]) * prog, a[1] + (b[1] - a[1]) * prog)
    d.line([P_(*a), P_(*e)], fill=color + (255,), width=width * ss)


def track(keys, s):
    """Interpolazione lineare di punti misurati (secondo del file -> (x, y))."""
    if s <= keys[0][0]:
        return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys[:-1], keys[1:]):
        if t0 <= s <= t1:
            u = (s - t0) / (t1 - t0)
            return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return keys[-1][1]


# maglia viola (dip_old_sgranato, di lato, guarda a destra): in buca 3,9-4,7 spalla 750,795 / gomito 615,800 (esce
# indietro) / mano 680,1005; poi risale: spalla 690,740 a 4,9, 665,680 a 5,2. Nello split la meta' alta parte da
# y SG_Y0 del fotogramma: le coordinate a schermo sono y - SG_Y0.
SHO = [(4.5, (750, 795)), (4.9, (690, 740)), (5.2, (665, 680)), (5.6, (680, 720))]
LX = 330                        # colonna delle etichette nello split (a sinistra, Nico e' a destra)


def gomiti():
    """Maglia viola: su "aperto" linea bianca spalla-gomito-mano e freccia arancio sul gomito che esce indietro;
    su "instabile" archi arancio che oscillano sulla spalla e la seguono mentre risale."""
    lab1 = chip("GOMITI APERTI", OR, 50)
    lab2 = chip("SPALLE INSTABILI", k.BLACK, 50)
    dy = -SG_Y0
    S_, E_, H_ = (750, 795 + dy), (615, 800 + dy), (680, 1005 + dy)

    def fn(im, t):
        if not (T3 <= t < T4):
            return
        s = SG_SS + (t - T3)            # secondo nel file
        if T_APERTO - 0.15 <= t and s < 4.75:
            u = k.ease((t - T_APERTO + 0.15) / 0.3)
            a = 1 - k.ease((s - 4.6) / 0.15)

            def draw(d, P_, ss):
                line_seg(d, P_, ss, S_, E_, min(u * 2, 1))
                if u > 0.5:
                    line_seg(d, P_, ss, E_, H_, (u - 0.5) * 2)
                if u >= 1:
                    k.arrow(d, P_, ss, [(600, 800 + dy), (470, 785 + dy)], 1, color=OR, width=11, head=32)
                    d.ellipse([P_(E_[0] - 16, E_[1] - 16), P_(E_[0] + 16, E_[1] + 16)], fill=OR + (255,))
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            k.aa(lay, (420, 740 + dy, 800, 1050 + dy), draw)
            if a < 1:
                lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(lay)
        if t >= T_APERTO - 0.15:
            k.put(im, lab1, LX, 565, k.pop((t - T_APERTO + 0.15) / 0.25))
        if t >= T_INST - 0.05:
            k.put(im, lab2, LX, 655, k.pop((t - T_INST + 0.05) / 0.25))
            sh = track(SHO, s)
            sh = (sh[0], sh[1] + dy)
            wob = 16 * math.sin((t - T_INST) * 18)

            def dw(d, P_, ss):
                for r in (58, 86):
                    box = [P_(sh[0] - r + wob, sh[1] - r), P_(sh[0] + r + wob, sh[1] + r)]
                    d.arc(box, 200, 340, fill=OR + (255,), width=7 * ss)
            k.aa(im, (sh[0] - 120, sh[1] - 120, sh[0] + 120, sh[1] + 40), dw)
    return fn


# colonna sulla maglia viola (alto schiena -> zona lombare/anca, coordinate del fotogramma) e quanto e' "aperto"
# (0 = dritto/compatto, verde; 1 = aperto a livello addome in buca, rosso). Buche a ~4,1-4,5 e ~6,0.
SPINE = [(3.0, (715, 760), (625, 1070), 0.0), (3.4, (705, 720), (620, 1075), 0.0), (3.8, (715, 750), (620, 1075), 0.1),
         (4.1, (690, 780), (565, 1100), 1.0), (4.4, (680, 790), (565, 1110), 1.0), (4.7, (700, 770), (580, 1090), 0.7),
         (5.0, (700, 720), (610, 1080), 0.0), (5.3, (690, 680), (605, 1060), 0.0), (5.6, (705, 750), (610, 1075), 0.2),
         (6.0, (690, 790), (565, 1105), 1.0), (6.4, (700, 740), (600, 1080), 0.5), (6.8, (705, 720), (615, 1075), 0.0)]
GREEN, RED = (60, 220, 90), (235, 45, 45)


def spine_at(s):
    if s <= SPINE[0][0]:
        return SPINE[0][1:]
    for (t0, a0, b0, c0), (t1, a1, b1, c1) in zip(SPINE[:-1], SPINE[1:]):
        if t0 <= s <= t1:
            u = (s - t0) / (t1 - t0)
            L = lambda p, q: (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            return L(a0, a1), L(b0, b1), c0 + (c1 - c0) * u
    return SPINE[-1][1:]


def colonna():
    """Linea che segue la colonna di Nico (maglia viola, nello split): verde quando e' compatto, diventa rossa e si
    inarca quando si apre a livello addome in buca. Entra con "era cosi'" e resta fino a fine split."""
    t_in = T3 + 0.45

    def fn(im, t):
        if not (t_in <= t < T_LAV):
            return
        s = SG_SS + (t - T3)
        top, bot, c = spine_at(s)
        top, bot = (top[0] + 30, top[1] - SG_Y0), (bot[0] - 20, bot[1] - SG_Y0)
        col = tuple(int(GREEN[i] + (RED[i] - GREEN[i]) * c) for i in range(3))
        u = k.ease((t - t_in) / 0.35)
        # curva: con l'apertura la zona lombare si inarca (centro spostato verso la pancia, a destra)
        mx, my = (top[0] + bot[0]) / 2, (top[1] + bot[1]) / 2
        dx, dy = bot[0] - top[0], bot[1] - top[1]
        n = math.hypot(dx, dy)
        bend = 34 * c
        ctrl = (mx + dy / n * bend, my - dx / n * bend)
        pts = []
        N = 24
        for i in range(int(N * u) + 1):
            v = i / N
            pts.append(((1 - v) ** 2 * top[0] + 2 * (1 - v) * v * ctrl[0] + v * v * bot[0],
                        (1 - v) ** 2 * top[1] + 2 * (1 - v) * v * ctrl[1] + v * v * bot[1]))

        def draw(d, P_, ss):
            if len(pts) > 1:
                d.line([P_(*p) for p in pts], fill=(0, 0, 0, 150), width=15 * ss, joint="curve")
                d.line([P_(*p) for p in pts], fill=col + (255,), width=9 * ss, joint="curve")
                for p in (pts[0], pts[-1]):
                    d.ellipse([P_(p[0] - 10, p[1] - 10), P_(p[0] + 10, p[1] + 10)], fill=col + (255,))
        xs = [p[0] for p in pts] + [ctrl[0]]; ys = [p[1] for p in pts] + [ctrl[1]]
        k.aa(im, (min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30), draw)
    return fn


def anno():
    return show(chip("1 ANNO E MEZZO FA", WH, 48, fg=k.BLACK), T3, T4, LX, 335)


def tecnica():
    a, b = chip("CARICHI LEGGERI", k.BLACK), chip("TECNICA", OR)

    def fn(im, t):
        if T_CAR - 0.05 <= t < T5:
            if t < T_LAV:   # nello split, a sinistra
                k.put(im, a, LX, 565, k.pop((t - T_CAR + 0.05) / 0.25))
            else:
                k.put(im, a, 540, 360)
        if T_TEC - 0.05 <= t < T5:
            k.put(im, b, 540, 460, k.pop((t - T_TEC + 0.05) / 0.25))
    return [fn]


def fermi():
    """dip_fermo: linea orizzontale tratteggiata all'altezza delle spalle in buca + FERMO; sulla 2a buca (su
    "fermi") fermo immagine di 0,5 s con leggero zoom (shot live=0), cosi' si capisce che e' un fermo."""
    lab = chip("FERMO", OR, 60)
    pauses = [(8.9, 9.5), (11.0, 11.75)]

    def fn(im, t):
        if not (T5 <= t < T6):
            return
        s = FE_SS + (t - T5) if t < T_FRZ else FE_BOT
        z = 1.0 + 0.04 * (t - T_FRZ) / 0.5 if t >= T_FRZ else 1.0
        for p0, p1 in pauses:
            if p0 - 0.05 <= s < p1 + 0.1:
                u = k.ease((s - p0 + 0.05) / 0.2)
                a_ = k.map_pt((90, 475), z, (330, 600))
                b_ = k.map_pt((90 + 640 * u, 475), z, (330, 600))

                def draw(d, P_, ss, a_=a_, b_=b_):
                    x, y = a_
                    while x < b_[0]:
                        d.line([P_(x, y), P_(min(x + 34, b_[0]), y)], fill=WH + (255,), width=8 * ss)
                        x += 52
                k.aa(im, (40, a_[1] - 25, 800, a_[1] + 25), draw)
        if s >= 8.85:
            k.put(im, lab, 820, 470, k.pop((s - 8.85) / 0.25))
    return fn


def elastico():
    """dip_loop: freccia arancio sull'elastico verde che si tende in chiusura (elastico ~ (300, 980))."""
    lab = chip("CHIUSURA", OR, 60)

    def fn(im, t):
        if not (T6 <= t < T7):
            return
        s = LO_SS + (t - T6)
        if s >= 9.9:
            u = k.ease((s - 9.9) / 0.3)
            bob = 8 * math.sin((s - 9.9) * 12)

            def draw(d, P_, ss):
                k.arrow(d, P_, ss, [(150, 1190 + bob), (395, 1035 + bob)], u, color=OR, width=12, head=36)
            k.aa(im, (110, 980, 450, 1240), draw)
        if t >= T_CHIUS - 0.25:
            k.put(im, lab, 560, 360, k.pop((t - T_CHIUS + 0.25) / 0.25))
    return fn


def settimana():
    """Settimana a linee sopra il video: 7 giorni, DIP PESANTE (arancio) / DIP LEGGERO (bianco) / 3° tratteggiato.
    Sul dip (layout A) a meta' schermo; su "raramente un terzo" c'e' Manuel a tutto schermo: la settimana sale in alto
    sopra la testa (layout B, etichette in riga), cosi' resta visibile senza coprire il viso."""
    days = "LMMGVSD"
    A = dict(bw=104, gap=14, y0=880, bh=110, lp=(None, -60), ll=(60, 1), l3=(-60, -60), sc=1.0)
    B = dict(bw=88, gap=12, y0=405, bh=78, sc=0.68)
    lp, ll = chip("DIP PESANTE", OR, 48), chip("DIP LEGGERO", WH, 48, fg=k.BLACK)
    l3 = chip("RARAMENTE UN 3°", k.BLACK, 44)

    def geo(m):
        L_ = lambda p, q: p + (q - p) * m
        bw, gap, y0, bh = (L_(A[x], B[x]) for x in ("bw", "gap", "y0", "bh"))
        x0 = 540 - (7 * bw + 6 * gap) / 2
        cx = lambda i: x0 + i * (bw + gap) + bw / 2
        pA = [(max(cx(0) + 40, 60 + lp.width / 2), A["y0"] - 60), (cx(3) + 60, A["y0"] + A["bh"] + 60),
              (cx(5) - 60, A["y0"] - 60)]
        pB = [(64 + lp.width * B["sc"] / 2, 335), (486, 335), (1012 - l3.width * B["sc"] / 2, 335)]
        lab = pA if m < 0.5 else pB
        return bw, gap, x0, y0, bh, lab, (1.0 if m < 0.5 else B["sc"])

    def fn(im, t):
        if not (T7 <= t < T8a):
            return
        m = k.ease((t - (T_RAR - 0.32)) / 0.3) if t >= T_RAR - 0.32 else 0.0   # sale prima dello stacco su Manuel
        bw, gap, x0, y0, bh, lab, sc = geo(m)
        f = k.font(k.F_BI, int(40 * sc))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for i, dch in enumerate(days):
            u = k.ease((t - T7 - 0.05 * i) / 0.25)
            if u <= 0:
                continue
            x = x0 + i * (bw + gap)
            y = y0 + (1 - u) * 40
            heavy = i == 0 and t >= T7 + 0.35
            light = i == 3 and t >= T_LEG - 0.1
            third = i == 5 and t >= T_RAR + 0.15

            def draw(d, P_, ss, x=x, y=y, heavy=heavy, light=light, third=third, u=u):
                al = int(255 * u)
                fill = OR + (al,) if heavy else (255, 255, 255, al) if light else (0, 0, 0, int(120 * u))
                d.rounded_rectangle([P_(x, y), P_(x + bw, y + bh)], radius=14 * ss, fill=fill)
                if third:   # bordo tratteggiato arancio
                    per = [(x, y), (x + bw, y), (x + bw, y + bh), (x, y + bh), (x, y)]
                    for a, b in zip(per[:-1], per[1:]):
                        L = math.dist(a, b); n = int(L // 22)
                        for j in range(0, n, 2):
                            p = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
                            q = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
                            d.line([P_(*p), P_(*q)], fill=OR + (al,), width=7 * ss)
                else:
                    d.rounded_rectangle([P_(x, y), P_(x + bw, y + bh)], radius=14 * ss,
                                        outline=(255, 255, 255, al), width=5 * ss)
            k.aa(lay, (x - 8, y - 8, x + bw + 8, y + bh + 8), draw)
            dl = ImageDraw.Draw(lay)
            col = (0, 0, 0, int(255 * u)) if light else (255, 255, 255, int(255 * u))
            dl.text((x + bw / 2, y + bh / 2), dch, font=f, fill=col, anchor="mm")
        im.alpha_composite(lay)
        sw = T_RAR - 0.17     # cambio di posto delle etichette (meta' della salita)
        rp = (lambda t0: k.pop((t - max(t0, sw)) / 0.25)) if t >= sw else (lambda t0: k.pop((t - t0) / 0.25))
        if t >= T7 + 0.35:
            k.put(im, lp, *lab[0], sc * rp(T7 + 0.35))
        if t >= T_LEG - 0.1:
            k.put(im, ll, *lab[1], sc * rp(T_LEG - 0.1))
        if t >= T_RAR + 0.1:
            k.put(im, l3, *lab[2], sc * k.pop((t - T_RAR - 0.1) / 0.25))
    return fn


def transfer():
    """Panca -> TRANSFER -> dip: PANCA al centro durante la panca, su "arrivando in gara" scivola a sinistra,
    la freccia TRANSFER si disegna e il chip DIP entra sul dip in gara."""
    cp, cpe = chip("PANCA", k.BLACK, 60), chip("ANCHE PESANTE", OR, 56)
    ct, cd = chip("TRANSFER", OR, 50), chip("DIP", k.BLACK, 60)
    Y = 340

    def fn(im, t):
        if not (T8a <= t < T9):
            return
        if t < T_ARR:
            k.put(im, cp, 540, Y, k.pop((t - T8a) / 0.25))
            if t >= T_PES - 0.05:
                k.put(im, cpe, 540, Y + 100, k.pop((t - T_PES + 0.05) / 0.25))
            return
        u = k.ease((t - T_ARR) / 0.3)
        xp = 540 + (200 - 540) * u
        k.put(im, cp, xp, Y)
        v = (t - T_ARR - 0.2) / 0.35
        if v > 0:
            def draw(d, P_, ss):
                k.arrow(d, P_, ss, [(318, Y), (770, Y)], min(v, 1), color=WH, width=9, head=30)
            k.aa(im, (300, Y - 40, 800, Y + 40), draw)
            if v >= 0.4:
                k.put(im, ct, 535, Y + 78, k.pop((v - 0.4) / 0.6))
        if t >= T_ARR + 0.55:
            k.put(im, cd, 860, Y, k.pop((t - T_ARR - 0.55) / 0.25))
    return fn


def cta():
    a = k.label_img("COMMENTA", k.BLACK, size=62, padx=26)
    b = k.label_img("DIP", OR, size=62, padx=26)
    em = emoji("📩", 60)
    w = a.width + b.width + 16 + 72
    img = Image.new("RGBA", (w, a.height), (0, 0, 0, 0))
    img.alpha_composite(a, (0, 0))
    img.alpha_composite(b, (a.width, 0))
    img.alpha_composite(em, (a.width + b.width + 16, (a.height - 60) // 2))
    def fn(im, t):    # entra con pop, sfuma negli ultimi 0,3 s (nel primo fotogramma del loop non c'e')
        if T_CTA <= t < T_END:
            a = 1 - k.ease((t - (T_END - 0.3)) / 0.3)
            k.put(im, img, 540, 1440, k.pop((t - T_CTA) / 0.25), a)
    return fn


def scala():
    """Finale: 87 -> 95 -> 97,5 in colonna a sinistra (la testa di Nico e' a destra), uno alla volta. Negli ultimi
    0,4 s 87 e 95 sfumano e il 97,5 sale e si ingrandisce fino a diventare il "+97,5 KG" del primo fotogramma:
    il loop riparte senza salto."""
    labs = [chip("87 KG", WH, 56, fg=k.BLACK), chip("95 KG", WH, 56, fg=k.BLACK), chip("97,5 KG", OR, 64)]
    big = k.label_img("+97,5 KG", OR, size=100, padx=32)       # identico a hook_label()
    ts = [T_MAN + 0.05, T_MAN + 0.4, T_MAN + 0.75]
    ys = [420, 560, 710]
    T_MORPH = T_END - 0.4

    def fn(im, t):
        if not (T_MAN <= t < T_END):
            return
        m = k.ease((t - T_MORPH) / (T_END - 1 / k.FPS - T_MORPH)) if t >= T_MORPH else 0.0
        fade = 1 - m
        for i, (lb, t0, y) in enumerate(zip(labs, ts, ys)):
            if i == 2 and m > 0:
                continue
            if t >= t0:
                k.put(im, lb, 230, y, k.pop((t - t0) / 0.25), fade)
            if i < 2 and t >= ts[i + 1] - 0.2 and fade > 0.05:
                v = (t - ts[i + 1] + 0.2) / 0.2

                def draw(d, P_, ss, y=y):
                    k.arrow(d, P_, ss, [(230, y + 40), (230, ys[i + 1] - 40)], min(v, 1), color=WH, width=7, head=20)
                lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
                k.aa(lay, (200, y + 30, 260, ys[i + 1] - 30), draw)
                if fade < 1:
                    lay.putalpha(lay.split()[3].point(lambda q: int(q * fade)))
                im.alpha_composite(lay)
        if m > 0:   # il 97,5 diventa il "+97,5 KG" grande dell'apertura
            s0 = labs[2].width / big.width
            k.put(im, big, 230 + (540 - 230) * m, 710 + (335 - 710) * m, s0 + (1 - s0) * m)
    return fn


def sub_y(t):
    if T3 <= t < T_LAV:                              # split: sul bordo basso della meta' alta (Nico)
        return 840
    if T_RAR <= t < T8a or T9 <= t < T_MAN:          # Manuel a tutto schermo: sotto il mento
        return 1300
    return 1270      # anche nel gancio: stessa altezza della fine, il loop non salta


def build():
    pages = vo.kara_pages(VOICE, TRJ, SPEED)
    for pg in pages:     # la prima pagina di ogni frase parte esattamente con la frase (niente frase vecchia sullo stacco)
        i0 = next(i for i, (w, tt) in enumerate(pg) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= pg[i0][1] - g0 <= 0.4:
                pg[i0] = (pg[i0][0], g0)
    L = [hook_label(), anno(), colonna(), gomiti(), *tecnica(), fermi(), elastico(), settimana(), transfer(), scala(), cta(),
         vo.kara_layer(pages, y=sub_y, size=74, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(0.02, "pop", 0.12), (T3, "whoosh", 0.10), (T_APERTO - 0.15, "disegno", 0.16), (T_INST, "pop", 0.16),
           (T_CAR, "pop", 0.16), (T_TEC, "pop", 0.16), (T_CTA, "pop", 0.18), (T5 + 0.25, "disegno", 0.14),
           (T_CHIUS - 0.25, "pop", 0.16), (T7 + 0.05, "trascina", 0.12), (T_LEG, "pop", 0.14),
           (T_RAR + 0.1, "pop", 0.14), (T_PES, "pop", 0.16), (T_ARR + 0.2, "swoosh", 0.12), (T_ARR + 0.55, "pop", 0.16),
           (T_MAN + 0.05, "punto_1", 0.14), (T_MAN + 0.4, "punto_2", 0.14), (T_MAN + 0.75, "punto_3", 0.16),
           (T_FRZ, "tick", 0.10)]
    print({n: round(x, 2) for n, x in zip(["1", "2", "3", "4", "5", "6", "7", "8a", "8b", "9", "end"], T)})
    print("aperto", round(T_APERTO, 2), "inst", round(T_INST, 2), "car", round(T_CAR, 2), "tec", round(T_TEC, 2),
          "fermi", round(T_FERMI, 2), "chius", round(T_CHIUS, 2), "leg", round(T_LEG, 2), "terzo", round(T_TERZO, 2),
          "pes", round(T_PES, 2), "arr", round(T_ARR, 2), "SG_SS", round(SG_SS, 2), "lav", round(T_LAV, 2), "OB_SS", round(OB_SS, 2), "LO_SS", round(LO_SS, 2),
          "END_SS", round(END_SS, 2))
    out = f"{OUT}/nico_dip.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
