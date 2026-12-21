#!/usr/bin/env python3
"""Reel "Il percorso di Francesco" V2 (21/12/2026, brief projects/brief_editor_francesco.md, sez. "Insight V1 e V2").
Rimontaggio dopo il trial V1 (salti 47,8%, meta' persi entro 3 s): ~11-12 s, stesso parlato IMG_0110, ordine nuovo:
 1 "Ci siamo presi 4 mesi per costruire delle basi solide." f5 STRETTO su Francesco (tirata dal basso fino al mento
   sopra la sbarra), titolo fermo "4 MESI / DI BASI" dal primo fotogramma, sottotitoli dal primo fotogramma;
 2 "Non partiamo subito a mille." trazione con l'elastico (f4), stretta;
 3 "Non deve essere un fuoco di paglia." fiamma GRANDE al centro che si spegne, poi mattoncini grandi;
 4 "Il mio compito adesso e' preservare questa passione." Manuel a tutto schermo stretto sul viso (occhi), tagli netti;
 5 "I carichi arriveranno, ne vedremo delle belle." f5 fino alla chiusura sopra la sbarra -> ponte -> loop sulla frase 1.
Niente Manuel nei primi 5 s. CTA "COMMENTA BASI" e "SALVALO SE STAI INIZIANDO" piu' grandi. File in `src_francesco/`
(vedi francesco.py). Il V1 resta francesco.py / out/francesco/francesco.mp4."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

S = "/home/user/Video-maker/src_francesco"
P = f"{S}/IMG_0110.MOV"
F1, F2, F3, F4, F5 = (f"{S}/f{i}.mp4" for i in range(1, 6))
OUT = "/home/user/Video-maker/out/francesco_v2"
TRJ = {P: "/home/user/Video-maker/out/francesco/tr_0110.json"}
WH = (255, 255, 255)
SPEED = 1.10

PIECES = [
    (P, 85.25, 88.02, "Ci siamo presi 4 mesi | per costruire / delle *basi solide.*", "fix_b"),
    (P, 40.72, 42.55, "Non partiamo / subito a mille.", "fix_a", "fix_b"),
    (P, 60.85, 62.62, "Non deve essere / un fuoco di paglia.", "fix_b"),
    (P, 101.55, 104.10, "Il mio compito adesso / è preservare | questa *passione.*", "fix_b"),
    (P, 115.05, 116.30, "I carichi arriveranno, | ne vedremo delle belle.", "fix_a", "fix_b", "nosplit"),  # code con respiro tolte
    (P, 116.58, 117.84, None, "fix_a", "fix_b", "nosplit"),
]
VOICE, T_VEND = vo.layout(PIECES, sp=SPEED, min_gap=0.12)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [T_VEND]
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)

HOLD = 0.05
BR = 0.35                    # ponte: Francesco appeso subito prima della tirata del gancio (loop)
T_BR = T_VEND + HOLD
TOTAL = T_BR + BR
T_CTA = T[3]                 # CTA in basso dalla frase 4 (~6 s)
T_SAVE = T[4]                # SALVALO sulla frase finale
XF = 0.22                    # dissolvenza solo tra i video di Francesco (mai sul volto)

HOOK_SS = 23.55              # f5: parte appeso e tira, mento sopra la sbarra a ~24,5
END_TOP = 34.45              # f5: ripetizione migliore, chiusura sopra la sbarra a ~34,4
ZF = 1.5                     # stretto su Francesco
CF = (580, 720)              # testa in alto ~300 (sopra la sbarra), sbarra ~390, appeso testa ~780
ZC = 1.3                     # Manuel: viso stretto (mento ~1290, sottotitoli e CTA sotto)
CC = (540, 936)                # occhi a ~700, bocca ~900: sottotitoli e CTA sotto il mento


def blank_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), (14, 16, 20))


def shots():
    out = []
    for i, g in enumerate(G):
        sh = vo.cam_shots(g, T[i + 1] if i + 1 < len(G) else TOTAL + 0.1, sp=SPEED, z0=1, z1=1, c=(540, 960))
        for s_ in sh:
            s_["pre"] = lambda fr, t: fr if T[3] <= t < T[4] else blank_pre(fr, t)
            s_["nosw"] = True
        out += sh
    return out


class Feed:
    def __init__(self):
        self.cur = None

    def frame(self, key, src, ss, t0, t1):
        if self.cur is None or self.cur[0] != key:
            if self.cur:
                self.cur[1].close()
            self.cur = (key, k.Clip(src, ss, round((t1 - t0) * k.FPS) + 4))
        return self.cur[1].read()


FEED = Feed()
END_SS = END_TOP - (T_BR - T[4])
# (chiave, t0, t1, file, ss, zoom0, zoom1, centro)
TOPS = [
    ("hook", 0.0, T[1], F5, HOOK_SS, ZF, ZF, CF),
    ("f4", T[1], T[2], F4, 27.55, 1.35, 1.40, (560, 700)),
    ("fire", T[2], T[3], F1, 7.6, 1.0, 1.04, (540, 900)),
    ("cam", T[3], T[4], None, None, ZC, ZC + 0.04, CC),
    ("end", T[4], T_BR, F5, END_SS, ZF, ZF, CF),
    ("ponte", T_BR, TOTAL + 0.1, F5, HOOK_SS - BR, ZF, ZF, CF),
]
XF_KEYS = {"f4", "fire"}     # dissolvenza solo entrando in questi; volto e loop con taglio netto


class Base:
    def __init__(self):
        self.last = None
        self.key = None
        self.frozen = None


BASE = Base()


def video_layer(im, t):
    for key, t0, t1, src, ss, z0, z1, c in TOPS:
        if t0 <= t < t1:
            u = (t - t0) / max(t1 - t0, 1e-3)
            if key == "cam":
                fr = k.zoom(im.convert("RGB"), z0 + (z1 - z0) * k.ease(u), c)
                im.paste(fr, (0, 0))
            else:
                fr = FEED.frame(key, src, ss, t0, t1)
                fr = k.zoom(fr, z0 + (z1 - z0) * u, c)
                if key == "fire":                      # sfondo scurito e morbido: la fiamma e i mattoncini in primo piano
                    fr = ImageEnhance.Brightness(fr.filter(ImageFilter.GaussianBlur(10))).enhance(0.38)
                im.paste(fr, (0, 0))
            if BASE.key != key:
                BASE.frozen = BASE.last if key in XF_KEYS else None
                BASE.key = key
            if BASE.frozen is not None and t - t0 < XF:
                a = k.ease((t - t0) / XF)
                im.alpha_composite(Image.blend(BASE.frozen, im, a), (0, 0))
            BASE.last = im.copy()
            return key, t - t0
    return None, 0


# ------------------------------------------------------------------ grafiche
def flame(im, u, cx, cy, s=1.0):
    """Fiamma a goccia, linee arancio con velo caldo: divampa (u 0-0.3), trema, si spegne (0.5-0.85), sale il fumo."""
    if u <= 0 or u >= 1.2:
        return
    grow = k.ease_out(min(u / 0.3, 1))
    die = k.ease(min(max((u - 0.5) / 0.35, 0), 1))
    h = 330 * s * grow * (1 - die)
    w = 95 * s * grow * (1 - 0.5 * die)
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))

    def outline(hh, ww, wob, base):
        left, right = [], []
        for i in range(31):
            f = -0.22 + 1.22 * i / 30
            hw = ww * (1 - max(f, 0)) ** 0.85 * min(1, (f + 0.22) / 0.32) ** 0.55
            y = base - hh * f
            off = wob * max(f, 0) ** 2
            left.append((cx - hw + off, y))
            right.append((cx + hw + off, y))
        return left + right[::-1]

    def fn(d, P_, ss):
        if h > 6:
            wob = math.sin(u * 38) * 14 * s * (1 - die)
            outer = outline(h, w, wob, cy)
            inner = outline(h * 0.55, w * 0.5, wob * 0.6, cy + 6 * s)
            d.polygon([P_(*p) for p in outer], fill=k.ORANGE + (80,))
            d.line([P_(*p) for p in outer + [outer[0]]], fill=k.ORANGE + (255,), width=int(7 * s) * ss, joint="curve")
            d.polygon([P_(*p) for p in inner], fill=(255, 200, 120, 100))
            d.line([P_(*p) for p in inner + [inner[0]]], fill=(255, 214, 150, 255), width=int(5 * s) * ss,
                   joint="curve")
        if u > 0.55:                                      # fumo: volute grigie che salgono e svaniscono
            v = min((u - 0.55) / 0.65, 1)
            for j in range(3):
                yy = cy - 60 * s - v * 260 * s - j * 60 * s
                xx = cx + math.sin(v * 5 + j * 2) * 26 * s
                r = (14 + j * 5) * s * 0.55 * (0.6 + v)
                al = int(210 * (1 - v) * (1 - j * 0.25))
                d.arc([P_(xx - r, yy - r), P_(xx + r, yy + r)], start=200, end=520, fill=(230, 230, 230, al),
                      width=int(5 * s) * ss)
    k.aa(lay, (cx - 175 * s, cy - 640 * s, cx + 175 * s, cy + 80 * s), fn)
    im.alpha_composite(lay)


def bricks(im, t, cx=540, ybot=1250, bw=250, bh=100, gap=14):
    """Mattoncini GRANDI bianchi a linee che si posano uno alla volta (3 + 2 sfalsati), base arancio con BASI."""
    x0 = cx - (3 * bw + 2 * gap) / 2
    rows = [[x0 + i * (bw + gap) for i in range(3)], [x0 + bw / 2 + gap / 2 + i * (bw + gap) for i in range(2)]]
    order = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)]
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    vb = k.ease_out(min(t / 0.2, 1))                    # base arancio che si apre per prima

    def fb(d, P_, ss):
        xa, xb = cx - (3 * bw + 2 * gap) / 2 - 20, cx + (3 * bw + 2 * gap) / 2 + 20
        mid = (xa + xb) / 2
        half = (xb - xa) / 2 * vb
        d.rounded_rectangle([P_(mid - half, ybot + 12), P_(mid + half, ybot + 40)], radius=8 * ss,
                            fill=k.ORANGE + (255,))
    if vb > 0:
        k.aa(lay, (cx - 450, ybot, cx + 450, ybot + 50), fb)
    for n, (r, i) in enumerate(order):
        v = (t - 0.05 - n * 0.07) / 0.18
        if v <= 0:
            continue
        drop = (1 - k.ease_out(min(v, 1))) * 110
        xb = rows[r][i]
        yb = ybot - r * (bh + gap) - drop
        al = int(255 * min(v * 1.6, 1))

        def fn(d, P_, ss, xb=xb, yb=yb, al=al):
            d.rounded_rectangle([P_(xb, yb - bh), P_(xb + bw, yb)], radius=10 * ss,
                                fill=(255, 255, 255, int(al * 0.25)), outline=WH + (al,), width=8 * ss)
        k.aa(lay, (xb - 12, yb - bh - 12, xb + bw + 12, yb + 12), fn)
    im.alpha_composite(lay)


def title_imgs():
    return k.label_img("4 MESI", k.BLACK, size=84, padx=30), k.label_img("DI BASI", k.ORANGE, size=84, padx=30)


def save_title():
    """Riquadro arancio GRANDE con segnalibro che entra vuoto, tap e si riempie: "SALVALO SE / STAI INIZIANDO"."""
    f = k.font(k.F_BI, 52)
    bw_ = int(f.getlength("STAI INIZIANDO") + 170)
    box = Image.new("RGBA", (bw_, 160), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(("SALVALO SE", "STAI INIZIANDO")):
        d.text((bw_ / 2 + 48, 50 + i * 60), ln, font=f, fill=WH + (255,), anchor="mm")
    taps = [T_SAVE + 0.45]
    BM = (64, 80)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 30 * sc, 45 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 21 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(8 * sc) * ss, joint="curve")
        return fn

    def fn(im, t):
        if not (T_SAVE <= t < T_BR):
            return
        lay = box.copy()
        filled = t >= taps[0]
        sc = 1.0
        v = t - taps[0]
        if 0 <= v < 0.35:
            sc = 1 + 0.18 * math.sin(math.pi * v / 0.35)
        k.aa(lay, (BM[0] - 62, BM[1] - 75, BM[0] + 62, BM[1] + 75), mark(filled, sc))
        if 0 <= v < 0.45:
            r = 22 + 60 * k.ease_out(v / 0.45)
            al = int(230 * (1 - v / 0.45))

            def fc(d2, P_, ss, r=r, al=al):
                d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=5 * ss)
            k.aa(lay, (BM[0] - 84, BM[1] - 80, BM[0] + 84, BM[1] + 80), fc)
        k.put(im, lay, 540, SAVE_Y, k.pop((t - T_SAVE) / 0.28))
    return fn, taps


SAVE_Y = 1130
TB_FRAC = 0.62               # fiamma nella prima meta' della frase 3, mattoncini nella seconda
CTA_Y = 1530


def cta_img():
    f1, f2 = k.font(k.F_BI, 58), k.font(k.F_BI, 42)
    l2, l3 = "TI MANDO IL PROGRAMMA", "PER INIZIARE"
    w = int(max(f1.getlength("COMMENTA BASI"), f2.getlength(l2)) + 70)
    im = Image.new("RGBA", (w, 196), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 46), "COMMENTA BASI", font=f1, fill=k.ORANGE + (255,), anchor="mm")
    d.text((w / 2, 112), l2, font=f2, fill=WH + (255,), anchor="mm")
    d.text((w / 2, 162), l3, font=f2, fill=WH + (255,), anchor="mm")
    return im


def main_layer():
    t1, t2 = title_imgs()
    cta = cta_img()

    def fn(im, t):
        key, u = video_layer(im, t)
        if key in ("hook", "ponte"):                       # fermi dal primo fotogramma, sui fianchi (mai sulla testa)
            k.put(im, t1, 540, 1105, 1)
            k.put(im, t2, 540, 1222, 1)
        if key == "fire":
            dur = T[3] - T[2]
            tb = TB_FRAC * dur                             # la fiamma si spegne, poi i mattoncini
            flame(im, u / (tb + 0.1) * 0.95, 540, 1250, s=2.1)
            if u >= tb:
                bricks(im, u - tb)
        if T_CTA <= t < T_BR:
            k.put(im, cta, 540, CTA_Y, k.pop((t - T_CTA) / 0.3))
    return fn


def sub_y(t):
    if t < T[1] or t >= T_BR:
        return 1440                    # gancio: sotto il titolo
    if T[2] <= t < T[3]:
        return 1440                    # fiamma/mattoncini fino a ~1290
    if t >= T_CTA:
        return 1330 if t < T_SAVE else 1300   # la CTA sta sotto (y 1432-1628)
    return 1450


def layers():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPEED)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    st, taps = save_title()
    return [main_layer(), st, vo.kara_layer(pages, y=sub_y, size=72, end=T_BR, maxw=980, first_from=0.0)], taps


def build():
    L, taps = layers()
    sw = 0.05
    dur3 = T[3] - T[2]
    tb = T[2] + dur3 * TB_FRAC
    sfx = [(T[1] - 0.05, "swoosh", sw), (T[2] - 0.05, "swoosh", sw), (T[2] + 0.05, "comparsa", 0.05)]
    sfx += [(tb + 0.05 + n * 0.07 + 0.14, "pop", 0.045) for n in range(5)]
    sfx += [(T_CTA + 0.05, "pop", 0.08), (T_SAVE, "pop", 0.07), (taps[0], "pop", 0.05)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "TOTAL", round(TOTAL, 2))
    out = f"{OUT}/francesco_v2.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=48, cols=12)


def still(ts):
    L, taps = layers()
    sh = shots()
    global FEED
    for t in ts:
        FEED = Feed()
        BASE.__init__()
        s = next((x for x in sh if x["t0"] <= t < x["t1"]), sh[-1])
        c = k.Clip(s["src"], s["ss"] + (t - s["t0"]) * s["sp"], 1)
        fr = s["pre"](c.read(), t)
        c.close()
        im = fr.convert("RGBA")
        for key, t0, t1, src, ss, z0, z1, cc in TOPS:
            if t0 <= t < t1 and src:
                FEED.cur = (key, k.Clip(src, ss + (t - t0), 2))
                BASE.key = key
        for fn in L:
            fn(im, t)
        d = ImageDraw.Draw(im)
        for y in (250, 285, 1580, 1635):
            d.line([(0, y), (1080, y)], fill=(0, 255, 255, 160), width=2)
        for x in (60, 1020):
            d.line([(x, 0), (x, 1920)], fill=(0, 255, 255, 160), width=2)
        d.rectangle([930, 1000, 1080, 1700], outline=(255, 0, 255, 200), width=3)
        im.convert("RGB").save(f"{OUT}/still_{t:05.2f}.jpg", quality=88)


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:2] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), vo.spd(v[1], v[2], SPEED), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)}, "end_ss", round(END_SS, 2))
    elif sys.argv[1:2] == ["still"]:
        still([float(x) for x in sys.argv[2:]])
    else:
        build()
