#!/usr/bin/env python3
"""Copertine 30/12/2026: Elia ("145 KG DI SQUAT" / "PRIMA ERA COSÌ", con riquadro dello squat vecchio) e serie Road to 200
("ROAD TO 200" / "OGGI 180", con la barra 130 -> 180 -> 200). Testi entro y 1550 e dentro il ritaglio 3:4 (240-1680)."""
import subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import elia_squat as e
import road_200 as r
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


def frame(path, ss):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-frames:v", "1", "-vf",
                          "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920", "-f",
                          "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    im = Image.frombytes("RGB", (1080, 1920), raw)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.1)).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=80, threshold=2)).convert("RGBA")


def shade(im, top=0):
    g = Image.new("L", (1, 1920))
    for y in range(1920):
        g.putpixel((0, y), int(top * max(0, 1 - y / 700) + 175 * min(max((y - 1150) / 450, 0), 1)))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", im.size, 0)] * 3, g.resize(im.size))))


def titles(im, a, b, sa, sb):
    for t, bg, s, y in ((a, k.BLACK, sa, 1340), (b, k.ORANGE, sb, 1472)):
        l = k.label_img(t, bg, size=s, padx=32)
        assert l.width <= 980 and y + l.height / 2 <= 1550, (l.size, y)
        k.put(im, l, 540, y)


def save(im, out):
    im = im.convert("RGB")
    im.save(f"{out}/copertina.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{out}/anteprima_griglia.jpg", quality=92)


def elia():
    im = frame(e.GARA, 22.35)
    shade(im)
    box = (60, 265, 380, 718)
    w, h = box[2] - box[0], box[3] - box[1]
    old = frame(e.OLD, 4.4).crop((340, 330, 340 + 740, 330 + 1047)).resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 2 * w - 1, 2 * h - 1], radius=52, fill=255)
    im.paste(old, box[:2], m.resize((w, h), Image.LANCZOS))

    def b(d, Q, ss):
        d.rounded_rectangle([Q(*box[:2]), Q(*box[2:])], radius=26 * ss, outline=k.ORANGE + (255,), width=8 * ss)
    k.aa(im, (box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10), b)
    k.put(im, k.label_img("PRIMA", k.ORANGE, size=54, padx=22), 220, 712)
    titles(im, "145 KG DI SQUAT", "PRIMA ERA COSÌ", 92, 92)
    save(im, e.OUT)


def road():
    im = frame(r.N180, 4.75)
    shade(im, 120)
    y, xs, f = 380, (160, 700, 920), k.font(k.F_BI, 74)

    def bar(d, Q, ss):
        d.line([Q(xs[0], y), Q(xs[1], y)], fill=k.WHITE + (255,), width=14 * ss)
        x = xs[1] + 40
        while x < xs[2] - 45:
            d.line([Q(x, y), Q(x + 24, y)], fill=k.ORANGE + (255,), width=14 * ss)
            x += 44
        for x in xs[:2]:
            d.ellipse([Q(x - 28, y - 28), Q(x + 28, y + 28)], fill=k.WHITE + (255,))
        for q in range(10):
            d.arc([Q(xs[2] - 38, y - 38), Q(xs[2] + 38, y + 38)], q * 36, q * 36 + 22, fill=k.ORANGE + (255,),
                  width=11 * ss)
    k.aa(im, (100, 320, 1000, 440), bar)
    for x, n in zip(xs, ("130", "180", "200")):
        ImageDraw.Draw(im).text((x, 480), n, font=f, fill=(k.ORANGE if n == "200" else k.WHITE) + (255,), anchor="mm",
                                stroke_width=6, stroke_fill=(0, 0, 0, 255))
    titles(im, "ROAD TO 200", "OGGI 180", 104, 92)
    save(im, r.OUT)


elia(), road()
