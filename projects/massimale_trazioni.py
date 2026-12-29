#!/usr/bin/env python3
"""Trial "Dimmi il tuo massimale di trazioni. Sii onesto." (25/12/2026), stile nogravity.workout: una sola scritta
fissa in stile testo di Instagram sopra una trazione zavorrata in loop, ~6,7 s, muto (la musica la mette Manuel).
Clip finale (25/12): IMG_9853 di Manuel (maglia azzurra, disco), ripetizioni 4,4-8,0 + 9,9-13,4 s montate in
Dip (28/12): IMG_0218 di Manuel (maglia fucsia), 3 ripetizioni COMPLETE (2,4-5,8 / 8,3-11,6 / 14,3-17,6 s) in src_dip/dip0218_cut.mp4,
abbassato di 140 px (crop+pad+fillborders smear) e scritta in alto: Y0=290 python3 projects/massimale_trazioni.py src_dip/dip0218_cut2.mp4 0 12 1.4 dip
src_traz/IMG_9853_cut.mp4 (via le pause da appeso). Comando: python3 projects/massimale_trazioni.py src_traz/IMG_9853_cut.mp4 0 8
cintura e disco, parte e finisce appeso = loop pulito. Scritta nel terzo basso: in alto c'e' la testa a fine tirata.
Uscita: out/massimale_trazioni/massimale_trazioni.mp4 + cover.jpg"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "/home/user/Video-maker"
import sys
# Manuel 25/12: serve un video SUO (non atleti). Uso: python3 projects/massimale_trazioni.py <video> [inizio] [durata]
SRC = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/src_traz/1-6VZfCqcRCZjXnfoT_Oqrcx68ciRWKiu.mov"
SS = sys.argv[2] if len(sys.argv) > 2 else "0"
DUR = sys.argv[3] if len(sys.argv) > 3 else "8"
COVER_T = sys.argv[4] if len(sys.argv) > 4 else "1.0"  # mento sopra la sbarra
ES = sys.argv[5] if len(sys.argv) > 5 else "trazioni"  # 28/12: stesso formato anche per dip, squat...
OUT = os.environ.get("OUT") or (f"{ROOT}/out/massimale_trazioni" if ES == "trazioni" else f"{ROOT}/out/massimale_{ES}")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
CTA = os.environ.get("CTA", "Scrivi i kg nei commenti 👇")  # ads 29/12: "Scrivimelo in DM 👇" per l'obiettivo Messaggi
TESTO = ["Dimmi il tuo massimale", f"di {ES}. Sii onesto.", "", CTA]  # CTA chiara (Manuel 25/12)
Y0 = int(os.environ.get("Y0", 1150))
STROKE = int(os.environ.get("STROKE", 0))  # ads 29/12: bordo sottile su fondi chiari  # nel feed 4:5 si vede y ~285-1635; sotto 1500 ci sono caption e nome

f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 68)
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
y = Y0
for riga in TESTO:
    if riga:
        emoji = riga.endswith("\U0001F447")
        t = riga[:-1].rstrip() if emoji else riga
        ew = 74 if emoji else 0
        x = W / 2 - ew / 2 - (8 if emoji else 0)
        dt.text((x, y), t, font=f, fill="white", anchor="ma", stroke_width=STROKE, stroke_fill=(0, 0, 0, 255))
        ds.text((x + 2, y + 3), t, font=f, fill=(0, 0, 0, 230), anchor="ma")
        if emoji:  # Noto Color Emoji esiste solo a 109 px: lo disegno a parte e lo rimpicciolisco
            e = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
            ImageDraw.Draw(e).text((0, 0), "\U0001F447", font=ImageFont.truetype(
                "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109), embedded_color=True)
            e = e.resize((ew, int(ew * 128 / 136)), Image.LANCZOS)
            txt.alpha_composite(e, (int(x + f.getlength(t) / 2 + 12), y + 2))
    y += 84 if riga else 40
sh = sh.filter(ImageFilter.GaussianBlur(5))
ov = Image.alpha_composite(sh, txt)
ov.save(f"{OUT}/testo.png")

subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", SS, "-t", DUR, "-i", SRC, "-i", f"{OUT}/testo.png", "-filter_complex",
                f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v];[v][1]overlay=0:0,format=yuv420p",
                "-an", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-r", "30", "-movflags", "+faststart",
                f"{OUT}/massimale_{ES}.mp4"], check=True)
# copertina: punto piu' alto della prima ripetizione, stessa scritta (regola dei reel a scritta unica)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", COVER_T, "-i", f"{OUT}/massimale_{ES}.mp4", "-frames:v", "1",
                "-q:v", "2", f"{OUT}/cover.jpg"], check=True)
c = Image.open(f"{OUT}/cover.jpg")
prev = c.copy(); d = ImageDraw.Draw(prev)
d.rectangle((0, 240, W - 1, 1680), outline=(232, 102, 44), width=6)  # ritaglio 3:4 della griglia
prev.resize((540, 960)).save(f"{OUT}/cover_anteprima_griglia.jpg")
print(OUT)
