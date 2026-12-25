#!/usr/bin/env python3
"""Trial "Dimmi il tuo massimale di trazioni. Sii onesto." (25/12/2026), stile nogravity.workout: una sola scritta
fissa in stile testo di Instagram sopra una trazione zavorrata in loop, ~6,7 s, muto (la musica la mette Manuel).
Clip: Drive "Broll IG" "Traiettoria efficiente verticale" (1-6VZfCqcRCZjXnfoT_Oqrcx68ciRWKiu), 2 ripetizioni con
cintura e disco, parte e finisce appeso = loop pulito. Scritta nel terzo basso: in alto c'e' la testa a fine tirata.
Uscita: out/massimale_trazioni/massimale_trazioni.mp4 + cover.jpg"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "/home/user/Video-maker"
SRC = f"{ROOT}/src_traz/1-6VZfCqcRCZjXnfoT_Oqrcx68ciRWKiu.mov"
OUT = f"{ROOT}/out/massimale_trazioni"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
TESTO = ["Dimmi il tuo massimale", "di trazioni.", "", "Sii onesto."]
Y0 = 1150  # nel feed 4:5 si vede y ~285-1635; sotto 1500 ci sono caption e nome

f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 68)
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
y = Y0
for riga in TESTO:
    if riga:
        dt.text((W / 2, y), riga, font=f, fill="white", anchor="ma")
        ds.text((W / 2 + 2, y + 3), riga, font=f, fill=(0, 0, 0, 230), anchor="ma")
    y += 84 if riga else 40
sh = sh.filter(ImageFilter.GaussianBlur(5))
ov = Image.alpha_composite(sh, txt)
ov.save(f"{OUT}/testo.png")

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", f"{OUT}/testo.png", "-filter_complex",
                f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v];[v][1]overlay=0:0,format=yuv420p",
                "-an", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-r", "30", "-movflags", "+faststart",
                f"{OUT}/massimale_trazioni.mp4"], check=True)
# copertina: punto piu' alto della prima ripetizione, stessa scritta (regola dei reel a scritta unica)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", f"{OUT}/massimale_trazioni.mp4", "-frames:v", "1",
                "-q:v", "2", f"{OUT}/cover.jpg"], check=True)
c = Image.open(f"{OUT}/cover.jpg")
prev = c.copy(); d = ImageDraw.Draw(prev)
d.rectangle((0, 240, W - 1, 1680), outline=(232, 102, 44), width=6)  # ritaglio 3:4 della griglia
prev.resize((540, 960)).save(f"{OUT}/cover_anteprima_griglia.jpg")
print(OUT)
