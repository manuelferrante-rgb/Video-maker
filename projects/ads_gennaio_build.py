#!/usr/bin/env python3
"""Creativita' delle ADS di gennaio 2027 dai montati di Manuel (Drive 1cudDoaYNsHc1xcW5M79IQIi7N6J5cYQi, 29/12/2026).
Per ogni reel: taglio prima di "salvalo" (CTA organica), riquadro "SCRIVIMI <PAROLA>" sopra la domanda organica
bruciata nel montato (dal fotogramma in cui compare), scheda finale (`ads_scheda_finale.py`), loudness -14 LUFS esatta.
Tempi trovati con trascrizione + energia della voce + comparsa dei riquadri (pixel arancio/bianchi).
Uso: python3 projects/ads_gennaio_build.py   ->  out/ads/finali/*.mp4"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/video-maker"
SRC = f"{ROOT}/src_ads/montati"
OUT = f"{ROOT}/out/ads/finali"
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
ARANCIO, NERO = (232, 102, 44, 255), (12, 12, 12, 255)

# nome: (file, fine, parola, riquadro (x0,y0,x1,y1) o None, inizio riquadro, riga sotto)
ADS = {
    "1_trazioni_tira_giu": ("tira_giu.mp4", 11.21, "TRAZIONI", (130, 250, 950, 430), 7.0, "ti mando il protocollo gratis"),
    "2_dip_100": ("dip_100.mp4", 8.58, "DIP", (160, 300, 920, 500), 6.3, "ti mando il protocollo gratis"),
    "3_panca_traiettoria": ("panca.mp4", 12.26, "PANCA", (150, 258, 960, 342), 7.0, None),
    "4_street_squat_jackson": ("squat_jackson.mp4", 15.21, "STREET", (80, 290, 1000, 480), 12.6, "ti mando Street 4 gratis"),
    "6_muscleup_nico_err": ("nico_err.mp4", 12.72, "MUSCLE UP", (100, 1340, 980, 1495), 9.55,
                            "ti mando il programma gratis"),  # 29/12: Manuel ok, il muscle up e' "l'errore"
    "7_caldo_inizia_qui": ("inizia_qui.mp4", 19.03, "ANALISI", None, 0, None),
}


def riquadro(box, parola, riga):
    """PNG 1080x1920 trasparente con un pannello nero che copre la domanda organica e la nuova CTA."""
    x0, y0, x1, y1 = box
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=NERO)
    h = y1 - y0
    if riga is None:  # pannello basso (panca): una riga sola in arancio
        f = ImageFont.truetype(FB, 46)
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), f"SCRIVIMI {parola} · PROGRAMMA GRATIS",
               font=f, fill=ARANCIO, anchor="mm")
        return img
    f1 = ImageFont.truetype(FB, 70)
    t1 = f"SCRIVIMI {parola}"
    l, t, r, b = d.textbbox((0, 0), t1, font=f1)
    bw, bh = r - l + 56, b - t + 30
    cx = (x0 + x1) / 2
    by = y0 + (h - bh - 62) / 2
    d.rectangle((cx - bw / 2, by, cx + bw / 2, by + bh), fill=ARANCIO)
    d.text((cx, by + bh / 2), t1, font=f1, fill="white", anchor="mm")
    d.text((cx, by + bh + 38), riga, font=ImageFont.truetype(FS, 42), fill="white", anchor="mm")
    return img


def loud(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])


def build(nome, cfg):
    src, fine, parola, box, t0, riga = cfg
    tmp = tempfile.mkdtemp()
    cut = f"{tmp}/cut.mp4"
    # 29/12 (Manuel: il dip si tagliava prima della scheda): ultima parola con dissolvenza audio di 60 ms e
    # fermo immagine di HOLD s in silenzio prima della scheda, cosi' lo stacco non e' brusco.
    HOLD = 0.35
    png = f"{tmp}/box.png"
    (riquadro(box, parola, riga) if box else Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))).save(png)
    fc = (f"[0:v]trim=0:{fine},setpts=PTS-STARTPTS[s];[s][1:v]overlay=0:0:enable='gte(t,{t0 if box else 0})',"
          f"tpad=stop_mode=clone:stop_duration={HOLD},format=yuv420p[v];"
          f"[0:a]atrim=0:{fine},asetpts=PTS-STARTPTS,afade=t=out:st={fine - 0.06}:d=0.06,apad=pad_dur={HOLD}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/{src}", "-loop", "1", "-t", str(fine + HOLD), "-i", png,
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(fine + HOLD), "-c:v", "libx264",
                    "-crf", "16", "-c:a", "aac", "-b:a", "192k", cut], check=True)
    full = f"{tmp}/full.mp4"
    subprocess.run([sys.executable, f"{ROOT}/projects/ads_scheda_finale.py", cut, parola, full], check=True,
                   capture_output=True)
    g = -14.0 - loud(full)
    out = f"{OUT}/{nome}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", full, "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.89:level=0",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(nome, f"{loud(out):.1f} LUFS")


if __name__ == "__main__":
    for k, v in ADS.items():
        if len(sys.argv) == 1 or k in sys.argv[1:]:
            build(k, v)
