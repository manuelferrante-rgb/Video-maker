#!/usr/bin/env python3
"""Manuel piccolo in un riquadro (picture in picture) con il labiale a tempo: per ogni t del reel si estrae il
fotogramma del parlato nel punto esatto della voce (stessi sotto-pezzi di vo.layout). Usato dove Manuel non deve
stare a tutto schermo (reel di Nico, dicembre 2026)."""
import subprocess
import tl_kit as k
import vo
from PIL import Image, ImageDraw

_cache = {}


def cam_src(voice, t, sp):
    for tr, path, a, b, _ in voice:
        q = vo.spd(path, a, sp)
        if tr <= t < tr + (b - a) / q:
            return path, a + (t - tr) * q
    tr, path, a, b, _ = min(voice, key=lambda v: abs(v[0] - t))
    return path, (b if t > tr else a)


def frame(path, s, box, center=(540, 830), cw=900):
    key = (path, round(s, 3), box)
    if key not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s:.3f}", "-i", path, "-frames:v", "1", "-vf",
                              "scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        fr = Image.frombytes("RGB", (1080, 1920), raw)
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        ch = cw * h / w
        cx, cy = center
        _cache[key] = fr.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((w, h), Image.LANCZOS)
    return _cache[key]


def layer(voice, sp, t0, t1, box=(60, 280, 400, 695), center=(540, 830), cw=900, fade_out=False):
    """Riquadro con bordo arancio tra t0 e t1 (entra in 0,2 s)."""
    x0, y0, x1, y1 = box

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        a = min((t - t0) / 0.2, 1)
        if fade_out:
            a = min(a, (t1 - t) / 0.2)
        path, s = cam_src(voice, t, sp)
        fr = frame(path, s, box, center, cw)
        mask = Image.new("L", fr.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], radius=26, fill=int(255 * a))
        im.paste(fr, (x0, y0), mask)
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))

        def border(d, Q, ss):
            d.rounded_rectangle([Q(x0, y0), Q(x1, y1)], radius=26 * ss, outline=k.ORANGE + (int(255 * a),),
                                width=6 * ss)
        k.aa(lay, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), border)
        im.alpha_composite(lay)
    return fn
