#!/usr/bin/env python3
"""Copertina 2 "Dividi l'anno" (18/12/2026), metodo standard: sfondo = Manuel alla panca 130 (in alto a destra),
davanti Manuel scontornato dal parlato IMG_0042 a 79,1 s (testa inclinata, sopracciglia alzate: perplesso), titolo
sotto il mento "SEMPRE STANCO?" / "DIVIDI COSI' L'ANNO". La copertina 1 (senza Manuel) e' cover_dividi_anno.py."""
import inspect, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tl_kit as k
import cover_eli_martina as ce
import dividi_anno as da

W, H = 1080, 1920
D = "/home/user/Video-maker/out/dividi_anno"
PARLATO = "/home/user/Video-maker/src_anno/IMG_0042.MOV"
DARK = (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
T_FACE = 79.1

# lo scontorno di cover_eli_martina (niente alone bianco tra i ricci) letto dal parlato di questo reel
_src = inspect.getsource(ce.cutout).replace('f"{R}/src_30nov/parlato.MOV"', "PARLATO")
_ns = dict(ce.__dict__, PARLATO=PARLATO)
exec(_src, _ns)
cutout = _ns["cutout"]


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(32, 18)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    assert w <= 960, (txt, w)
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


# sfondo: panca 130 in spinta, ingrandita e spostata perche' bilanciere e braccia stiano in alto a destra
c = k.Clip("/home/user/Video-maker/src_anno/panca130.MOV", 8.2, 1)
fr = c.read().copy()
c.close()
bg = k.zoom(fr, 1.35, (520, 1060))
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(bg.crop((0, 380, W, 380 + 1400)).resize((W, 1400)), (0, 0))
fade = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
fd = ImageDraw.Draw(fade)
for i in range(520):
    fd.line([(0, i), (W, i)], fill=DARK + (int(255 * (i / 519) ** 1.3),))
im.alpha_composite(fade, (0, 1400 - 520))
ImageDraw.Draw(im).rectangle([0, 1400, W, H], fill=DARK + (255,))
# Manuel scontornato: mezzo busto, un po' a sinistra del centro, mento sopra il titolo
fgc, alpha = cutout(T_FACE)
rgba = np.dstack([fgc[..., ::-1], alpha * 255]).astype(np.uint8)
man = Image.fromarray(rgba, "RGBA").crop((0, 450, W, H))
s = 0.64
man = man.resize((int(man.width * s), int(man.height * s)), Image.LANCZOS)
fd2 = np.array(man).astype(np.float32)            # il busto sfuma nel fondo scuro sotto il titolo
n = man.height
fd2[..., 3] *= np.clip((n - np.arange(n)) / 260.0, 0, 1)[:, None]
man = Image.fromarray(fd2.astype(np.uint8), "RGBA")
CHIN = 950 * s                                    # mento nel fotogramma del parlato a y ~1400 (1400 - 450)
im.alpha_composite(man, (int(W / 2 - man.width / 2 - 70), int(1065 - CHIN)))
y = box(im, "SEMPRE STANCO?", W / 2, 1080, 92, (0, 0, 0))
y = box(im, "DIVIDI COSÌ L'ANNO", W / 2, y, 86, k.ORANGE)
da.year_bar(im, 5.0, x0=80, x1=1000, y=1535, head=False)   # stessa barra della copertina 1, mesi entro y ~1600
im = im.convert("RGB")
im.save(f"{D}/copertina_dividi_anno_2.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_dividi_anno_2_griglia.jpg", quality=92)
print("titolo fino a", y)
