"""Muscle up Nico "l'errore": aggiunge "28,75 KG" (riquadro scuro con bordo arancione che compare con un pop e poi
"respira" leggermente) sullo spezzone della tirata giusta (3,933-5,700 s), a sinistra sopra lo striscione per non coprire
Nico, l'etichetta TIRATA GIUSTA e i sottotitoli. Richiesta di Manuel 30/12.
Uso: python3 projects/nico_err_2875.py <nico_err.mp4> -> out/nico_err/nico_err_2875.mp4"""
import math, subprocess, sys, pathlib
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1]
OUT = pathlib.Path("/home/user/video-maker/out/nico_err"); OUT.mkdir(parents=True, exist_ok=True)
T0, T1, FPS = 3.933, 5.700, 30
W, H = 1080, 1920
ARANCIO = (232, 102, 44)
F = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", 74)
TXT = "28,75 KG"
bb = F.getbbox(TXT); tw, th = bb[2] - bb[0], bb[3] - bb[1]
PADX, PADY, BORD = 26, 18, 6
bw, bh = tw + 2 * PADX, th + 2 * PADY
X0, Y0 = 64, 400                        # sopra lo striscione a sinistra, sotto y 300 (safe zone feed)
fr = OUT / "frames"; fr.mkdir(exist_ok=True)
n = int(round((T1 - T0) * FPS)) + 2
for i in range(n):
    t = i / FPS
    s = min(1.0, t / 0.18); scale = 0.6 + 0.4 * (1 - (1 - s) ** 3) + (0.06 * math.sin(math.pi * s) if s < 1 else 0)
    glow = 0.5 + 0.5 * math.sin(2 * math.pi * 1.4 * max(0, t - 0.18))   # "respiro" leggero del bordo
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    box = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    if t > 0.18:                                                        # alone arancio tenue che pulsa
        a = int(40 + 50 * glow)
        d.rounded_rectangle((6, 6, bw + 34, bh + 34), 16, outline=ARANCIO + (a,), width=6)
    d.rounded_rectangle((20, 20, bw + 20, bh + 20), 10, fill=(14, 14, 16, 235), outline=ARANCIO + (255,), width=BORD)
    d.text((20 + PADX - bb[0], 20 + PADY - bb[1]), TXT, font=F, fill="white")
    sw, sh = int(box.width * scale), int(box.height * scale)
    box = box.resize((sw, sh), Image.LANCZOS)
    cx, cy = X0 + bw / 2 + 20 - 20, Y0 + bh / 2
    img.alpha_composite(box, (int(cx - sw / 2), int(cy - sh / 2)))
    img.save(fr / f"{i:03d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(fr / "%03d.png"), "-c:v", "qtrle",
                str(OUT / "badge.mov")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-itsoffset", str(T0), "-i", str(OUT / "badge.mov"),
                "-filter_complex", f"[0:v][1:v]overlay=0:0:enable='between(t,{T0},{T1 - 0.01})':eof_action=pass[v]",
                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", str(OUT / "nico_err_2875.mp4")], check=True)
print(OUT / "nico_err_2875.mp4")
