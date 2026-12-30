#!/usr/bin/env python3
"""Reel "Elia: 145 kg di squat" (30/12/2026). Brief: projects/brief_editor_elia_road200.md, sez. 4.
Parlato IMG_0143 (`src_30dic/p_elia.mov`). Video in `src_30dic/`: e145 = gara (elia145.mp4 con i doppi tolti, 30 fps,
1080x1920: buca 21,7, in piedi 23,3), v6 = Elia vecchio (dischi verdi), v3 = Elia nuovo (luce blu).
Apre sulla risalita dalla buca (21,7), chiude sulla discesa (fino a 21,7): loop continuo."""
import math, os, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont, ImageOps

S = "/home/user/Video-maker/src_30dic"
P = f"{S}/p_elia.mov"
OUT = "/home/user/Video-maker/out/elia_squat"
TRJ = {P: f"{OUT}/tr.json"}
GARA, OLD, NEW = f"{S}/e145.mp4", f"{S}/v6.mp4", f"{S}/v3.mp4"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WH, OR, RED = k.WHITE, k.ORANGE, (225, 35, 35)
SPEED = 1.1


def prepare():
    """Registrazione schermo: via i fotogrammi doppi, 30 fps regolari, stop prima delle icone play/muto (~24 s)."""
    if not os.path.exists(GARA):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/elia145.mp4", "-t", "24.2", "-vf",
                        "mpdecimate,fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
                        "crop=1080:1920,setsar=1", "-c:v", "libx264", "-crf", "15", "-an", GARA], check=True)


PIECES = [
    (P, 9.41, 11.38, "145 kg di squat | per Elia."),
    (P, 17.33, 18.75, "Prima il suo squat | era così."),
    (P, 26.10, 29.03, "Usciva dal rack | in fretta, | non prendeva | l'aria giusta"),
    (P, 30.31, 32.21, "e non scaricava bene | il peso a terra."),
    (P, 35.98, 39.70, "Abbiamo sistemato | un passaggio alla volta: | prima la solidità, | poi i chili."),
    (P, 50.12, 51.36, "Commenta SQUAT"),
    (P, 53.25, 55.03, "e ti mando i passaggi | che abbiamo usato."),
    (P, 62.30, 63.71, "Così sono arrivati..."),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12)
T = [g[0] for g in vo.groups(VOICE)] + [TOTAL]
T1, T2, T3, T4, T5, T6, T6b, T7, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s + 0.25, SPEED)     # tempi parola di parakeet in anticipo
T_RACK, T_ARIA, T_PIEDI = rt(26.61), rt(28.13), rt(31.38)
T_CTA = 5.0
BUCA = 21.7
OLD_SS, NEW_SS = 3.0, 11.9
UP = 230                             # v6 e v3 alzati (pavimento specchiato sotto): piedi sopra la CTA


def shift_up(fr, t=None, d=UP):
    im = Image.new("RGB", fr.size)
    im.paste(fr.crop((0, d, k.W, k.H)), (0, 0))
    im.paste(ImageOps.flip(fr.crop((0, k.H - d, k.W, k.H))), (0, k.H - d))
    return im


def shots():
    return [dict(t0=0, t1=T2, src=GARA, ss=BUCA),
            dict(t0=T2, t1=T5, src=OLD, ss=OLD_SS, pre=shift_up),
            dict(t0=T5, t1=T6, src=NEW, ss=NEW_SS, pre=shift_up),
            dict(t0=T6, t1=T7, src=GARA, ss=14.2),
            dict(t0=T7, t1=T_END, src=GARA, ss=BUCA - (T_END - T7), nosw=True)]


def track(tab, s):
    if s <= tab[0][0]:
        return tab[0][1]
    for (s0, p0), (s1, p1) in zip(tab, tab[1:]):
        if s <= s1:
            u = (s - s0) / (s1 - s0)
            return tuple(a + (b - a) * u for a, b in zip(p0, p1))
    return tab[-1][1]


# punti misurati (coordinate 1080x1920 del video, prima dell'alzata UP)
HUB = [(3.4, (918, 427)), (3.9, (918, 502)), (4.4, (932, 583)), (4.9, (945, 680)), (5.4, (950, 748)),
       (5.9, (945, 700)), (6.4, (932, 612)), (6.9, (926, 535)), (7.4, (932, 440))]
BELLY = [(5.4, (640, 1050)), (5.9, (640, 1065)), (6.4, (655, 1000)), (6.9, (670, 1000)), (7.4, (640, 970))]
FEET = (650, 1525)
TD = 0.17                            # i fotogrammi misurati (filtro fps) sono ~0,17-0,25 s piu' avanti dell'etichetta
BAR = [(11.9, (967, 427)), (12.27, (940, 600)), (12.64, (913, 783)), (13.01, (891, 958)), (13.38, (875, 1012)),
       (13.75, (864, 886)), (14.12, (864, 824)), (14.49, (869, 759)), (14.86, (864, 648)), (15.23, (872, 508))]


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def big_number(txt, size=170):
    return k.text_img(txt, size=size, fpath=k.F_BI, stroke=10)


def number(img, t_out, total, y=385):
    """Numero grande dal primo fotogramma; rientra negli ultimi 0,2 s cosi' il loop non salta."""
    def fn(im, t):
        a = 1 - k.ease((t - t_out + 0.15) / 0.15) if t < t_out else k.ease((t - total + 0.2) / 0.17)
        k.put(im, img, 540, y, 1, a)
    return fn


def cta_layer(img, t0, total, y=1400, pulse=None):
    def fn(im, t):
        if t0 <= t:
            s = k.pop((t - t0) / 0.3)
            if pulse and 0 <= t - pulse < 0.4:
                s *= 1 + 0.07 * math.sin(math.pi * (t - pulse) / 0.4)
            k.put(im, img, 540, y, s, 1 - k.ease((t - total + 0.2) / 0.17))
    return fn


def cta_img():
    f1, f2 = k.font(k.F_BI, 58), k.font(k.F_BI, 46)
    w1 = f1.getlength("COMMENTA SQUAT:") + 70
    w2 = f2.getlength("TI MANDO I 3 PASSAGGI")
    w = int(max(w1, w2) + 70)
    im = Image.new("RGBA", (w, 134), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x0 = (w - w1) / 2
    d.text((x0, 40), "COMMENTA SQUAT:", font=f1, fill=OR + (255,), anchor="lm")
    im.alpha_composite(emoji("📩", 54), (int(x0 + w1 - 54), 13))
    d.text((w / 2, 101), "TI MANDO I 3 PASSAGGI", font=f2, fill=WH + (255,), anchor="mm")
    return im


STEPS = [("RACK", T_RACK, 480), ("ARIA", T_ARIA, 585), ("PIEDI A TERRA", T_PIEDI, 690)]
X0 = 60


def step_img(txt, state):
    """Etichetta con pallino: 'x' = errore (rosso), 'v' = sistemato (spunta su arancio)."""
    f = k.font(k.F_BI, 46)
    w = int(f.getlength(txt) + 112)
    im = Image.new("RGBA", (w, 84), k.BLACK + (255,))
    ImageDraw.Draw(im).text((86, 43), txt, font=f, fill=WH + (255,), anchor="lm")

    def dot(d, Q, ss):
        d.ellipse([Q(18, 16), Q(70, 68)], fill=(OR if state == "v" else RED) + (255,))
        if state == "v":
            d.line([Q(31, 43), Q(41, 54), Q(58, 31)], fill=WH + (255,), width=7 * ss, joint="curve")
        else:
            d.line([Q(33, 31), Q(55, 53)], fill=WH + (255,), width=7 * ss)
            d.line([Q(55, 31), Q(33, 53)], fill=WH + (255,), width=7 * ss)
    k.aa(im, (0, 0, 84, 84), dot)
    return im


def connector(im, a, b, u, r=16):
    """Linea bianca dall'etichetta al punto del corpo, con pallino arancio in punta."""
    e = k.ease_out(u)
    x, y = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e

    def draw(d, Q, ss):
        d.line([Q(*a), Q(x, y)], fill=WH + (255,), width=6 * ss)
        d.ellipse([Q(x - r, y - r), Q(x + r, y + r)], fill=OR + (255,), outline=WH + (255,), width=4 * ss)
    k.aa(im, (min(a[0], x) - 30, min(a[1], y) - 30, max(a[0], x) + 30, max(a[1], y) + 30), draw)


def prima():
    tag = k.label_img("PRIMA", OR, size=64, padx=26)
    im_x = [step_img(n, "x") for n, _, _ in STEPS]

    def fn(im, t):
        if not (T2 <= t < T5):
            return
        s = OLD_SS + t - T2
        k.put(im, tag, X0 + tag.width / 2, 355, k.pop((t - T2) / 0.25))
        for i, ((n, t0, y), lab) in enumerate(zip(STEPS, im_x)):
            if t < t0:
                continue
            t1 = STEPS[i + 1][1] if i < 2 else T5
            a = (X0 + lab.width - 4, y)
            if t < t1:
                p = [track(HUB, s - 0.25), track(BELLY, s - 0.25), FEET][i]
                p = (p[0], p[1] - UP)
                if i == 2:       # appoggio: linea a terra sotto i piedi
                    u = k.ease_out((t - t0) / 0.35)

                    def fl(d, Q, ss):
                        d.line([Q(FEET[0] - 150 * u, p[1] + 16), Q(FEET[0] + 150 * u, p[1] + 16)],
                               fill=OR + (255,), width=10 * ss)
                    k.aa(im, (480, p[1], 820, p[1] + 32), fl)
                connector(im, a, p, (t - t0) / 0.3)
            k.put(im, lab, X0 + lab.width / 2, y, k.pop((t - t0) / 0.25))
    return fn


def sistemato():
    """Elia nuovo: le 3 X diventano spunte arancio una alla volta; traiettoria del bilanciere in arancio."""
    im_x, im_v = [step_img(n, "x") for n, _, _ in STEPS], [step_img(n, "v") for n, _, _ in STEPS]
    ts = [T5 + 0.45, T5 + 0.95, T5 + 1.45]
    tag = k.label_img("ADESSO", OR, size=64, padx=26)

    def fn(im, t):
        if not (T5 <= t < T6):
            return
        s = NEW_SS + t - T5
        pts = [track(BAR, NEW_SS + (s - NEW_SS) * i / 40 - TD) for i in range(41)]

        def path(d, Q, ss):
            q = [Q(x, y - UP) for x, y in pts]
            d.line(q, fill=OR + (255,), width=10 * ss, joint="curve")
            x, y = q[-1]
            d.ellipse([x - 16 * ss, y - 16 * ss, x + 16 * ss, y + 16 * ss], fill=OR + (255,), outline=WH + (255,),
                      width=4 * ss)
        if s > NEW_SS + 0.05:
            k.aa(im, (800, 150, 1040, 860), path)
        k.put(im, tag, X0 + tag.width / 2, 355, k.pop((t - T5) / 0.25))
        for (n, _, y), a, b, t0 in zip(STEPS, im_x, im_v, ts):
            lab = b if t >= t0 else a
            v = (t - t0) / 0.3
            k.put(im, lab, X0 + lab.width / 2, y, 1 + 0.1 * math.sin(math.pi * v) if 0 <= v < 1 else 1)
    return fn, ts


def pages():
    pg = vo.kara_pages(VOICE, TRJ, SPEED)
    for p in pg:                        # la prima pagina di ogni frase parte con la voce
        i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= p[i0][1] - g0 <= 0.4:
                p[i0] = (p[i0][0], g0)
    return pg


def build():
    prepare()
    ok, ts = sistemato()
    L = [prima(), ok, number(big_number("145 KG"), T2, TOTAL), cta_layer(cta_img(), T_CTA, TOTAL, pulse=T6 + 0.35),
         vo.kara_layer(pages(), y=lambda t: 1150 if T2 <= t < T5 else 1265, size=74, end=T_END, maxw=940,
                       first_from=0.0)]
    sfx = [(T2, "whoosh", 0.07), (T_RACK, "punto_1", 0.12), (T_ARIA, "punto_2", 0.12), (T_PIEDI, "punto_3", 0.12),
           (T_CTA, "pop", 0.14), (T5, "whoosh", 0.07), (T6, "swoosh", 0.07)] + [(x, "pop", 0.14) for x in ts]
    print([round(x, 2) for x in T], "rack/aria/piedi", round(T_RACK, 2), round(T_ARIA, 2), round(T_PIEDI, 2))
    out = f"{OUT}/elia_squat_145.mp4"
    k.build(out, round(TOTAL * 30) / 30, shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE],
            cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
