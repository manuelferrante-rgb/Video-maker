#!/usr/bin/env python3
"""Copertina reel "Dip +100 kg: non spingo me stesso": dip in gara (Drive Broll IG "Dip 100 kg gara.MOV", HLG letto
come SDR), fotogramma in chiusura con i dischi appesi, ingrandito su Manuel; "+100 KG" in arancio, "UN DETTAGLIO",
titolo nero + arancio. Stile delle copertine nuove del feed (cover_feed_tecnici.py). Anteprima del ritaglio 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_dip"
SRC, T = f"{R}/src_9dic/b2/dip_gara_100.mov", 36.95  # punto piu' basso della discesa (Manuel 09/12)
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
Z, CX, CY = 1.6, 505, 1030         # zoom e centro: Manuel in buca al centro
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T), "-i", SRC, "-frames:v", "1", "-vf",
                "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920", f"{D}/frame.png"], check=True)


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(34, 18), align="c"):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = cx - w / 2 if align == "c" else cx
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


src = Image.open(f"{D}/frame.png").convert("RGB")
cw, ch = W / Z, H / Z
x0 = min(max(CX - cw / 2, 0), W - cw)
y0 = min(max(CY - ch / 2, 0), H - ch)
im = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
from PIL import ImageEnhance, ImageFilter            # HLG: tonemap mobius (colori naturali, bianchi non bruciati)
im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
a = np.asarray(im).astype(np.float32)
yy = np.linspace(0, 1, H)[:, None, None]
a *= 1 - 0.45 * np.clip((0.3 - yy) / 0.18, 0, 1)        # piu' scuro in alto, dove va il titolo
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# titolo in alto sul muro (libero), kg in basso accanto ai dischi: Manuel in buca resta tutto visibile
y = box(im, "UN DETTAGLIO", W / 2, 270, 40, (255, 255, 255), fg=(0, 0, 0), pad=(20, 10))
y = box(im, "NON PENSARE", W / 2, y + 12, 96, (0, 0, 0))
box(im, "A QUESTO", W / 2, y, 96, ORANGE)
box(im, "+100 KG", 30, 1430, 100, ORANGE, pad=(22, 20), align="l")
im = im.convert("RGB")
im.save(f"{D}/copertina_dip.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/anteprima_griglia.jpg", quality=92)
print("ok")
