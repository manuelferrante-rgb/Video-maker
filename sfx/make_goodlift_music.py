#!/usr/bin/env python3
"""Musica di sottofondo originale per GoodLift (sintesi numpy, nessuna licenza), v2 (30/12, feedback di Manuel:
"troppo meccanica e alta"): niente batteria. Pad caldi con riverbero, pianoforte ovattato lento (arpeggio legato),
basso morbido che respira, un solo riser leggero e un impatto profondo e filtrato su `hit`, sfumatura che si
chiude su `stop` (la musica si ferma li', resta solo la coda del riverbero).
Uso: python3 sfx/make_goodlift_music.py out.wav DURATA HIT STOP"""
import sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(11)
note = lambda m: 440.0 * 2 ** ((m - 69) / 12)
# Dm9 - Bbmaj7 - F/A - Cadd9 (scuro ma con apertura)
CH = [[50, 57, 60, 64, 65], [46, 53, 57, 60, 62], [45, 53, 57, 60, 65], [48, 55, 60, 62, 64]]
BASS = [38, 34, 33, 36]
ARP = [[62, 65, 69, 72, 69, 65], [58, 62, 65, 69, 65, 62], [57, 60, 65, 69, 65, 60], [60, 64, 67, 72, 67, 64]]


def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); h = np.ones_like(f)
    if hi: h *= 1 / np.sqrt(1 + (f / hi) ** 4)
    if lo: h *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X * (h[:, None] if x.ndim == 2 else h), n=len(x), axis=0)


def reverb(x, secs=2.6, wet=0.35):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t * 3.2 / secs * 2.3)[:, None]
    ir = fft_filter(ir, lo=180, hi=6000); ir /= np.sqrt((ir ** 2).sum(0))
    L = len(x) + n; N = 1 << (L - 1).bit_length()
    X = np.fft.rfft(x, N, axis=0); I = np.fft.rfft(ir, N, axis=0)
    y = np.fft.irfft(X * I, N, axis=0)[:L]
    out = np.zeros((L, 2)); out[:len(x)] = x * (1 - wet); out += y * wet * 3.0
    return out


def pad(notes, dur, bright):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for m in notes:
        for det, pan in ((-0.07, 0.2), (0.07, 0.8)):
            f = note(m + det)
            ph = rng.random()
            v = (np.sin(2 * np.pi * f * t + ph) + 0.35 * np.sin(4 * np.pi * f * t + ph) + 0.12 * np.sin(6 * np.pi * f * t))
            v *= 1 + 0.15 * np.sin(2 * np.pi * (0.2 + 0.1 * rng.random()) * t)
            out[:, 0] += v * (1 - pan); out[:, 1] += v * pan
    a, r = min(1.2, dur / 3), min(1.5, dur / 2.5)
    e = np.ones(n); e[:int(a * SR)] = np.linspace(0, 1, int(a * SR)) ** 2; e[-int(r * SR):] *= np.linspace(1, 0, int(r * SR)) ** 1.5
    return fft_filter(out * e[:, None], hi=bright) / (len(notes) * 2.5)


def piano(m, dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 2.2 * k)) for k, a in ((1, 1), (2, 0.45), (3, 0.18), (4, 0.08)))
    x *= np.minimum(1, t / 0.006)
    return fft_filter(x, hi=2400)


def bass(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    v = np.sin(2 * np.pi * note(m) * t) + 0.2 * np.sin(4 * np.pi * note(m) * t)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6)
    return v * np.clip(e, 0, 1)


def add(buf, x, t0, g=1.0, pan=0.5):
    i = int(t0 * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]
    if x.ndim == 1: buf[i:i + len(x), 0] += x * g * (1 - pan) * 1.4; buf[i:i + len(x), 1] += x * g * pan * 1.4
    else: buf[i:i + len(x)] += x * g


def make(dur, hit, stop, out=None, bpm=84):
    b = 60 / bpm
    buf = np.zeros((int((dur + 3) * SR), 2))
    # intro: pad scuro che sale + riser d'aria verso hit
    add(buf, pad([38, 45, 50, 57], hit + 0.8, 700), 0, 0.9)
    n = int(hit * SR); t = np.arange(n) / SR
    air = fft_filter(rng.standard_normal((n, 2)), lo=600, hi=5000) * ((t / hit) ** 2.5)[:, None] * 0.05
    add(buf, air, 0)
    # impatto profondo e morbido
    ti = np.arange(int(2.5 * SR)) / SR
    imp = np.sin(2 * np.pi * np.cumsum(32 + 40 * np.exp(-ti * 5)) / SR) * np.exp(-ti * 1.8)
    add(buf, imp, hit, 0.55)
    # corpo: accordi ogni 2 battute, piano arpeggiato a semiminime, basso che respira
    tt, i = hit, 0
    while tt < stop - 0.05:
        ci = i % 4; L = min(8 * b, stop - tt)
        add(buf, pad(CH[ci], L + 1.2, 1500), tt, 0.85)
        add(buf, bass(BASS[ci], L + 0.3), tt, 0.35)
        for j in range(int(L / b) + 1):
            tj = tt + j * b
            if tj < stop - 0.1:
                add(buf, piano(ARP[ci][j % 6] + (12 if (i % 2 and j % 3 == 2) else 0)), tj, 0.16, 0.35 + 0.3 * (j % 2))
        tt += 8 * b; i += 1
    # chiusura: un accordo di piano lungo su stop, poi solo coda
    for m in (50, 57, 62, 65, 69):
        add(buf, piano(m, 3.0), stop, 0.10)
    buf = reverb(buf[:int((dur + 2.5) * SR)])
    buf = buf[:int(dur * SR)]
    # sfumatura: tutto si abbassa da stop-0.2 a stop+0.6, resta la coda
    tt = np.arange(len(buf)) / SR
    g = np.clip(1 - (tt - (stop - 0.2)) / 0.8, 0.25, 1); g[tt > stop + 0.6] = 0.25 * np.clip(1 - (tt[tt > stop + 0.6] - stop - 0.6) / 1.2, 0, 1)
    buf *= g[:, None]
    buf = fft_filter(buf, lo=35)
    buf /= np.abs(buf).max() / 0.8
    if out:
        with wave.open(out, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((buf * 32767).astype(np.int16).tobytes())
    return buf


if __name__ == "__main__":
    a = sys.argv
    make(float(a[2]), float(a[3]), float(a[4]), a[1])
