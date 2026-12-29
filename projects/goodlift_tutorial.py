#!/usr/bin/env python3
"""GoodLift: video tutorial per il gruppo Telegram (18,5 s, muto con sfx leggeri).
Girato: registrazione dello schermo dell'app fatta da Claude (projects/goodlift_record.js, Chromium headless,
viewport 405x720 @2.667 = 1080x1920) sullo squat di lato IMG_7646 (Drive cartella "nuova").
Verdetto reale dell'app su quel video: GOOD LIFT, 97/100, femore 9 gradi sotto il parallelo, 0,44 m/s, RPE 7,5.
Uscita: out/goodlift_tutorial/goodlift_tutorial.mp4"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from reel_kit import W, H, FPS, ORANGE, BLACK, FBI, run, ease, pop, scaled, writer, load, SFXD  # noqa: E402

R = "/home/user/video-maker"
SRC = f"{R}/src_goodlift"
APP = f"{SRC}/app_squat7646.mp4"      # registrazione schermo (tempi: home 0, tap squat 2.7, tap carica 4.49,
SQUAT = f"{SRC}/IMG_7646.MOV"          # analisi 5.45-114.76, risultato 114.76, replay 118.9, cursore 123.9,
OUT = f"{R}/out/goodlift_tutorial"     # punto chiave 134.6, scroll 137.1)
os.makedirs(OUT, exist_ok=True)

# (sorgente, inizio, durata sorgente, durata in uscita)
SEGS = [
    (SQUAT, 5.6, 1.7, 1.7),      # 0.0  gancio: squat vero che scende in buca
    (APP, 0.3, 1.3, 1.3),        # 1.7  home con il logo
    (APP, 1.6, 3.8, 3.8),        # 3.0  griglia: tocco su Squat, poi "Carica un video"
    (APP, 5.85, 108.75, 4.2),    # 6.8  analisi accelerata, ripetizione che compare
    (APP, 115.2, 1.6, 1.6),      # 11.0 GOOD LIFT
    (APP, 123.9, 3.2, 1.6),      # 12.6 cursore che scorre: angoli e femore sopra/sotto
    (APP, 135.3, 0.9, 0.9),      # 14.2 punto chiave: FEMORE 9 SOTTO
    (APP, 120.2, 2.0, 1.0),      # 15.1 replay con la traiettoria dei dischi
    (APP, 139.6, 1.3, 1.3),      # 16.1 velocita' e RPE
    (None, 0, 0, 2.2),           # 17.4 chiusura
]
T = np.cumsum([0] + [s[3] for s in SEGS])
TOTAL = float(T[-1])


def seg(i, src, ss, dsrc, dout):
    out = f"{OUT}/s{i:02d}.mp4"
    nfr = round(dout * FPS)
    sp = dsrc / dout
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss}", "-t", f"{dsrc + 0.3}", "-i", src,
         "-vf", f"setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration=1",
         "-an", "-frames:v", str(nfr), "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", out])
    return out


def closing_bg():
    """Fondo della chiusura: la home dell'app sfocata e scurita + logo nitido."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", APP, "-frames:v", "1", f"{OUT}/home.png"], check=True)
    home = Image.open(f"{OUT}/home.png").convert("RGB").resize((W, H))
    logo = home.crop((0, 170, W, 450))
    bg = home.filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 10, 10)), 0.75)
    lw = logo.width
    m = np.asarray(logo.convert("L")) > 60
    cols = np.where(m.any(0))[0]; rows = np.where(m.any(1))[0]
    logo = logo.crop((max(cols[0] - 10, 0), max(rows[0] - 10, 0), min(cols[-1] + 10, lw), rows[-1] + 10))
    s = 820 / logo.width
    logo = logo.resize((820, int(logo.height * s)), Image.LANCZOS)
    bg.paste(logo, ((W - logo.width) // 2, 470))
    return bg


def build_video():
    files = []
    for i, (src, ss, dsrc, dout) in enumerate(SEGS):
        if src is None:
            closing_bg().save(f"{OUT}/close.png")
            out = f"{OUT}/s{i:02d}.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{OUT}/close.png", "-t", f"{dout}", "-r", str(FPS),
                 "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "15", out])
            files.append(out)
        else:
            files.append(seg(i, src, ss, dsrc, dout))
    with open(f"{OUT}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in files)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/base.mp4"])


# ---------- grafiche ----------
F = lambda s: ImageFont.truetype(FBI, s)
FB = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", s)


def box(txt, bg, size=64, padx=30, h=96, fg=(255, 255, 255)):
    f = F(size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (int(r - l + 2 * padx), h), bg + (255,))
    ImageDraw.Draw(im).text(((r - l) / 2 + padx, h / 2 + 2), txt, font=f, fill=fg + (255,), anchor="mm")
    return im


def stack(*ims, gap=0):
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (w, h)); y = 0
    for im in ims:
        out.paste(im, ((w - im.width) // 2, y)); y += im.height + gap
    return out


def strip(active):
    """Barra in basso VALIDITA' · BIOMECCANICA · TRAIETTORIA · RPE con la voce attiva in arancio."""
    words = ["VALIDITÀ", "BIOMECCANICA", "TRAIETTORIA", "RPE"]
    f = F(40)
    parts = []
    for i, wd in enumerate(words):
        parts.append((wd, ORANGE if i == active else (235, 235, 235)))
        if i < len(words) - 1:
            parts.append(("·", (140, 140, 140)))
    sp = 18
    widths = [f.getbbox(t)[2] - f.getbbox(t)[0] for t, _ in parts]
    tw = sum(widths) + sp * (len(parts) - 1)
    im = Image.new("RGBA", (tw + 56, 84), (12, 12, 12, 235))
    d = ImageDraw.Draw(im); x = 28
    for (t, c), w_ in zip(parts, widths):
        d.text((x, 42), t, font=f, fill=c + (255,), anchor="lm"); x += w_ + sp
    return im


def cx(im):
    return (W - im.width) // 2


# elementi: (immagine, x, y, t_in, t_out) con pop d'ingresso e dissolvenza d'uscita
EL = []
hook = stack(box("LA TUA ALZATA", BLACK, 78, h=116), box("È VALIDA?", ORANGE, 78, h=116))
EL.append((hook, cx(hook), 300, 0.05, T[1] - 0.05))
band = Image.new("RGBA", (W, 196), (13, 13, 13, 255))
EL.append((band, 0, 0, T[1] + 0.1, T[3]))
lbl0 = box("TE LO DICE GOODLIFT", BLACK, 52, h=84)
EL.append((lbl0, cx(lbl0), 56, T[1] + 0.1, T[2]))
step1 = stack(box("1 · SCEGLI L'ALZATA", BLACK, 52, h=84), box("VALE PER TUTTE E 6", ORANGE, 38, h=62))
EL.append((step1, cx(step1), 22, T[2] + 0.1, T[3]))
step2 = stack(box("2 · REGISTRATI DI LATO", BLACK, 56, h=90), box("O CARICA IL VIDEO", ORANGE, 56, h=90))
EL.append((step2, cx(step2), 1520, T[3] + 0.05, T[4] - 0.05))
tip = box("TELEFONO FERMO · TUTTO IL CORPO", (12, 12, 12), 34, h=60)
EL.append((tip, cx(tip), 1730, T[3] + 0.6, T[4] - 0.05))
for k, (a, b) in enumerate([(T[4], T[5]), (T[5], T[7]), (T[7], T[8]), (T[8], T[9])]):
    s = strip(k)
    EL.append((s, cx(s), 1808, a, b if k < 3 else T[9] - 0.02))
c1 = box("PROVALA GRATIS", ORANGE, 92, h=140)
c2 = box("LINK NEL GRUPPO", BLACK, 64, h=100)
c3 = box("manuelferrante.it/goodlift", (12, 12, 12), 46, h=78, fg=(232, 102, 44))
c4 = box("Aprila da Safari o Chrome", (12, 12, 12), 34, h=60, fg=(220, 220, 220))
EL += [(c1, cx(c1), 900, T[9] + 0.1, TOTAL + 1), (c2, cx(c2), 1050, T[9] + 0.3, TOTAL + 1),
       (c3, cx(c3), 1200, T[9] + 0.5, TOTAL + 1), (c4, cx(c4), 1320, T[9] + 0.7, TOTAL + 1)]


def build_gfx():
    p = writer(f"{OUT}/gfx.mov")
    for n in range(round(TOTAL * FPS)):
        t = n / FPS
        fr = Image.new("RGBA", (W, H))
        for im, x, y, a, b in EL:
            if not (a <= t < b):
                continue
            s = 1.0 if im.width == W else pop((t - a) / 0.22)
            al = 1.0 if b - t > 0.12 else max((b - t) / 0.12, 0)
            sim = scaled(im, s, al)
            if sim is None:
                continue
            fr.alpha_composite(sim, (int(x + (im.width - sim.width) / 2), int(y + (im.height - sim.height) / 2)))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


# ---------- audio: solo sfx leggeri ----------
SFX = [(0.05, "pop", 0.35), (T[1], "whoosh", 0.12), (T[1] + 0.1, "comparsa", 0.25),
       (T[2] + 0.1, "pop", 0.3), (T[2] + 1.1, "click", 0.35), (T[2] + 2.89, "click", 0.35),
       (T[3] + 0.05, "pop", 0.3), (T[3], "swoosh", 0.10), (T[4] + 0.15, "ding", 0.30),
       (T[5], "trascina", 0.18), (T[6], "punto_1", 0.25), (T[7], "punto_2", 0.25), (T[8], "punto_3", 0.25),
       (T[9], "whoosh", 0.12), (T[9] + 0.1, "hit", 0.25)]


def build_audio():
    sr = 48000
    mix = np.zeros((int((TOTAL + 0.5) * sr), 2), np.float32)
    for t, nm, v in SFX:
        a = load(f"{SFXD}/{nm}.wav") * v
        i = int(t * sr); j = min(i + len(a), len(mix))
        mix[i:j] += a[: j - i]
    mix = mix[: int(TOTAL * sr)]
    pk = np.abs(mix).max()
    if pk > 0.7:
        mix *= 0.7 / pk
    with wave.open(f"{OUT}/sfx.wav", "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr)
        wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    build_video(); build_gfx(); build_audio()
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/base.mp4", "-i", f"{OUT}/gfx.mov", "-i", f"{OUT}/sfx.wav",
         "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL}",
         "-movflags", "+faststart", f"{OUT}/goodlift_tutorial.mp4"])
    print("ok", TOTAL, list(np.round(T, 2)))
