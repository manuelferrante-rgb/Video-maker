#!/usr/bin/env python3
"""Reel Instagram GoodLift "VALIDA O NO REP?" (~12 s, solo testo + sfx leggeri, la musica la mette Manuel su IG).
Formato dei dati: la domanda E' il reel, a schermo dal primo fotogramma (come "Dimmi il tuo massimale"), risposta entro
5 s, CTA a parola chiave entro l'8° s, loop.
  0.0-0.8  squat di Manuel (IMG_7646, di lato) che scende in buca, titolo VALIDA / O NO REP?
  0.8-4.4  fermo in buca: cerchio su anca-ginocchio, "Scrivilo nei commenti", conto alla rovescia 3-2-1
  4.4-8.4  GoodLift sulla stessa ripetizione (replay fotogramma per fotogramma): leve, FEMORE 10° SOTTO, GOOD LIFT 98
  8.4-12.0 COMMENTA GOODLIFT / e ti mando l'app, poi il video riparte (loop sulla discesa)
Verdetto reale dell'app su questo video (1080p): GOOD LIFT 98/100, femore 10° sotto il parallelo.
Fotogrammi dell'app: src_goodlift/cap/squat (projects/goodlift_capture.js).
Uscita: out/goodlift_reel/goodlift_valida.mp4 + copertina cover_goodlift_valida.png"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from reel_kit import W, H, FPS, ORANGE, FBI, run, pop, ease, load, SFXD  # noqa: E402

R = "/home/user/video-maker"
S = f"{R}/src_goodlift"
CAP = f"{S}/cap/squat"
OUT = f"{R}/out/goodlift_reel"
os.makedirs(f"{OUT}/raw", exist_ok=True)
SQUAT = f"{S}/IMG_7646.MOV"
KEY = 6.667                                   # istante in buca (= punto chiave dell'app)
K = 4.0
BG = (11, 11, 11)
T_DESC, T_FRZ, T_APP, T_CTA, TOTAL = 0.0, 0.8, 4.4, 8.4, 12.0
META = json.load(open(f"{CAP}/meta.json"))
VFR = [f"{CAP}/verdict/{f}" for f in sorted(os.listdir(f"{CAP}/verdict"))]
VT = META["shots"]["verdict"]["times"]
RECT = META["shots"]["verdict"]["rects"]

F = lambda n: ImageFont.truetype(FBI, n)


def box(txt, bg, size=96, padx=34, h=140, fg=(255, 255, 255)):
    f = F(size); l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (int(r - l + 2 * padx), h), bg + (255,))
    ImageDraw.Draw(im).text(((r - l) / 2 + padx, h / 2 + 2), txt, font=f, fill=fg + (255,), anchor="mm")
    return im


def soft(txt, size=58, bg=(0, 0, 0, 160), fg=(255, 255, 255), padx=30, pady=16):
    f = F(size); l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 2 * padx, b - t + 2 * pady), bg[:3] + (0,))
    d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=bg)
    d.text((padx - l, pady - t), txt, font=f, fill=fg + (255,))
    return im


def put(fr, im, cx, cy, u, dur=0.22, alpha=1.0):
    s = pop(u / dur)
    if s <= 0:
        return
    sim = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if alpha < 1:
        sim.putalpha(sim.split()[3].point(lambda q: int(q * alpha)))
    fr.alpha_composite(sim, (int(cx - sim.width / 2), int(cy - sim.height / 2)))


TITLE1, TITLE2 = box("VALIDA", (12, 12, 12)), box("O NO REP?", ORANGE)
SUB = soft("Scrivilo nei commenti 👇".replace(" 👇", ""), 56)
CTA1 = box("COMMENTA GOODLIFT", ORANGE, 82, h=124)
CTA2 = box("e ti mando l'app", (12, 12, 12), 62, h=100)


def prep():
    for f in os.listdir(f"{OUT}/raw"):
        os.remove(f"{OUT}/raw/{f}")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{KEY - T_FRZ}", "-t", f"{T_FRZ + 0.05}", "-i", SQUAT, "-vf",
         f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}", "-q:v", "2",
         f"{OUT}/raw/f%03d.jpg"])


def raw_frame(u):
    fs = sorted(os.listdir(f"{OUT}/raw"))
    return Image.open(f"{OUT}/raw/{fs[min(int(u * FPS), len(fs) - 1)]}").convert("RGB")


def ring(fr, c, r, u):
    k = ease(min(1, u / 0.25)); rr = r * (1.2 - 0.2 * k)
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for wdt, al in ((18, 70), (7, 255)):
        d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), outline=ORANGE + (int(al * k),), width=wdt)
    fr.alpha_composite(lay)


def countdown(fr, u):
    """3-2-1 in un cerchio, in basso al centro (zona sicura)."""
    n = 3 - int(u / 1.0)
    if n < 1:
        return
    v = u % 1.0
    cx, cy, r = W // 2, 760, 78
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 170))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - v), fill=ORANGE + (255,), width=9)
    s = pop(v / 0.18)
    f = F(int(96 * max(s, 0.01)))
    d.text((cx, cy + 4), str(n), font=f, fill=(255, 255, 255, 255), anchor="mm")
    fr.alpha_composite(lay)


def app_frame(u):
    """replay dell'app (intestazione GOOD LIFT + video con le leve), dalla discesa alla risalita, un po' rallentato."""
    t = 5.6 + u * (8.07 - 5.6) / (T_CTA - T_APP)
    i = int(np.argmin([abs(x - t) for x in VT]))
    src = Image.open(VFR[i]).convert("RGB")
    vr = RECT["verdict"]; st = RECT["replay-stage"]
    fr = Image.new("RGBA", (W, H), BG + (255,))
    # intestazione GOOD LIFT (spunta + scritta + motivo), larga 760, in alto
    hd = src.crop((int(vr[0] * K), int(vr[1] * K), int((vr[0] + 275) * K), int((vr[1] + vr[3]) * K)))
    hd = hd.resize((560, int(hd.height * 560 / hd.width)), Image.LANCZOS)
    fr.paste(hd, ((W - hd.width) // 2, 270))
    # video con le leve, grande
    vd = src.crop((int((st[0] + 2) * K), int((st[1] + 2) * K), int((st[0] + st[2] - 2) * K), int((st[1] + st[3] - 2) * K)))
    hh = 1500 - (270 + hd.height + 16)
    vd = vd.resize((int(vd.width * hh / vd.height), hh), Image.LANCZOS)
    m = Image.new("L", vd.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, vd.width - 1, vd.height - 1), 34, fill=255)
    fr.paste(vd, ((W - vd.width) // 2, 270 + hd.height + 16), m)
    return fr


def frame(t):
    if t < T_FRZ:
        fr = raw_frame(t).convert("RGBA")
    elif t < T_APP:
        v = t - T_FRZ
        base = raw_frame(T_FRZ)
        z = 1 + 0.06 * ease(min(1, v / (T_APP - T_FRZ)))                 # lento avvicinamento sul fermo
        cw, ch = int(W / z), int(H / z); cx, cy = 430, 1400              # verso anca e ginocchio
        x0 = int(min(max(cx - cw / 2, 0), W - cw)); y0 = int(min(max(cy - ch / 2, 0), H - ch))
        fr = base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS).convert("RGBA")
        if v < 0.1:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - v / 0.1)))))
        # cerchio su anca-ginocchio (coordinate del fermo, corrette per lo zoom)
        px, py = (400 - x0) * z, (1500 - y0) * z
        ring(fr, (px, py), 190 * z, v - 0.1)
        if v >= 0.4:
            put(fr, SUB, W / 2, 1150, v - 0.4)
        if v >= 0.6:
            countdown(fr, v - 0.6)
    elif t < T_CTA:
        fr = app_frame(t - T_APP)
        v = t - T_APP
        if v < 0.08:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(60 * (1 - v / 0.08)))))
    else:
        fr = app_frame(T_CTA - T_APP - 0.001)
        v = t - T_CTA
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(120 * ease(min(1, v / 0.3))))))
        put(fr, CTA1, W / 2, 1330, v - 0.1)
        put(fr, CTA2, W / 2, 1450, v - 0.3)
    # titolo sempre visibile fino alla risposta (domanda = il reel)
    if t < T_APP:
        put(fr, TITLE1, W / 2, 380, t + 0.3)
        put(fr, TITLE2, W / 2, 520, t + 0.15)
    return fr


def build_video():
    prep()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                          "-pix_fmt", "yuv420p", f"{OUT}/base.mp4"], stdin=subprocess.PIPE)
    for n in range(round(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()


SFX = [(T_FRZ, "hit", 0.16), (T_FRZ + 0.4, "pop", 0.18), (T_FRZ + 0.6, "tick", 0.25), (T_FRZ + 1.6, "tick", 0.25),
       (T_FRZ + 2.6, "tick", 0.25), (T_APP, "whoosh", 0.10), (T_APP + 0.25, "ding", 0.22), (T_CTA + 0.1, "pop", 0.22)]


def build_audio():
    import wave
    sr = 48000; n = int(TOTAL * sr)
    mix = np.zeros((n, 2), np.float32)
    for t, nm, g in SFX:
        a = load(f"{SFXD}/{nm}.wav") * g; i = int(t * sr); j = min(i + len(a), n)
        mix[i:j] += a[: j - i]
    with wave.open(f"{OUT}/sfx.wav", "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr)
        wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def build_cover():
    """copertina: fermo in buca, titolo VALIDA / O NO REP? (entro y 1550), anteprima del ritaglio 3:4."""
    prep() if not os.listdir(f"{OUT}/raw") else None
    fr = raw_frame(T_FRZ).convert("RGBA")
    ring(fr, (400, 1500), 190, 1.0)
    big1, big2 = box("VALIDA", (12, 12, 12), 120, h=170), box("O NO REP?", ORANGE, 120, h=170)
    fr.alpha_composite(big1, ((W - big1.width) // 2, 560)); fr.alpha_composite(big2, ((W - big2.width) // 2, 730))
    fr.convert("RGB").save(f"{OUT}/cover_goodlift_valida.png")
    g = fr.convert("RGB").crop((0, 240, W, 1680)); g.save(f"{OUT}/cover_griglia_3x4.png")


if __name__ == "__main__":
    build_video(); build_audio(); build_cover()
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/base.mp4", "-i", f"{OUT}/sfx.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL}", "-movflags", "+faststart",
         f"{OUT}/goodlift_valida.mp4"])
    print("ok")
