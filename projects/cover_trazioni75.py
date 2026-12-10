#!/usr/bin/env python3
"""Copertina reel "Da 3 trazioni a +75 kg" (V2, 10/12): diversa da "tira giu' la sbarra" (stessa gara +75).
Meta' alta: gara +75 col mento sopra la sbarra (Drive Broll IG "Trazioni 75 kg gara.MOV", 13,75 s, tonemap mobius).
Meta' bassa: pannello scuro con il grafico che sale dal riquadro del parco 2021 ("gli inizi", 3 TRAZIONI) fino a +75 KG,
come le animazioni del reel. Titolo sulla giunta "LA PRIMA COSA / CHE HO CAMBIATO" (frase del reel). Anteprima del ritaglio 3:4."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_trazioni75"
SRC, T = f"{R}/src_9dic/b2/trazioni_gara_75.mov", 13.75       # mento sopra la sbarra
REEL = "/root/.claude/uploads/335f6a65-df29-540f-830c-a06aece51746/7e9ab396-trazioni_75.mp4"  # montato (riquadro parco)
ORANGE, DARK = (232, 102, 44), (18, 20, 24)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
SERIF_I = f"{R}/assets/fonts/InstrumentSerif-Italic.ttf"
SPLIT = 1010                                                    # fine della foto
subprocess.run(["mkdir", "-p", D])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T), "-i", SRC, "-frames:v", "1", "-vf",
                "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920", f"{D}/frame.png"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", REEL, "-frames:v", "1", f"{D}/m12.png"], check=True)


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(34, 18), align="c"):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = cx - w / 2 if align == "c" else (cx - w if align == "r" else cx)
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


# --- meta' alta: la gara
Z, CX, CY = 1.8, 800, 790
src = Image.open(f"{D}/frame.png").convert("RGB")
cw, ch = W / Z, SPLIT / Z
x0 = min(max(CX - cw / 2, 0), W - cw)
y0 = min(max(CY - ch / 2, 0), H - ch)
top = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, SPLIT), Image.LANCZOS)
top = top.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
a = np.asarray(top).astype(np.float32)
yy = np.linspace(0, 1, SPLIT)[:, None, None]
a = a * (1 - 1.0 * np.clip((yy - 0.6) / 0.38, 0, 1)) + np.array(DARK) * 1.0 * np.clip((yy - 0.6) / 0.38, 0, 1)
im = Image.new("RGBA", (W, H), DARK + (255,))
im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
d = ImageDraw.Draw(im)

# --- meta' bassa: grafico che sale
BASE, XL, XR = 1650, 360, 980
d.line([(80, BASE), (XR, BASE)], fill=(255, 255, 255, 120), width=3)
n = 8
for i in range(n):
    u = i / (n - 1)
    bw = (XR - XL) / n - 14
    bx = XL + i * (XR - XL) / n + 7
    bh = 40 + 300 * u ** 1.5
    col = ORANGE if i >= 2 else (150, 150, 158)
    d.rectangle([bx, BASE - bh, bx + bw, BASE - 4], fill=col + (255,))
tx = XR - ((XR - XL) / n - 14) / 2 - 7
box(im, "+75 KG", XR, BASE - 340 - 125, 84, ORANGE, pad=(22, 16), align="r")

# riquadro del parco (gli inizi) all'inizio del grafico
fr = Image.open(f"{D}/m12.png").convert("RGB")
card_img = fr.crop((85, 690, 485, 1230)).resize((230, 310), Image.LANCZOS)
card = Image.new("RGBA", (card_img.width + 12, card_img.height + 12), (255, 255, 255, 255))
card.paste(card_img, (6, 6))
cx0, cy0 = 70, BASE - card.height - 70
im.alpha_composite(card, (cx0, cy0))
ft_cap = ImageFont.truetype(SERIF_I, 54)
d = ImageDraw.Draw(im)
d.text((cx0 + card.width / 2, cy0 - 12), "gli inizi", font=ft_cap, fill=(255, 255, 255), anchor="ms",
       stroke_width=4, stroke_fill=(0, 0, 0))
box(im, "3 TRAZIONI", cx0 + card.width / 2, BASE - 58, 34, (255, 255, 255), fg=(0, 0, 0), pad=(14, 8))

# --- titolo sulla giunta
y = box(im, "LA PRIMA COSA", W / 2, 900, 92, (0, 0, 0))
box(im, "CHE HO CAMBIATO", W / 2, y, 92, ORANGE)

im = im.convert("RGB")
im.save(f"{D}/copertina_trazioni75.jpg", quality=95)
im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/anteprima_griglia.jpg", quality=92)
print("ok")
