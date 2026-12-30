#!/usr/bin/env python3
"""Musica cinematografica originale per il tutorial/promo GoodLift (sintesi numpy, nessuna licenza).
Struttura: suspense (drone scuro + battito + tic-tac + riser) fino a `hit`, poi impatto e ostinato che cresce
(pluck in Re minore a crome, kick morbido, archi) fino a `end_hit`, chiusura con impatto e coda.
Uso: python3 sfx/make_goodlift_music.py out.wav DURATA HIT END_HIT [BPM]"""
import sys, wave
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from make_music import SR, note, env, lp_fast, hp_fast, saw, kick, boom, pluck, add, rng  # noqa: E402

CH = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]   # Dm  Bb  F  C
BASS = [26, 22, 29, 24]
ARP = [[62, 65, 69, 65, 62, 65, 69, 72], [58, 62, 65, 62, 58, 62, 65, 70],
       [60, 65, 69, 65, 60, 65, 69, 72], [60, 64, 67, 64, 60, 64, 67, 72]]


def strings(notes, dur, bright=900):
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for m in notes:
        for det, pan in ((-0.08, 0.15), (0.0, 0.5), (0.09, 0.85)):
            f = note(m + det) * (1 + 0.002 * np.sin(2 * np.pi * 5 * t))
            v = saw(f, t + rng.random())
            out[:, 0] += v * (1 - pan); out[:, 1] += v * pan
    return lp_fast(out, bright) * env(n, 0.35, 0.5)[:, None] / (len(notes) * 3)


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp_fast(rng.standard_normal(n), 1500) * (t / dur) ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / dur) ** 2) / SR) * (t / dur) ** 3 * 0.25
    return (x * 0.35 + tone) * env(n, 0.01, 0.02)


def tick():
    t = np.arange(int(0.05 * SR)) / SR
    return hp_fast(rng.standard_normal(len(t)), 3500) * np.exp(-t * 120) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) * 0.3


def heartbeat():
    t = np.arange(int(0.35 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(55 + 40 * np.exp(-t * 30)) / SR) * np.exp(-t * 12)


def make(dur, hit, end_hit, bpm=100, out=None):
    b = 60 / bpm
    buf = np.zeros((int((dur + 2) * SR), 2))
    # --- suspense
    drone = strings([38, 45, 50], hit + 0.4, 500)
    add(buf, drone, 0, 0.9)
    k = 0.0
    while k < hit - 0.05:
        add(buf, heartbeat(), k, 0.55); add(buf, heartbeat(), k + 0.22, 0.35)
        k += 2 * b
    k = 0.0
    while k < hit - 0.05:
        add(buf, tick(), k, 0.12, 0.65 if int(k / b) % 2 else 0.35)
        k += b
    add(buf, riser(min(hit, 2.2)), hit - min(hit, 2.2), 0.55)
    # --- impatto + ostinato
    add(buf, boom(3.0), hit, 1.0)
    t, bar = hit, 0
    while t < end_hit - 0.01:
        ci = bar % 4
        seg = min(4 * b, end_hit - t)
        grow = min(1.0, 0.45 + 0.55 * (t - hit) / max(end_hit - hit, 0.1))
        add(buf, strings(CH[ci], seg + 0.4, 700 + 1400 * grow), t, 0.75)
        add(buf, strings([BASS[ci], BASS[ci] + 12], seg + 0.2, 220), t, 0.9)
        for j in range(8):
            tt = t + j * b / 2
            if tt < end_hit - 0.02:
                add(buf, pluck(ARP[ci][j], 0.35), tt, 0.22 * grow, 0.3 + 0.4 * (j % 2))
        for j in range(4):
            tt = t + j * b
            if tt < end_hit - 0.02:
                add(buf, kick(0.45), tt, 0.5 * grow)
                if j % 2:
                    add(buf, tick(), tt, 0.10 * grow, 0.5)
        t += 4 * b; bar += 1
    add(buf, riser(1.2), end_hit - 1.2, 0.35)
    # --- chiusura
    add(buf, boom(3.0), end_hit, 1.0)
    add(buf, strings([50, 57, 62, 65], dur - end_hit + 1.0, 1200), end_hit, 0.8)
    buf = buf[:int(dur * SR)]
    fade = int(0.8 * SR); buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    buf = hp_fast(buf, 28)
    buf /= np.abs(buf).max() / 0.85
    if out:
        with wave.open(out, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((buf * 32767).astype(np.int16).tobytes())
    return buf


if __name__ == "__main__":
    a = sys.argv
    make(float(a[2]), float(a[3]), float(a[4]), float(a[5]) if len(a) > 5 else 100, a[1])
