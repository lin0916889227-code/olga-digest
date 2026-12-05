#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Композитный мастер сводного выпуска: границы кусков ПО ЗВУКУ, склейка trim/atrim, расшифровка со сдвигом.

Запускается в облаке (job composite_master), из engine/. Вход — week2/cut_list.json (черновые границы по коду
дней), расшифровки дней week2/../расшифровки/<день>.json|.txt, мастер-записи archiv/olga_<день>.mov, archiv/intro.mp4.
Правило границ (его слово 04.12.2026, «обрубаешь слова, обрезаешь буквы»): самая близкая RMS-пауза (10 мс, порог −50 дБ)
к первому/последнему слову whisper; старт куска = конец паузы − 0,08 с, конец куска = начало паузы + 0,12 с.
Куски с "keep": true (04-12 — границы уже по звуку) не трогаются.
Выход: week2/olga.mov, week2/olga.mp3, week2/cut_list.final.json (с offset), week2/olga.json, week2/olga_text.txt.
"""
import json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
os.chdir(ENG)

SR = 16000
FRAME = 0.010
THR_DB = -50.0
LEAD, TAILPAD = 0.08, 0.12
MIN_PAUSE = 0.12


def audio(path, a, d):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(a, 0):.3f}", "-t", f"{d:.3f}", "-i", path,
           "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return x


def quiet_runs(x, t_start, thr=THR_DB):
    n = int(SR * FRAME)
    m = len(x) // n
    if m == 0:
        return []
    fr = x[: m * n].reshape(m, n)
    rms = np.sqrt((fr ** 2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    q = db < thr
    runs, i = [], 0
    while i < m:
        if q[i]:
            j = i
            while j < m and q[j]:
                j += 1
            if (j - i) * FRAME >= MIN_PAUSE:
                runs.append((t_start + i * FRAME, t_start + j * FRAME))
            i = j
        else:
            i += 1
    return runs


def words_of(day):
    segs = json.load(open(f"week2/../расшифровки/{day}.json"))
    lines = open(f"week2/../расшифровки/{day}.txt", encoding="utf-8").read().splitlines()
    return segs, lines


def main():
    cuts = json.load(open("week2/cut_list.json"))
    out_cuts, log = [], []
    for c in cuts:
        if c["day"] == "intro":
            c2 = dict(c, from_=0.0)
            c2["from"], c2["to"] = 0.0, c["to"]
            out_cuts.append(c2)
            continue
        path = f"archiv/olga_{c['day']}.mov"
        segs, _ = words_of(c["day"])
        ws = [w for s in segs for w in s["words"] if re.search(r"[А-Яа-яЁёA-Za-z]", w["w"])]   # «3.», «4.» на стыках — мусор whisper
        a, b = c["from"], c["to"]
        if c.get("keep"):
            out_cuts.append(dict(c))
            log.append(f"{c['n']:2d} {c['name'][:30]:30s} {a:8.2f}-{b:8.2f}  (оставлено как есть)")
            continue
        head_words = [w for w in ws if w["t0"] >= a - 0.3]
        w0 = head_words[0]["t0"] if head_words else a
        tail_words = [w for w in ws if a <= w["t0"] < b]
        w1 = tail_words[-1]["t1"] if tail_words else b
        after = [w for w in ws if w["t0"] >= b - 0.05]
        next_t0 = after[0]["t0"] if after else b + 5
        x = audio(path, a - 1.5, (b - a) + 3.0)
        runs = quiet_runs(x, a - 1.5)
        new_a, new_b = a, b
        cand = [r for r in runs if r[1] <= w0 + 0.35 and r[1] >= a - 1.0]
        if not cand:   # переход приложения не тише −50 дБ — вторая попытка мягче
            cand = [r for r in quiet_runs(x, a - 1.5, -42.0) if r[1] <= w0 + 0.35 and r[1] >= a - 1.0]
            print(f"   {c['n']}: пауза в голове не найдена при −50, при −42: {[(round(p,2), round(q,2)) for p, q in cand][-3:]}")
        if cand:
            new_a = cand[-1][1] - LEAD
        else:
            new_a = w0 - 0.30   # LEAD-правило по whisper
        cand = [r for r in runs if r[0] >= w1 - 0.35 and r[0] <= b + 1.0]
        if cand:
            new_b = min(cand[0][0] + TAILPAD, next_t0 - 0.05)
        new_a = max(new_a, 0.0)
        c2 = dict(c)
        c2["from"], c2["to"] = round(new_a, 3), round(new_b, 3)
        c2["dur"] = round(new_b - new_a, 3)
        out_cuts.append(c2)
        log.append(f"{c['n']:2d} {c['name'][:30]:30s} {a:8.2f}-{b:8.2f} -> {new_a:8.2f}-{new_b:8.2f}  слова {w0:.2f}..{w1:.2f} след.{next_t0:.2f}")
    print("\n".join(log))

    # offsets
    off = 0.0
    for c in out_cuts:
        c["offset"] = round(off, 3)
        c["dur"] = round(c["to"] - c["from"], 3)
        off += c["dur"]
    json.dump(out_cuts, open("week2/cut_list.final.json", "w"), ensure_ascii=False, indent=1)
    print("итого", round(off, 2), "с")

    # merged transcript
    merged, lines_out = [], []
    intro = json.load(open("week2/intro.json"))
    intro_lines = open("week2/intro_text.txt", encoding="utf-8").read().splitlines()
    for i, s in enumerate(intro):
        merged.append({"t0": s["t0"], "t1": s["t1"], "text": intro_lines[i] if i < len(intro_lines) else s["text"],
                       "words": [dict(w) for w in s["words"]]})
        lines_out.append(merged[-1]["text"])
    for c in out_cuts:
        if c["day"] == "intro":
            continue
        segs, lines = words_of(c["day"])
        a, b, sh = c["from"], c["to"], c["offset"] - c["from"]
        for i, s in enumerate(segs):
            kept = [w for w in s["words"] if w["t1"] > a + 0.05 and w["t0"] < b]   # whisper начинает слово на 0,1–0,3 с раньше звука
            if not kept:
                continue
            whole = len(kept) == len(s["words"])
            text = lines[i] if (whole and i < len(lines)) else " ".join(w["w"].strip() for w in kept)
            ws2 = [{"t0": round(max(w["t0"], a) + sh, 3), "t1": round(min(w["t1"], b) + sh, 3), "w": w["w"]} for w in kept]
            merged.append({"t0": ws2[0]["t0"], "t1": ws2[-1]["t1"], "text": text, "words": ws2})
            lines_out.append(text)
    json.dump(merged, open("week2/olga.json", "w"), ensure_ascii=False, indent=0)
    open("week2/olga_text.txt", "w", encoding="utf-8").write("\n".join(lines_out) + "\n")
    print("сегментов:", len(merged), "слов:", sum(len(s["words"]) for s in merged))

    # splice
    files, idx, inputs = [], {}, []
    for c in out_cuts:
        p = "archiv/intro.mp4" if c["day"] == "intro" else f"archiv/olga_{c['day']}.mov"
        if p not in idx:
            idx[p] = len(files)
            files.append(p)
        inputs.append(idx[p])
    cmd = ["ffmpeg", "-y"]
    for f in files:
        cmd += ["-i", f]
    filt, parts = [], []
    for n, (c, i) in enumerate(zip(out_cuts, inputs)):
        a, b = c["from"], c["to"]
        filt.append(f"[{i}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps=30[v{n}]")
        filt.append(f"[{i}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{n}]")
        parts.append(f"[v{n}][a{n}]")
    filt.append(f"{''.join(parts)}concat=n={len(out_cuts)}:v=1:a=1[outv][outa]")
    cmd += ["-filter_complex", ";".join(filt), "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "week2/olga.mov"]
    print(" ".join(cmd)[:300], "...")
    subprocess.run(cmd, check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "week2/olga.mov", "-vn", "-acodec", "libmp3lame", "week2/olga.mp3"], check=True)
    for st in ("v:0", "a:0"):
        try:
            d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", st, "-show_entries", "stream=duration",
                                "-of", "default=noprint_wrappers=1:nokey=1", "week2/olga.mov"], capture_output=True, text=True).stdout.strip()
            print(st, "duration:", d)
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    main()
