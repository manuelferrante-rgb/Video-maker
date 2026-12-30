"""Storie in combo con i 2 reel di Nico sul muscle up (30/12/2026, chat strategia).
Ordine: 1 (video nullo + SONDAGGIO forza/tecnica) -> 2 (la scelta + SONDAGGIO tutto/scegliere) -> REEL "la scelta"
-> 3 (QUIZ perche' si e' piantato) -> REEL "l'errore" -> 4 (CTA: rispondi MUSCLE UP).
Gli sticker (sondaggi, quiz) li mette Manuel nelle zone libere indicate. Stile e helper da stories_set2.py.
Uso: python3 projects/stories_nico_mu.py -> out/stories_nico_mu/"""
import ast
import os
import subprocess
import types

from PIL import Image, ImageDraw

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stories_set2.py")).read()
_tree = ast.parse(_src)
_tree.body = [n for n in _tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
              or (isinstance(n, ast.Assign) and not isinstance(n.value, ast.Call))]
S = types.ModuleType("S")
exec(compile(_tree, "stories_set2", "exec"), S.__dict__)

SRC = "/home/user/video-maker/src_nicomu"   # nullo1.mov (diretta gara 23,75 nullo), old2875.mp4, mu_traz.mp4
# Drive: nullo1 = 1kB7g6GeQmCp0EovG-81GYu9XFz0GcT73, old2875 = 1v0xht3oVwL0M3WA8Iq5KpNKq3TNgJm8e, mu_traz = 1MbCbqY1OBxW2XC5k7HYplSl1Uvf0BOOd
OUT = "/home/user/video-maker/out/stories_nico_mu"
os.makedirs(OUT, exist_ok=True)
S.D = OUT
S.LOGO = "/home/user/video-maker/assets/brand/logo_mf_trasparente.png"
W, H = S.W, S.H


def frame(clip, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{SRC}/{clip}", "-frames:v", "1", out], check=True)
    return out


def handle(im, y=1600):
    d = ImageDraw.Draw(im)
    ft = S.f(S.FX, 30)
    txt = "@_manuelferrante"
    d.text(((W - ft.getlength(txt)) / 2, y), txt, font=ft, fill=S.IVORY + (170,))


def next_tag(im, y, txt):
    """etichetta "nella prossima storia" con frecce a destra."""
    y2 = S.label(im, txt, y, 46, box=S.ORANGE)
    return y2


# ---------- STORIA 1: video del nullo + sondaggio ----------
VY = 800                                   # inizio del video (sotto: titolo + zona sondaggio)
VH = H - VY
ov = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(ov)
for yy in range(VY):
    t = yy / VY
    d.line([(0, yy), (W, yy)], fill=(int(10 + 10 * t), int(26 + 16 * t), int(44 + 22 * t), 255))
for x0 in range(-VY, W + 120, 120):
    d.polygon([(x0, 0), (x0 + 46, 0), (x0 + 46 + VY * 0.45, VY), (x0 + VY * 0.45, VY)], fill=S.NAVY + (60,))
d.rectangle([0, VY - 8, W, VY], fill=S.ORANGE + (255,))
y = S.label(ov, "HA GIÀ FATTO 28,75 KG", 300, 66)
y = S.label(ov, "IN GARA: NULLO", y + 6, 66, box=S.ORANGE)
S.text_block(ov, ["Secondo te cosa è successo?"], y + 22, 48, font=S.FX, color=S.IVORY)
S.sticker_zone(ov, 680, VY - 10, "VOTA QUI SOTTO")
S.logo(ov, w=170, x=56, y=120)
ov.save(f"{OUT}/_ov1.png")
# crop sulla sbarra (diretta orizzontale 2622x1206): Nico a x ~1100; rallentato a 0,7x
cw = int(1000 * W / VH)
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-ss", "2.6", "-t", "4.0", "-i", f"{SRC}/nullo1.mov",
    "-loop", "1", "-i", f"{OUT}/_ov1.png",
    "-filter_complex",
    f"[0:v]crop={cw}:1000:{1100 - cw // 2}:40,scale={W}:{VH},setsar=1,setpts=PTS/0.7,fps=30,"
    f"pad={W}:{H}:0:{VY}[v];[v][1:v]overlay=0:0:shortest=1,format=yuv420p[o]",
    "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-movflags", "+faststart",
    f"{OUT}/storia1_nullo_sondaggio.mp4"], check=True)

# ---------- STORIA 2: la scelta + sondaggio ----------
f2 = frame("old2875.mp4", 34.3, f"{OUT}/_f2.png")       # gara vecchia, Nico sopra la sbarra
bg = S.background(f2, crop_y=0.35, dark=0.58, blur=3, zoom=1.15, cx=0.75)
y = S.label(bg, "IL MUSCLE UP", 380, 76)
y = S.label(bg, "È IL SUO PUNTO FORTE", y + 6, 76)
y = S.text_block(bg, ["Ma sul totale porta meno chili", "di dip e squat."], y + 40, 52, font=S.FX, color=S.IVORY,
                 hl={"MENO", "CHILI"})
y = S.label(bg, "TU COSA AVRESTI FATTO?", y + 40, 62, box=S.ORANGE)
S.sticker_zone(bg, y + 150, y + 380, "SPINGERE TUTTO o SCEGLIERE?")
next_tag(bg, 1440, "LA NOSTRA SCELTA: PROSSIMA STORIA")
handle(bg, 1530)
S.save(bg, "storia2_scelta_sondaggio")

# ---------- STORIA 3 (tra i due reel): quiz ----------
f3 = frame("nullo1.mov", 3.65, f"{OUT}/_f3.png")        # la tirata parte troppo presto
im3 = Image.open(f3).convert("RGB")
cw3 = int(1206 * W / H)
im3.crop((1100 - cw3 // 2, 0, 1100 + cw3 // 2, 1206)).save(f"{OUT}/_f3c.png")
bg = S.background(f"{OUT}/_f3c.png", crop_y=0.3, dark=0.56, blur=2)
y = S.label(bg, "PERCHÉ SI È PIANTATO?", 380, 70)
S.text_block(bg, ["Il muscle up era il suo punto forte.", "Cosa non ha funzionato?"], y + 34, 48, font=S.FX,
             color=S.IVORY)
S.sticker_zone(bg, 760, 1180, "INDOVINA")
next_tag(bg, 1440, "LA RISPOSTA: PROSSIMA STORIA")
handle(bg, 1530)
S.save(bg, "storia3_quiz")

# ---------- STORIA 4: CTA ----------
f4 = frame("mu_traz.mp4", 5.6, f"{OUT}/_f4.png")        # trazioni modalita' muscle up con l'elastico
bg = S.background(f4, crop_y=0.3, dark=0.62, blur=4)
y = S.label(bg, "GLI ESERCIZI LI HAI VISTI", 380, 70)
y = S.label(bg, "MA AL TUO LIVELLO?", y + 6, 70, box=S.ORANGE)
y = S.text_block(bg, ["Come usarli dipende da dove", "si pianta il TUO muscle up."], y + 40, 48, font=S.FX,
                 color=S.IVORY, hl={"TUO"})
y = S.text_block(bg, ["Rispondi a questa storia con"], y + 60, 50, font=S.FX, color=S.IVORY)
y = S.label(bg, "MUSCLE UP", y + 6, 92, box=S.ORANGE)
S.text_block(bg, ["e ti spiego come usarli", "in base al tuo muscle up."], y + 22, 50, font=S.FX, color=S.IVORY)
S.chevrons_down(bg, W / 2, 1440, n=3, size=40)
S.save(bg, "storia4_cta_muscle_up")
print("ok", OUT)
