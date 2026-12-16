#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка выпуска из клипов сцен + звук: голос Ольги (мастер) и звуки на движении.

    python3 sborka.py <папка с olga_XX.mp4> <выход.mp4>
    OLGA_SCENES=07,08,09  — собрать только отрезок (для проверки)

Клипы идут подряд без зазоров (кадры тайлятся по номерам), звук — исходная
дорожка Ольги с того же отсчёта, поверх — события scenes.EVENTS из zvuk/sfx,
в конце — нормализация громкости под YouTube (−14 LUFS).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

# фоновые звуки — его слово 26.11.2026: "жух"/удар на входе в сюжет (whoosh, impact) —
# всё ещё очень жёстко после первого среза до 30%, добавлена вторая половинная
# правка — итого 15% от исходного; остальные (click/tick/pop/ding и т.п. на
# списках/панелях) — по громкости нормальные, лёгкий срез до 90%. Голос [v0] не трогаем.
import math
SFX_HARD = {"whoosh", "impact", "swoosh"}
SFX_GAIN_HARD_DB = 20 * math.log10(0.15)
SFX_GAIN_SOFT_DB = 20 * math.log10(0.90)


def sfx_gain_db(snd):
    return SFX_GAIN_HARD_DB if snd in SFX_HARD else SFX_GAIN_SOFT_DB


def main():
    clips, out = sys.argv[1], sys.argv[2]
    import scenes
    want = [s.strip() for s in os.environ.get("OLGA_SCENES", "").split(",") if s.strip()]
    sc = [s for s in scenes.SCENES if not want or s["id"] in want]
    missing = [s["id"] for s in sc if not os.path.exists(os.path.join(clips, "olga_%s.mp4" % s["id"]))]
    if missing:
        sys.exit("нет клипов сцен: %s" % ", ".join(missing))
    t_start, t_end = sc[0]["t0"], sc[-1]["t1"]
    tmp = os.path.join(HERE, "sborka_tmp")
    os.makedirs(tmp, exist_ok=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for s in sc:
            f.write("file '%s'\n" % os.path.abspath(os.path.join(clips, "olga_%s.mp4" % s["id"])))
    video = os.path.join(tmp, "video.mp4")
    subprocess.run([C.ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    # звук: голос кусками (между паузами речи), приглушения, события и собственный звук вставок —
    # всё в ВРЕМЕНИ РОЛИКА (scenes.VOICE_PIECES / EVENTS_OUT / CLIP_AUDIO); без пауз = прежняя схема
    voice = os.path.join(HERE, "golos", "olga.mp3")
    # языковая версия (OLGA_LANG=en): голос — дубляж golos/olga_<lang>.mp3 на той же мастер-шкале, русский оригинал
    # тем же куском снизу на OLGA_UNDER_DB (его слово 29.11/16.12: «приглушённый, еле-еле слышный»)
    lang = os.environ.get("OLGA_LANG", "ru").lower()
    tracks = [(voice, 0.0)]
    if lang != "ru":
        dub = os.path.join(HERE, "golos", "olga_%s.mp3" % lang)
        if not os.path.exists(dub):
            sys.exit("нет дубляжа %s — сначала прогон с dub=%s (dubbing.py) и коммит golos/olga_%s.mp3" % (dub, lang, lang))
        tracks = [(dub, 0.0), (voice, float(os.environ.get("OLGA_UNDER_DB", "-28")))]
    pieces = getattr(scenes, "VOICE_PIECES", [(0.0, 0.0, C.master_dur())])
    ducks = getattr(scenes, "VOICE_DUCKS_OUT", [])
    evs = [(t - t_start, snd, db) for (t, snd, db) in getattr(scenes, "EVENTS_OUT", scenes.EVENTS) if t_start <= t < t_end]
    clips_a = [(o - t_start, nm, ss, d, db) for (o, nm, ss, d, db) in getattr(scenes, "CLIP_AUDIO", []) if t_start <= o < t_end]
    # первый вход — тишина ровно на длину отрезка: amix duration=first держит общую длину по нему
    # (иначе длина мерилась бы по первому куску голоса, и ролик обрезался бы на первой паузе речи)
    inputs = ["-f", "lavfi", "-t", "%.3f" % (t_end - t_start), "-i", "anullsrc=r=48000:cl=stereo"]
    flt, names = [], ["[0:a]"]
    k = 1
    for (src, gain_db), (o, m, d) in [(tr, pc) for tr in tracks for pc in pieces]:
        o1, o2 = max(o, t_start), min(o + d, t_end)
        if o2 - o1 <= 0.01:
            continue
        m1 = m + (o1 - o)
        inputs += ["-ss", "%.3f" % m1, "-t", "%.3f" % (o2 - o1), "-i", src]
        f = "[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%.1fdB" % (k, gain_db)
        for (da, db_) in ducks:                      # приглушение в координатах этого куска
            a1, a2 = max(da, o1) - o1, min(db_, o2) - o1
            if a2 > a1:
                f += ",volume=enable='between(t\\,%.3f\\,%.3f)':volume=0.03" % (a1, a2)
        f += ",adelay=%d|%d[v%d]" % (int((o1 - t_start) * 1000), int((o1 - t_start) * 1000), k)
        flt.append(f)
        names.append("[v%d]" % k)
        k += 1
    for (tt, snd, db) in evs:
        p = os.path.join(HERE, "zvuk", "sfx", snd + ".wav")
        if not os.path.exists(p):
            continue
        inputs += ["-i", p]
        flt.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%.1fdB,adelay=%d|%d[e%d]" % (k, db + sfx_gain_db(snd), int(tt * 1000), int(tt * 1000), k))
        names.append("[e%d]" % k)
        k += 1
    for (tt, nm, ss, d, db) in clips_a:
        p = nm if os.path.isabs(nm) else (os.path.join(HERE, nm) if os.path.exists(os.path.join(HERE, nm)) else C.apath(nm))
        if not os.path.exists(p):
            continue
        inputs += ["-ss", "%.3f" % ss, "-t", "%.3f" % d, "-i", p]
        flt.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.5,afade=t=out:st=%.2f:d=0.8,volume=%.1fdB,adelay=%d|%d[c%d]" % (k, d - 0.8, db, int(tt * 1000), int(tt * 1000), k))
        names.append("[c%d]" % k)
        k += 1
    flt.append("%samix=inputs=%d:normalize=0:duration=first[mix]" % ("".join(names), len(names)))
    flt.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:attack=5:release=60[aout]")
    audio = os.path.join(tmp, "audio.m4a")
    subprocess.run([C.ffmpeg(), "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[aout]",
                    "-c:a", "aac", "-b:a", "192k", audio], check=True)
    subprocess.run([C.ffmpeg(), "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out], check=True)
    print("готово:", out, "%.1f с, %d кусков голоса, %d событий звука, %d звуков вставок" % (t_end - t_start, len(pieces), len(evs), len(clips_a)))


if __name__ == "__main__":
    main()
