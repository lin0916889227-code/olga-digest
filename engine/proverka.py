#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Числовые проверки ПЕРЕД пробами (28.11.2026, Fable):
    python3 proverka.py dliny      — длина каждого клипа против длины его сцены (клип короче = замирание)
    python3 proverka.py perehody   — переходы между дублями, вшитые в запись ведущей (сдвиг/размытие/
                                      белая рамка приложения) → готовый список для S.OLGA_HOLD в scenes.py
Обе проверки — чистая механика, можно отдавать Haiku (mehanika)."""
import os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def dliny():
    import scenes
    src = open("scenes.py", encoding="utf-8").read()
    dur = {s["fn"].__name__: (s["id"], s["t1"] - s["t0"]) for s in scenes.SCENES}
    bad = 0
    for m in re.finditer(r"def (sc\w+)\(t\):(.*?)(?=\ndef |\Z)", src, re.S):
        fn, body = m.groups()
        for v in re.finditer(r'V\("([^"]+)", ([\d.]+), .*?speed=([\d.]+), src_end=([\d.]+)\)', body):
            name, s0, sp, se = v.group(1), float(v.group(2)), float(v.group(3)), float(v.group(4))
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      os.path.join("archiv", name)], capture_output=True, text=True).stdout or 0)
            sid, L = dur.get(fn, ("?", 0))
            need, have = L * sp, min(se, d) - s0
            # сцена может переключать клипы по t (if t < ...) — тогда таблица покажет лишнее замирание, смотреть глазами
            flag = "ЗАМИРАНИЕ ~%.0f с экрана" % ((need - have) / sp) if need > have + 0.3 else "ок"
            bad += flag != "ок"
            print(f"{fn:6s} сц{sid} {L:5.1f} с ×{sp} → нужно {need:5.1f} с исходника, есть {have:5.1f} с (файл {d:.1f}) — {flag}")
    print("замираний:", bad)


def perehody(path="archiv/olga.mov"):
    W, H = 192, 106
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps=30,scale={W}:{H}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE, bufsize=10 ** 7)
    prev, D, WH = None, [], []
    x0, x1, y0, y1 = int(W * 0.015), int(W * 0.09), int(H * 0.03), int(H * 0.12)
    while True:
        raw = p.stdout.read(W * H)
        if len(raw) < W * H:
            break
        f = np.frombuffer(raw, dtype=np.uint8).reshape(H, W).astype(np.int16)
        D.append(0 if prev is None else np.abs(f - prev).mean())
        prev = f
        ring = np.concatenate([f[:, x0:x1].ravel(), f[:, W - x1:W - x0].ravel(), f[y0:y1, :].ravel(), f[H - y1:H - y0, :].ravel()])
        WH.append((ring > 228).mean())
    D, WH = np.array(D), np.array(WH)

    def rmax(a, k=3):   # исходник ~20 к/с: каждый третий кадр — дубль с нулевой разницей
        b = a.copy()
        for s in range(1, k):
            b[s:] = np.maximum(b[s:], a[:-s])
        return b

    act = (rmax(D) > 4.5) | (rmax(WH) > 0.08)
    out, i, n = [], 0, len(act)
    while i < n:
        if act[i]:
            j = i
            while j < n and (act[j] or act[min(n - 1, j + 1)] or act[min(n - 1, j + 2)]):
                j += 1
            if j - i >= 9:
                out.append((round(i / 30 - 0.07, 2), round(j / 30 + 0.1, 2), round(float(D[i:j].max()), 0)))
            i = j
        else:
            i += 1
    for a, b, mx in out:
        print(f"  {a:7.2f}–{b:7.2f}  ({b - a:.1f} с)  макс разница {mx:.0f}{'  ← слабый, глянуть глазами' if mx < 20 else ''}")
    print("S.OLGA_HOLD = [" + ", ".join(f"({a}, {b})" for a, b, mx in out if mx >= 20) + "]")


# ── мина 04.12.2026: ветка нового дня форкнулась от предыдущей, golos/olga.mp3 унаследовался старым —
# расшифровали вчерашний звук под сегодняшние видео-вставки, координатор поверил докладу агента не проверив.
# Звать СРАЗУ после извлечения olga.mp3 из сегодняшнего мастер-видео, ДО commit/push/transcribe.
def golos(master_video, mp3="golos/olga.mp3"):
    def dur(path):
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "csv=p=0", path], capture_output=True, text=True).stdout or 0)
    d_src, d_mp3 = dur(master_video), dur(mp3)
    diff = abs(d_src - d_mp3)
    print(f"мастер-видео {master_video}: {d_src:.1f} с")
    print(f"{mp3}: {d_mp3:.1f} с")
    if diff > 1.5:
        print(f"СТОП — расхождение {diff:.1f} с. {mp3} НЕ сегодняшний звук (похоже, унаследован с прошлой ветки "
              f"или извлечён не из того файла). Перезаписать: ffmpeg -y -i '{master_video}' -vn -acodec "
              f"libmp3lame -q:a 2 {mp3}, проверить снова, и только потом commit/push/transcribe.")
        sys.exit(1)
    print("ок — звук сегодняшний")


# ── его правило 03.12.2026: «вы только посмотрите / послушайте / вот это» — ВСЕГДА под видео или фото, не под ведущей с панелью
CALLS = ("посмотрите", "посмотри", "послушайте", "взгляните", "наблюдаем", "увидите", "увидеть", "полюбуйтесь", "только посмотрите")


def posmotrite(hold=3.0):
    import inspect, re
    import scenes, core as C
    ws = C.words()
    hits = []
    for i, w in enumerate(ws):
        nw = re.sub(r"[^а-яё]", "", w["w"].lower())
        if any(nw.startswith(c) for c in CALLS):
            ctx = " ".join(x["w"].strip() for x in ws[max(0, i - 2):i + 3])
            hits.append((w["t0"], ctx))
    bad = 0
    for m, ctx in hits:
        if not scenes.IN(m):
            print("  (вырезано)  %7.2f  %s" % (m, ctx))
            continue
        ok = True
        for mm in (m, min(m + hold, scenes.END)):
            if not scenes.IN(mm):
                continue
            o = scenes.OUT(mm)
            sc = next((x for x in scenes.SCENES if x["t0"] <= o < x["t1"]), None)
            if sc is None:
                continue
            fn = getattr(scenes, sc["fn"].__name__, None)
            src = inspect.getsource(fn) if fn else ""
            if not re.search(r"\bV\(|foto\(|\bkb\(|cover\(", src):
                ok = False
                bad += 1
                print("  ГОЛЫЙ ПРИЗЫВ %7.2f (ролик %6.2f)  «%s» → сцена %s (%s) без видео/фото" % (m, scenes.OUT(m), ctx, sc["id"], sc["fn"].__name__))
                break
        if ok:
            print("  ок          %7.2f  «%s»" % (m, ctx))
    print("голых призывов:", bad)


if __name__ == "__main__":
    # мина 04.12.2026 (повтор той же мины на этом же выпуске): "perehody" молча игнорировал путь из
    # аргумента и всегда брал дефолт archiv/olga.mov — это гитигнорённый файл, который переживает смену
    # дня нетронутым (вчерашний олга.mov из 03-12 спокойно пролежал там и выдал вчерашние стыки как сегодняшние).
    if len(sys.argv) > 1 and sys.argv[1] == "styki":
        import scenes, styki_gate
        styki_gate.check(scenes.CUTS, verbose=True); print("границы вырезов: ок"); sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "posmotrite":
        posmotrite(); sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "golos":
        golos(sys.argv[2]); sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "perehody":
        perehody(sys.argv[2] if len(sys.argv) > 2 else "golos/olga.mov"); sys.exit(0)
    {"dliny": dliny}[sys.argv[1] if len(sys.argv) > 1 else "dliny"]()
