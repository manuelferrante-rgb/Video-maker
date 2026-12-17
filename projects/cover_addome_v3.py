#!/usr/bin/env python3
"""Copertine ADDOME V3 (17/12): squat 200 (IMG_6947, 20,6 s, colore opzione 6 = tonemap hable) + addome (live.mov).
Tre versioni: A sopra/sotto, B squat a tutto schermo + addome in riquadro, C affiancate. Titoli entro y 1550,
anteprima del ritaglio 3:4 (y 240-1680)."""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, W, H = "/home/user/Video-maker", 1080, 1920
D = f"{R}/out/cover_addome_v3"
ORANGE = (232, 102, 44)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
HABLE = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "20.6", "-i", f"{R}/src_squat200/IMG_6947.MOV",
                "-frames:v", "1", "-vf", HABLE, f"{D}/squat.png"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", f"{R}/src_addome/live.mov", "-frames:v", "1",
                f"{D}/addome.png"], check=True)
SQ = Image.open(f"{D}/squat.png").convert("RGB")     # 2160x3840
AB = Image.open(f"{D}/addome.png").convert("RGB")    # 1440x1920


def crop_fit(img, cx, cy, cw, tw, th):
    """ritaglio centrato in (cx, cy) largo cw (pixel sorgente) con il rapporto tw:th"""
    ch = cw * th / tw
    x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    return img.crop((x0, y0, x0 + int(cw), y0 + int(ch))).resize((tw, th), Image.LANCZOS)


def sharp(im):
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))


def box(d, txt, y, size, bg, cx=W / 2):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + 60, b - t + 32
    x0 = cx - w / 2
    d.rectangle([x0, y, x0 + w, y + h], fill=bg)
    d.text((x0 + 30 - l, y + 16 - t), txt, font=ft, fill=(255, 255, 255))
    return y + h


def save(im, name):
    im.save(f"{D}/{name}.jpg", quality=95)
    im.crop((0, 240, W, 1680)).save(f"{D}/{name}_3x4.jpg", quality=90)


# squat: viso a ~(1330, 1520), disco a destra, ginocchio ~(1400, 2700) nel 2160x3840
# A: sopra squat (y 0-1060), sotto addome (y 1060-1920), titolo sulla linea di stacco
A = Image.new("RGB", (W, H))
A.paste(sharp(crop_fit(SQ, 1250, 1600, 1900, W, 1060)), (0, 0))
A.paste(sharp(crop_fit(AB, 790, 1180, 620, W, 860)), (0, 1060))
d = ImageDraw.Draw(A)
box(d, "200 KG", 300, 90, ORANGE, cx=300)
y = box(d, "L'ADDOME CHE", 1000, 74, (0, 0, 0))
box(d, "REGGE 200 KG", y, 74, ORANGE)
save(A, "A_sopra_sotto")

# B: squat a tutto schermo, addome in riquadro arrotondato in alto a sinistra
B = sharp(crop_fit(SQ, 1250, 2000, 2000, W, H))
ins = sharp(crop_fit(AB, 790, 1180, 470, 380, 520))
m = Image.new("L", ins.size, 0)
ImageDraw.Draw(m).rounded_rectangle([0, 0, ins.width - 1, ins.height - 1], 36, fill=255)
fr = Image.new("RGB", (ins.width + 16, ins.height + 16), (255, 255, 255))
fm = Image.new("L", fr.size, 0)
ImageDraw.Draw(fm).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 42, fill=255)
B.paste(fr, (52, 312), fm)
B.paste(ins, (60, 320), m)
d = ImageDraw.Draw(B)
y = box(d, "LA MIA ROUTINE ADDOME", 1300, 66, (0, 0, 0))
box(d, "PER REGGERE 200 KG", y, 66, ORANGE)
save(B, "B_riquadro")

# C: affiancate (squat a sinistra, addome a destra), etichette alla stessa altezza, titolo sotto
C = Image.new("RGB", (W, H))
C.paste(sharp(crop_fit(SQ, 1250, 1900, 1060, 540, H)), (0, 0))
C.paste(sharp(crop_fit(AB, 780, 1200, 400, 540, H)), (540, 0))
d = ImageDraw.Draw(C)
d.rectangle([536, 0, 544, H], fill=(0, 0, 0))
box(d, "200 KG", 330, 70, ORANGE, cx=270)
box(d, "ADDOME", 330, 70, (0, 0, 0), cx=810)
y = box(d, "NON SOLO ESTETICA", 1300, 72, (0, 0, 0))
box(d, "L'ADDOME CHE REGGE 200 KG", y, 58, ORANGE)
save(C, "C_affiancate")
