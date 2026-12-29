#!/usr/bin/env python3
"""Scheda finale delle ADS di gennaio 2027 (29/12/2026): 2,5 s attaccati in coda a un reel adattato per le
sponsorizzate. Ultimo fotogramma del reel sfocato e scurito + "SCRIVIMI <PAROLA>" (nero + arancio, Inter Black
Italic) + l'offerta concreta in una riga + @_manuelferrante. Pop leggero all'ingresso. Niente musica.

Uso:
  python3 projects/ads_scheda_finale.py <video> <PAROLA> <uscita.mp4>   # reel + scheda (audio del reel mantenuto)
  python3 projects/ads_scheda_finale.py --solo <immagine_o_video> <PAROLA> <uscita.mp4>   # solo la scheda (anteprima)
Le offerte sono in OFFERTE: solo regali che esistono davvero (protocollo trazioni, varianti stacco, guida addome)
oppure l'analisi del video (panca, squat, ANALISI).
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = "/home/user/video-maker"
W, H, DUR, FPS = 1080, 1920, 2.5, 30
OFFERTE = {  # 29/12 Manuel: solo i protocolli che ha gia' (cartella "Protocolli MF")
    "TRAZIONI": ["e ti mando il mio protocollo", "trazioni: 12 settimane, gratis"],
    "PANCA": ["e ti mando il mio programma", "panca: 8 settimane, gratis"],
    "SQUAT": ["e ti mando il mio programma", "squat: 8 settimane, gratis"],
    "STREET": ["e ti mando Street 4: muscle up,", "trazioni, dip e squat in 8 settimane"],
    "DIP": ["e ti mando il mio protocollo", "dip: dippa il tuo peso corporeo"],
    "MUSCLE UP": ["e ti mando il mio programma", "muscle up, gratis"],
    "ANALISI": ["e mandami un video della tua", "alzata: te la guardo io"],
}
ARANCIO, NERO, AVORIO = (232, 102, 44), (12, 12, 12), (242, 238, 227)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def box(img, cx, y, testo, size, fondo, colore="white", pad=(34, 18)):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, size)
    l, t, r, b = d.textbbox((0, 0), testo, font=f)
    w, h = r - l, b - t
    x0 = int(cx - w / 2 - pad[0])
    d.rectangle((x0, y, x0 + w + 2 * pad[0], y + h + 2 * pad[1]), fill=fondo)
    d.text((x0 + pad[0] - l, y + pad[1] - t), testo, font=f, fill=colore)
    return y + h + 2 * pad[1]


def scheda(fondo_img, parola):
    bg = fondo_img.convert("RGB").resize((W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.38)
    img = bg.convert("RGBA")
    y = box(img, W / 2, 760, "SCRIVIMI", 96, NERO)
    y = box(img, W / 2, y - 4, parola, 128, ARANCIO)
    d = ImageDraw.Draw(img)
    fs = ImageFont.truetype(FS, 54)
    y += 50
    for riga in OFFERTE[parola]:
        d.text((W / 2, y), riga, font=fs, fill=AVORIO, anchor="ma", stroke_width=2, stroke_fill=(0, 0, 0))
        y += 70
    d.text((W / 2, y + 40), "IN DM", font=ImageFont.truetype(FB, 60), fill=ARANCIO, anchor="ma")
    d.text((W / 2, 1420), "@_manuelferrante", font=ImageFont.truetype(FS, 40), fill=(255, 255, 255, 200), anchor="ma")
    return img.convert("RGB")


def main():
    solo = sys.argv[1] == "--solo"
    a = sys.argv[2:] if solo else sys.argv[1:]
    src, parola, out = a[0], a[1].upper(), a[2]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = tempfile.mkdtemp()
    if src.lower().endswith((".jpg", ".jpeg", ".png")):
        last = src
    else:
        last = f"{tmp}/last.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", src, "-frames:v", "1", last], check=True)
    card = f"{tmp}/card.png"
    scheda(Image.open(last), parola).save(card)
    # clip della scheda: piccolo zoom d'ingresso (pop) + pop.wav leggero
    clip = f"{tmp}/card.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(DUR), "-i", card, "-i", f"{ROOT}/sfx/pop.wav",
                    "-filter_complex",
                    f"[0:v]scale={W}:{H},zoompan=z='if(lt(on,5),1.06-0.012*on,1)':d=1:s={W}x{H}:fps={FPS},format=yuv420p[v];"
                    f"[1:a]volume=0.25,aresample=48000,apad,atrim=0:{DUR},aformat=channel_layouts=stereo[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
                    "-t", str(DUR), clip], check=True)
    if solo:
        os.replace(clip, out)
        Image.open(card).save(out.rsplit(".", 1)[0] + ".jpg", quality=92)
    else:
        # il reel resta com'e' (voce); se non ha audio si aggiunge silenzio
        has_a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
        ain = "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0]"
        if not has_a:
            d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout.strip()
            ain = f"anullsrc=r=48000:cl=stereo,atrim=0:{d}[a0]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", clip, "-filter_complex",
                        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,format=yuv420p[v0];"
                        f"{ain};[1:v]setsar=1[v1];[v0][a0][v1][1:a]concat=n=2:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-c:a", "aac",
                        "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    main()
