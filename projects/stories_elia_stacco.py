"""Storie prima del reel di Elia (stacco 180 nullo), 18/12/2026.
1) video: il 180 che non sale + "180 KG DI STACCO FALLITI" / "Cosa ha bloccato il bilanciere?" + zona per lo sticker quiz
2) immagine: 175 chiusi | 180 fallito + zona per il box domande "Cosa miglioreresti per il 180?"
Poi Manuel ricondivide il reel.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

import ast
import types

# importa da stories_set2 solo costanti e funzioni (il file genera anche le sue storie se eseguito)
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stories_set2.py")).read()
_tree = ast.parse(_src)
_tree.body = [n for n in _tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
              or (isinstance(n, ast.Assign) and not isinstance(n.value, ast.Call))]
S = types.ModuleType("S")
exec(compile(_tree, "stories_set2", "exec"), S.__dict__)

SRC = "/home/user/Video-maker/src_elia"
OUT = "/home/user/Video-maker/out/stories_elia"
os.makedirs(OUT, exist_ok=True)
S.D = OUT
W, H = S.W, S.H
TM = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def frame(clip, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{SRC}/{clip}", "-frames:v", "1",
                    "-vf", TM, out], check=True)
    return out


def handle(im):
    d = ImageDraw.Draw(im)
    ft = S.f(S.FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, 1600), txt, font=ft, fill=S.IVORY + (170,))


# ---------- STORIA 1: video del 180 ----------
# layout a fasce: titolo in alto, fascia LIBERA per il quiz, video sotto (il quiz non copre Elia)
VY = 960                      # inizio del video
VH = H - VY                   # 960 px di video, larghezza piena
ov = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(ov)
for yy in range(VY):
    t = yy / VY
    d.line([(0, yy), (W, yy)], fill=(int(10 + 10 * t), int(26 + 16 * t), int(44 + 22 * t), 255))
for x0 in range(-VY, W + 120, 120):  # righe diagonali leggere come nelle altre storie
    d.polygon([(x0, 0), (x0 + 46, 0), (x0 + 46 + VY * 0.45, VY), (x0 + VY * 0.45, VY)], fill=S.NAVY + (60,))
d.rectangle([0, VY - 8, W, VY], fill=S.ORANGE + (255,))
y = S.label(ov, "180 KG DI STACCO", 290, 70)
y = S.label(ov, "FALLITI", y + 6, 70, box=S.ORANGE)
S.text_block(ov, ["Cosa ha bloccato il bilanciere?"], y + 22, 52, font=S.FX, color=S.IVORY)
S.sticker_zone(ov, 630, VY - 20, "SCEGLI LA RISPOSTA")
S.logo(ov, w=200, x=56, y=140)  # logo in alto a sinistra, sopra il titolo (versione A scelta da Manuel)
ov.save(f"{OUT}/_ov1.png")
# due prospettive del 180: da davanti (sr3 = registrazione schermo, 3 dischi rossi + 2,5) e in diagonale (IMG_6528)
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-ss", "13.4", "-t", "2.3", "-i", f"{SRC}/sr3.mov",
    "-ss", "13.9", "-t", "3.8", "-i", f"{SRC}/IMG_6528.MOV",
    "-loop", "1", "-i", f"{OUT}/_ov1.png",
    "-filter_complex",
    f"[0:v]crop=970:862:0:360,scale={W}:{VH},setsar=1,fps=30,format=yuv420p[a];"
    f"[1:v]{TM},crop=1500:1333:0:1720,scale={W}:{VH},setsar=1,fps=30[b];"
    f"[a][b]concat=n=2:v=1:a=0,pad={W}:{H}:0:{VY}[v];[v][2:v]overlay=0:0:shortest=1,format=yuv420p[o]",
    "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-movflags", "+faststart",
    f"{OUT}/storia1_180_fallito.mp4"], check=True)

# ---------- STORIA 2: 175 chiusi | 180 fallito + box domande ----------
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "16.0", "-i", f"{SRC}/sr2.mov", "-frames:v", "1", f"{OUT}/_f175.png"], check=True)
f175 = f"{OUT}/_f175.png"  # 175 da davanti, chiuso a gambe tese (3 dischi rossi)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "15.0", "-i", f"{SRC}/sr3.mov", "-frames:v", "1", f"{OUT}/_f180.png"], check=True)
f180 = f"{OUT}/_f180.png"  # 180 da davanti, il bilanciere non si stacca
bg = S.background(f180, crop_y=0.6, dark=0.72, blur=18)
y = S.label(bg, "175 CHIUSI. 180 NO.", 430, 84)
cw, ch, cy = 456, 560, y + 36
# ritagli sorgente (2160x3840): Elia nel 175 a destra del giudice, nel 180 a sinistra
S.photo_card(bg, f175, (0, 0, 1044, 1282), 60, cy, cw, ch, label_txt="175 KG", label_box=(0, 0, 0))
S.photo_card(bg, f180, (0, 200, 970, 1391), W - 60 - cw, cy, cw, ch, label_txt="180 KG", label_box=S.ORANGE)
S.sticker_zone(bg, cy + ch + 110, 1480, "COSA MIGLIORERESTI PER I 180?")
handle(bg)
S.save(bg, "storia2_175_180")
print("ok", OUT)
