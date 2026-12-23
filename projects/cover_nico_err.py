#!/usr/bin/env python3
"""Copertina del reel "Nico muscle up: l'errore" (23/12/2026): Nico sotto la sbarra nella prova nulla (v_nullo_a)
che guarda la sbarra prima della tirata), titolo "PERCHÉ HA SBAGLIATO" (nero) / "QUESTO MUSCLE UP" (arancio) sotto il
busto, testi entro y 1550. Anteprima del ritaglio 3:4 della griglia (y 240-1680)."""
import sys
import subprocess
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageFilter

SRC = "/home/user/Video-maker/src_nico_mu/v_nullo_a.mp4"
OUT = "/home/user/Video-maker/out/nico_err"
SS = float(sys.argv[1]) if len(sys.argv) > 1 else 2.9


def frame():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SS), "-i", SRC, "-frames:v", "1",
                          "-vf", "scale=1080:1920,eq=gamma=1.08:saturation=1.06:contrast=1.04", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def main():
    im = k.zoom(frame(), 1.1, (560, 900)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = im.convert("RGBA")
    # fondo sfumato al buio sotto, dove va il titolo
    g = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        g.putpixel((0, y), int(170 * min(max((y - 1000) / 450, 0), 1)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (1080, 1920), 0)] * 3, g.resize((1080, 1920)))))
    t1 = k.label_img("PERCHÉ HA SBAGLIATO", k.BLACK, size=74, padx=32)
    t2 = k.label_img("QUESTO MUSCLE UP", k.ORANGE, size=80, padx=32)
    k.put(im, t1, 540, 1250, 1)
    k.put(im, t2, 540, 1400, 1)
    for w in (t1, t2):
        assert w.width <= 960, w.width
    im = im.convert("RGB")
    im.save(f"{OUT}/copertina.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{OUT}/anteprima_griglia.jpg", quality=92)


if __name__ == "__main__":
    main()
