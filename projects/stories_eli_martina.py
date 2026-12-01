#!/usr/bin/env python3
"""Storie per il reel "Ogni corpo ha la sua alzata" (Elisabetta | Martina), 01/12/2026.
Formato nuovo e piu' semplice (richiesta di Manuel): 1) domanda secca con zona sticker, 2) spiegazione breve +
"il reel nella prossima storia". Logo piccolo in alto a sinistra. Uscita: out/stories_eli_martina/storia_1.png, _2.png"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

R = "/home/user/Video-maker"
OUT = f"{R}/out/stories_eli_martina"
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


def storia_1(eli, mar):
    im = Image.new("RGBA", (W, H), (12, 12, 14, 255))
    top = 0, 1150
    im.paste(cover(eli, 540, top[1], 0.5), (0, 0))
    im.paste(cover(mar, 540, top[1], 0.55), (540, 0))
    # sfumatura al buio in basso e leggera in alto (per il logo)
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        a = 0
        if y > 700:
            a = min(255, int((y - 700) / 450 * 255))
        if y < 380:
            a = max(a, int((380 - y) / 380 * 150))
        g.putpixel((0, y), a)
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 12)] * 3 + [g.resize((W, H))]))
    d = ImageDraw.Draw(im)
    d.line([(540, 0), (540, 1000)], fill=(255, 255, 255), width=6)
    fl = font("Inter-BlackItalic.otf", 56)
    box(d, (270, 960), "SBARRA", fl, (0, 0, 0))
    box(d, (810, 960), "BILANCIERE", fl, ORANGE)
    q1 = font("Inter-BlackItalic.otf", 92)
    y = centered(d, 1150, "TU SEI PIÙ DA", q1)
    y = centered(d, y + 30, "SBARRA", q1, ORANGE)
    centered(d, y + 30, "O BILANCIERE?", q1)
    # zona sticker libera: 1460-1700
    footer(d)
    logo(im)
    im.convert("RGB").save(f"{OUT}/storia_1.png")


def storia_2(eli, mar):
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    # due foto tonde affiancate
    for img, cx, cy, fy in ((eli, 360, 640, 0.33), (mar, 720, 640, 0.52)):
        ph = cover(img, 300, 300, fy).convert("RGBA")
        m = Image.new("L", (300, 300), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255)
        ring = Image.new("RGBA", (316, 316), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([0, 0, 315, 315], fill=IVORY + (255,))
        im.alpha_composite(ring, (cx - 158, cy - 158))
        im.paste(ph, (cx - 150, cy - 150), m)
    fb = font("Inter-BlackItalic.otf", 40)
    box(d, (360, 840), "SBARRA", fb, (0, 0, 0))
    box(d, (720, 840), "BILANCIERE", fb, ORANGE)
    t = font("Inter-BlackItalic.otf", 76)
    y = centered(d, 970, "OGNI CORPO", t)
    y = centered(d, y + 22, "HA LA SUA ALZATA", t, ORANGE)
    s = font("Inter-SemiBold.otf", 46)
    y = centered(d, y + 70, "Leve, peso e mobilità", s, IVORY)
    y = centered(d, y + 18, "decidono dove vai forte.", s, IVORY)
    y = centered(d, y + 46, "Il punto forte lo sfrutti.", s, IVORY)
    y = centered(d, y + 18, "Quello debole lo curi, senza mollarlo.", s, IVORY)
    box(d, (540, y + 130), "IL REEL NELLA PROSSIMA STORIA  →", font("Inter-BlackItalic.otf", 46), ORANGE)
    footer(d)
    logo(im)
    im.convert("RGB").save(f"{OUT}/storia_2.png")


if __name__ == "__main__":
    eli = Image.open(f"{OUT}/eli.png").convert("RGB")
    mar = Image.open(f"{OUT}/mar.png").convert("RGB")
    storia_1(eli, mar)
    storia_2(eli, mar)
    s = Image.new("RGB", (W * 2 + 40, H), (60, 60, 60))
    s.paste(Image.open(f"{OUT}/storia_1.png"), (0, 0)); s.paste(Image.open(f"{OUT}/storia_2.png"), (W + 40, 0))
    s.resize((s.width // 2, s.height // 2)).save(f"{OUT}/anteprima.jpg")
