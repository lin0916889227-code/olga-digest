#!/usr/bin/env python3
"""Сдвиг звука готового файла относительно мастера olga.mp3 в нескольких точках (взаимная корреляция).
    python3 engine/sinhron.py film.mp4 <старт отрезка в ролике, с> <точки в ролике через запятую>
Точки в времени РОЛИКА; мастер-время берётся через scenes.MASTER()."""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scenes
import core as C; FF = C.ffmpeg()
SR = 16000
def pcm(path, ss, d):
    out = subprocess.run([FF, "-loglevel", "error", "-ss", "%.3f" % ss, "-t", "%.3f" % d, "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32)
film, start = sys.argv[1], float(sys.argv[2])
pts = [float(x) for x in sys.argv[3].split(",")]
master = os.path.join(HERE, "golos", "olga.mp3")
W = 6.0; MAXLAG = int(0.5 * SR)
for p in pts:
    a = pcm(film, p - start, W)
    b = pcm(master, scenes.MASTER(p), W + 1.0)
    if len(a) < SR or len(b) < SR: print("%.1f: мало данных" % p); continue
    a = (a - a.mean()) / (a.std() + 1e-6); b = (b - b.mean()) / (b.std() + 1e-6)
    best, bl = -1, 0
    for lag in range(-MAXLAG, MAXLAG, 8):
        if lag >= 0: x, y = a[: len(a) - lag], b[lag: lag + len(a) - lag]
        else: x, y = a[-lag:], b[: len(a) + lag]
        n = min(len(x), len(y)); c = float(np.dot(x[:n], y[:n]) / n)
        if c > best: best, bl = c, lag
    print("точка %.1f с ролика (мастер %.1f): сдвиг %+d мс, корреляция %.2f" % (p, scenes.MASTER(p), bl * 1000 // SR, best))
