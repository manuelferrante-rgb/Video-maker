#!/usr/bin/env python3
"""Reel "Il percorso di Francesco" (21/12/2026, brief projects/brief_editor_francesco.md): caso studio NATURALE, ~19 s.
Drive "Il percorso di Francesco" (1qf5DrSWGq-vAC53_BitJcAOELDluPncX), file in `src_francesco/`:
  IMG_0110.MOV parlato (id 1jBb_zHwPKyfEQ4S1kk_sTn5210UPZCrX, 4K SDR, ripreso a mano dal basso: faccia nella meta' alta);
  f1 = -1357492505099155148.mp4 (1fBbpuQXvWuMpJiuCftPVzst3F3xjs0kQ) appeso / scapolari;
  f2 = -2364593682160567750.mp4 (1jrOXvyfZxT2nWS_CaXqbABuw0d7ypmnS) trazioni con elastico;
  f3 = -4433214088707353625.mp4 (1vJwtcxIYO1Ix8kEqg12K64U0OUgpEhaK) dip alle parallele basse;
  f4 = 3534141274573306096.mp4 (1z320yPSlLKPxaguidT-bw_tgY4v-NRe_) trazioni con elastico (altra serie);
  f5 = -8590332085686308540.mp4 (1oNBd1FMLpJKR_ygv8UaAiD5VUn8BCpKz) trazioni a corpo libero.
Tono naturale: dissolvenze 0,25 s tra i video, due animazioni lente (fiamma che si spegne + mattoncini; barra dei 4 mesi),
testi fermi. Voce 1,1x (1,15-1,25 sulle frasi lente), pause tolte sopra 0,2 s, -14 LUFS, sottotitoli dal primo fotogramma.
Nessuna clip arriva alla parte finale in cui Francesco va verso il telefono (f1 > 16, f2 > 33, f3 > 35, f4 > 39, f5 > 44)."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFilter

S = "/home/user/Video-maker/src_francesco"
P = f"{S}/IMG_0110.MOV"
F1, F2, F3, F4, F5 = (f"{S}/f{i}.mp4" for i in range(1, 6))
OUT = "/home/user/Video-maker/out/francesco"
TRJ = {P: f"{OUT}/tr_0110.json"}
WH = (255, 255, 255)
DARKC = (14, 16, 20)
SPEED = 1.10

PIECES = [
    (P, 0.90, 4.40, "Quando Francesco / è arrivato da me | ha detto che vuole diventare / un atleta di calisthenics."),
    (P, 16.55, 19.35, "Ho subito notato / che era molto portato.", 1.25),
    (P, 40.72, 42.55, "Non partiamo / subito a mille.", "fix_a", "fix_b", 1.2),
    (P, 60.85, 65.55, "Non deve essere / un fuoco di paglia, | ma l'importante adesso / è costruire | delle fondamenta.", 1.2),
    (P, 85.25, 88.30, "Ci siamo presi 4 mesi | per costruire / delle basi solide.", 1.2),
    (P, 101.55, 104.25, "Il mio compito adesso / è preservare | questa *passione.*", 1.15),
    (P, 115.05, 118.55, "I carichi arriveranno, | ne vedremo delle belle.", "fix_a", "nosplit", 1.2),
]
VOICE, T_VEND = vo.layout(PIECES, sp=SPEED, min_gap=0.20)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [T_VEND]
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)

# ------------------------------------------------------------------ tempi chiave
T_FUOCO = rt(61.75)          # "fuoco di paglia": la fiamma divampa e si spegne
T_FOND = rt(64.25)           # "fondamenta": i mattoncini si posano
T_BASI = rt(87.35)           # "basi solide"
HOLD = 0.12
BR = 0.40                    # ponte: Francesco appeso subito prima della tirata del gancio (loop)
T_BR = T_VEND + HOLD
TOTAL = T_BR + BR
T_CTA = T[4]                 # CTA in basso dalla frase 5
T_SAVE = T[6]                # SALVALO dalla frase finale
XF = 0.25                    # dissolvenza tra un video e l'altro

HOOK_SS = 23.55              # f5: tirata che arriva col mento sopra la sbarra a ~24,5
END_TOP = 34.45              # f5: ripetizione migliore, chiusura sopra la sbarra a ~34,4
SPLIT = lambda t: T[1] <= t < T[3]
MT = 200                     # parlato: ricci da y ~160, occhi ~520, bocca ~680 -> nella meta' bassa occhi ~1280, bocca ~1440


def split_pre(fr, t):
    im = Image.new("RGB", (k.W, k.H), DARKC)
    im.paste(fr.crop((0, MT, 1080, MT + 960)), (0, 960))
    return im


def blank_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), DARKC)


def shots():
    out = []
    for i, g in enumerate(G):
        sh = vo.cam_shots(g, T[i + 1] if i + 1 < len(G) else TOTAL + 0.1, sp=SPEED, z0=1, z1=1, c=(540, 960))
        for s_ in sh:
            s_["pre"] = lambda fr, t: split_pre(fr, t) if SPLIT(t) else (fr if T[5] <= t < T[6] else blank_pre(fr, t))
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
END_SS = END_TOP - (T_BR - T[6])
# (chiave, t0, t1, file, ss, zoom0, zoom1, centro, y del ritaglio nello split | "cam" = Manuel a tutto schermo)
TOPS = [
    ("hook", 0.0, T[1], F5, HOOK_SS, 1.0, 1.0, (540, 960), None),
    ("f1", T[1], T[2], F1, 7.6, 1.0, 1.0, (540, 960), 150),
    ("f2", T[2], T[3], F2, 18.9, 1.0, 1.0, (540, 960), 40),
    ("f4", T[3], T[4], F4, 21.2, 1.0, 1.0, (540, 960), None),
    ("f3", T[4], T[5], F3, 9.6, 1.0, 1.0, (540, 960), None),
    ("cam", T[5], T[6], None, None, 1.0, 1.08, (540, 620), None),
    ("end", T[6], T_BR, F5, END_SS, 1.0, 1.0, (540, 960), None),
    ("ponte", T_BR, TOTAL + 0.1, F5, HOOK_SS - BR, 1.0, 1.0, (540, 960), None),
]
NOXF = {"ponte", "hook"}     # il ponte entra con taglio netto (loop esatto sul primo fotogramma)


class Base:
    """Dissolvenza: all'inizio di ogni pezzo il fotogramma composto (video + camera) parte dall'ultimo del pezzo prima."""
    def __init__(self):
        self.last = None
        self.key = None
        self.frozen = None


BASE = Base()


def video_layer(im, t):
    for key, t0, t1, src, ss, z0, z1, c, yoff in TOPS:
        if t0 <= t < t1:
            u = (t - t0) / max(t1 - t0, 1e-3)
            if key == "cam":                                   # Manuel a tutto schermo, zoom lento verso di lui
                fr = k.zoom(im.convert("RGB"), z0 + (z1 - z0) * k.ease(u), c)
                im.paste(fr, (0, 0))
            else:
                fr = FEED.frame(key, src, ss, t0, t1)
                fr = k.zoom(fr, z0 + (z1 - z0) * u, c)
                if yoff is None:
                    im.paste(fr, (0, 0))
                else:
                    im.paste(fr.crop((0, yoff, 1080, yoff + 960)), (0, 0))
            if BASE.key != key:
                BASE.frozen = BASE.last if key not in NOXF else None
                BASE.key = key
            if BASE.frozen is not None and t - t0 < XF:
                a = k.ease((t - t0) / XF)
                im.alpha_composite(Image.blend(BASE.frozen, im, a), (0, 0))
            BASE.last = im.copy()
            return key, t - t0
    return None, 0


# ------------------------------------------------------------------ grafiche
def name_tags():
    f1, f2 = k.label_img("FRANCESCO", k.BLACK, size=60, padx=24), k.label_img("4 MESI", k.ORANGE, size=60, padx=24)
    return f1, f2


def flame(im, u, cx, cy, s=1.0):
    """Fiamma a goccia, linee arancio con velo caldo dentro: divampa (u 0-0.35), trema, si spegne (0.55-0.9) e sale
    il fumo."""
    if u <= 0 or u >= 1.25:
        return
    grow = k.ease_out(min(u / 0.35, 1))
    die = k.ease(min(max((u - 0.55) / 0.35, 0), 1))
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
            d.polygon([P_(*p) for p in outer], fill=k.ORANGE + (70,))
            d.line([P_(*p) for p in outer + [outer[0]]], fill=k.ORANGE + (255,), width=int(8 * s) * ss, joint="curve")
            d.polygon([P_(*p) for p in inner], fill=(255, 200, 120, 90))
            d.line([P_(*p) for p in inner + [inner[0]]], fill=(255, 214, 150, 255), width=int(6 * s) * ss,
                   joint="curve")
        if u > 0.6:                                           # fumo: volute grigie che salgono e svaniscono
            v = min((u - 0.6) / 0.65, 1)
            for j in range(3):
                yy = cy - 60 * s - v * 260 * s - j * 60 * s
                xx = cx + math.sin(v * 5 + j * 2) * 26 * s
                r = (18 + j * 7) * s * (0.6 + v)
                al = int(210 * (1 - v) * (1 - j * 0.25))
                d.arc([P_(xx - r, yy - r), P_(xx + r, yy + r)], start=200, end=520, fill=(230, 230, 230, al),
                      width=int(6 * s) * ss)
    k.aa(lay, (cx - 170 * s, cy - 620 * s, cx + 170 * s, cy + 70 * s), fn)
    im.alpha_composite(lay)


def bricks(im, t, x0=300, x1=780, ybot=1570):
    """Mattoncini bianchi a linee che si posano uno alla volta sotto i piedi (2 file sfalsate)."""
    bw, bh, gap = 152, 62, 10
    rows = [[x0 + i * (bw + gap) for i in range(3)], [x0 + bw / 2 + gap / 2 + i * (bw + gap) for i in range(2)]]
    order = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)]
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    for n, (r, i) in enumerate(order):
        v = (t - n * 0.22) / 0.3
        if v <= 0:
            continue
        drop = (1 - k.ease_out(min(v, 1))) * 70
        xb = rows[r][i]
        yb = ybot - r * (bh + gap) - drop
        al = int(255 * min(v * 1.5, 1))

        def fn(d, P_, ss, xb=xb, yb=yb, al=al):
            d.rounded_rectangle([P_(xb, yb - bh), P_(xb + bw, yb)], radius=6 * ss, fill=(255, 255, 255, int(al * 0.28)),
                                outline=WH + (al,), width=6 * ss)
        k.aa(lay, (xb - 10, yb - bh - 10, xb + bw + 10, yb + 10), fn)
    im.alpha_composite(lay)


MONTHS = [("MESE 1", "TRAZIONI"), ("MESE 2", "DIP"), ("MESE 3", "TECNICA"), ("MESE 4", "FORZA")]


def months_bar(im, t, dur, y=380):
    """Barra dei 4 mesi che si riempie piano, un blocco per mese; BASI SOLIDE alla fine."""
    x0, x1 = 70, 1010
    bw = (x1 - x0 - 3 * 14) / 4
    step = max(min(dur * 0.62, 2.0) / 4, 0.3)
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    for i in range(4):
        v = k.ease((t - 0.1 - i * step) / (step * 0.9))
        xa = x0 + i * (bw + 14)

        def fn(d, P_, ss, xa=xa, v=v, i=i):
            d.rounded_rectangle([P_(xa, y - 62), P_(xa + bw, y + 62)], radius=14 * ss, fill=(0, 0, 0, 130),
                                outline=WH + (230,), width=4 * ss)
            if v > 0:
                d.rounded_rectangle([P_(xa + 6, y + 56 - 112 * v), P_(xa + bw - 6, y + 56)], radius=10 * ss,
                                    fill=k.ORANGE + (235,))
        k.aa(lay, (xa - 10, y - 75, xa + bw + 10, y + 75), fn)
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    for i, (m, lab) in enumerate(MONTHS):
        xa = x0 + i * (bw + 14) + bw / 2
        d.text((xa, y - 24), m, font=k.font(k.F_BI, 30), fill=WH + (255,), anchor="mm", stroke_width=2,
               stroke_fill=(0, 0, 0))
        d.text((xa, y + 22), lab, font=k.font(k.F_BI, 40 if len(lab) < 8 else 36), fill=WH + (255,), anchor="mm",
               stroke_width=3, stroke_fill=(0, 0, 0))


def save_title():
    """Sul finale, in alto a sinistra (accanto alle mani di Francesco, non sulla testa): riquadro arancio con segnalibro
    che entra vuoto, tap e si riempie. "SALVALO SE / STAI INIZIANDO"."""
    f = k.font(k.F_BI, 38)
    box = Image.new("RGBA", (400, 122), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(("SALVALO SE", "STAI INIZIANDO")):
        d.text((242, 38 + i * 46), ln, font=f, fill=WH + (255,), anchor="mm")
    taps = [T_SAVE + 0.45]
    BM = (50, 61)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 24 * sc, 36 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 17 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(7 * sc) * ss, joint="curve")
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
        k.aa(lay, (BM[0] - 55, BM[1] - 60, BM[0] + 55, BM[1] + 60), mark(filled, sc))
        if 0 <= v < 0.45:
            r = 18 + 55 * k.ease_out(v / 0.45)
            al = int(230 * (1 - v / 0.45))

            def fc(d2, P_, ss, r=r, al=al):
                d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=5 * ss)
            k.aa(lay, (BM[0] - 75, BM[1] - 66, BM[0] + 75, BM[1] + 66), fc)
        k.put(im, lay, 60 + box.width / 2, 600, k.pop((t - T_SAVE) / 0.28))
    return fn, taps


def cta_img():
    f1, f2 = k.font(k.F_BI, 40), k.font(k.F_BI, 36)
    l2 = "TI MANDO I MIEI PRIMI 4 MESI"
    w = int(max(f1.getlength("COMMENTA BASI"), f2.getlength(l2)) + 60)
    im = Image.new("RGBA", (w, 120), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 36), "COMMENTA BASI", font=f1, fill=k.ORANGE + (255,), anchor="mm")
    d.text((w / 2, 86), l2, font=f2, fill=WH + (255,), anchor="mm")
    return im


def main_layer():
    tag1, tag2 = name_tags()
    basi = k.label_img("BASI SOLIDE", k.ORANGE, size=56, padx=24)
    cari = [k.label_img("I CARICHI", k.BLACK, size=50, padx=20), k.label_img("ARRIVERANNO", k.ORANGE, size=50, padx=20)]
    cta = cta_img()

    def fn(im, t):
        key, u = video_layer(im, t)
        if key in ("hook", "ponte"):                            # fermi dal primo fotogramma, accanto al busto
            k.put(im, tag1, 70 + tag1.width / 2, 570, 1)
            k.put(im, tag2, 70 + tag2.width / 2, 665, 1)
        if key == "f4":
            flame(im, (t - T_FUOCO + 0.1) / 1.3, 230, 1000, 1.0)
            if t >= T_FOND - 0.1:
                bricks(im, t - (T_FOND - 0.1))
        if key == "f3":
            months_bar(im, u, T[5] - T[4])
            if t >= T_BASI:
                k.put(im, basi, 800, 600, k.pop((t - T_BASI) / 0.28))
        if key == "end":
            if u >= 0.3:
                s = k.pop((u - 0.3) / 0.28)
                k.put(im, cari[0], 1010 - cari[0].width / 2, 520, s)
                k.put(im, cari[1], 1010 - cari[1].width / 2, 598, s)
        if T_CTA <= t < T_BR:
            k.put(im, cta, 540, 1560, k.pop((t - T_CTA) / 0.3))
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def sub_y(t):
    if SPLIT(t):
        return 870
    if T[3] <= t < T[4]:
        return 1290                    # sotto c'e' il gradino con i mattoncini
    if t >= T_CTA:
        return 1405                    # la CTA sta sotto, a y 1500-1620
    return 1450


def build():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPEED)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    st, taps = save_title()
    L = [main_layer(), st, vo.kara_layer(pages, y=sub_y, size=70, end=T_BR, maxw=980, first_from=0.0)]
    sw = 0.05
    sfx = [(T[1] - 0.05, "swoosh", sw), (T[2] - 0.05, "swoosh", sw), (T[3] - 0.05, "swoosh", sw),
           (T_FUOCO - 0.1, "whoosh", 0.05), (T_FUOCO + 0.6, "swoosh", 0.04)]
    sfx += [(T_FOND - 0.1 + n * 0.22 + 0.25, "pop", 0.05) for n in range(5)]
    sfx += [(T[4] - 0.05, "swoosh", sw), (T_CTA + 0.05, "pop", 0.08)]
    step = max(min((T[5] - T[4]) * 0.62, 2.0) / 4, 0.3)
    sfx += [(T[4] + 0.1 + i * step, nm, 0.07) for i, nm in enumerate(("punto_1", "punto_2", "punto_3", "punto_3"))]
    sfx += [(T_BASI, "pop", 0.08), (T[5] - 0.05, "swoosh", sw), (T[6] - 0.05, "swoosh", sw), (T_SAVE, "pop", 0.07),
            (taps[0], "pop", 0.05), (T[6] + 0.3, "pop", 0.06)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "TOTAL", round(TOTAL, 2))
    out = f"{OUT}/francesco.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=48, cols=12)


def still(ts):
    pages = vo.kara_pages(VOICE, TRJ, sp=SPEED)
    st, taps = save_title()
    L = [main_layer(), st, vo.kara_layer(pages, y=sub_y, size=70, end=T_BR, maxw=980, first_from=0.0)]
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
        for key, t0, t1, src, ss, z0, z1, cc, yoff in TOPS:
            if t0 <= t < t1 and src:
                FEED.cur = (key, k.Clip(src, ss + (t - t0), 2))
                BASE.key = key
        for fn in L:
            fn(im, t)
        d = ImageDraw.Draw(im)
        for y in (250, 300, 1580, 1635):
            d.line([(0, y), (1080, y)], fill=(0, 255, 255, 160), width=2)
        for x in (60, 1020):
            d.line([(x, 0), (x, 1920)], fill=(0, 255, 255, 160), width=2)
        d.rectangle([930, 1000, 1080, 1700], outline=(255, 0, 255, 200), width=3)
        im.convert("RGB").save(f"{OUT}/still_{t:05.2f}.jpg", quality=88)


if __name__ == "__main__":
    if sys.argv[1:2] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), vo.spd(v[1], v[2], SPEED), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)},
              dict(fuoco=round(T_FUOCO, 2), fond=round(T_FOND, 2), basi=round(T_BASI, 2), end_ss=round(END_SS, 2)))
    elif sys.argv[1:2] == ["still"]:
        still([float(x) for x in sys.argv[2:]])
    else:
        build()
