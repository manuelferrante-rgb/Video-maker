#!/usr/bin/env python3
"""Copertine "Il percorso di Francesco" (21/12/2026). 1 = brief: Francesco col mento sopra la sbarra (f5 34,3) in alto,
pannello scuro sotto con "IL PERCORSO DI FRANCESCO" (nero) + "4 MESI DI FONDAMENTA" (arancio). 2 = metodo standard: stesso
sfondo + Manuel scontornato dal parlato IMG_0110 a 116,3 s (mezzo sorriso), titolo sotto il mento. Testi entro y 1550."""
import inspect, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tl_kit as k
import cover_eli_martina as ce
import francesco as fr_reel

W, H = 1080, 1920
D = "/home/user/Video-maker/out/francesco"
S = "/home/user/Video-maker/src_francesco"
PARLATO = f"{S}/IMG_0110.MOV"
DARK = (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
T_FACE = 116.3

_src = inspect.getsource(ce.cutout).replace('f"{R}/src_30nov/parlato.MOV"', "PARLATO")
_ns = dict(ce.__dict__, PARLATO=PARLATO)
exec(_src, _ns)
cutout = _ns["cutout"]


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(30, 18)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    assert w <= 980, (txt, w)
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


def background(top_h, c, z):
    cl = k.Clip(f"{S}/f5.mp4", 34.3, 1)
    fr = cl.read().copy()
    cl.close()
    bg = k.zoom(fr, z, c)
    im = Image.new("RGBA", (W, H), DARK + (255,))
    y0 = int(c[1] - top_h / 2) if False else 0
    im.paste(bg.crop((0, 0, W, top_h)), (0, 0))
    fade = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    for i in range(300):
        fd.line([(0, i), (W, i)], fill=DARK + (int(255 * (i / 299) ** 1.3),))
    im.alpha_composite(fade, (0, top_h - 300))
    return im


# ---- 1: senza Manuel
im = background(1260, (570, 820), 1.35)
y = box(im, "IL PERCORSO DI FRANCESCO", W / 2, 1250, 62, (0, 0, 0))
y = box(im, "4 MESI DI FONDAMENTA", W / 2, y, 66, k.ORANGE)
fr_reel.months_bar(im, 10.0, 3.0, y=1500)   # la barra dei 4 mesi del reel, piena
im.convert("RGB").save(f"{D}/copertina_francesco.jpg", quality=95)
im.convert("RGB").crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_francesco_griglia.jpg", quality=92)
print("1: titolo fino a", y)

# ---- 2: con Manuel scontornato
im = background(1420, (640, 820), 1.35)
fgc, alpha = cutout(T_FACE)
rgba = np.dstack([fgc[..., ::-1], alpha * 255]).astype(np.uint8)
man = Image.fromarray(rgba, "RGBA")
s = 0.50
man = man.resize((int(man.width * s), int(man.height * s)), Image.LANCZOS)
a = np.array(man).astype(np.float32)
n = man.height
a[..., 3] *= np.clip((n - np.arange(n)) / 260.0, 0, 1)[:, None]
man = Image.fromarray(a.astype(np.uint8), "RGBA")
CHIN = 1290 * s                      # 116,3: ricci da y ~210, occhi ~645, bocca ~930, mento ~1290
im.alpha_composite(man, (int(W / 2 - man.width / 2 - 190), int(1255 - CHIN)))
y = box(im, "IL PERCORSO DI FRANCESCO", W / 2, 1262, 62, (0, 0, 0))
y = box(im, "4 MESI DI FONDAMENTA", W / 2, y, 66, k.ORANGE)
fr_reel.months_bar(im, 10.0, 3.0, y=1512)
im.convert("RGB").save(f"{D}/copertina_francesco_2.jpg", quality=95)
im.convert("RGB").crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_francesco_2_griglia.jpg", quality=92)
print("2: titolo fino a", y)
