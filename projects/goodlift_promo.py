#!/usr/bin/env python3
"""GoodLift: video di presentazione (Telegram atleti, poi riusabile), ~20 s, voce di Manuel + musica originale.
Struttura (richiesta di Manuel 30/12): gancio con il punto chiave di 3 alzate (trazione alla sbarra, panca al petto,
squat in buca) fermate + "DUBBI SULLA TUA ALZATA?" -> logo "CI PENSA GOODLIFT" -> scelta alzata e caricamento
veloci -> verdetti veri di squat, trazioni, panca -> funzioni (cursore, traiettoria, RPE) -> "PROVALA" + dito in giu'.
Registrazioni schermo: projects/goodlift_record.js (Chromium headless) sui video di Manuel.
Verdetti reali: squat IMG_7646 GOOD LIFT 97, femore 9 sotto, RPE 7,5; trazioni IMG_9853 (3,5-14 s) GOOD LIFT valida
ma al limite, 4/4, 91, RPE 5; panca IMG_0288 GOOD LIFT occhio ai comandi, 4/4, 95, fermo 0,1 s, RPE 5.
Uscita: out/goodlift_promo/goodlift_promo.mp4"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sfx"))
from reel_kit import W, H, FPS, ORANGE, BLACK, FBI, run, pop, scaled, writer, load, SFXD  # noqa: E402
from make_goodlift_music import make as make_music  # noqa: E402

R = "/home/user/video-maker"
S = f"{R}/src_goodlift"
OUT = f"{R}/out/goodlift_promo"
os.makedirs(OUT, exist_ok=True)
APP_SQ, APP_TR, APP_PA = f"{S}/app_squat7646.mp4", f"{S}/app_traz2.mp4", f"{S}/app_panca.mp4"
TRAZ, PANCA, SQUAT = f"{S}/up/IMG_9853.mp4", f"{S}/up/IMG_0288.mp4", f"{S}/IMG_7646.MOV"
VOICE = f"{S}/up/voce.m4a"

# (sorgente, inizio, durata sorgente, durata in uscita, fermo-immagine finale)
SEGS = [
    (TRAZ, 4.90, 0.55, 0.55, 0.25),     # 0  trazione: mento alla sbarra
    (PANCA, 2.95, 0.55, 0.55, 0.25),    # 1  panca: bilanciere al petto
    (SQUAT, 6.15, 0.55, 0.55, 0.25),    # 2  squat: in buca
    (APP_SQ, 0.3, 0.7, 0.7, 0),         # 3  logo GoodLift
    (APP_SQ, 2.2, 2.65, 1.6, 0),        # 4  tocco Squat + Carica un video
    (APP_SQ, 6.0, 104.0, 0.6, 0),       # 5  analisi (lampo)
    (APP_SQ, 115.2, 1.5, 1.5, 0),       # 6  squat GOOD LIFT 97
    (APP_TR, 130.0, 1.5, 1.5, 0),       # 7  trazioni GOOD LIFT valida ma al limite
    (APP_PA, 569.0, 1.5, 1.5, 0),       # 8  panca GOOD LIFT occhio ai comandi
    (APP_SQ, 123.9, 3.6, 1.8, 0),       # 9  squat: cursore avanti e indietro
    (APP_PA, 572.0, 3.6, 1.8, 0),       # 10 panca: replay con traiettoria
    (APP_TR, 139.0, 3.6, 1.8, 0),       # 11 trazioni: cursore, mento sopra/sotto
    (APP_SQ, 140.0, 0.8, 0.8, 0),       # 12 squat RPE 7,5
    (APP_TR, 155.2, 0.8, 0.8, 0),       # 13 trazioni RPE 5
    (APP_PA, 592.0, 0.8, 0.8, 0),       # 14 panca RPE 5
    (None, 0, 0, 2.8, 0),               # 15 chiusura PROVALA
]
DUR = [s[3] + s[4] for s in SEGS]
T = np.concatenate([[0], np.cumsum(DUR)])
TOTAL = float(T[-1])

# voce: pezzi (inizio, fine) nel file grezzo, pause tagliate, 1,1x; ognuno con l'istante di uscita
VP = [([(3.98, 6.62)], 0.25),                                   # Hai dubbi sulla tua alzata? Ci pensa GoodLift.
      ([(7.38, 9.38)], T[4] + 0.05),                            # Scegli l'alzata e carica il video.
      ([(10.76, 11.95), (12.18, 14.60)], T[6] + 0.1),           # Ti dice se e' valida, rip. per rip., e perche'.
      ([(15.50, 16.90)], T[9] + 0.1),                           # Vai avanti e indietro.
      ([(17.53, 19.32)], T[10] + 0.1),                          # Vedi la traiettoria del bilanciere
      ([(19.52, 20.88)], T[12] + 0.05),                         # e l'RPE stimato.
      ([(21.43, 23.22)], T[15] + 0.15)]                         # Provala, il link e' qui sotto.
SP = 1.1


def seg(i, src, ss, dsrc, dout, frz):
    out = f"{OUT}/s{i:02d}.mp4"
    nfr = round((dout + frz) * FPS)
    sp = dsrc / dout
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss}", "-t", f"{dsrc + 0.3}", "-i", src,
         "-vf", f"setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={W}:{H},setsar=1,trim=end_frame={round(dout * FPS)},tpad=stop_mode=clone:stop_duration=3",
         "-an", "-frames:v", str(nfr), "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", out])
    return out


def closing_bg():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", APP_SQ, "-frames:v", "1", f"{OUT}/home.png"], check=True)
    from PIL import ImageFilter
    home = Image.open(f"{OUT}/home.png").convert("RGB").resize((W, H))
    logo = home.crop((0, 170, W, 450))
    bg = Image.blend(home.filter(ImageFilter.GaussianBlur(28)), Image.new("RGB", (W, H), (10, 10, 10)), 0.78)
    m = np.asarray(logo.convert("L")) > 60
    cols = np.where(m.any(0))[0]; rows = np.where(m.any(1))[0]
    logo = logo.crop((max(cols[0] - 10, 0), max(rows[0] - 10, 0), min(cols[-1] + 10, W), rows[-1] + 10))
    logo = logo.resize((820, int(logo.height * 820 / logo.width)), Image.LANCZOS)
    bg.paste(logo, ((W - logo.width) // 2, 520))
    return bg


def build_video():
    files = []
    for i, (src, ss, dsrc, dout, frz) in enumerate(SEGS):
        if src is None:
            closing_bg().save(f"{OUT}/close.png")
            out = f"{OUT}/s{i:02d}.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{OUT}/close.png", "-t", f"{dout}", "-r", str(FPS),
                 "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "15", out])
            files.append(out)
        else:
            files.append(seg(i, src, ss, dsrc, dout, frz))
    with open(f"{OUT}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in files)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/base.mp4"])


# ---------- grafiche ----------
F = lambda s: ImageFont.truetype(FBI, s)


def box(txt, bg, size=64, padx=30, h=96, fg=(255, 255, 255)):
    f = F(size); l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (int(r - l + 2 * padx), h), bg + (255,))
    ImageDraw.Draw(im).text(((r - l) / 2 + padx, h / 2 + 2), txt, font=f, fill=fg + (255,), anchor="mm")
    return im


def stack(*ims):
    w = max(i.width for i in ims); h = sum(i.height for i in ims)
    out = Image.new("RGBA", (w, h)); y = 0
    for im in ims:
        out.paste(im, ((w - im.width) // 2, y)); y += im.height
    return out


def strip(active):
    words = ["VALIDITÀ", "BIOMECCANICA", "TRAIETTORIA", "RPE"]
    f = F(40); parts = []
    for i, wd in enumerate(words):
        parts.append((wd, ORANGE if i == active else (235, 235, 235)))
        if i < 3:
            parts.append(("·", (140, 140, 140)))
    widths = [f.getbbox(t)[2] - f.getbbox(t)[0] for t, _ in parts]
    im = Image.new("RGBA", (sum(widths) + 18 * (len(parts) - 1) + 56, 84), (12, 12, 12, 235))
    d = ImageDraw.Draw(im); x = 28
    for (t, c), w_ in zip(parts, widths):
        d.text((x, 42), t, font=f, fill=c + (255,), anchor="lm"); x += w_ + 18
    return im


def finger():
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (160, 160))
    ImageDraw.Draw(im).text((80, 80), "👇", font=f, embedded_color=True, anchor="mm")
    return im.resize((300, 300), Image.LANCZOS)


cx = lambda im: (W - im.width) // 2
EL = []   # (immagine, x, y, t_in, t_out, pop?)
hook = stack(box("DUBBI SULLA", BLACK, 84, h=124), box("TUA ALZATA?", ORANGE, 84, h=124))
EL.append((hook, cx(hook), 250, 0.05, T[3], True))
band = Image.new("RGBA", (W, 196), (13, 13, 13, 255))
EL.append((band, 0, 0, T[3], T[4], False))
logo_lbl = box("CI PENSA GOODLIFT", ORANGE, 56, h=92)
EL.append((logo_lbl, cx(logo_lbl), 52, T[3] + 0.05, T[4], True))
st1 = stack(box("SCEGLI L'ALZATA", BLACK, 52, h=84), box("E CARICA IL VIDEO", ORANGE, 52, h=84))
EL.append((band, 0, 0, T[4], T[5], False))
EL.append((st1, cx(st1), 14, T[4] + 0.05, T[5], True))
lifts = [("SQUAT", 6), ("TRAZIONI", 7), ("PANCA", 8)]
for k, (a, b) in enumerate([(T[6], T[9]), (T[9], T[10]), (T[10], T[11]), (T[11], T[12]), (T[12], T[15])]):
    act = [0, 1, 2, 1, 3][k]
    s = strip(act)
    EL.append((s, cx(s), 1808, a, b, k == 0))
c1 = box("PROVALA", ORANGE, 110, h=170)
c2 = box("manuelferrante.it/goodlift", (12, 12, 12), 50, h=84, fg=ORANGE)
EL += [(c1, cx(c1), 980, T[15] + 0.1, TOTAL + 1, True), (c2, cx(c2), 1170, T[15] + 0.3, TOTAL + 1, True)]
FINGER = finger()
FLASH = [T[1], T[2], T[3]]          # lampo bianco leggero al fermo-immagine
FREEZE = [T[0] + 0.55, T[1] + 0.55, T[2] + 0.55]


def build_gfx():
    p = writer(f"{OUT}/gfx.mov")
    for n in range(round(TOTAL * FPS)):
        t = n / FPS
        fr = Image.new("RGBA", (W, H))
        for fz in FREEZE:                       # lampo al fermo
            if 0 <= t - fz < 0.12:
                a = int(70 * (1 - (t - fz) / 0.12))
                fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))
        for im, x, y, a, b, pp in EL:
            if not (a <= t < b):
                continue
            s = pop((t - a) / 0.22) if pp else 1.0
            al = 1.0 if b - t > 0.1 else max((b - t) / 0.1, 0)
            sim = scaled(im, s, al)
            if sim is not None:
                fr.alpha_composite(sim, (int(x + (im.width - sim.width) / 2), int(y + (im.height - sim.height) / 2)))
        if t >= T[15] + 0.5:                   # dito che indica il link sotto, rimbalzo morbido
            u = t - (T[15] + 0.5)
            yy = 1300 + int(28 * abs(np.sin(u * 4.2)))
            fi = scaled(FINGER, min(1.0, pop(u / 0.25)), 1.0)
            if fi is not None:
                fr.alpha_composite(fi, (cx(fi), yy))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


# ---------- audio ----------
SR = 48000


def voice_track():
    raw = load(VOICE)
    trk = np.zeros((int((TOTAL + 1) * SR), 2), np.float32)
    mask = np.zeros(len(trk), np.float32)
    for parts, t0 in VP:
        pieces = [raw[int(a * SR):int(b * SR)].copy() for a, b in parts]
        for pc in pieces:                       # micro-fade per non avere click
            f = min(240, len(pc) // 4); pc[:f] *= np.linspace(0, 1, f)[:, None]; pc[-f:] *= np.linspace(1, 0, f)[:, None]
        x = np.concatenate(pieces)
        with wave.open(f"{OUT}/_v.wav", "wb") as wv:
            wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
            wv.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        y = load_filtered(f"{OUT}/_v.wav", f"atempo={SP}")
        i = int(t0 * SR); j = min(i + len(y), len(trk))
        trk[i:j] += y[: j - i]; mask[i:j] = 1
    return trk[: int(TOTAL * SR)], mask[: int(TOTAL * SR)]


def load_filtered(path, af):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


SFX = [(T[0] + 0.55, "hit", 0.18), (T[1] + 0.55, "hit", 0.18), (T[2] + 0.55, "hit", 0.18),
       (T[3], "whoosh", 0.12), (T[4] + 0.3, "click", 0.3), (T[4] + 1.35, "click", 0.3), (T[5], "swoosh", 0.10),
       (T[6] + 0.2, "ding", 0.22), (T[7] + 0.2, "ding", 0.22), (T[8] + 0.2, "ding", 0.22),
       (T[9], "trascina", 0.16), (T[10], "disegno", 0.14), (T[11], "trascina", 0.16),
       (T[12], "punto_1", 0.2), (T[13], "punto_2", 0.2), (T[14], "punto_3", 0.2),
       (T[15], "whoosh", 0.12), (T[15] + 0.5, "pop", 0.25)]


def build_audio():
    n = int(TOTAL * SR)
    v, mask = voice_track()
    mus = make_music(TOTAL, T[3], T[15])[:n].astype(np.float32)
    mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))
    k = int(0.15 * SR)                          # ducking morbido sotto la voce
    m = np.convolve(mask, np.ones(k) / k, mode="same")
    duck = 0.30 - 0.17 * m
    sfx = np.zeros((n, 2), np.float32)
    for t, nm, g in SFX:
        a = load(f"{SFXD}/{nm}.wav") * g
        i = int(t * SR); j = min(i + len(a), n)
        if i < n:
            sfx[i:j] += a[: j - i]
    mix = v + mus * duck[:, None] + sfx
    with wave.open(f"{OUT}/mix_pre.wav", "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    # loudness esatta -14 LUFS (misura + guadagno), limitatore leggero
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{OUT}/mix_pre.wav", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    il = float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    g = -14.0 - il
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/mix_pre.wav", "-af",
         f"volume={g:.2f}dB,alimiter=limit=0.89:level=false", f"{OUT}/mix.wav"])
    print("loudness pre", il, "gain", round(g, 2))


if __name__ == "__main__":
    build_video(); build_gfx(); build_audio()
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/base.mp4", "-i", f"{OUT}/gfx.mov", "-i", f"{OUT}/mix.wav",
         "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL}",
         "-movflags", "+faststart", f"{OUT}/goodlift_promo.mp4"])
    print("ok", round(TOTAL, 2), [round(x, 2) for x in T])
