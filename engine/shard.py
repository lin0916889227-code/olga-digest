#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Клип одной сцены выпуска.

    python3 shard.py 09 out/09.mp4 [--workers 4]   # сцена целиком
    python3 shard.py 09 proba.jpg --frame 136.0     # один кадр (мастер-время) для проверки
    python3 shard.py --list                          # список сцен (матрица облака)

Кадры считаются кусками по процессам (каждый — свой непрерывный отрезок, чтобы
видео читалось последовательно), склейка ffmpeg в H.264 30 к/с без звука.
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402


def _render_chunk(args):
    sid, i0, i1, tmp = args
    import scenes
    s = scenes.BY_ID[sid]
    t0 = time.time()
    for i in range(i0, i1):
        t = i / C.FPS
        im = s["fn"](t)
        im.convert("RGB").save(os.path.join(tmp, "f%06d.jpg" % i), quality=93, subsampling=0)
    return (i0, i1, time.time() - t0)


def main():
    if "--list" in sys.argv:
        import scenes
        print(json.dumps([s["id"] for s in scenes.SCENES]))
        return
    sid, out = sys.argv[1], sys.argv[2]
    import scenes
    s = scenes.BY_ID[sid]
    if "--frame" in sys.argv:
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        s["fn"](t).convert("RGB").save(out, quality=92)
        print("кадр:", out)
        return
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else (os.cpu_count() or 2)
    f0, f1 = s["f0"], s["f1"]
    n = f1 - f0
    tmp = os.path.join(HERE, "frames_" + sid)
    os.makedirs(tmp, exist_ok=True)
    workers = max(1, min(workers, n))
    step = (n + workers - 1) // workers
    jobs = [(sid, f0 + k * step, min(f1, f0 + (k + 1) * step), tmp) for k in range(workers) if f0 + k * step < f1]
    t0 = time.time()
    with Pool(len(jobs)) as p:
        res = p.map(_render_chunk, jobs)
    print("сцена %s: %d кадров за %.0f с (%s)" % (sid, n, time.time() - t0, ", ".join("%d-%d %.0fs" % r for r in res)))
    # склейка
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for i in range(f0, f1):
            f.write("file '%s'\nduration %.6f\n" % (os.path.join(tmp, "f%06d.jpg" % i), 1.0 / C.FPS))
        f.write("file '%s'\n" % os.path.join(tmp, "f%06d.jpg" % (f1 - 1)))
    cmd = [C.ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
           "-vsync", "cfr", "-r", str(C.FPS), "-frames:v", str(n),
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("клип:", out, os.path.getsize(out) // 1024, "КБ")


if __name__ == "__main__":
    main()
