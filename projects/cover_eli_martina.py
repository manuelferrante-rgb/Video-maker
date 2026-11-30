#!/usr/bin/env python3
"""Copertina "OGNI CORPO / HA LA SUA ALZATA" (30/11/2026, format "Due atleti, una scelta").
Fondo = split delle due alzate (Elisabetta col mento sopra la sbarra E1 25,6 s | Martina che scende M1 27,3 s), niente bordi
bianchi; etichetta FISSA di serie "DUE ATLETI, UNA SCELTA" sopra il titolo (solo in copertina, uguale in tutte le
puntate del format: usare `serie_label()`); titolo nero + arancio. Tutto dentro il ritaglio 3:4 (y 240-1680)."""
import subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

R, W, H = "/home/user/Video-maker", 1080, 1920
ORANGE, BLACK = (232, 102, 44), (12, 12, 12)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
D = f"{R}/out/cover_eli_martina"
sys.path.insert(0, R)
from make_reel import Matter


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


def cutout(t):
    """Manuel scontornato dal parlato (metodo della copertina Tira giu': niente bordo bianco tra i ricci)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{R}/src_30nov/parlato.MOV", "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    mt = Matter(f"{R}/models/u2net_human_seg.onnx")
    a0 = mt.run([fr])[0]
    person = (a0 > 0.3).astype(np.uint8)
    band = cv2.dilate(person, np.ones((61, 61), np.uint8))
    # pelle = colore del muro: l'interno della sagoma va riempito tutto (niente buchi sulla guancia)
    m0 = (a0 > 0.5).astype(np.uint8)
    cnts, _ = cv2.findContours(m0, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(m0)
    cv2.drawContours(filled, [max(cnts, key=cv2.contourArea)], -1, 1, thickness=-1)
    core = cv2.erode(filled, np.ones((9, 9), np.uint8))
    small = cv2.resize(fr, (W // 4, H // 4))
    msk = cv2.resize(band * 255, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
    wall = cv2.resize(cv2.inpaint(small, msk, 15, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
    wall = cv2.GaussianBlur(wall, (0, 0), 6).astype(np.float32)
    f32 = fr.astype(np.float32)
    diff = np.abs(f32 - wall).max(axis=2)          # quanto il pixel si stacca dal muro (bianco)
    aw = np.clip((diff - 24) / 50.0, 0, 1)
    alpha = np.where(core > 0, 1.0, aw * (band > 0))
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 0.8)
    # colore "pulito" sui bordi: tolgo la parte di muro mescolata nei ricci (niente alone bianco)
    am = np.clip(alpha, 0.05, 1)[..., None]
    fgc = np.clip((f32 - (1 - am) * wall) / am, 0, 255)
    fgc = np.where(alpha[..., None] > 0.98, f32, fgc)
    alpha = np.clip((alpha - 0.2) / 0.8, 0, 1)
    # niente bordo bianco (Manuel): bordo ristretto di 2 px su tutta la sagoma + bordo dei ricci piu' duro
    alpha = cv2.erode(alpha.astype(np.float32), np.ones((5, 5), np.uint8))
    edge = (core == 0)
    alpha = np.where(edge, np.clip((alpha - 0.3) / 0.7, 0, 1) ** 1.4, alpha)
    # fuori dall'interno pieno: i pixel col colore del muro (il bianco tra i ricci) vanno via del tutto
    wallish = np.clip((diff - 60) / 35.0, 0, 1)
    ring = (filled > 0) & (cv2.erode(filled, np.ones((91, 91), np.uint8)) == 0) & (np.arange(H) < 1250)[:, None]
    alpha = np.where(edge | ring, np.minimum(alpha, wallish), alpha)   # anche il bianco tra i ricci dentro la sagoma
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.7)      # via la nebbia chiara attorno ai capelli
    x = np.arange(W)
    alpha = alpha * np.clip(np.minimum(x, W - 1 - x) / 120.0, 0, 1)[None, :]
    alpha = alpha * np.clip((H - 1 - np.arange(H)) / 60.0, 0, 1)[:, None]   # il busto sfuma in basso, niente taglio dritto
    return fgc, alpha


def make():
    left = frame(f"{R}/src_30nov/E1.mp4", 25.6)
    right = frame(f"{R}/src_30nov/M1.MOV", 26.6)   # faccia alta, sopra la testa di Manuel
    im = Image.new("RGB", (W, H))
    # ogni meta' = ritaglio del fotogramma (centro x, y in alto, zoom) riportato a 540x1920: niente fasce vuote
    for i, (fr, cx, ytop, z) in enumerate(((left, 620, 0, 1.0), (right, 610, 330, 1.12))):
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
    im = ImageEnhance.Contrast(im).enhance(1.04)
    # Manuel scontornato al centro, mezzo busto, mento appena sopra l'etichetta (fotogramma 20,0 s, deciso)
    fgc, alpha = cutout(20.0)
    SC, CY = 0.62, 1235 - 1150 * 0.62
    M = np.float32([[SC, 0, W / 2 * (1 - SC)], [0, SC, CY]])
    fg = cv2.warpAffine(fgc, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    bg = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR).astype(np.float32)
    shd = cv2.GaussianBlur(al, (0, 0), 30)[..., None]
    bg = bg * (1 - 0.5 * shd)
    img = bg * (1 - al[..., None]) + fg * al[..., None]
    g = np.clip((np.arange(H) - 1600) / 260.0, 0, 1)[:, None, None]
    img = img * (1 - 0.9 * g)
    im = Image.fromarray(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")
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
