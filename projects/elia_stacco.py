#!/usr/bin/env python3
"""Reel ELIA "180 kg di stacco: ecco perche' non sono saliti" (17/12/2026, brief projects/brief_editor_elia_stacco.md).
Girato in `src_elia/` (Drive): parlato IMG_9944 (cartella parlati, id 1lHkq9fpL9cKYgEOQ7VvcJcDZnrM1aIlm), gara
(cartella "Gara PL Elia" 1dMMjRHugELbUdkhTkDe4_2pDbU_hC7ek, 4K HLG -> tonemap mobius): IMG_6528 = 180 NULLO
(id 1Ov1SkfYSEk8Bss4GU9WyQFVOyZufu8IW). Allenamento (registrazioni schermo SDR, stessa cartella, tutte chiamate
"ScreenRecording_12-12-2026 3-30-11 PM_1.mov"): SR_1 (id 1PnxUUNyZNmmR4hjiaLeLHDKzTWmFoNGm, 18,8 s, alzata 13,6-15),
SR_2 (id 14g2rrppBkHL6V7_3j_EkG1kXXjHQQ4vB, setup senza alzata), SR_3 (id 1bdDVdVyoPdeqInsF9pHFa24nbjT8GQyR, alzata 7,3-8,7).
Layout per frase come da brief; alzate a tempo reale (regola di Manuel 27/11: niente rallenty, anche se il brief
chiedeva la tirata rallentata). Loop: il ponte finale sono i fotogrammi della gara subito prima del primo."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import math
import numpy as np
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_elia"
P = f"{S}/IMG_9944.MOV"
G28 = f"{S}/IMG_6528.MOV"
SR1, SR2, SR3 = f"{S}/SR_1.mov", f"{S}/SR_2.mov", f"{S}/SR_3.mov"
OUT = "/home/user/Video-maker/out/elia_stacco"
TRJ = {P: f"{OUT}/tr_parlato.json"}
DARKC = (14, 16, 20)
WH = (255, 255, 255)

PIECES = [
    (P, 4.18, 6.00, "Questi sono 180 kg / di stacco."),
    (P, 35.44, 38.43, "Ecco il motivo per cui / non sono saliti | e come risolverlo."),
    (P, 22.85, 24.36, "Il problema / non è la forza."),
    (P, 86.99, 89.84, "Guarda come il bilanciere | è lontano dalla tibia."),
    (P, 91.55, 93.35, "La spalla / è troppo avanti:"),
    (P, 93.99, 97.13, "appena si stacca / il bilanciere da terra, | slitta in avanti."),
    # Manuel 17/12: tolta "Adesso sappiamo come risolverlo"; "E con l'elastico" ripetuto tolto (frase unita);
    # piu' veloci le frasi dove parla lento (fino a "slitta in avanti" resta 1,1x)
    (P, 173.12, 175.80, "Inseriremo delle varianti | con il fermo in incastro", 1.2),
    (P, 193.30, 196.36, "e uno stacco da rialzo / con l'elastico:", 1.25),
    (P, 206.05, 208.55, "se non rimani in spinta, / ti butta in avanti.", 1.2),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_CTA = 7.0
BR = 0.27                           # ponte: gli ultimi fotogrammi sono la gara subito prima del primo
T_BR = T_END - BR
HOOK_END_SRC = 17.45                # IMG_6528: tirata ferma 16,3-17,1, a 17,3 lascia e si rialza
HOOK_SS = HOOK_END_SRC - T[2]
HZ0, HZ1, HC = 1.40, 1.50, (470, 1250)
T5B_ANIM = T[6] - 1.0               # ultimo secondo della frase 5: animazione del baricentro

SPLIT_I = (2, 6)                 # frasi in split (Manuel sotto)
SPLIT = lambda t: any(T[i] <= t < T[i + 1] for i in SPLIT_I)

# ------------------------------------------------------------------ Manuel nella meta' bassa (scala 1,0)
# IMG_9944 1080x1920: occhi ~1010, bocca ~1240, fondo barba ~1480. Da y 860: fronte intera sotto lo split,
# occhi ~1110, bocca ~1340, la CTA (1420-1480) sta sulla barba sotto la bocca.
MT = 860


def split_pre(fr, t):
    im = Image.new("RGB", (k.W, k.H), DARKC)
    im.paste(fr.crop((0, MT, 1080, MT + 960)), (0, 960))
    return im


def dark_pre(fr, t):
    return Image.new("RGB", (k.W, k.H), DARKC)


def shots():
    out = []
    for i, g in enumerate(G):
        sh = vo.cam_shots(g, T[i + 1], z0=1, z1=1, c=(540, 960))
        for s in sh:
            s["pre"] = split_pre if i in SPLIT_I else dark_pre
            s["nosw"] = True
        out += sh
    return out


class Top:
    def __init__(self):
        self.cur = None
        self.frz = {}

    def frame(self, key, src, ss, t0, sp=1.0):
        if self.cur is None or self.cur[0] != key:
            if self.cur:
                self.cur[1].close()
            n = round((T_END - t0) * k.FPS) + 3
            self.cur = (key, k.Clip(src, ss, n, sp))
        return self.cur[1].read()

    def still(self, src, ss):
        if (src, ss) not in self.frz:
            c = k.Clip(src, ss, 1)
            self.frz[(src, ss)] = c.read().copy()
            c.close()
        return self.frz[(src, ss)]


TOP = Top()


# ------------------------------------------------------------------ disegno
def lerp(a, b, u):
    return a + (b - a) * u


def lerp_pt(p, q, u):
    return (lerp(p[0], q[0], u), lerp(p[1], q[1], u))


def track(keys, t):
    """keys = [(t_src, (x, y))]: posizione interpolata al secondo t_src."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            return lerp_pt(p0, p1, (t - t0) / (t1 - t0))
    return keys[-1][1]


def pen_line(im, a, b, prog, color, width, glow=True, dash=None):
    """Linea che si disegna da a verso b con la 'penna' luminosa sulla punta."""
    if prog <= 0:
        return
    e = lerp_pt(a, b, min(prog, 1))
    box = (min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 40, max(a[1], b[1]) + 40)

    def fn(d, P_, ss):
        L = math.dist(a, e)
        if dash:
            n = int(L // dash)
            for j in range(0, n + 1, 2):
                p0 = lerp_pt(a, e, j * dash / max(L, 1))
                p1 = lerp_pt(a, e, min((j + 1) * dash, L) / max(L, 1))
                d.line([P_(*p0), P_(*p1)], fill=(0, 0, 0, 150), width=(width + 5) * ss)
                d.line([P_(*p0), P_(*p1)], fill=color + (255,), width=width * ss)
        else:
            d.line([P_(*a), P_(*e)], fill=(0, 0, 0, 150), width=(width + 5) * ss)
            d.line([P_(*a), P_(*e)], fill=color + (255,), width=width * ss)
        if glow and prog < 1:
            for r, al in ((24, 60), (15, 120), (8, 255)):
                d.ellipse([P_(e[0] - r, e[1] - r), P_(e[0] + r, e[1] + r)], fill=(255, 255, 255, al))
    k.aa(im, box, fn)


def gap_arrow(im, a, b, prog, color=k.ORANGE, width=8, head=22):
    """Doppia freccia orizzontale tra a e b (si apre dal centro)."""
    if prog <= 0:
        return
    m = lerp_pt(a, b, 0.5)
    pa, pb = lerp_pt(m, a, prog), lerp_pt(m, b, prog)

    def fn(d, P_, ss):
        for p, q in ((m, pa), (m, pb)):
            k.arrow(d, P_, ss, [p, q], 1, color=(0, 0, 0), width=width + 5, head=head + 5, accent=(0, 0, 0))
            k.arrow(d, P_, ss, [p, q], 1, color=color, width=width, head=head, accent=color)
    k.aa(im, (min(a[0], b[0]) - 50, a[1] - 50, max(a[0], b[0]) + 50, a[1] + 50), fn)


def ring(d, P_, ss, c, r, u, color, width):
    d.ellipse([P_(c[0] - r, c[1] - r), P_(c[0] + r, c[1] + r)], outline=(255, 255, 255, 70), width=width * ss)
    if u > 0:
        d.arc([P_(c[0] - r, c[1] - r), P_(c[0] + r, c[1] + r)], start=-90, end=-90 + 360 * min(u, 1),
              fill=color + (255,), width=width * ss)


# ------------------------------------------------------------------ omino sumo (di lato, guarda a destra)
R_PL = 118      # raggio del disco
POSES = {       # coordinate locali: x a destra, y in su dal pavimento; origine = meta' piede
    # assetto corretto: spalla sopra il bilanciere, bilanciere sopra la meta' piede
    "good": dict(bar=(0, R_PL), knee=(28, 168), hip=(-118, 262), sh=(8, 440), head=(62, 500)),
    # errore: spalle avanti, bilanciere lontano davanti alla meta' piede
    "bad": dict(bar=(58, R_PL), knee=(40, 160), hip=(-112, 285), sh=(112, 420), head=(170, 462)),
    # appena staccato (fermo in incastro)
    "lift": dict(bar=(0, R_PL + 34), knee=(24, 178), hip=(-110, 290), sh=(12, 468), head=(64, 530)),
    # errore che si allarga: il bilanciere slitta avanti
    "slide": dict(bar=(105, R_PL + 22), knee=(46, 170), hip=(-92, 318), sh=(150, 420), head=(206, 455)),
}


def pose_mix(a, b, u):
    A, B = POSES[a], POSES[b]
    return {n: lerp_pt(A[n], B[n], u) for n in A}


def draw_fig(im, o, s, pose, alpha=1.0, block=0, com=None, band=None, plate_col=None):
    """o = (x, y) a schermo della meta' piede sul pavimento; s = scala. block = altezza del rialzo sotto i piedi
    (il bilanciere resta a terra). com = x locale del baricentro. band = (anchor_x, alpha) elastico."""
    def X(p, lift=0):
        return (o[0] + p[0] * s, o[1] - (p[1] + lift) * s)
    al = int(255 * alpha)
    bar = X(pose["bar"])
    ankle, heel, toe = X((-14, 22 + block)), X((-70, block)), X((70, block))
    knee, hip, sh, head = X(pose["knee"], block), X(pose["hip"], block), X(pose["sh"], block), X(pose["head"], block)
    box = (o[0] - 420 * s, o[1] - 640 * s, o[0] + 470 * s, o[1] + 30 * s)

    def fn(d, P_, ss):
        wl = lambda pts, w, c=WH, a=al: d.line([P_(*p) for p in pts], fill=c + (a,), width=max(int(w * s), 2) * ss,
                                               joint="curve")
        # pavimento
        wl([X((-330, 0)), X((400, 0))], 4, WH, int(al * 0.5))
        if block:
            x0, y0 = X((-120, block))
            x1, y1 = X((95, 0))
            d.rectangle([P_(x0, y0), P_(x1, y1)], outline=k.ORANGE + (al,), width=max(int(5 * s), 2) * ss)
        if band:   # elastico agganciato sotto i piedi e passato SOPRA il bilanciere (Manuel 17/12)
            ax, ba = band
            anc = X((ax, block))
            rb = 22 * s
            ca = int(al * ba)
            w_ = max(int(9 * s), 2) * ss
            d.line([P_(*anc), P_(bar[0] - rb, bar[1])], fill=k.ORANGE + (ca,), width=w_)
            d.line([P_(*anc), P_(bar[0] + rb, bar[1])], fill=k.ORANGE + (ca,), width=w_)
            d.arc([P_(bar[0] - rb, bar[1] - rb), P_(bar[0] + rb, bar[1] + rb)], start=180, end=360,
                  fill=k.ORANGE + (ca,), width=w_)
        # disco (dietro le gambe)
        pc = plate_col or WH
        d.ellipse([P_(bar[0] - R_PL * s, bar[1] - R_PL * s), P_(bar[0] + R_PL * s, bar[1] + R_PL * s)],
                  outline=pc + (al,), width=max(int(6 * s), 2) * ss)
        d.ellipse([P_(bar[0] - 16 * s, bar[1] - 16 * s), P_(bar[0] + 16 * s, bar[1] + 16 * s)], fill=pc + (al,))
        # corpo
        wl([heel, toe], 12)
        wl([ankle, knee, hip], 15)
        wl([hip, sh], 17)
        wl([sh, bar], 10)
        r = 36 * s
        d.ellipse([P_(head[0] - r, head[1] - r), P_(head[0] + r, head[1] + r)], outline=WH + (al,),
                  width=max(int(9 * s), 2) * ss)
        if com is not None:
            c = X((com, 300 + block))
            cr = 17 * s
            d.ellipse([P_(c[0] - cr - 5, c[1] - cr - 5), P_(c[0] + cr + 5, c[1] + cr + 5)], fill=WH + (al,))
            d.ellipse([P_(c[0] - cr, c[1] - cr), P_(c[0] + cr, c[1] + cr)], fill=k.ORANGE + (al,))
    k.aa(im, box, fn)
    return dict(bar=bar, sh=sh, hip=hip, X=X)


# ------------------------------------------------------------------ geometrie sui video (fotogramma 1080x1920)
# IMG_6528 a 14,6 s (setup): tibia vicina (fronte) 298,1335 -> 318,1545; presa sul bilanciere 460,1435
FRZ_SS = 14.6
SHIN = ((312, 1335), (331, 1545))
BARV = ((458, 1565), (458, 1250))
FZ0, FZ1, FC = HZ1, 1.75, (420, 1330)
# SR_1: spalla e presa del braccio sinistro (la camera segue: punti misurati ogni ~0,6 s)
SR1_SS = 13.6 - (T[5] - T[4])
SH_KEYS = [(12.1, (208, 962)), (12.6, (208, 946)), (13.1, (190, 915)), (13.6, (200, 808)), (14.0, (231, 669)),
           (14.4, (262, 608)), (14.8, (285, 577))]                       # spalla (braccio sinistro, ben visibile)
HAND_KEYS = [(12.1, (323, 1431)), (12.6, (323, 1423)), (13.1, (305, 1408)), (13.6, (315, 1323)), (14.0, (323, 1254)),
             (14.4, (315, 1208)), (14.8, (323, 1131))]                   # mano sinistra sul bilanciere


def title_180():
    f = k.font(k.F_BI, 120)
    im = Image.new("RGBA", (int(f.getlength("180 KG") + 70), 170), k.ORANGE + (255,))
    ImageDraw.Draw(im).text((im.width / 2, 88), "180 KG", font=f, fill=WH + (255,), anchor="mm")
    return im


def top_layer():
    t180 = title_180()
    lab_tib = [k.label_img("LONTANO", k.BLACK, size=44, padx=22), k.label_img("DALLA TIBIA", k.ORANGE, size=44, padx=22)]
    lab_sp = k.label_img("SPALLA AVANTI", k.BLACK, size=48, padx=24)
    lab_com = k.label_img("BARICENTRO", k.ORANGE, size=46, padx=24)
    lab_fermo = k.label_img("FERMO IN INCASTRO", k.ORANGE, size=36, padx=20)
    lab_ri = k.label_img("STACCO DA RIALZO", k.BLACK, size=32, padx=18)
    lab_el = k.label_img("+ ELASTICO", k.ORANGE, size=32, padx=18)
    lab_sn = [k.label_img("SE NON SPINGI,", k.BLACK, size=32, padx=18),
              k.label_img("TI BUTTA AVANTI", k.ORANGE, size=32, padx=18)]

    def fn(im, t):
        if t < T[2]:                                       # 1-2) gara a tutto schermo (180 nullo, tempo reale)
            fr = TOP.frame("hook", G28, HOOK_SS, 0.0)
            z = lerp(HZ0, HZ1, k.ease(t / T[2]))
            im.paste(k.zoom(fr, z, HC), (0, 0))
            k.put(im, t180, 540, 330, 1)
        elif t < T[3]:                                     # 3) split: allenamento, alzata intera
            fr = TOP.frame("sr3", SR3, 7.45, T[2])
            im.paste(fr.crop((0, 60, 1080, 1020)), (0, 0))
        elif t < T[4]:                                     # 4) fermo immagine del setup in gara + linee
            fr = TOP.still(G28, FRZ_SS)
            u = t - T[3]
            z = lerp(FZ0, FZ1, k.ease(u / 0.6))
            c = lerp_pt(HC, FC, k.ease(u / 0.6))
            im.paste(k.zoom(fr, z, c), (0, 0))
            M = lambda p: k.map_pt(p, z, c)
            if u < 0.12:                                   # lampo bianco leggero sul fermo
                im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(90 * (1 - u / 0.12)))))
            pen_line(im, M(SHIN[0]), M(SHIN[1]), k.ease((u - 0.55) / 0.4), WH, 9)
            pen_line(im, M(BARV[0]), M(BARV[1]), k.ease((u - 0.95) / 0.45), k.ORANGE, 9, dash=22)
            gy = 1440
            gap_arrow(im, M((323, gy)), M((458, gy)), k.ease((u - 1.45) / 0.35))
            if u > 1.5:
                s = k.pop((u - 1.5) / 0.28)
                k.put(im, lab_tib[0], 780, 1000, s)
                k.put(im, lab_tib[1], 780, 1066, s)
        elif t < T5B_ANIM:                                 # 5) SR_1: spalla davanti al bilanciere, poi stacca
            st = SR1_SS + (t - T[4])
            fr = TOP.frame("sr1", SR1, SR1_SS, T[4])
            im.paste(fr, (0, 0))
            sh, hd = track(SH_KEYS, st), track(HAND_KEYS, st)
            u = t - T[4]
            if t < T[5]:
                pen_line(im, sh, (sh[0], 1640), k.ease((u - 0.2) / 0.45), WH, 8, dash=20)
                if u > 0.55:
                    gap_arrow(im, (sh[0] + 6, hd[1]), (hd[0] - 6, hd[1]), k.ease((u - 0.6) / 0.3))
                    k.put(im, lab_sp, 760, 660, k.pop((u - 0.6) / 0.28))
            else:                                          # stacca: freccia del bilanciere che scivola avanti
                v = t - T[5]
                pen_line(im, sh, (sh[0], 1640), 1, WH, 8, dash=20, glow=False)
                a = (hd[0] + 10, hd[1])
                b = (hd[0] - 190, hd[1] + 40)

                def fa(d, P_, ss, pr=k.ease((v - 0.1) / 0.45)):
                    k.arrow(d, P_, ss, [a, b], pr, color=(0, 0, 0), width=19, head=48, accent=(0, 0, 0))
                    k.arrow(d, P_, ss, [a, b], pr, color=k.ORANGE, width=13, head=42, accent=k.ORANGE)
                k.aa(im, (b[0] - 70, a[1] - 80, a[0] + 60, b[1] + 80), fa)
        elif t < T[6]:                                     # 5 fine) animazione del baricentro
            u = (t - T5B_ANIM) / (T[6] - T5B_ANIM)
            v = k.ease((u - 0.15) / 0.55)
            pose = pose_mix("bad", "slide", v)
            o, s = (520, 1120), 1.35
            g = draw_fig(im, o, s, pose, com=lerp(10, 112, v))
            mid = g["X"]((0, 0))
            pen_line(im, (mid[0], mid[1] + 10), (mid[0], mid[1] - 640 * s * 0.85), k.ease(u / 0.3), WH, 5,
                     dash=18, glow=False)
            c = g["X"]((lerp(10, 112, v), 300))
            k.put(im, lab_com, c[0] + 230, c[1] + 40, k.pop((u - 0.1) / 0.3))
        elif t < T[7]:                                     # 7) split: fermo in incastro, timer 2 s
            ImageDraw.Draw(im).rectangle([0, 0, 1080, 960], fill=DARKC)
            u = t - T[6]
            up = k.ease((u - 0.35) / 0.4)
            pose = pose_mix("good", "lift", up)
            draw_fig(im, (380, 830), 0.55, pose)   # sotto il titolo SALVALO (300-470)
            tu = (u - 0.75) / 1.4                          # il timer si riempie (2 s di fermo, accelerati)
            if u > 0.6:
                def ft(d, P_, ss):
                    ring(d, P_, ss, (790, 610), 66, tu, k.ORANGE, 10)
                k.aa(im, (710, 530, 870, 690), ft)
                f = k.font(k.F_BI, 64)
                tx = Image.new("RGBA", (200, 90), (0, 0, 0, 0))
                ImageDraw.Draw(tx).text((100, 45), "2 s", font=f, fill=WH + (255,), anchor="mm")
                k.put(im, tx, 790, 612, k.pop((u - 0.6) / 0.28))
            k.put(im, lab_fermo, 790, 740, k.pop((u - 0.1) / 0.28))
        elif t < T_BR:                                     # 8-9) rialzo + elastico a tutto schermo
            o, s = (560, 1190), 1.12
            if t < T[8]:
                u = t - T[7]
                pose = POSES["good"]
                eb = k.ease((u - 1.25) / 0.4)              # "con l'elastico": l'elastico si aggancia
                draw_fig(im, o, s, pose, block=34, band=(48, eb) if eb > 0 else None)
                k.put(im, lab_ri, 240, 700, k.pop((u - 0.1) / 0.28))
                if u > 1.25:
                    k.put(im, lab_el, 240, 756, k.pop((u - 1.25) / 0.28))
            else:
                u = t - T[8]
                up = k.ease((u - 0.2) / 0.5)
                fail = k.ease((u - 1.35) / 0.4)           # "ti butta in avanti"
                pose = pose_mix("good", "lift", up) if fail <= 0 else pose_mix("lift", "slide", fail)
                g = draw_fig(im, o, s, pose, block=34, band=(48, 1))
                if fail > 0:
                    b = g["bar"]
                    a2 = (b[0] + 40, b[1] - 170)

                    def fa(d, P_, ss, pr=fail):
                        k.arrow(d, P_, ss, [(a2[0] - 120, a2[1]), (a2[0] + 90, a2[1])], pr, color=k.ORANGE,
                                width=13, head=40, accent=k.ORANGE)
                    k.aa(im, (a2[0] - 160, a2[1] - 60, a2[0] + 160, a2[1] + 60), fa)
                    s2 = k.pop((u - 1.35) / 0.28)
                    k.put(im, lab_sn[0], 240, 700, s2)
                    k.put(im, lab_sn[1], 240, 756, s2)
                else:
                    k.put(im, lab_ri, 240, 700, 1)
                    k.put(im, lab_el, 240, 756, 1)
        else:                                              # ponte: la gara subito prima del primo fotogramma
            fr = TOP.frame("bridge", G28, HOOK_SS - BR, T_BR)
            im.paste(k.zoom(fr, HZ0, HC), (0, 0))
            k.put(im, t180, 540, 330, 1)
        if SPLIT(t):
            ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return fn


def save_title():
    """Dal fermo alla fine (non nel ponte): riquadro arancio x 90-990, y 300-470, 2 righe + segnalibro che si
    riempie con un tap (Manuel 17/12)."""
    f = k.font(k.F_BI, 54)
    box = Image.new("RGBA", (900, 170), k.ORANGE + (255,))
    d = ImageDraw.Draw(box)
    for i, ln in enumerate(("SALVALO: TI SERVIRÀ", "AL PROSSIMO STACCO")):
        d.text((540, 54 + i * 64), ln, font=f, fill=WH + (255,), anchor="mm")
    taps = [T[6] + 0.4, T_END - 1.5]
    BM = (125, 85)                                      # centro del segnalibro dentro il riquadro

    def mark(filled, sc):
        def fn(d2, P_, ss):
            w, h = 30 * sc, 44 * sc
            cx, cy = BM
            pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h - 22 * sc), (cx - w, cy + h)]
            if filled:
                d2.polygon([P_(*p) for p in pts], fill=WH + (255,))
            d2.line([P_(*p) for p in pts + [pts[0]]], fill=WH + (255,), width=int(8 * sc) * ss, joint="curve")
        return fn

    def fn(im, t):
        if not (T[6] <= t < T_BR):
            return
        lay = box.copy()
        filled = t >= taps[0]
        sc = 1.0
        for tp in taps:
            v = t - tp
            if 0 <= v < 0.35:
                sc = 1 + 0.18 * math.sin(math.pi * v / 0.35)          # rimbalzo
        k.aa(lay, (BM[0] - 70, BM[1] - 80, BM[0] + 70, BM[1] + 80), mark(filled, sc))
        for tp in taps:                                            # cerchio del tap che si allarga e sparisce
            v = t - tp
            if 0 <= v < 0.45:
                r = 20 + 70 * k.ease_out(v / 0.45)
                al = int(230 * (1 - v / 0.45))

                def fc(d2, P_, ss, r=r, al=al):
                    d2.ellipse([P_(BM[0] - r, BM[1] - r), P_(BM[0] + r, BM[1] + r)], outline=WH + (al,),
                               width=6 * ss)
                k.aa(lay, (BM[0] - 95, BM[1] - 95, BM[0] + 95, BM[1] + 95), fc)
        k.put(im, lay, 540, 385, k.pop((t - T[6]) / 0.28))
    return fn, taps


def cta_img():
    f = k.font(k.F_BI, 30)      # Manuel 17/12: "COMMENTA STACCO: TI MANDO LE 2 VARIANTI"
    parts = [("COMMENTA STACCO: ", k.ORANGE), ("TI MANDO LE 2 VARIANTI", WH)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 44), 64), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 22
    for p, c in parts:
        d.text((x, 33), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


def cta():
    img = cta_img()
    assert img.width <= 780, img.width

    def fn(im, t):
        if T_CTA <= t < T_BR:
            k.put(im, img, 510, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def sub_y(t):
    if SPLIT(t):
        return 870
    if t < T[2] or t >= T_BR:
        return 1450 if t < T_CTA else 1300
    if T[3] <= t < T5B_ANIM:
        return 380                    # fermo e SR_1: in basso ci sono linee, mani e bilanciere
    return 1300


def build():
    pages = vo.kara_pages(VOICE, TRJ)
    for gt in T[1:-1]:      # la prima pagina di ogni frase parte con la voce
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    # ultima frase: l'ASR non sente "in" di "in spinta" e sballa il karaoke -> tempi dalla ritrascrizione dell'uscita
    last = [p for p in pages if p[0][0] == "se"][0]
    fix = iter([17.07, 17.24, 17.40, 17.62, 17.72, 18.27, 18.36, 18.66, 18.75])
    last[:] = [(w, next(fix) if tt is not None else None) for w, tt in last]
    st, taps = save_title()
    L = [top_layer(), cta(), st, vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=980, first_from=0.0)]
    sw = 0.06
    sfx = [(T[2] - 0.05, "swoosh", sw), (T[3], "comparsa", 0.10), (T[3] + 0.55, "disegno", 0.07),
           (T[3] + 1.5, "pop", 0.12), (T[4] - 0.05, "swoosh", sw), (T[4] + 0.6, "pop", 0.10),
           (T[5] + 0.1, "trascina", 0.08), (T5B_ANIM - 0.05, "swoosh", sw), (T[6] - 0.05, "swoosh", sw), (T[6] + 0.05, "pop", 0.12),
           (taps[0], "pop", 0.05), (taps[1], "pop", 0.05),
           (T[6] + 0.75, "tick", 0.06), (T[7] - 0.05, "swoosh", sw), (T[7] + 0.1, "pop", 0.10),
           (T[7] + 1.3, "pop", 0.10), (T[8] + 1.35, "trascina", 0.09), (T_CTA, "pop", 0.14),
           (T_BR - 0.05, "swoosh", sw)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "hook_ss", round(HOOK_SS, 2), "ponte", round(T_BR, 2))
    out = f"{OUT}/elia_stacco.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2]),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=46, cols=10)


if __name__ == "__main__":
    if sys.argv[1:] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2), {f"T{i}": round(x, 2) for i, x in enumerate(T)})
    else:
        build()
