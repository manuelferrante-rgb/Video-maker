#!/usr/bin/env python3
"""Reel "Infortunio" (06/12/2026, trial muto: la musica la mette Manuel). Brief in chat + projects/infortunio_reel.md.
Stile preso dal reel di riferimento (atleta a terra, 💔, scritte corte), nessuna sua clip o frase.
15 s, nessun parlato, nessun sottotitolo: scritte bianche Inter ExtraBold con bordo nero, centrate a y ~760, una alla
volta; 3 punti della riabilitazione nei riquadri del brand; tagli secchi; sfx leggerissimo solo sulla caduta.
Loop: il ponte finale e' lo stesso squat della caduta (IMG_7840 3,9 -> 5,9) che si collega al primo fotogramma (5,9)."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_infortunio"
V = lambda n: f"{S}/IMG_{n}.MOV"
OUT = "/home/user/Video-maker/out/infortunio"
TOTAL = 15.0
RISE_SS, RISE_D = 1.35, 2.15       # intro (Manuel 06/12, 2a): parte da dove si spezza la schiena (dopo la risalita)
FOLD_SS = 5.9                      # taglio secco: si piega in avanti e il bilanciere si appoggia sulle sicure

REHAB = [("9410", 1.0), ("9414", 21.0), ("9461", 0.5), ("9464", 39.07), ("9469", 1.77), ("9473", 18.07)]
RD = 5.0 / len(REHAB)              # ~0,83 s l'una


def shots():
    sh = [dict(t0=0.0, t1=RISE_D, src=V("7840"), ss=RISE_SS),
          dict(t0=RISE_D, t1=3.0, src=V("7840"), ss=FOLD_SS)]
    for i, (n, ss) in enumerate(REHAB):
        sh.append(dict(t0=3.0 + i * RD, t1=3.0 + (i + 1) * RD, src=V(n), ss=ss))
    sh += [dict(t0=8.0, t1=9.0, src=V("9605"), ss=5.8),          # good morning
           dict(t0=9.0, t1=10.0, src=V("9609"), ss=1.8),         # split squat sulla bosu
           dict(t0=10.0, t1=11.0, src=V("9126"), ss=14.0),       # ritorno al carico: risale dalla buca
           dict(t0=11.0, t1=13.0, src=V("9299"), ss=2.9),        # squat che sale forte
           dict(t0=13.0, t1=TOTAL, src=V("9126"), ss=8.3)]   # ponte: scende in buca e risale in piedi -> si riparte da in piedi
    return sh


# ------------------------------------------------------------------ scritte
YC = 760
F_EB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
EMOJI_F = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI_F, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def text_em(txt, size, em=None, maxw=960):
    """text_img di tl_kit (bianco, bordo nero, *parola* arancio) + emoji Noto in fondo all'ultima riga."""
    im = k.text_img(txt, size=size, maxw=maxw)
    if not em:
        return im
    f = ImageFont.truetype(F_EB, size)
    last = txt.split("\n")[-1].replace("*", "")
    lw = f.getlength(last)
    s = int(size * 1.05)
    e = emoji(em, s)
    out = Image.new("RGBA", (im.width + s + 20, im.height), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0))
    n = len(txt.split("\n"))
    lh = size * 1.12 + 8
    x = (im.width + lw) / 2 + 12
    y = 7 + 12 + (n - 1) * lh + (size * 1.1 - s) / 2
    out.alpha_composite(e, (int(x), int(y)))
    # ricentra: tolgo lo spazio vuoto a destra se l'emoji non arriva al bordo
    return out.crop(out.getbbox())


def still(img, t0, t1, cx=540, cy=YC):
    return k.popped(img, t0, t1, cx, cy, dur_out=0.001, still=True)


def point_img(n, txt):
    num = k.label_img(str(n), k.ORANGE, size=52, padx=22)
    lab = k.label_img(txt, k.BLACK, size=46, padx=22, h=num.height)
    im = Image.new("RGBA", (num.width + lab.width, num.height), (0, 0, 0, 0))
    im.alpha_composite(num, (0, 0)); im.alpha_composite(lab, (num.width, 0))
    return im


POINTS = [(3.5, "SOSTEGNO DELLA COLONNA"), (4.9, "OBLIQUI E LOMBARE ALLUNGATI"), (6.3, "CARICO CHE TORNA PIANO")]


def points():
    imgs = [point_img(i + 1, t) for i, (_, t) in enumerate(POINTS)]
    x0 = 60      # lista in basso a sinistra (y 1300-1530): nelle 6 clip la testa sta sopra, mai coperta

    def fn(im, t):
        if not (3.0 <= t < 8.0):
            return
        for i, ((t_in, _), img) in enumerate(zip(POINTS, imgs)):
            if t >= t_in:
                k.put(im, img, x0 + img.width / 2, 1300 + i * 115, k.pop((t - t_in) / 0.25))
    return fn


KG180 = k.label_img("180 KG", k.ORANGE, size=64, padx=26)


def layers():
    return [
        still(KG180, 0.0, 3.0, 60 + KG180.width / 2, 300),
        still(text_em("6 singole a *210* *kg.*", 78), 0.0, 1.1),
        still(text_em("Una settimana dopo, a 180,\nla schiena *si* *blocca*", 70, "💔"), 1.1, 3.0),
        still(text_em("UN MESE DI RIABILITAZIONE", 60), 3.0, 8.0, 540, 275),
        points(),
        still(text_em("Oggi si *riparte.*", 84), 8.0, 11.0),
        still(text_em("Commenta *SCHIENA*:\nti mando gli esercizi\nche ho fatto", 70, "📩"), 11.0, 14.3),
        still(k.text_img("sempre con il via libera del tuo fisioterapista", size=38, maxw=960), 11.0, 14.3, 540, 960),
    ]


SFX = [(RISE_D + 0.5, "hit", 0.05)]       # solo sulla caduta, leggerissimo

if __name__ == "__main__":
    out = f"{OUT}/infortunio.mp4"
    k.build(out, TOTAL, shots(), layers(), SFX, sfx_target=-32.0, cut_swoosh=0)
