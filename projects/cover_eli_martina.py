#!/usr/bin/env python3
"""Copertina "OGNI CORPO / HA LA SUA ALZATA" (30/11/2026, format "Due atleti, una scelta").
Fondo = split delle due alzate (Elisabetta col mento sopra la sbarra E1 25,6 s | Martina che scende M1 27,3 s), niente bordi
bianchi; etichetta FISSA di serie "DUE ATLETI, UNA SCELTA" sopra il titolo (solo in copertina, uguale in tutte le
puntate del format: usare `serie_label()`); titolo nero + arancio. Tutto dentro il ritaglio 3:4 (y 240-1680)."""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

R, W, H = "/home/user/Video-maker", 1080, 1920
ORANGE, BLACK = (232, 102, 44), (12, 12, 12)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
D = f"{R}/out/cover_eli_martina"


def frame(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf",
                          f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw)


def label(txt, bg, size, padx=34, pady=18, fg=(255, 255, 255)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    im = Image.new("RGBA", (r - l + 2 * padx, b - t + 2 * pady), bg + (255,))
    ImageDraw.Draw(im).text((padx - l, pady - t), txt, font=ft, fill=fg)
    return im


def serie_label():
    """Etichetta fissa della serie "Due atleti, una scelta": piccola, bianca con bordo arancio, uguale per ogni puntata."""
    ft = ImageFont.truetype(FB, 40)
    txt = "DUE ATLETI, UNA SCELTA"
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 52, b - t + 26
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=5)
    d.text((26 - l, 13 - t), txt, font=ft, fill=BLACK)
    return im


def make():
    left = frame(f"{R}/src_30nov/E1.mp4", 25.6)
    right = frame(f"{R}/src_30nov/M1.MOV", 27.3)
    im = Image.new("RGB", (W, H))
    # ogni meta' = ritaglio del fotogramma (centro x, y in alto, zoom) riportato a 540x1920: niente fasce vuote
    for i, (fr, cx, ytop, z) in enumerate(((left, 430, 0, 1.0), (right, 610, 330, 1.12))):
        w, h = W / 2 / z, H / z
        x0 = min(max(cx - w / 2, 0), W - w)
        y0 = min(max(ytop, 0), H - h)
        half = fr.resize((W // 2, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
        if i == 0:   # Elisabetta piu' in basso: faccia dentro il ritaglio 3:4; sopra si prolunga il muro arancio
            sh = 330
            top = half.crop((0, 0, W // 2, 2)).resize((W // 2, sh))
            half = Image.fromarray(__import__("numpy").vstack([__import__("numpy").array(top),
                                                               __import__("numpy").array(half)[:H - sh]]))
        im.paste(half, (i * W // 2, 0))
    ImageDraw.Draw(im).rectangle([W // 2 - 3, 0, W // 2 + 2, H], fill=(0, 0, 0))
    im = ImageEnhance.Contrast(im).enhance(1.04).convert("RGBA")
    # ombra morbida dietro i testi per staccarli dal fondo (niente fasce piene)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([0, 1200, W, 1620], fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(70)))
    s = serie_label()
    r1 = label("OGNI CORPO", BLACK, 96)
    r2 = label("HA LA SUA ALZATA", ORANGE, 82)
    y = 1260
    im.alpha_composite(s, ((W - s.width) // 2, y))
    y += s.height + 18
    im.alpha_composite(r1, ((W - r1.width) // 2, y))
    y += r1.height + 10
    im.alpha_composite(r2, ((W - r2.width) // 2, y))
    out = im.convert("RGB")
    out.save(f"{D}/copertina_ogni_corpo.jpg", quality=95)
    out.crop((0, 240, W, 1680)).save(f"{D}/_check_griglia.jpg", quality=90)
    print("ok, titolo fino a y", y + r2.height)


if __name__ == "__main__":
    make()
