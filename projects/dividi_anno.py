#!/usr/bin/env python3
"""Reel "Dividi l'anno" (18/12/2026, brief projects/brief_editor_programmazione_anno.md, sezione AGGIORNAMENTO 18/12).
Parlato IMG_0042 (Drive parlati, id 15PtpXCKe0UcHmjRhPkdsOYMHCgQKyMB0): solo le prese della tabella, 1,15x, pause tolte.
Video in `src_anno/` (Drive "Broll IG"; alcuni erano nel cestino, si scaricano lo stesso con l'id):
  panca130.MOV (1dPDlwerbEz_kXxbRXoMh6P044c-l94FC) gancio + ponte del loop; IMG_9326 (13AdDFsPW6DXBGh_x9sLbF8HjcS2XsmPz)
  panca sulla fatica; IMG_7976 (1q3y9Y_VlxYtCMAyhLeP-zxSRozJMOGPW) trazioni zavorrate = SERIE; IMG_6841
  (1qqonI8ysX5FiDa_rF70gkQ8X2isBpEGg) dip = RIPETIZIONI; IMG_7178 (1eTUvxQ8f5vcClfToD3nTrgak-Uhn-6ta) squat = KG;
  IMG_9865 (1iEjP6QJxZpFySp85bdpRS2iUuFR3iii3) sit-up GHD + IMG_5524 (1YGznFzDZUHD-De1cx1JmXY4xkZBEeJhe) plank sul volume;
  IMG_7834 (1OXStsViDTIyD3PcrNo5zi09A-I6QE3rQ) dip sulla base; trazioni_gara75 (1LTUNX2avw0frjINBuKQVFdJ_2SNZRGNb)
  sull'intensita'; dip_gara100 (1MfwQb2fvilV3TJm3xMZLUQsK5z0W57NA) su "ripagato".
Nota: il brief indicava IMG_9703/IMG_9705 per trazioni e dip, ma sono parlati: al loro posto IMG_7976 e IMG_6841.
Clip HLG (Manuel 18/12: "sistemali come quello precedente con i colori"): hable + colorbalance (COLORFIX), niente mobius."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFilter

S = "/home/user/Video-maker/src_anno"
P = f"{S}/IMG_0042.MOV"
PANCA, P26, D93 = f"{S}/panca130.MOV", f"{S}/IMG_9326.MOV", f"{S}/IMG_9693.MOV"
TRZ, DIP1, SQ = f"{S}/IMG_7976.MOV", f"{S}/IMG_6841.MOV", f"{S}/IMG_7178.MOV"
GHD, PLK, DIP2 = f"{S}/IMG_9865.MOV", f"{S}/IMG_5524.MOV", f"{S}/IMG_7834.MOV"
TGARA, DGARA = f"{S}/trazioni_gara75.MOV", f"{S}/dip_gara100.MOV"
OUT = "/home/user/Video-maker/out/dividi_anno"
TRJ = {P: "/home/user/Video-maker/out/anno/tr_0042.json"}
WH = (255, 255, 255)
DARKC = (14, 16, 20)
RED2 = (226, 52, 40)
k.TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
             "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,colorbalance=rs=-0.06:rm=-0.06:rh=-0.04:bm=0.03,"
             "eq=contrast=1.10:saturation=0.88:gamma=1.05")
SPEED = 1.10

# V3 (Manuel 18/12): script completo dettato da Manuel. Velocita' 1,1x, frasi lente 1,15-1,3x (sillabe/s). Prese: la migliore dopo ogni "ripeto".
# "Quindi aumenti": tra "quindi" e "aumenti" non c'e' pausa (taglio = "menti"), si tiene "Quindi" e si toglie la "E".
PIECES = [
    (P, 4.90, 7.95, "Se mentre ti alleni / ti senti stanco, | guarda fino alla fine / questo video."),
    (P, 23.85, 28.50, "Vuoi diventare / più forte? | E stai programmando / un accumulo di fatica.", 1.3),
    (P, 37.37, 39.70, "Quindi aumenti serie, / ripetizioni e chili.", "fix_a", 1.2),
    (P, 78.66, 81.48, "La strada è giusta, | ma tutto questo / ti farà essere | più affaticato.", "fix_a"),
    # "programmazione" della presa a 98,5 ha il -ne quasi muto (attacca "ripeto"): Manuel sentiva "programmazio".
    # "...in una bella" da quella presa (taglio prima della "p", 100,15) + "programmazione." intera da quella a 101,4.
    (P, 98.45, 100.15, "Suddividi l'anno | in una bella / programmazione.", "fix_b", 1.2),
    (P, 102.71, 103.52, None, "fix_a", "fix_b", 1.2),
    (P, 110.02, 113.05, "In questa fase / migliora | il gesto specifico", 1.3),
    (P, 125.30, 127.10, "e non ricercare / troppo il carico.", 1.15),
    (P, 133.10, 138.30, "La fatica / continuerà a crescere. | Ma questo ti farà / costruire | una base solida.", 1.2),
    (P, 156.40, 162.45, "Quando poi / questi parametri | verranno riabbassati, | ricercando / più intensità,", 1.3),
    (P, 178.70, 181.25, "vedrai che tutta / questa fatica | e questo lavoro | sarà ripagato."),
    (P, 211.95, 214.40, "Salva questo post | e usalo nei tuoi / prossimi allenamenti.", "fix_b"),
]
PAUSA = 0.25                  # piccola pausa dopo il gancio (Manuel 18/12)
VER = __import__("os").environ.get("VER", "A")   # A = giunzione "in una bella programmazione"; B = presa intera
if VER == "B":   # "Suddividi l'anno facendo una programmazione." (presa unica 101,42-103,52)
    _i = next(j for j, pc in enumerate(PIECES) if pc[1] == 98.45)
    PIECES[_i:_i + 2] = [(P, 101.42, 103.52, "Suddividi l'anno | facendo una / programmazione.", "fix_a", "fix_b", 1.2)]
MIN_GAP = 0.20                # pause tolte sopra 0,2 s: frasi fluide, niente jump cut sulla faccia
_v1, _t1 = vo.layout(PIECES[:1], sp=SPEED, min_gap=MIN_GAP)
_v2, T_VEND = vo.layout(PIECES[1:], t0=_t1 + PAUSA, sp=SPEED, min_gap=MIN_GAP)
VOICE = _v1 + _v2
G = vo.groups(VOICE)
T = [g[0] for g in G] + [T_VEND]
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)

# ------------------------------------------------------------------ tempi chiave (secondi del reel)
T_ACC = rt(27.45)            # "accumulo di fatica": compare la barra FATICA
T_SERIE = rt(38.20)          # "serie"
T_RIPE = rt(38.52)           # "ripetizioni"
T_KG = rt(39.40)             # "chili"
T_DIP1 = T_RIPE - 0.05       # stacchi bam bam
T_PLK = T_KG - 0.12
T_P26 = T[3] + 0.20          # il plank sfora un attimo su "La strada": stacco sulla panca
T_GESTO = rt(112.35)         # "gesto specifico"
T_CAR = rt(126.40)           # "carico"
T_FAT2 = rt(133.35)          # "La fatica continuera' a crescere"
T_MA = rt(135.85)            # "Ma questo...": dip sulla base
T_PAR = rt(157.50)           # "parametri verranno riabbassati": le linee si invertono
T_INT = rt(161.05)           # "ricercando piu' intensita'"
T_RIPAG = rt(180.85)         # "ripagato"
T_SARA = rt(180.55)          # "sara'": entra RIPAGATO (resta ~0,9 s)
HOLD = 0.10
BR = 0.35                    # ponte: discesa della panca 130 che rientra sul primo fotogramma
T_BR = T_VEND + HOLD
TOTAL = T_BR + BR
T_L = T[10] + 0.35           # lo split finale parte 0,35 s dopo la frase: RIPAGATO si legge
T_SAVE = T_L

PANCA_SS, PANCA_Z, PANCA_C = 6.50, 1.25, (650, 1010)
SPLIT = lambda t: (T[1] <= t < T_P26) or (T[5] <= t < T_MA) or (T_L <= t < T_BR)
MT = 560                      # IMG_0042: ricci da y ~600, occhi ~1000, bocca ~1260 -> nella meta' bassa da y 1000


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
            s_["pre"] = lambda fr, t: split_pre(fr, t) if SPLIT(t) else blank_pre(fr, t)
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
DG_SS = 38.80 - (T_RIPAG + 0.12 - T[9])        # dip +100: chiusura valida appena dopo "ripagato"
TG_SS = 13.80 - (T_INT + 0.75 - T[8])          # trazioni +75: mento sopra la sbarra su "intensita'"
# (chiave, t0, t1, file, ss, zoom0, zoom1, centro, y del ritaglio nello split)
TOPS = [
    ("hook", 0.0, T[1], PANCA, PANCA_SS, PANCA_Z, PANCA_Z + 0.06, PANCA_C, None),
    ("d93", T[1], T[2], D93, 0.40, 1.0, 1.04, (560, 900), 300),
    ("trz", T[2], T_DIP1, TRZ, 4.30, 1.0, 1.04, (560, 900), 330),
    ("dip1", T_DIP1, T_PLK, DIP1, 3.55, 1.0, 1.03, (480, 960), 380),
    ("plk", T_PLK, T_P26, PLK, 2.00, 1.0, 1.04, (480, 1100), 560),
    ("p26", T_P26, T[4], P26, 15.40, 1.15, 1.20, (560, 900), None),
    ("anno", T[4], T[5], PANCA, 2.0, 1.15, 1.15, (560, 1000), None),
    ("sq", T[5], T[6], SQ, 4.90, 1.0, 1.04, (560, 960), 420),
    ("ghd", T[6], T_MA, GHD, 5.90, 1.0, 1.04, (540, 900), 300),
    ("dip2", T_MA, T[8], DIP2, 15.85, 1.12, 1.16, (430, 980), None),
    ("tgara", T[8], T[9], TGARA, TG_SS, 2.1, 2.1, (790, 850), None),
    ("dgara", T[9], T_L, DGARA, DG_SS, 1.3, 1.3, (430, 790), None),
    ("salva", T_L, T_BR, DGARA, DG_SS + (T_L - T[9]), 1.3, 1.3, (430, 790), 0),
    ("ponte", T_BR, TOTAL + 0.1, PANCA, PANCA_SS - BR, PANCA_Z, PANCA_Z, PANCA_C, None),
]


def video_layer(im, t):
    for key, t0, t1, src, ss, z0, z1, c, yoff in TOPS:
        if t0 <= t < t1:
            fr = FEED.frame(key, src, ss, t0, t1)
            u = (t - t0) / max(t1 - t0, 1e-3)
            fr = k.zoom(fr, z0 + (z1 - z0) * u, c)
            if key in ("anno", "salva"):                       # video sfocato e scurito sotto le grafiche
                fr = fr.filter(ImageFilter.GaussianBlur(14))
                fr = Image.blend(fr, Image.new("RGB", fr.size, DARKC), 0.55)
            if yoff is None:
                im.paste(fr, (0, 0))
            else:
                im.paste(fr.crop((0, yoff, 1080, yoff + 960)), (0, 0))
            return key, t - t0
    return None, 0


# ------------------------------------------------------------------ grafiche
def txt(s, size, color=WH, f=None, stroke=0):
    f = f or k.font(k.F_BI, size)
    l, tt, r, b = f.getbbox(s)
    im = Image.new("RGBA", (int(r - l + 16 + 2 * stroke), int(size * 1.35 + 2 * stroke)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2), s, font=f, fill=color + (255,), anchor="mm",
                            stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return im


def shade(im, box, a=110, r=26):
    """Velo scuro morbido dietro le grafiche (leggibilita' sopra il video, non una scheda piena)."""
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (x1 - x0 + 80, y1 - y0 + 80), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([40, 40, lay.width - 40, lay.height - 40], radius=r, fill=(0, 0, 0, a))
    lay = lay.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(lay, (x0 - 40, y0 - 40))


COUNTERS = [("SERIE", 3, 5, "punto_1"), ("RIPETIZIONI", 6, 10, "punto_2"), ("KG", 100, 120, "punto_3")]


def counter_row(im, y, name, a, b, u, s):
    """Riga a linee: riquadro bianco sottile, nome, freccia arancio che sale, numero che corre da a a b."""
    if s <= 0:
        return
    w, h = 560, 104
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    x0, y0 = 20, 20

    def fn(d, P_, ss):
        d.rounded_rectangle([P_(x0, y0), P_(x0 + w, y0 + h)], radius=18 * ss, fill=(0, 0, 0, 120),
                            outline=WH + (255,), width=4 * ss)
        ax, ay = x0 + w - 70, y0 + h / 2
        d.line([P_(ax, ay + 30), P_(ax, ay - 22)], fill=k.ORANGE + (255,), width=9 * ss)
        d.polygon([P_(ax - 22, ay - 12), P_(ax + 22, ay - 12), P_(ax, ay - 40)], fill=k.ORANGE + (255,))
    k.aa(lay, (0, 0, lay.width, lay.height), fn)
    d = ImageDraw.Draw(lay)
    d.text((x0 + 28, y0 + h / 2 + 2), name, font=k.font(k.F_BI, 50), fill=WH + (255,), anchor="lm")
    n = round(a + (b - a) * k.ease_out(u))
    d.text((x0 + w - 120, y0 + h / 2 + 2), str(n), font=k.font(k.F_BI, 62), fill=k.ORANGE + (255,), anchor="rm")
    k.put(im, lay, 70 + lay.width / 2, y, s)


def fatigue(im, f0, f1, u, s):
    """Barra FATICA in alto: si riempie da bianco ad arancio a rosso."""
    if s <= 0:
        return
    x0, x1, y = 300, 990, 380
    shade(im, (70, 320, 1010, 440), a=120)
    lab = txt("FATICA", 56, stroke=0)
    k.put(im, lab, 180, y, s)
    fill = f0 + (f1 - f0) * k.ease(u)

    def fn(d, P_, ss):
        d.rounded_rectangle([P_(x0, y - 26), P_(x1, y + 26)], radius=26 * ss, outline=WH + (255,), width=4 * ss)
        if fill > 0.02:
            xe = x0 + 6 + (x1 - x0 - 12) * fill
            steps = 60
            for i in range(steps):
                f0 = i / steps
                xa = x0 + 6 + (x1 - x0 - 12) * f0
                if xa > xe:
                    break
                c = lerp_col(WH, k.ORANGE, min(f0 / 0.55, 1)) if f0 < 0.55 else lerp_col(k.ORANGE, RED2, (f0 - 0.55) / 0.45)
                xb = min(x0 + 6 + (x1 - x0 - 12) * (i + 1) / steps, xe)
                d.rectangle([P_(xa, y - 18), P_(xb + 1, y + 18)], fill=c + (255,))
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    k.aa(lay, (x0 - 20, y - 40, x1 + 20, y + 40), fn)
    if s < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * min(s, 1))))
    im.alpha_composite(lay)


def lerp_col(a, b, u):
    u = min(max(u, 0), 1)
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


MONTHS = "GFMAMGLASOND"
PHASES = [("FASE 1", "ACCUMULO", 0, 6, WH), ("FASE 2", "INTENSITÀ", 6, 10, k.ORANGE), ("", "TEST", 10, 12, k.ORANGE)]


def year_bar(im, t, x0=80, x1=1000, y=1000, head=True):
    """Animazione principale: la barra dell'anno si disegna e si divide in VOLUME / INTENSITA' / TEST
    (etichette grandi dentro i blocchi)."""
    lw = (x1 - x0) / 12
    draw_u = k.ease(t / 0.4)
    ph_t = [0.42, 0.80, 1.18]
    BH = 120
    if head:
        k.put(im, txt("IL TUO ANNO", 66), 540, y - BH - 150, k.pop(t / 0.25))
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))

    def fn(d, P_, ss):
        xe = x0 + (x1 - x0) * draw_u
        d.line([P_(x0, y), P_(xe, y)], fill=WH + (255,), width=6 * ss)
        for m in range(13):
            xm = x0 + m * lw
            if xm <= xe + 1:
                d.line([P_(xm, y - 16), P_(xm, y + 16)], fill=WH + (220,), width=4 * ss)
        for i, (_, _, a, b, col) in enumerate(PHASES):
            v = k.ease((t - ph_t[i]) / 0.3)
            if v <= 0:
                continue
            xa, xb = x0 + a * lw + 6, x0 + a * lw + 6 + ((b - a) * lw - 12) * v
            if i == 2:
                d.rounded_rectangle([P_(xa, y - BH - 8), P_(xb, y - 8)], radius=14 * ss, fill=col + (255,))
            else:
                d.rounded_rectangle([P_(xa, y - BH - 8), P_(xb, y - 8)], radius=14 * ss, outline=col + (255,),
                                    width=6 * ss, fill=(0, 0, 0, 120))
    k.aa(lay, (x0 - 20, y - BH - 30, x1 + 20, y + 30), fn)
    im.alpha_composite(lay)
    fm = k.font(k.F_EB, 40)
    d = ImageDraw.Draw(im)
    for m, ch in enumerate(MONTHS):
        xm = x0 + (m + 0.5) * lw
        if xm <= x0 + (x1 - x0) * draw_u:
            d.text((xm, y + 50), ch, font=fm, fill=WH + (235,), anchor="mm")
    for i, (top, name, a, b, col) in enumerate(PHASES):
        s = k.pop((t - ph_t[i] - 0.12) / 0.28)
        cx = x0 + (a + b) / 2 * lw
        if top:
            k.put(im, txt(top, 44, col), cx, y - BH - 50, s)
        k.put(im, txt(name, (58, 50, 46)[i], WH), cx, y - BH / 2 - 8, s)


def graph(im, box, inv, s, tag, tag_col):
    """Mini grafico a 2 linee: VOLUME (bianca) e CARICO (arancio). inv 0 -> volume alto/carico basso,
    inv 1 -> si invertono."""
    if s <= 0:
        return
    x0, y0, x1, y1 = box
    shade(im, (x0 - 10, y0 - 100, x1 + 10, y1 + 20), a=125)
    hi, lo = y0 + 40, y1 - 40
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    draw = k.ease(s)

    def curve(yv0, yv1, u):
        pts = []
        n = 24
        for i in range(n + 1):
            f = i / n
            if f > draw:
                break
            x = x0 + 20 + (x1 - x0 - 40) * f
            yy = yv0 + (yv1 - yv0) * k.ease(min(max((f - 0.55) / 0.45, 0), 1) * u) if u > 0 else yv0
            pts.append((x, yy))
        return pts

    v_end = hi + (lo - hi) * inv
    c_end = lo + (hi - lo) * inv

    def fn(d, P_, ss):
        d.line([P_(x0, y0), P_(x0, y1), P_(x1, y1)], fill=WH + (200,), width=3 * ss)
        for pts, col in ((curve(hi, lo, inv), WH), (curve(lo, hi, inv), k.ORANGE)):
            if len(pts) > 1:
                d.line([P_(*p) for p in pts], fill=(0, 0, 0, 160), width=12 * ss, joint="curve")
                d.line([P_(*p) for p in pts], fill=col + (255,), width=7 * ss, joint="curve")
    k.aa(lay, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), fn)
    im.alpha_composite(lay)
    fv = k.font(k.F_BI, 42)
    d = ImageDraw.Draw(im)
    if draw > 0.9:
        d.text((x0 + 26, hi + 32), "VOLUME", font=fv, fill=WH + (255,), anchor="lm",
               stroke_width=3, stroke_fill=(0, 0, 0))
        d.text((x0 + 26, lo - 32), "CARICO", font=fv, fill=k.ORANGE + (255,), anchor="lm",
               stroke_width=3, stroke_fill=(0, 0, 0))
    k.put(im, k.label_img(tag, tag_col, size=44, padx=16, fg=WH if tag_col != WH else k.BLACK), (x0 + x1) / 2,
          y0 - 62, k.pop(s / 0.6))


def blocks(im, t, x0=600, x1=920, ybot=1330):
    """Fondamenta: 3 blocchi che si impilano dal basso, etichetta BASE."""
    bh, gap = 92, 10
    lay = Image.new("RGBA", (k.W, k.H), (0, 0, 0, 0))
    for i in range(3):
        v = (t - 0.15 - i * 0.32) / 0.25
        if v <= 0:
            continue
        drop = (1 - k.ease_out(v)) * 120
        yb = ybot - i * (bh + gap) - drop
        inset = i * 24

        def fn(d, P_, ss, yb=yb, inset=inset, i=i):
            d.rounded_rectangle([P_(x0 + inset, yb - bh), P_(x1 - inset, yb)], radius=10 * ss,
                                fill=(k.ORANGE if i == 0 else (20, 20, 20)) + (235,), outline=WH + (255,), width=4 * ss)
        k.aa(lay, (x0 - 10, yb - bh - 10, x1 + 10, yb + 10), fn)
    im.alpha_composite(lay)
    s = k.pop((t - 1.05) / 0.28)
    k.put(im, k.label_img("BASE SOLIDA", k.BLACK, size=50, padx=22), (x0 + x1) / 2, ybot - 3 * (bh + gap) - 50, s)


def big_label(s_txt, bg=k.ORANGE, size=96):
    return k.label_img(s_txt, bg, size=size, padx=34)


def save_title():
    """Dall'inizio della frase 7 al ponte: riquadro arancio con segnalibro che entra vuoto, tap, si riempie
    (tap ripetuto 1,5 s prima della fine). Testo: SALVALO: DIVIDI COSI' IL TUO ANNO."""
    f = k.font(k.F_BI, 58)
    box = Image.new("RGBA", (900, 170), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(("SALVALO: DIVIDI", "COSÌ IL TUO ANNO")):
        d.text((545, 54 + i * 64), ln, font=f, fill=WH + (255,), anchor="mm")
    taps = [T_SAVE + 0.40]
    BM = (95, 85)

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 28 * sc, 42 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 20 * sc), (cx - w, cy + h)]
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
        for tp in taps:
            v = t - tp
            if 0 <= v < 0.35:
                sc = 1 + 0.18 * math.sin(math.pi * v / 0.35)
        k.aa(lay, (BM[0] - 70, BM[1] - 80, BM[0] + 70, BM[1] + 80), mark(filled, sc))
        for tp in taps:
            v = t - tp
            if 0 <= v < 0.45:
                r = 20 + 70 * k.ease_out(v / 0.45)
                al = int(230 * (1 - v / 0.45))

                def fc(d2, P_, ss, r=r, al=al):
                    d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,), width=6 * ss)
                k.aa(lay, (BM[0] - 95, BM[1] - 95, BM[0] + 95, BM[1] + 95), fc)
        k.put(im, lay, 540, 385, k.pop((t - T_SAVE) / 0.28))
    return fn, taps


def main_layer():
    kg130 = big_label("130 KG")
    kg75 = big_label("+75 KG", size=84)
    ripag = big_label("RIPAGATO", size=84)
    fase1 = k.label_img("FASE 1", WH, size=44, padx=18, fg=k.BLACK)
    tecn = k.label_img("GESTO TECNICO", k.BLACK, size=52, padx=22)
    carm = k.label_img("CARICO MODERATO", k.ORANGE, size=52, padx=22)

    def fn(im, t):
        key, u = video_layer(im, t)
        if key in ("hook", "ponte"):
            k.put(im, kg130, 540, 340, 1)
        if key == "d93" and t >= T_ACC:                         # accumulo di fatica: 0 -> 35%
            fatigue(im, 0.0, 0.35, (t - T_ACC) / max(T[2] - T_ACC, 0.3), k.pop((t - T_ACC) / 0.25))
        if T[2] <= t < T_P26:                                   # contatori (uno per parola, restano)
            ts = [T_SERIE - 0.05, T_DIP1, T_PLK + 0.05]
            for i, (nm, a, b, _) in enumerate(COUNTERS):
                if t >= ts[i]:
                    v = t - ts[i]
                    counter_row(im, 360 + i * 130, nm, a, b, v / 0.6, k.pop(v / 0.25))
        if key == "p26":                                        # piu' affaticato: 35 -> 75%
            fatigue(im, 0.35, 0.75, (t - T_P26) / max(T[4] - T_P26 - 0.2, 0.3), 1)
        if key == "anno":
            year_bar(im, t - T[4])
        if T[5] <= t < T_FAT2:                                  # fase 1: gesto tecnico, carico moderato
            k.put(im, fase1, 70 + fase1.width / 2, 322, k.pop((t - T[5]) / 0.25))
            if t >= T_GESTO:
                k.put(im, tecn, 70 + tecn.width / 2, 402, k.pop((t - T_GESTO) / 0.25))
            if t >= T_CAR:
                k.put(im, carm, 70 + carm.width / 2, 486, k.pop((t - T_CAR) / 0.25))
        if T_FAT2 <= t < T_MA:                                  # la fatica continua a crescere: 75 -> 95%
            fatigue(im, 0.75, 0.95, (t - T_FAT2) / max(T_MA - T_FAT2 - 0.2, 0.3), k.pop((t - T_FAT2) / 0.25))
        if key == "dip2":
            blocks(im, u)
        if key == "tgara":
            if t >= T_PAR - 0.3:
                graph(im, (580, 430, 1010, 720), min(max((t - T_PAR) / 1.2, 0), 1), (t - T_PAR + 0.3) / 0.5,
                      "FASE 2", k.ORANGE)
            if t >= T_INT:
                k.put(im, kg75, 270, 400, k.pop((t - T_INT) / 0.28))
        if key == "dgara" and t >= T_SARA:
            k.put(im, ripag, 540, 400, k.pop((t - T_SARA) / 0.28))
        if key == "salva":
            year_bar(im, 0.3 + (t - T_L), y=700, head=False)
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def sub_y(t):
    return 870 if SPLIT(t) else 1450


def build(preview=None):
    pages = vo.kara_pages(VOICE, TRJ, sp=SPEED)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    st, taps = save_title()
    L = [main_layer(), st, vo.kara_layer(pages, y=sub_y, size=72, end=T_BR, maxw=980, first_from=0.0)]
    sw = 0.06
    sfx = [(T[1] - 0.05, "swoosh", sw), (T_ACC + 0.05, "trascina", 0.06), (T[2] - 0.05, "swoosh", sw),
           (T_SERIE - 0.05, "punto_1", 0.10), (T_DIP1, "punto_2", 0.10), (T_PLK + 0.05, "punto_3", 0.10),
           (T_P26 - 0.05, "swoosh", sw), (T_P26 + 0.1, "trascina", 0.06),
           (T[4] - 0.05, "swoosh", sw), (T[4] + 0.05, "disegno", 0.08), (T[4] + 0.54, "pop", 0.07),
           (T[4] + 0.92, "pop", 0.07), (T[4] + 1.30, "pop", 0.08),
           (T[5] - 0.05, "swoosh", sw), (T[5], "pop", 0.06), (T_GESTO, "pop", 0.07), (T_CAR, "pop", 0.07),
           (T[6] - 0.05, "swoosh", sw * 0.7), (T_FAT2 + 0.05, "trascina", 0.06),
           (T_MA - 0.05, "swoosh", sw), (T_MA + 0.15, "pop", 0.06), (T_MA + 0.47, "pop", 0.06),
           (T_MA + 0.79, "pop", 0.06), (T_MA + 1.05, "pop", 0.06),
           (T[8] - 0.05, "swoosh", sw), (T_PAR - 0.3, "disegno", 0.06), (T_INT, "pop", 0.09),
           (T[9] - 0.05, "swoosh", sw), (T_SARA, "hit", 0.05),
           (T_L - 0.05, "swoosh", sw), (T_L, "pop", 0.07), (taps[0], "pop", 0.05), (T_BR - 0.05, "swoosh", sw)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "TOTAL", round(TOTAL, 2))
    out = f"{OUT}/dividi_anno.mp4" if VER == "A" else f"{OUT}/dividi_anno_B.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, out.replace(".mp4", "_sheet.jpg"), n=48, cols=12)


def still(ts):
    """Fotogrammi di prova a piena risoluzione (con le linee della safe zone)."""
    import os
    os.makedirs(OUT, exist_ok=True)
    pages = vo.kara_pages(VOICE, TRJ, sp=SPEED)
    st, taps = save_title()
    L = [main_layer(), st, vo.kara_layer(pages, y=sub_y, size=72, end=T_BR, maxw=980, first_from=0.0)]
    sh = shots()
    for t in ts:
        global FEED
        FEED = Feed()
        s = next((x for x in sh if x["t0"] <= t < x["t1"]), sh[-1])
        c = k.Clip(s["src"], s["ss"] + (t - s["t0"]) * s["sp"], 1)
        fr = s["pre"](c.read(), t)
        c.close()
        im = fr.convert("RGBA")
        # i video sopra: lettura diretta al secondo giusto
        for key, t0, t1, src, ss, z0, z1, cc, yoff in TOPS:
            if t0 <= t < t1:
                FEED.cur = (key, k.Clip(src, ss + (t - t0), 2))
        for fn in L:
            fn(im, t)
        d = ImageDraw.Draw(im)
        for y in (250, 300, 1480, 1580):
            d.line([(0, y), (1080, y)], fill=(0, 255, 255, 160), width=2)
        for x in (60, 1020):
            d.line([(x, 0), (x, 1920)], fill=(0, 255, 255, 160), width=2)
        d.rectangle([930, 1000, 1080, 1700], outline=(255, 0, 255, 200), width=3)
        im.convert("RGB").save(f"{OUT}/still_{t:05.2f}.jpg", quality=88)


if __name__ == "__main__":
    if sys.argv[1:2] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)},
              dict(acc=round(T_ACC, 2), serie=round(T_SERIE, 2), ripe=round(T_RIPE, 2), kg=round(T_KG, 2),
                   gesto=round(T_GESTO, 2), car=round(T_CAR, 2), fat2=round(T_FAT2, 2), ma=round(T_MA, 2),
                   par=round(T_PAR, 2), int=round(T_INT, 2), ripag=round(T_RIPAG, 2), tg=round(TG_SS, 2),
                   dg=round(DG_SS, 2)))
    elif sys.argv[1:2] == ["still"]:
        still([float(x) for x in sys.argv[2:]])
    else:
        build()
