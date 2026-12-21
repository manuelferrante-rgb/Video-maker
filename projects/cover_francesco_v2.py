#!/usr/bin/env python3
"""Copertina NUOVA del reel "Il percorso di Francesco" V2 (21/12/2026): diversa dalla V1 (Instagram segnala i rimontaggi
troppo simili). Francesco col mento sopra la sbarra (f5 34,6), stretto e schiarito, titolo "4 MESI / DI BASI" grande
sulle gambe con i mattoncini sotto, riga "IL PERCORSO DI FRANCESCO". Anteprima del ritaglio 3:4 della griglia."""
import sys
import subprocess
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageFilter

S = "/home/user/Video-maker/src_francesco"
OUT = "/home/user/Video-maker/out/francesco_v2"
SS = 34.6


def frame():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SS), "-i", f"{S}/f5.mp4", "-frames:v", "1",
                          "-vf", "scale=1080:1920,eq=gamma=1.3:saturation=1.08:contrast=1.04", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def bricks(d, cx, ybot, bw=200, bh=78, gap=12):
    x0 = cx - (3 * bw + 2 * gap) / 2
    d.rounded_rectangle([x0 - 18, ybot + 10, x0 + 3 * bw + 2 * gap + 18, ybot + 34], radius=8, fill=k.ORANGE)
    for r, n in ((0, 3),):
        xs = x0 + (bw / 2 + gap / 2 if r else 0)
        for i in range(n):
            xa = xs + i * (bw + gap)
            yb = ybot - r * (bh + gap)
            d.rounded_rectangle([xa, yb - bh, xa + bw, yb], radius=9, fill=(255, 255, 255, 70),
                                outline=(255, 255, 255, 255), width=7)


def main():
    im = k.zoom(frame(), 1.6, (560, 640))
    # viso in ombra (guarda in alto): schiarito con una maschera morbida, solo li'
    from PIL import ImageEnhance
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([400, 300, 680, 560], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(45))
    im = Image.composite(ImageEnhance.Brightness(im).enhance(1.45), im, m).convert("RGBA")
    # fondo sfumato al buio sotto, dove vanno titolo e mattoncini
    g = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        g.putpixel((0, y), int(200 * min(max((y - 1000) / 500, 0), 1)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (1080, 1920), 0)] * 3, g.resize((1080, 1920)))))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bricks(ImageDraw.Draw(lay), 540, 1500, bw=230, bh=90)
    im.alpha_composite(lay)
    t1 = k.label_img("4 MESI", k.BLACK, size=130, padx=40)
    t2 = k.label_img("DI BASI", k.ORANGE, size=130, padx=40)
    sub = k.label_img("IL PERCORSO DI FRANCESCO", (255, 255, 255), size=44, padx=26, fg=k.BLACK)
    k.put(im, sub, 540, 998, 1)
    k.put(im, t1, 540, 1130, 1)
    k.put(im, t2, 540, 1300, 1)
    for w in (sub, t1, t2):
        assert w.width <= 960, w.width
    im = im.convert("RGB")
    im.save(f"{OUT}/copertina_v2.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{OUT}/anteprima_griglia_v2.jpg", quality=92)


if __name__ == "__main__":
    main()
