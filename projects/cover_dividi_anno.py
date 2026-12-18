#!/usr/bin/env python3
"""Copertina "Dividi l'anno" (18/12/2026, brief projects/brief_editor_programmazione_anno.md): meta' alta la panca 130 in
spinta (panca130.MOV 8,2 s), meta' bassa scura con la barra dell'anno VOLUME / INTENSITA' / TEST (la stessa del reel),
titolo nero "SEMPRE STANCO?" + arancio "DIVIDI COSI' L'ANNO". Testi entro y 1550; anteprima del ritaglio 3:4 della griglia."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
from PIL import Image, ImageDraw, ImageFont
import tl_kit as k
import dividi_anno as da

W, H = 1080, 1920
D = "/home/user/Video-maker/out/dividi_anno"
DARK = (14, 16, 20)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"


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


c = k.Clip(da.PANCA, 8.2, 1)
fr = k.zoom(c.read().copy(), 1.15, (600, 1000))
c.close()
TOPH = 1080
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(fr.crop((0, 420, W, 420 + TOPH)), (0, 0))
fade = Image.new("RGBA", (W, 260), (0, 0, 0, 0))     # sfumatura del video nel fondo scuro
fd = ImageDraw.Draw(fade)
for i in range(260):
    fd.line([(0, i), (W, i)], fill=DARK + (int(255 * (i / 259) ** 1.4),))
im.alpha_composite(fade, (0, TOPH - 260))
y = box(im, "SEMPRE STANCO?", W / 2, 1010, 92, (0, 0, 0))
y = box(im, "DIVIDI COSÌ L'ANNO", W / 2, y, 86, k.ORANGE)
da.year_bar(im, 5.0, x0=80, x1=1000, y=1485, head=False)
im = im.convert("RGB")
im.save(f"{D}/copertina_dividi_anno.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/copertina_dividi_anno_griglia.jpg", quality=92)
print("titolo fino a", y)
