#!/usr/bin/env python3
"""ADDOME V5 (24/12): ritocco sul file finale V4 dell'editor (src_misc/addome_v4.mp4).
1) primo fotogramma diverso dalla V4 gia' uscita: parte zoomato 1.15 e torna a 1.0 in 1 s (punch-out);
2) CTA finale (7.2 s -> fine) sostituita: "COMMENTA ADDOME / TI MANDO LA GUIDA" (la voce si ferma su "e ti mando...");
3) copertina nuova (non la C). Audio: Manuel sceglie su Instagram un brano diverso da Sport Power."""
import subprocess
from PIL import Image, ImageDraw, ImageFont
R = "/home/user/Video-maker"; D = f"{R}/out/addome_v5"; SRC = f"{R}/src_misc/addome_v4.mp4"
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
ORANGE, DARK, WHITE = (232, 102, 44), (12, 12, 14), (255, 255, 255)

# CTA overlay
im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rectangle([150, 1380, 930, 1530], fill=DARK + (245,))
f1, f2 = ImageFont.truetype(FB, 60), ImageFont.truetype(FB, 44)
w1 = d.textlength("COMMENTA ", font=f1); w2 = d.textlength("ADDOME", font=f1); x = 540 - (w1 + w2) / 2
d.text((x, 1392), "COMMENTA ", font=f1, fill=WHITE); d.text((x + w1, 1392), "ADDOME", font=f1, fill=ORANGE)
d.text((540, 1475), "TI MANDO LA GUIDA", font=f2, fill=WHITE, anchor="mt")
im.save(f"{D}/cta.png")

# bottone dal 1,5 s: pillola "COMMENTA ADDOME" con freccia verso l'icona commenti (colonna destra, y ~1230)
for k, on in (("a", True), ("b", False)):
    b = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    fp = ImageFont.truetype(FB, 52)
    t1, t2 = "COMMENTA ", "ADDOME"
    w = bd.textlength(t1, font=fp) + bd.textlength(t2, font=fp)
    x1 = 885; x0 = x1 - w - 70; y0, y1 = 1130, 1228
    bd.rounded_rectangle([x0, y0, x1, y1], 45, fill=DARK + (235,), outline=ORANGE + (255,), width=4)
    bd.text((x0 + 35, y0 + 18), t1, font=fp, fill=WHITE)
    bd.text((x0 + 35 + bd.textlength(t1, font=fp), y0 + 18), t2, font=fp, fill=ORANGE)
    if on:
        cxp = (x0 + x1) / 2
        bd.polygon([(cxp - 24, 1238), (cxp + 24, 1238), (cxp, 1268)], fill=ORANGE + (255,))
    b.save(f"{D}/btn_{k}.png")
vf = ("[0:v]scale=iw*(1+0.15*max(0\\,1-t)):-2:eval=frame,crop=1080:1920,setsar=1[z];"
      "[z][2:v]overlay=0:0:enable='between(t,1.5,7.2)*lt(mod(t,0.8),0.5)'[z2];"
      "[z2][3:v]overlay=0:0:enable='between(t,1.5,7.2)*gte(mod(t,0.8),0.5)'[z3];"
      "[z3][1:v]overlay=0:0:enable='gte(t,7.2)'[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-loop", "1", "-i", f"{D}/cta.png",
                "-loop", "1", "-i", f"{D}/btn_a.png", "-loop", "1", "-i", f"{D}/btn_b.png", "-filter_complex", vf,
                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-shortest", "-movflags", "+faststart", f"{D}/addome_v5.mp4"], check=True)

# copertina: fotogramma pulito dell'originale IMG_6947 (squat 200 in buca, HLG -> tonemap hable come la V4)
TM = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "15.0", "-i", f"{R}/src_addome/IMG_6947.MOV", "-frames:v", "1",
                "-vf", TM + ",scale=1080:-2", f"{D}/f.png"], check=True)
c = Image.open(f"{D}/f.png").convert("RGB")
c = c.resize((1080, int(c.height * 1080 / c.width)))
Z, CX, CY = 1.45, 600, 900
cw, ch = 1080 / Z, 1920 / Z
x0 = min(max(CX - cw / 2, 0), c.width - cw); y0 = min(max(CY - ch / 2, 0), c.height - ch)
cov = c.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((1080, 1920), Image.LANCZOS)
ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
for y in range(1150, 1920):
    od.line([(0, y), (1080, y)], fill=DARK + (int(235 * min(1.0, (y - 1150) / 250)),))
cov = Image.alpha_composite(cov.convert("RGBA"), ov); d = ImageDraw.Draw(cov)
def box(t, y, bg, size=84):
    f = ImageFont.truetype(FB, size); l, tp, r, b = f.getbbox(t); w = r - l + 60
    d.rectangle([540 - w / 2, y, 540 + w / 2, y + b - tp + 36], fill=bg); d.text((540 - w / 2 + 30 - l, y + 18 - tp), t, font=f, fill=WHITE)
    return y + b - tp + 36
y = box("LA ROUTINE ADDOME", 1290, DARK)
box("PER REGGERE 200 KG", y, ORANGE)
cov.convert("RGB").save(f"{D}/copertina_addome_v5.png")
cov.convert("RGB").crop((0, 240, 1080, 1680)).resize((540, 720)).save(f"{D}/copertina_griglia.png")
