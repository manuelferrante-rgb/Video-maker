"""Copertine alternative "Dalla palestra allo streetlifting" (Manuel 03/12: niente faccione, piu' mainstream).
A = muscle up in gara in alto a destra + foto della trazione a petto nudo (IMG_6935_1a6e, in tirata) in basso a sinistra.
B = schermo diviso in diagonale: trazione a petto nudo a sinistra, muscle up in gara a destra.
C = solo il muscle up in gara, grande.
Titolo: riga nera + riga arancio (Inter Black Italic), anteprima del ritaglio 3:4 della griglia."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R, W, H = "/home/user/video-maker", 1080, 1920
S = f"{R}/src_03dic"
D = f"{R}/out/palestra_street"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
L1, L2 = "DALLA PALESTRA", "ALLO STREETLIFTING"


def grab(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf",
                          f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw)


def zoom(im, z, cx, cy):
    w, h = W / z, H / z
    x0, y0 = min(max(cx - w / 2, 0), W - w), min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def fit(txt, size, maxw=1000):
    while ImageFont.truetype(FB, size).getlength(txt) + 68 > maxw:
        size -= 2
    return size


def label(im, txt, cx, y, size, box=(0, 0, 0)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    pw, ph = 34, 18
    w, h = r - l + pw * 2, b - t + ph * 2
    d = ImageDraw.Draw(im)
    d.rectangle([cx - w / 2, y, cx + w / 2, y + h], fill=box)
    d.text((cx - w / 2 + pw - l, y + ph - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


def title(im, y):
    y2 = label(im, L1, W / 2, y, fit(L1, 96))
    label(im, L2, W / 2, y2 + 10, fit(L2, 96), box=ORANGE)


def shade(im, y0, y1, k=0.75):
    """Scurisce dolcemente dal basso (leggibilita' del titolo)."""
    a = np.asarray(im).astype(np.float32)
    g = np.clip((np.arange(H) - y0) / max(y1 - y0, 1), 0, 1)[:, None, None]
    return Image.fromarray(np.clip(a * (1 - k * g), 0, 255).astype(np.uint8))


def save(im, name):
    im.save(f"{D}/{name}.jpg", quality=95)
    im.crop((0, 240, 1080, 1680)).resize((540, 720)).save(f"{D}/{name}_griglia.jpg", quality=85)


MU = grab(f"{S}/IMG_5622.MOV", 7.5)          # sopra la sbarra, in gara
PU = grab(f"{S}/IMG_6935_1a6e.MOV", 0.55)    # trazione a petto nudo, in tirata

# ---- A: muscle up in alto a destra + foto della trazione in basso a sinistra
a = zoom(MU, 1.3, 415, 980)
a = shade(a, 1150, 1900, 0.8)
card = PU.crop((250, 560, 950, 1700)).resize((470, 765), Image.LANCZOS)
frame = Image.new("RGBA", (card.width + 20, card.height + 20), ORANGE + (255,))
frame.paste(card, (10, 10))
mask = Image.new("L", frame.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, frame.width - 1, frame.height - 1], radius=26, fill=255)
frame.putalpha(mask)
frame = frame.rotate(4, resample=Image.BICUBIC, expand=True)
sh = Image.new("RGBA", frame.size, (0, 0, 0, 0))
sh.putalpha(frame.split()[3].point(lambda v: int(v * 0.55)))
sh = sh.filter(ImageFilter.GaussianBlur(18))
A = a.convert("RGBA")
A.alpha_composite(sh, (52, 560))
A.alpha_composite(frame, (40, 540))
A = A.convert("RGB")
title(A, 1420)
save(A, "copertina_alt_A")

# ---- B: diagonale, trazione a sinistra e muscle up a destra
left = zoom(PU, 1.15, 600, 1080)
right = zoom(MU, 1.45, 470, 900)
m = Image.new("L", (W, H), 0)
ImageDraw.Draw(m).polygon([(0, 0), (640, 0), (440, H), (0, H)], fill=255)
B = Image.composite(left, right, m)
d = ImageDraw.Draw(B)
d.line([(640, 0), (440, H)], fill=ORANGE, width=12)
B = shade(B, 1250, 1900, 0.7)
title(B, 1120)
save(B, "copertina_alt_B")

# ---- C: solo il muscle up in gara, grande
C = zoom(MU, 1.6, 540, 900)
C = shade(C, 1150, 1900, 0.8)
title(C, 1180)
save(C, "copertina_alt_C")

# striscia di confronto (griglia 3:4)
strip = Image.new("RGB", (540 * 3 + 40, 760), (30, 30, 30))
dd = ImageDraw.Draw(strip)
for i, n in enumerate("ABC"):
    strip.paste(Image.open(f"{D}/copertina_alt_{n}_griglia.jpg"), (i * 560, 40))
    dd.text((i * 560 + 10, 8), n, font=ImageFont.truetype(FB, 28), fill=(255, 255, 255))
strip.save(f"{D}/copertine_alternative_griglia.jpg", quality=90)
print("ok")
