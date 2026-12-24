#!/usr/bin/env python3
"""Reel "97,5 kg di dip a 70 kg" V2 (Nico, 24/12/2026): STESSO parlato e stesso audio del V1 (`nico_dip.py`), montaggio
nuovo. Regole di Manuel per il V2: primo fotogramma diverso dal V1 (split PRIMA | +97,5 KG), un elemento nuovo ogni 4-5 s,
Manuel MAI a schermo intero (solo in piccolo nel riquadro della CTA), CTA "COMMENTA DIP" dal 6° s, scheda da salvare
sul loop, settimana a 3 blocchi sopra il dip in gara, TRANSFER -> SCARICO -> GARA, finale sulle prove con la spunta che
torna allo split d'apertura (loop). Il video della prova a 87 non c'e': 87 e 95 spuntati sulla prova a 95."""
import math, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
import nico_dip as V1
from PIL import Image, ImageDraw

P, VOICE, TOTAL, SPEED = V1.P, V1.VOICE, V1.TOTAL, V1.SPEED
T = V1.T
T1, T2, T3, T4, T5, T6, T7, T8a, T8b, T9, T_END = T
rt = V1.rt
W_ = 0.3
G97, G95, SGR, OLDB, FERMO, LOOP, PANCA = V1.G97, V1.G95, V1.SGR, V1.OLDB, V1.FERMO, V1.LOOP, V1.PANCA
OUT = "/home/user/Video-maker/out/nico_dip"
WH, OR = k.WHITE, k.ORANGE
GREEN, RED = (60, 200, 90), (225, 40, 40)
chip, emoji, show, track = V1.chip, V1.emoji, V1.show, V1.track

T_APERTO, T_INST, T_CAR, T_TEC, T_LAV = V1.T_APERTO, V1.T_INST, V1.T_CAR, V1.T_TEC, V1.T_LAV
FE_BOT, T_CHIUS = V1.FE_BOT, V1.T_CHIUS
# Manuel 24/12: fermo subito (solo la ripetizione col fermo), poi il loop in overloading prima e piu' lungo, e la scheda
# da salvare sopra il loop che continua.
T_FRZ = T5 + 0.8                             # arriva in buca e si blocca
T_LP = T_FRZ + 0.5                           # dopo 0,5 s di fermo parte il loop
FE_SS = FE_BOT - (T_FRZ - T5)
LO_SS = 6.6                                  # loop: buca 7,0 -> chiusura 8,0 prima della scheda, poi la rep dopo sotto
V1.FE_SS, V1.T_FRZ, V1.T6 = FE_SS, T_FRZ, T_LP   # fermi() del V1 legge questi valori
T_LEG, T_RAR = V1.T_LEG, V1.T_RAR
T_PES, T_ARR, T_PB = V1.T_PES, V1.T_ARR, V1.T_PB
T_SCAR = rt(70.39 + W_)                      # "scaricato"
T_GARA = rt(69.51 + W_)                      # "in gara"
T_CTA = 6.0                                  # COMMENTA DIP fisso dal 6° s
T_C95 = T9 + 1.25                            # CTA: dalla prova a 95 alla prova a 97,5

# ------------------------------------------------------------------ inquadrature
OPEN_SGR, OPEN_G97 = 3.0, 14.75              # split d'apertura: maglia viola | gara 97,5
SPL_LX, SPL_RX = 760, 430                    # centri dei due soggetti nel fotogramma 1080x1920
LOOPT = 0.35                                 # ultimi 0,35 s: si torna allo split (identico al primo fotogramma)
T_LS = T_END - LOOPT
SG_Z, SG_C = 1.18, (740, 1060)               # maglia viola a tutto schermo, piu' grande
SG_SS = 4.08 - (T_APERTO - T3)               # buca su "aperto" (come V1)
PIP = (60, 280, 400, 695)                    # riquadro di Manuel nella CTA (x0, y0, x1, y1)


def split_pre(sgr_ss, n):
    """Meta' sinistra = maglia viola (letta qui), destra = la clip dello shot (gara 97,5)."""
    st = {}

    def pre(fr, t):
        if "c" not in st:
            st["c"] = k.Clip(SGR, sgr_ss, n)
        left = st["c"].read()
        im = Image.new("RGB", (k.W, k.H))
        im.paste(left.crop((SPL_LX - 270, 0, SPL_LX + 270, k.H)), (0, 0))
        im.paste(fr.crop((SPL_RX - 270, 0, SPL_RX + 270, k.H)), (540, 0))
        ImageDraw.Draw(im).rectangle([537, 0, 542, k.H], fill=OR)
        return im
    return pre


def shots():
    nA = round(T2 * k.FPS) + 6
    return [
        dict(t0=0, t1=T2, src=G97, ss=OPEN_G97, pre=split_pre(OPEN_SGR, nA)),
        dict(t0=T2, t1=T3, src=G97, ss=14.95, z0=1.25, z1=1.32, c=(420, 860)),
        dict(t0=T3, t1=T_LAV, src=SGR, ss=SG_SS, z0=SG_Z, z1=SG_Z, c=SG_C),
        dict(t0=T_LAV, t1=T5, src=OLDB, ss=V1.OB_SS),
        dict(t0=T5, t1=T_FRZ, src=FERMO, ss=FE_SS),
        dict(t0=T_FRZ, t1=T_LP, src=FERMO, ss=FE_BOT, live=0, z0=1.0, z1=1.04, c=(330, 600)),
        dict(t0=T_LP, t1=T7, src=LOOP, ss=LO_SS),
        dict(t0=T7, t1=T8a, src=G95, ss=3.6, z0=1.12, z1=1.18, c=(470, 1000)),
        dict(t0=T8a, t1=T_PB, src=PANCA, ss=10.4 - 0.55, z0=1.0, z1=1.03, c=(540, 900)),
        dict(t0=T_PB, t1=T_ARR, src=PANCA, ss=26.3, z0=1.03, z1=1.06, c=(540, 900)),
        dict(t0=T_ARR, t1=T_SCAR, src=G95, ss=4.75, z0=1.3, z1=1.36, c=(420, 950)),
        dict(t0=T_SCAR, t1=T9, src=G97, ss=13.0, z0=1.15, z1=1.2, c=(420, 900)),
        dict(t0=T9, t1=T_C95, src=G95, ss=5.3, z0=1.15, z1=1.15, c=(330, 930)),
        dict(t0=T_C95, t1=T_LS, src=G97, ss=OPEN_G97 - (T_LS - T_C95), z0=1.15, z1=1.15, c=(300, 900)),
        dict(t0=T_LS, t1=T_END, src=G97, ss=OPEN_G97 - LOOPT,
             pre=split_pre(OPEN_SGR - LOOPT, round(LOOPT * k.FPS) + 4)),
    ]


# ------------------------------------------------------------------ grafiche
def apertura():
    """PRIMA | +97,5 KG sopra le due meta'; dal 1° s contatore piccolo 87 -> 95 -> 97,5 sotto il +97,5. Negli ultimi
    0,35 s del reel le stesse scritte rientrano, cosi' il loop riparte identico."""
    pr = chip("PRIMA", WH, 60, fg=k.BLACK)
    kg = k.label_img("+97,5 KG", OR, size=74, padx=26)
    cnt = [chip("87 KG", k.BLACK, 44), chip("95 KG", k.BLACK, 44), chip("97,5 KG ✓", (40, 160, 70), 44)]
    tc = [1.0, 1.55, 2.1]

    def fn(im, t):
        if t < T2:
            k.put(im, pr, 270, 335, 1)
            k.put(im, kg, 810, 335, 1)
            i = max([j for j, x in enumerate(tc) if t >= x] or [-1])
            if i >= 0:
                k.put(im, cnt[i], 810, 440, k.pop((t - tc[i]) / 0.22))
        elif T2 <= t < T3:
            k.put(im, k.label_img("+97,5 KG", OR, size=100, padx=32), 540, 335, k.pop((t - T2) / 0.25))
        elif t >= T_LS:
            u = (t - T_LS) / 0.2
            k.put(im, pr, 270, 335, k.pop(u))
            k.put(im, kg, 810, 335, k.pop(u))
    return fn


def P_(p):
    """Punto del fotogramma della maglia viola -> schermo (zoom fisso)."""
    return k.map_pt(p, SG_Z, SG_C)


def gomiti():
    """Maglia viola a tutto schermo: su "aperto" linea grande spalla-gomito-mano + freccia sul gomito che esce, su
    "instabile" archi grandi che oscillano sulla spalla; colonna che da verde diventa rossa quando si apre."""
    lab0 = chip("1 ANNO E MEZZO FA", WH, 52, fg=k.BLACK)
    lab1 = chip("GOMITI APERTI", OR, 58)
    lab2 = chip("SPALLE INSTABILI", k.BLACK, 58)
    S_, E_, H_ = P_((750, 795)), P_((615, 800)), P_((680, 1005))

    def fn(im, t):
        if not (T3 <= t < T_LAV):
            return
        s = SG_SS + (t - T3)
        k.put(im, lab0, 352, 335, 1 if t > T3 + 0.25 else k.pop((t - T3) / 0.25))
        # colonna
        if t >= T3 + 0.45:
            top, bot, c = V1.spine_at(s)
            top, bot = P_((top[0] + 30, top[1])), P_((bot[0] - 20, bot[1]))
            col = tuple(int(GREEN[i] + (RED[i] - GREEN[i]) * c) for i in range(3))
            u = k.ease((t - T3 - 0.45) / 0.35)
            mx, my = (top[0] + bot[0]) / 2, (top[1] + bot[1]) / 2
            dx, dy = bot[0] - top[0], bot[1] - top[1]
            n = math.hypot(dx, dy)
            ctrl = (mx + dy / n * 40 * c, my - dx / n * 40 * c)
            N = 24
            pts = [((1 - v) ** 2 * top[0] + 2 * (1 - v) * v * ctrl[0] + v * v * bot[0],
                    (1 - v) ** 2 * top[1] + 2 * (1 - v) * v * ctrl[1] + v * v * bot[1])
                   for v in [i / N for i in range(int(N * u) + 1)]]

            def dsp(d, Q, ss):
                if len(pts) > 1:
                    d.line([Q(*p) for p in pts], fill=(0, 0, 0, 150), width=18 * ss, joint="curve")
                    d.line([Q(*p) for p in pts], fill=col + (255,), width=12 * ss, joint="curve")
                    for p in (pts[0], pts[-1]):
                        d.ellipse([Q(p[0] - 13, p[1] - 13), Q(p[0] + 13, p[1] + 13)], fill=col + (255,))
            xs = [p[0] for p in pts] + [ctrl[0]]; ys = [p[1] for p in pts] + [ctrl[1]]
            k.aa(im, (min(xs) - 40, min(ys) - 40, max(xs) + 40, max(ys) + 40), dsp)
        # gomiti
        if T_APERTO - 0.15 <= t and s < 4.75:
            u = k.ease((t - T_APERTO + 0.15) / 0.3)
            a = 1 - k.ease((s - 4.6) / 0.15)

            def draw(d, Q, ss):
                V1.line_seg(d, Q, ss, S_, E_, min(u * 2, 1), width=12)
                if u > 0.5:
                    V1.line_seg(d, Q, ss, E_, H_, (u - 0.5) * 2, width=12)
                if u >= 1:
                    k.arrow(d, Q, ss, [P_((600, 800)), P_((450, 783))], 1, color=OR, width=15, head=42)
                    d.ellipse([Q(E_[0] - 20, E_[1] - 20), Q(E_[0] + 20, E_[1] + 20)], fill=OR + (255,))
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            k.aa(lay, (300, 600, 1000, 1350), draw)
            if a < 1:
                lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(lay)
        if t >= T_APERTO - 0.15:
            k.put(im, lab1, 300, 450, k.pop((t - T_APERTO + 0.15) / 0.25))
        if t >= T_INST - 0.05:
            k.put(im, lab2, 300, 560, k.pop((t - T_INST + 0.05) / 0.25))
            sh = P_(track(V1.SHO, s))
            wob = 20 * math.sin((t - T_INST) * 18)

            def dw(d, Q, ss):
                for r in (75, 112):
                    d.arc([Q(sh[0] - r + wob, sh[1] - r), Q(sh[0] + r + wob, sh[1] + r)], 200, 340,
                          fill=OR + (255,), width=10 * ss)
            k.aa(im, (sh[0] - 150, sh[1] - 150, sh[0] + 150, sh[1] + 50), dw)
        if t >= T_CAR - 0.05:      # "carichi leggeri" ancora sulla maglia viola
            k.put(im, chip("CARICHI LEGGERI", WH, 58, fg=k.BLACK), 300, 670, k.pop((t - T_CAR + 0.05) / 0.25))
    return fn


def tecnica():
    a, b = chip("CARICHI LEGGERI", k.BLACK, 58), chip("TECNICA", OR, 62)

    def fn(im, t):
        if T_LAV <= t < T5:
            k.put(im, a, 540, 360)
            if t >= T_TEC - 0.05:
                k.put(im, b, 540, 465, k.pop((t - T_TEC + 0.05) / 0.25))
    return fn


def salva_card():
    """Sul loop: scheda grande e ferma (~2 s) da salvare, con segnalibro che si riempie: TI PIANTI IN BUCA? -> FERMO IN
    BUCA / NON CHIUDI? -> LOOP IN OVERLOADING."""
    W, H = 960, 470
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, W, H], radius=30, fill=(14, 16, 20, 238), outline=OR + (255,), width=6)
    fq, fa = k.font(k.F_BI, 46), k.font(k.F_BI, 54)
    rows = [("TI PIANTI IN BUCA?", "FERMO IN BUCA"), ("NON CHIUDI?", "LOOP IN OVERLOADING")]
    for i, (q, a) in enumerate(rows):
        y = 150 + i * 165
        d.text((60, y - 38), q, font=fq, fill=(230, 230, 230, 255), anchor="lm")
        d.text((60, y + 28), "→", font=fa, fill=OR + (255,), anchor="lm")
        d.text((130, y + 28), a, font=fa, fill=WH + (255,), anchor="lm")
    # testata SALVALO
    hdr = Image.new("RGBA", (330, 86), OR + (255,))
    ImageDraw.Draw(hdr).text((205, 44), "SALVALO", font=k.font(k.F_BI, 46), fill=WH + (255,), anchor="mm")
    t0, t1 = T6 + 0.05, T7
    tap = t0 + 0.7
    BM = (52, 43)

    def mark(filled, sc):
        def f(dd, Q, ss):
            w, h = 19 * sc, 28 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 13 * sc), (cx - w, cy + h)]
            if filled:
                dd.polygon([Q(*p) for p in pts], fill=WH + (255,))
            dd.line([Q(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(6 * sc) * ss, joint="curve")
        return f

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        dim = Image.new("RGBA", im.size, (0, 0, 0, int(55 * min((t - t0) / 0.2, 1))))
        im.alpha_composite(dim)
        p = k.pop((t - t0) / 0.3)
        k.put(im, card, 540, 760, p)
        h = hdr.copy()
        v = t - tap
        sc = 1 + 0.2 * math.sin(math.pi * v / 0.35) if 0 <= v < 0.35 else 1.0
        k.aa(h, (BM[0] - 44, BM[1] - 42, BM[0] + 44, BM[1] + 42), mark(t >= tap, sc))
        if 0 <= v < 0.45:
            r = 16 + 40 * k.ease_out(v / 0.45)
            al = int(230 * (1 - v / 0.45))

            def fc(dd, Q, ss, r=r, al=al):
                dd.ellipse([Q(BM[0] - r, BM[1] - r), Q(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=4 * ss)
            k.aa(h, (BM[0] - 60, BM[1] - 60, BM[0] + 60, BM[1] + 60), fc)
        k.put(im, h, 540, 760 - H / 2 - 10, p)
    return fn


def settimana():
    """3 blocchi grandi sopra il dip in gara: DIP PESANTE (arancio) / DIP LEGGERO (bianco) / RARAMENTE UN 3° (tratteggiato)."""
    bw, bh, gap, y0 = 300, 235, 18, 290
    x0 = 540 - (3 * bw + 2 * gap) / 2
    f1, f2 = k.font(k.F_BI, 50), k.font(k.F_BI, 64)
    spec = [("DIP", "PESANTE", T7 + 0.2, "heavy"), ("DIP", "LEGGERO", T_LEG - 0.1, "light"),
            ("RARAMENTE", "UN 3°", T_RAR + 0.1, "third")]

    def fn(im, t):
        if not (T7 <= t < T8a):
            return
        for i, (l1, l2, ts, kind) in enumerate(spec):
            if t < ts:
                continue
            x = x0 + i * (bw + gap)
            box = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0))

            def draw(d, Q, ss, kind=kind):
                r = [Q(10, 10), Q(10 + bw, 10 + bh)]
                if kind == "heavy":
                    d.rounded_rectangle(r, radius=22 * ss, fill=OR + (255,))
                elif kind == "light":
                    d.rounded_rectangle(r, radius=22 * ss, fill=WH + (255,))
                else:
                    d.rounded_rectangle(r, radius=22 * ss, fill=(0, 0, 0, 170))
                    per = [(10, 10), (10 + bw, 10), (10 + bw, 10 + bh), (10, 10 + bh), (10, 10)]
                    for a, b in zip(per[:-1], per[1:]):
                        L = math.dist(a, b); n = int(L // 26)
                        for j in range(0, n, 2):
                            pa = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
                            pb = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
                            d.line([Q(*pa), Q(*pb)], fill=OR + (255,), width=8 * ss)
            k.aa(box, (0, 0, bw + 20, bh + 20), draw)
            dd = ImageDraw.Draw(box)
            col = (20, 20, 20, 255) if kind == "light" else (255, 255, 255, 255)
            fa = f1
            while fa.getlength(l1) > bw - 30:
                fa = k.font(k.F_BI, fa.size - 2)
            dd.text((10 + bw / 2, 10 + bh * 0.34), l1, font=fa, fill=col, anchor="mm")
            fb = f2
            while fb.getlength(l2) > bw - 30:
                fb = k.font(k.F_BI, fb.size - 2)
            dd.text((10 + bw / 2, 10 + bh * 0.68), l2, font=fb, fill=col, anchor="mm")
            k.put(im, box, x + bw / 2, y0 + bh / 2, k.pop((t - ts) / 0.25))
    return fn


def panca_scarico():
    """Panca a tutto schermo (PANCA / ANCHE PESANTE), poi freccia TRANSFER verso il dip in gara, poi la linea
    SCARICO -> GARA (arancio) sul dip a 97,5."""
    cp, cpe = chip("PANCA", k.BLACK, 66), chip("ANCHE PESANTE", OR, 58)
    ct, cd = chip("TRANSFER", OR, 54), chip("DIP", k.BLACK, 66)
    cs, cg = chip("SCARICO", WH, 62, fg=k.BLACK), chip("GARA", OR, 66)
    Y = 340

    def fn(im, t):
        if not (T8a <= t < T9):
            return
        if t < T_ARR:
            k.put(im, cp, 540, Y, k.pop((t - T8a) / 0.25))
            if t >= T_PES - 0.05:
                k.put(im, cpe, 540, Y + 105, k.pop((t - T_PES + 0.05) / 0.25))
            return
        if t < T_SCAR:
            u = k.ease((t - T_ARR) / 0.25)
            k.put(im, cp, 540 + (200 - 540) * u, Y)
            v = (t - T_ARR - 0.12) / 0.3
            if v > 0:
                def draw(d, Q, ss):
                    k.arrow(d, Q, ss, [(330, Y), (760, Y)], min(v, 1), color=WH, width=11, head=34)
                k.aa(im, (310, Y - 45, 790, Y + 45), draw)
                if v >= 0.4:
                    k.put(im, ct, 545, Y + 82, k.pop((v - 0.4) / 0.6))
            if t >= T_ARR + 0.4:
                k.put(im, cd, 875, Y, k.pop((t - T_ARR - 0.4) / 0.22))
            return
        k.put(im, cs, 270, Y, k.pop((t - T_SCAR) / 0.25))
        v = (t - T_SCAR - 0.15) / 0.3
        if v > 0:
            def draw2(d, Q, ss):
                k.arrow(d, Q, ss, [(430, Y), (640, Y)], min(v, 1), color=WH, width=11, head=34)
            k.aa(im, (410, Y - 45, 670, Y + 45), draw2)
        if t >= T_SCAR + 0.35:
            k.put(im, cg, 800, Y, k.pop((t - T_SCAR - 0.35) / 0.22))
    return fn


_pip_cache = {}


def cam_src(t):
    for tr, path, a, b, _ in VOICE:
        q = vo.spd(path, a, SPEED)
        if tr <= t < tr + (b - a) / q:
            return a + (t - tr) * q
    tr, path, a, b, _ = min(VOICE, key=lambda v: abs(v[0] - t))
    return b


def pip_frame(s):
    key = round(s, 3)
    if key not in _pip_cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s:.3f}", "-i", P, "-frames:v", "1", "-vf",
                              "scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        fr = Image.frombytes("RGB", (1080, 1920), raw)
        x0, y0, x1, y1 = PIP
        w, h = x1 - x0, y1 - y0
        cw = 900
        ch = cw * h / w
        crop = fr.crop((540 - cw / 2, 860 - ch / 2, 540 + cw / 2, 860 + ch / 2)).resize((w, h), Image.LANCZOS)
        _pip_cache[key] = crop
    return _pip_cache[key]


def cta_finale():
    """CTA: Manuel piccolo nel riquadro in alto a sinistra (labiale), sotto le prove con la spunta verde: 87 e 95 sulla
    prova a 95, 97,5 sulla prova a 97,5; poi si torna allo split d'apertura."""
    labs = [chip("87 KG ✓", (40, 160, 70), 54), chip("95 KG ✓", (40, 160, 70), 54), chip("97,5 KG ✓", (40, 160, 70), 64)]
    ts = [T9 + 0.15, T9 + 0.65, T_C95 + 0.1]
    ys = [800, 905, 1020]
    x0, y0, x1, y1 = PIP

    def fn(im, t):
        if not (T9 <= t < T_LS):
            return
        a = min((t - T9) / 0.2, 1)
        fr = pip_frame(cam_src(t))
        mask = Image.new("L", fr.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], radius=26, fill=int(255 * a))
        im.paste(fr, (x0, y0), mask)
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))

        def border(d, Q, ss):
            d.rounded_rectangle([Q(x0, y0), Q(x1, y1)], radius=26 * ss, outline=OR + (int(255 * a),), width=6 * ss)
        k.aa(lay, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), border)
        im.alpha_composite(lay)
        for lb, t0, y in zip(labs, ts, ys):
            if t >= t0:
                k.put(im, lb, 230, y, k.pop((t - t0) / 0.22))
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

    def fn(im, t):
        if T_CTA <= t < T_END:
            al = 1 - k.ease((t - (T_LS - 0.1)) / 0.3)
            if al > 0:
                k.put(im, img, 540, 1440, k.pop((t - T_CTA) / 0.25), al)
    return fn


def build():
    pages = vo.kara_pages(VOICE, V1.TRJ, SPEED)
    for pg in pages:
        i0 = next(i for i, (w, tt) in enumerate(pg) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= pg[i0][1] - g0 <= 0.4:
                pg[i0] = (pg[i0][0], g0)
    L = [apertura(), gomiti(), tecnica(), V1.fermi(), salva_card(), settimana(), panca_scarico(), cta_finale(),
         cta(), vo.kara_layer(pages, y=1270, size=74, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(1.0, "tick", 0.06), (1.55, "tick", 0.06), (2.1, "pop", 0.12), (T2, "whoosh", 0.08), (T3, "whoosh", 0.08),
           (T_APERTO - 0.15, "disegno", 0.16), (T_INST, "pop", 0.16), (T_CTA, "pop", 0.16), (T_TEC, "pop", 0.16),
           (T5 + 0.25, "disegno", 0.14), (T_FRZ, "tick", 0.10), (T_LP, "swoosh", 0.08), (T6 + 0.05, "comparsa", 0.12),
           (T6 + 0.75, "pop", 0.18), (T7 + 0.2, "punto_1", 0.14), (T_LEG - 0.1, "punto_2", 0.14),
           (T_RAR + 0.1, "punto_3", 0.14), (T8a, "swoosh", 0.08), (T_PES, "pop", 0.14), (T_ARR + 0.12, "swoosh", 0.12),
           (T_ARR + 0.4, "pop", 0.14), (T_SCAR, "pop", 0.14), (T_SCAR + 0.35, "pop", 0.16),
           (T9 + 0.15, "punto_1", 0.12), (T9 + 0.65, "punto_2", 0.12), (T_C95 + 0.1, "punto_3", 0.16)]
    print({n: round(x, 2) for n, x in zip(["1", "2", "3", "4", "5", "6", "7", "8a", "8b", "9", "end"], T)},
          "scar", round(T_SCAR, 2), "c95", round(T_C95, 2), "ls", round(T_LS, 2))
    out = f"{OUT}/nico_dip_v2.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet_v2.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
