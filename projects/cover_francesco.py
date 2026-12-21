#!/usr/bin/env python3
"""Copertine "Il percorso di Francesco" (21/12/2026, 2a richiesta di Manuel: "un paio di foto luminose di Francesco,
muscle up e dip; il percorso di Francesco, come gestire un ragazzo giovane; magari un disegno di basi; tre opzioni").
Nei girati non c'e' un muscle up: al suo posto la trazione col mento sopra la sbarra (f5 18,7). Dip: f3 7,6.
Foto schiarite (eq). Disegno "BASI" = muretto di mattoni a linee bianche con la fila di base arancio.
A = due foto affiancate + titolo + muretto; B = dip a tutto schermo + trazione in riquadro + titolo sopra il muretto;
C = Manuel scontornato (parlato 56,5, sorride) + le due foto in alto + titolo + muretto. Testi entro y 1550."""
import inspect, math, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import tl_kit as k
import cover_eli_martina as ce

W, H = 1080, 1920
D = "/home/user/Video-maker/out/francesco"
S = "/home/user/Video-maker/src_francesco"
PARLATO = f"{S}/IMG_0110.MOV"
DARK = (14, 16, 20)
WH = (255, 255, 255)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
T_FACE = 56.5
BRIGHT = {"f5": "eq=brightness=0.06:gamma=1.35:saturation=1.1", "f3": "eq=brightness=0.03:gamma=1.15:saturation=1.08"}

_src = inspect.getsource(ce.cutout).replace('f"{R}/src_30nov/parlato.MOV"', "PARLATO")
_ns = dict(ce.__dict__, PARLATO=PARLATO)
exec(_src, _ns)
cutout = _ns["cutout"]


def grab(name, t, mirror=False):
    vf = f"{BRIGHT[name]},scale={W}:{H}:flags=lanczos" + (",hflip" if mirror else "") + ",unsharp=5:5:0.6"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{S}/{name}.mp4", "-frames:v", "1", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1).copy()


def region(img, cx, cy, w, h, out_w, out_h):
    """Ritaglio w x h centrato su (cx, cy) (dentro il fotogramma), portato a out_w x out_h."""
    x0 = min(max(cx - w / 2, 0), W - w)
    y0 = min(max(cy - h / 2, 0), H - h)
    return img.resize((out_w, out_h), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def framed(img, angle=0.0, border=14):
    """Foto con bordo bianco arrotondato e ombra (tipo foto appesa), ruotata."""
    w, h = img.size
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=22, fill=WH + (255,))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    card.paste(img, (border, border), m)
    pad = 40
    sh = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad + 8, pad + 14, pad + card.width + 8, pad + card.height + 14], radius=22,
                                         fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(card, (pad, pad))
    return sh.rotate(angle, resample=Image.BICUBIC, expand=True)


def box(im, txt, cx, y, size, bg, fg=WH, pad=(30, 18), maxw=1000):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    assert w <= maxw, (txt, w)
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


def small(im, txt, cx, y, size=52):
    ft = ImageFont.truetype(FB, size)
    ImageDraw.Draw(im).text((cx, y), txt, font=ft, fill=WH + (255,), anchor="mt", stroke_width=5,
                            stroke_fill=(0, 0, 0))
    l, t, r, b = ft.getbbox(txt)
    return y + b - t + 12


def title(im, y):
    """IL PERCORSO DI (piccolo) / FRANCESCO (nero, grande) / COME GESTIRE / UN RAGAZZO GIOVANE (arancio, 2 righe)."""
    y = small(im, "IL PERCORSO DI", W / 2, y)
    y = box(im, "FRANCESCO", W / 2, y, 120, (0, 0, 0), pad=(36, 20))
    y = box(im, "COME GESTIRE", W / 2, y, 58, k.ORANGE, pad=(26, 12))
    return box(im, "UN RAGAZZO GIOVANE", W / 2, y - 2, 58, k.ORANGE, pad=(26, 12))


def basi(im, cx, ytop, width=700, rows=2, label=True):
    """Fondamenta a linee: sopra mattoncini sfalsati bianchi, sotto una base arancio piena con scritto BASI."""
    bh, gap = 54, 10
    n = 4
    bw = (width - (n - 1) * gap) / n
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0 = cx - width / 2
    ybase = ytop + (rows - 1) * (bh + gap)

    def fn(d, P_, ss):
        for r in range(rows - 1):
            y1 = ytop + r * (bh + gap)
            off = 0 if r % 2 == 0 else bw / 2 + gap / 2
            cnt = n if r % 2 == 0 else n - 1
            for i in range(cnt):
                xa = x0 + off + i * (bw + gap)
                d.rounded_rectangle([P_(xa, y1), P_(xa + bw, y1 + bh)], radius=8 * ss, fill=(0, 0, 0, 120),
                                    outline=WH + (255,), width=5 * ss)
        d.rounded_rectangle([P_(x0 - 20, ybase), P_(x0 + width + 20, ybase + bh + 16)], radius=10 * ss,
                            fill=k.ORANGE + (255,), outline=WH + (255,), width=5 * ss)
    k.aa(lay, (x0 - 40, ytop - 20, x0 + width + 40, ybase + bh + 40), fn)
    im.alpha_composite(lay)
    if label:
        ft = ImageFont.truetype(FB, 58)
        ImageDraw.Draw(im).text((cx, ybase + (bh + 16) / 2 + 2), "BASI", font=ft, fill=WH + (255,), anchor="mm")
    return ybase + bh + 16


def dark_fade(im, y0, y1):
    fade = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    for i in range(y1 - y0):
        fd.line([(0, i), (W, i)], fill=DARK + (int(255 * (i / (y1 - y0 - 1)) ** 1.4),))
    im.alpha_composite(fade, (0, y0))
    ImageDraw.Draw(im).rectangle([0, y1, W, H], fill=DARK + (255,))


def save(im, name):
    im = im.convert("RGB")
    im.save(f"{D}/{name}.jpg", quality=95)
    im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/{name}_griglia.jpg", quality=92)


PULL = grab("f5", 18.7)          # mento sopra la sbarra
DIP = grab("f3", 7.6)            # dip in chiusura, palestra chiara

# ---------------------------------------------------------------- A: due foto affiancate
im = Image.new("RGBA", (W, H), DARK + (255,))
# Manuel 21/12: nell'anteprima della griglia (y 240-1680) le facce erano tagliate -> foto piu' in basso (da y 220),
# trazione presa piu' in alto (testa ~ y 460, dip ~ y 510)
TOPY = 220
im.paste(region(PULL, 540, 680, 480, 1130, 537, 1260), (0, TOPY))
im.paste(region(DIP, 470, 1000, 560, 1310, 537, 1260), (543, TOPY))
top = Image.new("RGBA", (W, 120), (0, 0, 0, 0))                   # attacco morbido col fondo scuro in alto
td = ImageDraw.Draw(top)
for i in range(120):
    td.line([(0, i), (W, i)], fill=DARK + (int(255 * (1 - i / 119) ** 1.5),))
im.alpha_composite(top, (0, TOPY))
ImageDraw.Draw(im).rectangle([537, TOPY, 542, 1260], fill=k.ORANGE)
dark_fade(im, 880, 1260)
y = title(im, 1030)
basi(im, W / 2, y + 30, width=700, rows=2)
print("A: titolo fino a", y)
save(im, "copertina_francesco_A")

# ---------------------------------------------------------------- B: dip a tutto schermo + trazione in riquadro
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(region(DIP, 430, 1000, 820, 1460, W, 1700).crop((0, 0, W, 1700)), (0, 0))
dark_fade(im, 1000, 1700)
card = framed(region(PULL, 540, 700, 560, 820, 360, 527), angle=-6)
im.alpha_composite(card, (W - card.width + 10, 230))
y = title(im, 1080)
basi(im, W / 2, y + 28, width=640, rows=2)
print("B: titolo fino a", y)
save(im, "copertina_francesco_B")

# ---------------------------------------------------------------- C: Manuel + le due foto
im = Image.new("RGBA", (W, H), (28, 31, 38, 255))
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))                      # fondo scuro con un alone caldo dietro Manuel
gd = ImageDraw.Draw(g)
for r in range(700, 0, -20):
    gd.ellipse([W / 2 - r, 760 - r, W / 2 + r, 760 + r], fill=(232, 102, 44, int(36 * (1 - r / 700))))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
c1 = framed(region(PULL, 540, 700, 560, 820, 300, 439), angle=7)
c2 = framed(region(DIP, 430, 900, 600, 880, 300, 440), angle=-7)
im.alpha_composite(c2, (-20, 250))
im.alpha_composite(c1, (W - c1.width + 20, 250))
fgc, alpha = cutout(T_FACE)
rgba = np.dstack([fgc[..., ::-1], alpha * 255]).astype(np.uint8)
man = Image.fromarray(rgba, "RGBA")
s = 0.56
man = man.resize((int(man.width * s), int(man.height * s)), Image.LANCZOS)
a = np.array(man).astype(np.float32)
a[..., 3] *= np.clip((man.height - np.arange(man.height)) / 240.0, 0, 1)[:, None]
man = Image.fromarray(a.astype(np.uint8), "RGBA")
CHIN = 1260 * s                       # 56,5: ricci da y ~180, occhi ~660, bocca ~930, mento ~1260
im.alpha_composite(man, (int(W / 2 - man.width / 2), int(1075 - CHIN)))
y = title(im, 1060)
basi(im, W / 2, y + 28, width=640, rows=2)
print("C: titolo fino a", y)
save(im, "copertina_francesco_C")
