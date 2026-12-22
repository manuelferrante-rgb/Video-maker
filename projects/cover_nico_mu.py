#!/usr/bin/env python3
"""Copertina del reel "Nico muscle up: la scelta" (22/12/2026): la prova nulla (v_nullo_b a 14,6, sopra la sbarra
con il viso visibile), titolo "HA FATTO 28 KG" (nero) / "E NE SBAGLIA 25" (arancio) sotto il
busto, testi entro y 1550. Anteprima del ritaglio 3:4 della griglia (y 240-1680)."""
import sys
import subprocess
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageFilter

SRC = "/home/user/Video-maker/src_nico_mu/v_nullo_b.mp4"
OUT = "/home/user/Video-maker/out/nico_mu"
SS = 14.6


def frame():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SS), "-i", SRC, "-frames:v", "1",
                          "-vf", "scale=1080:1920,eq=gamma=1.08:saturation=1.06:contrast=1.04", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def main():
    im = k.zoom(frame(), 1.15, (560, 760)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = im.convert("RGBA")
    # fondo sfumato al buio sotto, dove va il titolo
    g = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        g.putpixel((0, y), int(170 * min(max((y - 1000) / 450, 0), 1)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (1080, 1920), 0)] * 3, g.resize((1080, 1920)))))
    t1 = k.label_img("HA FATTO 28 KG", k.BLACK, size=104, padx=36)
    t2 = k.label_img("E NE SBAGLIA 25", k.ORANGE, size=96, padx=32)
    k.put(im, t1, 540, 1250, 1)
    k.put(im, t2, 540, 1400, 1)
    for w in (t1, t2):
        assert w.width <= 960, w.width
    im = im.convert("RGB")
    im.save(f"{OUT}/copertina.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{OUT}/anteprima_griglia.jpg", quality=92)


if __name__ == "__main__":
    main()
