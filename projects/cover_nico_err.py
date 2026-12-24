#!/usr/bin/env python3
"""Copertina del reel "Nico muscle up: l'errore" (23/12/2026), V2 (Manuel: "falla meglio, con qualche dettaglio tecnico").
Fotogramma della prova nulla nel punto dell'errore (v_nullo_a25 a 3,8: corpo inarcato, gambe avanti, viso nitido) con
l'analisi a linee sopra: traccia rossa del bacino (oscillazione), verticale tratteggiata della sbarra, linea arancio del
corpo con l'angolo rispetto alla verticale, cerchi su spalle e bacino, NULLO rosso. Titolo in alto sul muro libero
"PERCHÉ HA SBAGLIATO" (nero) / "QUESTO MUSCLE UP" (arancio), dentro il ritaglio 3:4 della griglia (y 240-1680)."""
import math, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

SRC = "/home/user/Video-maker/src_nico_err/v_nullo_a25.mp4"
OUT = "/home/user/Video-maker/out/nico_err"
SS = 3.8
OR, RED, WH = k.ORANGE, (225, 35, 35), k.WHITE
# punti misurati sul fotogramma 3,8 (coordinate 1080x1920)
HANDS = [(404, 684), (668, 659)]
BAR_X = 536
SHO = (505, 1040)
HIP = (372, 1378)
TRACE = [(780, 1420), (720, 1465), (620, 1500), (500, 1488), (420, 1440), (HIP[0], HIP[1])]


def frame():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SS), "-i", SRC, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    im = Image.frombytes("RGB", (1080, 1920), raw)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=80, threshold=2))


def shade(im):
    """Muro in alto un po' piu' scuro (titolo leggibile) e fondo sfumato al buio."""
    g = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        top = 110 * max(0, 1 - y / 620)
        bot = 150 * min(max((y - 1500) / 420, 0), 1)
        g.putpixel((0, y), int(top + bot))
    im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (1080, 1920), 0)] * 3, g.resize((1080, 1920)))))


def analysis(im):
    def draw(d, P, ss):
        # verticale della sbarra (tratteggiata)
        y = 640
        while y < 1560:
            d.line([P(BAR_X, y), P(BAR_X, min(y + 30, 1560))], fill=WH + (235,), width=6 * ss)
            y += 52
        # traccia del bacino
        d.line([P(*p) for p in TRACE], fill=RED + (255,), width=11 * ss, joint="curve")
        # punta di freccia sulla traccia
        (x1, y1), (x2, y2) = TRACE[-2], TRACE[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        hd = 34
        d.polygon([P(x2 + 10 * math.cos(a), y2 + 10 * math.sin(a)),
                   P(x2 - hd * math.cos(a - 0.5), y2 - hd * math.sin(a - 0.5)),
                   P(x2 - hd * math.cos(a + 0.5), y2 - hd * math.sin(a + 0.5))], fill=RED + (255,))
        # linea del corpo spalle -> bacino (prolungata verso le gambe)
        ex = (HIP[0] + (HIP[0] - SHO[0]) * 0.35, HIP[1] + (HIP[1] - SHO[1]) * 0.35)
        d.line([P(*SHO), P(*ex)], fill=OR + (255,), width=9 * ss)
        # angolo tra la verticale (dalle spalle) e il corpo
        r = 210
        a0 = math.pi / 2                                   # verso il basso
        a1 = math.atan2(HIP[1] - SHO[1], HIP[0] - SHO[0])
        pts = [P(SHO[0] + r * math.cos(a0 + (a1 - a0) * i / 20), SHO[1] + r * math.sin(a0 + (a1 - a0) * i / 20))
               for i in range(21)]
        d.line(pts, fill=OR + (255,), width=7 * ss)
        y = SHO[1]
        while y < SHO[1] + r + 40:
            d.line([P(SHO[0], y), P(SHO[0], min(y + 18, SHO[1] + r + 40))], fill=OR + (255,), width=5 * ss)
            y += 30
        # cerchio sul bacino (sulle spalle coprirebbe il viso)
        for (cx, cy), rr in ((HIP, 92),):
            d.ellipse([P(cx - rr, cy - rr), P(cx + rr, cy + rr)], outline=OR + (255,), width=8 * ss)
        # puntini sulle mani (presa)
        for hx, hy in HANDS:
            d.ellipse([P(hx - 13, hy - 13), P(hx + 13, hy + 13)], fill=OR + (255,), outline=WH + (255,), width=3 * ss)
    k.aa(im, (60, 600, 1020, 1700), draw)


def main():
    im = frame().convert("RGBA")
    shade(im)
    analysis(im)
    q = k.label_img("?", OR, size=70, padx=22)
    k.put(im, q, 190, 1330)                                 # angolo: "?" accanto all'arco
    nul = k.label_img("NULLO", RED, size=64, padx=24)
    k.put(im, nul, 820, 880)
    t1 = k.label_img("PERCHÉ HA SBAGLIATO", k.BLACK, size=76, padx=30)
    t2 = k.label_img("QUESTO MUSCLE UP", k.ORANGE, size=86, padx=32)
    for w in (t1, t2):
        assert w.width <= 980, w.width
    k.put(im, t1, 540, 345)
    k.put(im, t2, 540, 470)
    im = im.convert("RGB")
    im.save(f"{OUT}/copertina.jpg", quality=94)
    im.crop((0, 240, 1080, 1680)).resize((360, 480)).save(f"{OUT}/anteprima_griglia.jpg", quality=92)


if __name__ == "__main__":
    main()
