#!/usr/bin/env python3
"""Storie per il reel "L'aria in pancia" (squat 200 kg), 02/12/2026. Stesso formato delle storie Elisabetta|Martina:
1) domanda secca con zona per lo sticker sondaggio ("Per compattarti nello squat, su cosa ti concentri?"), 2) spiegazione breve + "il reel nella prossima
storia". Fotogrammi: S1 20 s (in buca, luci rosa), S2 19 s (in buca, palestra beige). Uscita: out/stories_aria/"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

R = "/home/user/Video-maker"
OUT = f"{R}/out/stories_aria"
F = "/usr/share/fonts/opentype/inter/"
W, H = 1080, 1920
ORANGE, NAVY, IVORY = (232, 102, 44), (20, 48, 79), (242, 238, 227)


def font(name, size):
    return ImageFont.truetype(F + name, size)


def cover(img, w, h, cy=0.5):
    """Ritaglia l'immagine per riempire w x h (centrata, cy = centro verticale)."""
    s = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int(min(max(im.height * cy - h / 2, 0), im.height - h))
    return im.crop((x, y, x + w, y + h))


def logo(im):
    lg = Image.open(f"{R}/assets/brand/logo_mf_trasparente.png").convert("RGBA")
    lg = lg.resize((170, round(lg.height * 170 / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (56, 262 - lg.height // 2 + 40))


def box(d, xy_center, text, fnt, bg, fg=(255, 255, 255), pad=(26, 14)):
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    x, y = xy_center[0] - w / 2, xy_center[1] - h / 2
    d.rectangle([x, y, x + w, y + h], fill=bg)
    d.text((x + pad[0] - l, y + pad[1] - t), text, font=fnt, fill=fg)
    return y + h


def centered(d, y, text, fnt, fill=(255, 255, 255)):
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    d.text(((W - (r - l)) / 2 - l, y - t), text, font=fnt, fill=fill)
    return y + (b - t)


def footer(d):
    centered(d, 1800, "@_manuelferrante", font("Inter-SemiBold.otf", 34), (200, 200, 200))




def fade(im, top_from=None, start=700, span=450):
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        a = min(255, max(0, int((y - start) / span * 255)))
        if y < 380:
            a = max(a, int((380 - y) / 380 * 150))
        g.putpixel((0, y), a)
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 12)] * 3 + [g.resize((W, H))]))


def storia_1(s1):
    im = Image.new("RGBA", (W, H), (12, 12, 14, 255))
    im.paste(cover(s1, W, 1250, 0.40), (0, 0))
    fade(im, start=760, span=420)
    d = ImageDraw.Draw(im)
    box(d, (W / 2, 1000), "200 KG", font("Inter-BlackItalic.otf", 64), ORANGE)
    q1 = font("Inter-BlackItalic.otf", 84)
    y = centered(d, 1130, "PER COMPATTARTI", q1)
    y = centered(d, y + 26, "NELLO SQUAT, SU", q1)
    y = centered(d, y + 26, "COSA TI CONCENTRI?", q1, ORANGE)
    # zona sticker sondaggio libera: ~1480-1720
    footer(d)
    logo(im)
    im.convert("RGB").save(f"{OUT}/storia_1.png")


def storia_2(s2):
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    cx, cy, r = 540, 620, 190
    ph = s2.crop((100, 1060, 940, 1900)).resize((2 * r, 2 * r), Image.LANCZOS).convert("RGBA")  # in buca, faccia e bilanciere
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    ring = Image.new("RGBA", (2 * r + 16, 2 * r + 16), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([0, 0, 2 * r + 15, 2 * r + 15], fill=IVORY + (255,))
    im.alpha_composite(ring, (cx - r - 8, cy - r - 8))
    im.paste(ph, (cx - r, cy - r), m)
    t = font("Inter-BlackItalic.otf", 80)
    y = box(d, (W / 2, 900), "PRIMA L'ARIA", t, (0, 0, 0))
    y = box(d, (W / 2, y + 62), "IN PANCIA", t, ORANGE)
    s = font("Inter-SemiBold.otf", 44)
    y = centered(d, y + 70, "Addominali stretti e schiena dritta", s, IVORY)
    y = centered(d, y + 18, "servono, ma vengono dopo.", s, IVORY)
    y = centered(d, y + 46, "Prima mandi l'aria in pancia,", s, IVORY)
    y = centered(d, y + 18, "come se gonfiassi una busta,", s, IVORY)
    y = centered(d, y + 18, "e spingi contro la cintura.", s, IVORY)
    y = centered(d, y + 46, "Il core diventa un blocco:", s, IVORY)
    y = centered(d, y + 18, "schiena protetta, forza al bilanciere.", s, IVORY)
    box(d, (540, y + 120), "IL REEL NELLA PROSSIMA STORIA  →", font("Inter-BlackItalic.otf", 46), ORANGE)
    footer(d)
    logo(im)
    im.convert("RGB").save(f"{OUT}/storia_2.png")


if __name__ == "__main__":
    s1 = Image.open(f"{OUT}/s1.png").convert("RGB")
    s2 = Image.open(f"{OUT}/s2.png").convert("RGB")
    storia_1(s1)
    storia_2(s2)
    s = Image.new("RGB", (W * 2 + 40, H), (60, 60, 60))
    s.paste(Image.open(f"{OUT}/storia_1.png"), (0, 0)); s.paste(Image.open(f"{OUT}/storia_2.png"), (W + 40, 0))
    s.resize((s.width // 2, s.height // 2)).save(f"{OUT}/anteprima.jpg")
