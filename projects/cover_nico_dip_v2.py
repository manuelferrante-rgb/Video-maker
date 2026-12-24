#!/usr/bin/env python3
"""Copertina del reel "97,5 kg di dip a 70 kg" V2 (24/12/2026): split PRIMA (maglia viola, dip_old_sgranato) | OGGI
(gara 97,5, dip_0134 in chiusura col viso visibile), titolo "97,5 KG A 70 KG" (nero) / "COME CI SIAMO ARRIVATI"
(arancio), testi entro y 1550. Anteprima del ritaglio 3:4 della griglia (y 240-1680)."""
import subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

S = "/home/user/Video-maker/src_nico"
OUT = "/home/user/Video-maker/out/nico_dip"


def frame(path, ss):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-frames:v", "1", "-vf",
                          "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1080, 1920), raw)


def main():
    left = k.zoom(frame(f"{S}/dip_old_sgranato.mov", 5.0), 1.1, (760, 1050)).filter(ImageFilter.GaussianBlur(0.6))
    right = k.zoom(frame(f"{S}/dip_0134.mov", 16.0), 1.15, (420, 900))
    right = ImageEnhance.Contrast(right).enhance(1.05).filter(ImageFilter.UnsharpMask(radius=2, percent=60))
    im = Image.new("RGB", (1080, 1920))
    im.paste(left.crop((350, 0, 890, 1920)), (0, 0))
    im.paste(right.crop((270, 0, 810, 1920)), (540, 0))
    ImageDraw.Draw(im).rectangle([537, 0, 542, 1920], fill=k.ORANGE)
    im = im.convert("RGBA")
    g = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        g.putpixel((0, y), int(160 * min(max((y - 1100) / 400, 0), 1)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (1080, 1920), 0)] * 3, g.resize((1080, 1920)))))
    k.put(im, k.label_img("PRIMA", k.WHITE, size=62, padx=26, fg=k.BLACK), 270, 340)
    k.put(im, k.label_img("OGGI", k.ORANGE, size=62, padx=26), 810, 340)
    t1 = k.label_img("97,5 KG A 70 KG", k.BLACK, size=92, padx=34)
    t2 = k.label_img("COME CI SIAMO ARRIVATI", k.ORANGE, size=70, padx=30)
    for w in (t1, t2):
        assert w.width <= 980, w.width
    k.put(im, t1, 540, 1290)
    k.put(im, t2, 540, 1420)
    im = im.convert("RGB")
    im.save(f"{OUT}/copertina_v2.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{OUT}/anteprima_griglia_v2.jpg", quality=92)


if __name__ == "__main__":
    main()
