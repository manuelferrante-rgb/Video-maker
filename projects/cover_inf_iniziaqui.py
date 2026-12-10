#!/usr/bin/env python3
"""Copertine 10/12 (stile "meta' foto + meta' grafico", come cover_trazioni75.py):
- INFORTUNIO V2: sopra lo squat a 180 kg che cede (dal montato, con "180 KG"), sotto pannello scuro con i 3 esercizi
  numerati (flesso-estensione, side bend, good morning) presi dal montato; titolo "3 ESERCIZI / CHE NON TOLGO PIU'".
- INIZIA QUI (fissato): sopra Manuel in camera, sotto 3 atleti in alzata; titolo "INIZIA QUI / COME LAVORO".
Anteprima del ritaglio 3:4 per entrambe."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R, W, H = "/home/user/Video-maker", 1080, 1920
U = "/root/.claude/uploads/335f6a65-df29-540f-830c-a06aece51746"
INF, IQ = f"{U}/0bb71377-infortunio_v2.mp4", f"{U}/d33d0e71-inizia_qui.mp4"
D = f"{R}/out/cover_10dic"
ORANGE, DARK = (232, 102, 44), (18, 20, 24)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
subprocess.run(["mkdir", "-p", D])


def frame(src, t):
    p = f"{D}/f_{abs(hash((src, t)))}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")


def box(im, txt, cx, y, size, bg, fg=(255, 255, 255), pad=(34, 18)):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = cx - w / 2
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


def top_half(img, split, y0=0):
    """Parte alta della foto che sfuma nel fondo scuro."""
    a = np.asarray(img.crop((0, y0, W, y0 + split))).astype(np.float32)
    yy = np.linspace(0, 1, split)[:, None, None]
    m = np.clip((yy - 0.62) / 0.36, 0, 1)
    a = a * (1 - m) + np.array(DARK) * m
    im = Image.new("RGBA", (W, H), DARK + (255,))
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 0))
    return im


def cell(im, img, x, y, w, h, label=None, num=None):
    card = Image.new("RGBA", (w + 10, h + 10), (255, 255, 255, 255))
    card.paste(img.resize((w, h), Image.LANCZOS), (5, 5))
    im.alpha_composite(card, (int(x), int(y)))
    if num:
        box(im, num, x + 40, y - 22, 40, ORANGE, pad=(16, 8))
    if label:
        box(im, label, x + (w + 10) / 2, y + h - 34, 28, (0, 0, 0), pad=(12, 7))


def save(im, name):
    im = im.convert("RGB")
    im.save(f"{D}/{name}.jpg", quality=95)
    im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/{name}_griglia.jpg", quality=92)


# ---------------- INFORTUNIO
im = top_half(frame(INF, 2.0), 1010)
box(im, "INFORTUNIO", 539, 250, 128, (200, 30, 30), pad=(40, 36))   # rosso, copre il "180 KG" del montato (310-768 x 260-418)
y = box(im, "3 ESERCIZI", W / 2, 760, 96, (0, 0, 0))     # piu' in alto: sotto ~1500 l'interfaccia copre
box(im, "CHE NON TOLGO PIÙ", W / 2, y, 88, ORANGE)
ex = [(8.5, "FLESSO-ESTENSIONE"), (9.5, "SIDE BEND"), (11.0, "GOOD MORNING")]
cw, chh, gap = 316, 420, 26
x = (W - (3 * (cw + 10) + 2 * gap)) / 2
for i, (t, lab) in enumerate(ex):
    f = frame(INF, t).crop((240, 1130, 840, 1920))
    cell(im, f, x + i * (cw + 10 + gap), 1040, cw, chh, label=lab, num=str(i + 1))
save(im, "copertina_infortunio")

# ---------------- INIZIA QUI
from PIL import ImageFilter
m = frame(IQ, 4.9)                               # Manuel in camera, occhi aperti e sguardo in camera
bg = m.resize((int(W * 1.3), int(H * 1.3))).crop((int(W * .15), 0, int(W * .15) + W, H)).filter(ImageFilter.GaussianBlur(30))
sm = m.resize((int(W * .8), int(H * .8)), Image.LANCZOS)
mk = Image.new("L", sm.size, 0)
ImageDraw.Draw(mk).rectangle([40, 40, sm.width - 40, sm.height - 40], fill=255)
bg.paste(sm, (int(W * .1), 70), mk.filter(ImageFilter.GaussianBlur(25)))              # la scritta STESSO METODO del montato resta sotto la foto
im = top_half(bg, 1010)
y = box(im, "INIZIA QUI", W / 2, 905, 112, (0, 0, 0))
box(im, "COME LAVORO", W / 2, y, 92, ORANGE)
A = f"{R}/src_10dic/atleti"
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
at = [("muscleup_nudo.mp4", 2.0, None, 0.0), ("trazioni_donna.mov", 2.0, HLG, 0.5), ("jasmin_squat.png", 0, None, 0.3)]   # Jasmin 200 kg (screenshot di Manuel, 10/12)
cw, chh, gap = 316, 390, 26
x = (W - (3 * (cw + 10) + 2 * gap)) / 2
for i, (fn, t, vf, vy) in enumerate(at):
    if fn.endswith(".png"):                       # screenshot: tolgo le bande nere sopra e sotto
        f = Image.open(f"{A}/{fn}").convert("RGB")
        g = np.asarray(f.convert("L"))
        rows = np.where(g.mean(1) > 15)[0]
        f = f.crop((0, rows.min(), f.width, rows.max()))
        f = f.crop((0, 400, 922, 1685))              # Jasmin dal bilanciere ai piedi
        f.save(f"{D}/at_{i}.png")
        fn = None
    out = f"{D}/at_{i}.png"
    if fn:
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{A}/{fn}", "-frames:v", "1"]
        subprocess.run(cmd + (["-vf", vf] if vf else []) + [out], check=True)
    f = Image.open(out).convert("RGB")
    fw, fh = f.size                               # ritaglio centrale con il rapporto della cella
    tw = min(fw, fh * cw / chh)
    th = tw * chh / cw
    y0 = (fh - th) * vy
    f = f.crop((int((fw - tw) / 2), int(y0), int((fw + tw) / 2), int(y0 + th)))
    cell(im, f, x + i * (cw + 10 + gap), 1160, cw, chh)
box(im, "100+ ATLETI", W / 2, 1160 + chh - 20, 48, ORANGE, pad=(20, 10))
save(im, "copertina_inizia_qui")
print("ok")
