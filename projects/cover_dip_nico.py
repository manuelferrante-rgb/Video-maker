#!/usr/bin/env python3
"""Copertine reel "97,5 kg di dip a 70 kg" (Nico, 22/12): 4 proposte diverse, nello stile del feed.
A prima/oggi (foto gara sopra + pannello scuro con il dip vecchio), B numero gigante sulla foto, C split verticale
PRIMA (b/n) | OGGI, D foto + pannello con le 3 prove 87/95/97,5. Testi entro y 1550; anteprima ritaglio 3:4."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_dip_nico"
ORANGE, DARK, WHITE = (232, 102, 44), (18, 20, 24), (255, 255, 255)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
ANTON = f"{R}/models/Anton-Regular.ttf"
SERIF_I = f"{R}/assets/fonts/InstrumentSerif-Italic.ttf"
GARA = Image.open(f"{D}/g_15.3.png").convert("RGB")      # in buca, dischi in vista
BUCA = Image.open(f"{D}/b_15.1.png").convert("RGB")      # 97,5 in buca, il piu' nitido della discesa
NITIDA = Image.open(f"{D}/k_16.0.png").convert("RGB")    # 97,5 in chiusura, fotogramma piu' nitido (IMG_0134 16.0 s)
LOCK = Image.open(f"{D}/g_11.8.png").convert("RGB")      # in chiusura
OLD = Image.open(f"{D}/o_4.8.png").convert("RGB")        # dip vecchio, aperto
VIOLA = Image.open(f"{D}/v_2.5.png").convert("RGB")      # dip vecchio luce viola (256x480), in buca


def zoom(src, cx, cy, z, w, h):
    cw, ch = w / z, h / z
    x0 = min(max(cx - cw / 2, 0), src.width - cw)
    y0 = min(max(cy - ch / 2, 0), src.height - ch)
    out = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def enhance(img, gain=1.12, gamma=0.88):
    """piu' chiara e pulita: leggera riduzione del rumore, luminosita', contrasto locale."""
    img = img.filter(ImageFilter.MedianFilter(3))
    a = np.asarray(img).astype(np.float32) / 255
    a = np.clip((a ** gamma) * gain, 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8))
    return img.filter(ImageFilter.UnsharpMask(radius=2.5, percent=90, threshold=3))


def fade(img, start, end, col=DARK, top=False):
    a = np.asarray(img).astype(np.float32)
    yy = np.linspace(0, 1, img.height)[:, None, None]
    k = np.clip((yy - start) / (end - start), 0, 1)
    if top:
        k = np.clip((end - yy) / (end - start), 0, 1)
    a = a * (1 - k) + np.array(col) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def box(im, txt, cx, y, size, bg, fg=WHITE, pad=(32, 16), align="c", font=FB):
    ft = ImageFont.truetype(font, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = cx - w / 2 if align == "c" else (cx - w if align == "r" else cx)
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


def card(img, w, h, border=8):
    c = Image.new("RGBA", (w + border * 2, h + border * 2), WHITE + (255,))
    c.paste(img.resize((w, h), Image.LANCZOS), (border, border))
    return c


def save(im, name):
    im = im.convert("RGB")
    im.save(f"{D}/{name}.png")
    p = im.crop((0, 240, W, 1680)).resize((540, 720))
    g = Image.new("RGB", (540, 720 + 0), DARK); g.paste(p, (0, 0)); g.save(f"{D}/{name}_griglia.png")


# A) foto gara sopra + pannello scuro con il dip vecchio (versione scelta da Manuel, 22/12)
SPLIT = 1060
top = fade(zoom(NITIDA, 540, 640, 1.1, W, SPLIT), 0.66, 0.99)
im = Image.new("RGBA", (W, H), DARK + (255,)); im.paste(top, (0, 0))
d = ImageDraw.Draw(im)
fa = ImageFont.truetype(ANTON, 250)
d.text((W / 2, 1010), "97,5 KG", font=fa, fill=ORANGE, anchor="ms")
box(im, "DI DIP A 70 KG DI PESO", W / 2, 1040, 64, (0, 0, 0))
crop = VIOLA.crop((0, 95, 256, 445)).resize((330, 450), Image.LANCZOS)
crop = crop.filter(ImageFilter.GaussianBlur(0.6))
cd = ImageDraw.Draw(crop, "RGBA")
cd.rectangle([0, 0, 330, 70], fill=(0, 0, 0, 170))
cd.text((165, 50), "1 anno e mezzo fa", font=ImageFont.truetype(SERIF_I, 46), fill=WHITE, anchor="ms")
old = card(crop, 330, 450)
im.alpha_composite(old, (80, 1170))
ft = ImageFont.truetype(FB, 70)
d.line([(470, 1390), (570, 1390)], fill=ORANGE + (255,), width=10)
d.polygon([(570, 1360), (620, 1390), (570, 1420)], fill=ORANGE + (255,))
d.text((830, 1300), "COME", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1390), "CI SIAMO", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1480), "ARRIVATI", font=ft, fill=ORANGE, anchor="mm")
save(im, "A_prima_oggi")

# A) foto gara sopra + pannello scuro con il dip vecchio (versione scelta da Manuel, 22/12)
SPLIT = 1060
top = fade(enhance(zoom(BUCA, 500, 700, 1.1, W, SPLIT)), 0.66, 0.99)
im = Image.new("RGBA", (W, H), DARK + (255,)); im.paste(top, (0, 0))
d = ImageDraw.Draw(im)
fa = ImageFont.truetype(ANTON, 250)
d.text((W / 2, 1010), "97,5 KG", font=fa, fill=ORANGE, anchor="ms")
box(im, "DI DIP A 70 KG DI PESO", W / 2, 1040, 64, (0, 0, 0))
crop = VIOLA.crop((0, 95, 256, 445)).resize((330, 450), Image.LANCZOS)
crop = crop.filter(ImageFilter.GaussianBlur(0.6))
cd = ImageDraw.Draw(crop, "RGBA")
cd.rectangle([0, 0, 330, 70], fill=(0, 0, 0, 170))
cd.text((165, 50), "1 anno e mezzo fa", font=ImageFont.truetype(SERIF_I, 46), fill=WHITE, anchor="ms")
old = card(crop, 330, 450)
im.alpha_composite(old, (80, 1170))
ft = ImageFont.truetype(FB, 70)
d.line([(470, 1390), (570, 1390)], fill=ORANGE + (255,), width=10)
d.polygon([(570, 1360), (620, 1390), (570, 1420)], fill=ORANGE + (255,))
d.text((830, 1300), "COME", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1390), "CI SIAMO", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1480), "ARRIVATI", font=ft, fill=ORANGE, anchor="mm")
save(im, "A1_buca_chiara")

# A) foto gara sopra + pannello scuro con il dip vecchio (versione scelta da Manuel, 22/12)
SPLIT = 1060
top = fade(enhance(zoom(NITIDA, 540, 640, 1.1, W, SPLIT)), 0.66, 0.99)
im = Image.new("RGBA", (W, H), DARK + (255,)); im.paste(top, (0, 0))
d = ImageDraw.Draw(im)
fa = ImageFont.truetype(ANTON, 250)
d.text((W / 2, 1010), "97,5 KG", font=fa, fill=ORANGE, anchor="ms")
box(im, "DI DIP A 70 KG DI PESO", W / 2, 1040, 64, (0, 0, 0))
crop = VIOLA.crop((0, 95, 256, 445)).resize((330, 450), Image.LANCZOS)
crop = crop.filter(ImageFilter.GaussianBlur(0.6))
cd = ImageDraw.Draw(crop, "RGBA")
cd.rectangle([0, 0, 330, 70], fill=(0, 0, 0, 170))
cd.text((165, 50), "1 anno e mezzo fa", font=ImageFont.truetype(SERIF_I, 46), fill=WHITE, anchor="ms")
old = card(crop, 330, 450)
im.alpha_composite(old, (80, 1170))
ft = ImageFont.truetype(FB, 70)
d.line([(470, 1390), (570, 1390)], fill=ORANGE + (255,), width=10)
d.polygon([(570, 1360), (620, 1390), (570, 1420)], fill=ORANGE + (255,))
d.text((830, 1300), "COME", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1390), "CI SIAMO", font=ft, fill=WHITE, anchor="mm")
d.text((830, 1480), "ARRIVATI", font=ft, fill=ORANGE, anchor="mm")
save(im, "A2_chiusura_chiara")

# B) numero gigante sulla foto in chiusura
im = Image.new("RGBA", (W, H)); im.paste(fade(zoom(LOCK, 470, 1050, 1.25, W, H), 0.5, 0.82), (0, 0))
d = ImageDraw.Draw(im)
fa = ImageFont.truetype(ANTON, 330)
d.text((W / 2 - 40, 1380), "97,5", font=fa, fill=ORANGE, anchor="ms", stroke_width=6, stroke_fill=(0, 0, 0))
d.text((W / 2 + 290, 1380), "KG", font=ImageFont.truetype(ANTON, 90), fill=WHITE, anchor="ls")
y = box(im, "DI DIP A 70 KG DI PESO", W / 2, 1410, 62, (0, 0, 0))
box(im, "COME CI SIAMO ARRIVATI", W / 2, y + 14, 50, WHITE, fg=(0, 0, 0), pad=(24, 12))
save(im, "B_numero")

# C) split verticale PRIMA (b/n) | OGGI
im = Image.new("RGBA", (W, H), DARK + (255,))
left = ImageOps.grayscale(zoom(OLD, 590, 900, 1.25, 540, H)).convert("RGB")
left = Image.fromarray(np.clip(np.asarray(left).astype(np.float32) ** 1.0 * 0.85, 0, 255).astype(np.uint8))
right = zoom(GARA, 470, 1000, 1.25, 540, H)
im.paste(left, (0, 0)); im.paste(right, (540, 0))
im.paste(fade(im.convert("RGB"), 0.55, 0.85), (0, 0))
d = ImageDraw.Draw(im)
d.rectangle([536, 0, 544, H], fill=ORANGE + (255,))
box(im, "PRIMA", 270, 330, 60, (0, 0, 0))
box(im, "OGGI 97,5 KG", 810, 330, 60, ORANGE)
y = box(im, "COSA ABBIAMO", W / 2, 1230, 92, (0, 0, 0))
box(im, "CAMBIATO NEL DIP", W / 2, y, 92, ORANGE)
d.text((W / 2, 1520), "Nico, 70 kg di peso", font=ImageFont.truetype(SERIF_I, 70), fill=WHITE, anchor="ms")
save(im, "C_split")

# D) foto + pannello con le 3 prove
SPLIT = 1080
im = Image.new("RGBA", (W, H), DARK + (255,)); im.paste(fade(zoom(LOCK, 470, 715, 1.3, W, SPLIT), 0.66, 0.99), (0, 0))
d = ImageDraw.Draw(im)
y = box(im, "70 KG DI PESO", W / 2, 900, 92, (0, 0, 0))
box(im, "97,5 KG DI DIP", W / 2, y, 92, ORANGE)
fn, fs = ImageFont.truetype(ANTON, 96), ImageFont.truetype(FB, 34)
for i, (kg, h) in enumerate([("87", 150), ("95", 200), ("97,5", 250)]):
    x0 = 120 + i * 290; x1 = x0 + 250; base = 1520
    col = ORANGE if i == 2 else (60, 64, 72)
    d.rectangle([x0, base - h, x1, base], fill=col + (255,))
    d.text(((x0 + x1) / 2, base - h - 16), kg, font=fn, fill=WHITE, anchor="ms")
    d.text(((x0 + x1) / 2, base - 24), f"PROVA {i + 1}  \u2713", font=fs, fill=WHITE, anchor="ms")
save(im, "D_tre_prove")
