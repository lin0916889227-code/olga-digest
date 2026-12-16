#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДУБЛЯЖ ВЫПУСКА ЕЁ КЛОНОМ НА ДРУГОМ ЯЗЫКЕ — НА РАННЕРЕ (ключ сервиса из секрета репозитория, не с его ПК).

Сервис VoiceGen, модуль Dubbing (тест 29.11.2026, SKILL olga-digest «АНГЛИЙСКАЯ ВЕРСИЯ»):
  POST /api/v1/client/dubbing {source_language: ru, text, voice_id (клон «ОЛЬКА NEWS»), voice_source: clone,
       target_languages: [{language, voice_id, voice_source: clone}], timestamps_granularity: phrase, speed?}
  GET  /api/v1/client/dubbing/{job_id} → status done, tracks[].language/audio_url/srt_url

Почему по сегментам, а не одним куском: сервис держит длительность ПЕРЕВОДА равной длительности СВОЕЙ русской
начитки, а не её живой записи. Чтобы шкала выпуска (стыки, отбивки, планы клипов) не поползла, каждая фраза
расшифровки (`golos/olga.json` + выверенный `olga_text.txt`, строка = сегмент) дублируется отдельной задачей и
ставится РОВНО на своё мастер-время t0. Если английская фраза длиннее своего слота (до начала следующей) — ускоряется
atempo (до ×1,35), дальше — подрезается с затуханием. Отчёт по каждой фразе — dub_report.txt.

    python3 dubbing.py en <папка результата> [--limit N] [--speed 1.1]
→ <папка>/olga_en.mp3 (на всю длину мастера), olga_en.srt-пофразно не нужен: слова для субтитров даёт whisper по дорожке.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("VOICEGEN_API_URL", "https://api.qw1voicegencore.pro")
KEY = os.environ.get("VOICEGEN_API_KEY", "")
TEMPLATE = os.environ.get("VOICEGEN_TEMPLATE", "ОЛЬКА NEWS")
MAX_TEMPO = 1.35


def _req(method, path, body=None, raw=False, timeout=180):
    url = path if path.startswith("http") else URL.rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("X-API-Key", KEY)
    if data:
        req.add_header("Content-Type", "application/json")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                blob = r.read()
            return blob if raw else json.loads(blob.decode("utf-8"))
        except urllib.error.HTTPError as e:
            txt = e.read()[:400].decode("utf-8", "replace")
            if e.code == 409:
                raise SystemExit("сервис ответил 409 на %s %s: %s" % (method, path, txt))
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise SystemExit("сервис ответил %s на %s %s: %s" % (e.code, method, path, txt))
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise SystemExit("нет связи с сервисом: %s" % e)


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def duration(path):
    out = subprocess.run([ffmpeg(), "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    return (int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) if m else 0.0


def voice_id_of(template_name):
    if os.environ.get("VOICEGEN_VOICE_ID"):
        return os.environ["VOICEGEN_VOICE_ID"]
    tpls = _req("GET", "/api/v1/client/templates")
    if isinstance(tpls, dict):
        tpls = tpls.get("templates") or tpls.get("items") or []
    for t in tpls:
        if t.get("name") == template_name:
            for k in ("voice_id", "custom_voice_id", "voiceId"):
                if t.get(k):
                    return t[k]
            v = t.get("voice") or {}
            if isinstance(v, dict) and (v.get("id") or v.get("voice_id")):
                return v.get("id") or v.get("voice_id")
            sys.exit("в шаблоне «%s» не нашёл voice_id; ключи шаблона: %s — задай VOICEGEN_VOICE_ID" % (template_name, sorted(t.keys())))
    sys.exit("шаблона «%s» нет в сервисе; есть: %s" % (template_name, ", ".join(sorted(t.get("name", "?") for t in tpls))))


def dub_one(i, text, lang, vid, speed, outdir):
    body = {"client_request_id": "olga-%s-%03d-%d" % (lang, i, int(time.time())),
            "source_language": "ru", "text": text, "voice_id": vid, "voice_source": "clone",
            "target_languages": [{"language": lang, "voice_id": vid, "voice_source": "clone"}],
            "timestamps_granularity": "phrase"}
    if speed and abs(speed - 1.0) > 1e-6:
        body["speed"] = speed
    # лимит сервиса: не больше ТРЁХ активных задач дубляжа на ключ (409 job_limit, 16.12.2026) — ждём и повторяем
    for attempt in range(400):
        try:
            ans = _req("POST", "/api/v1/client/dubbing", body)
            break
        except SystemExit as e:
            if "job_limit" in str(e) or " 409 " in str(e):
                time.sleep(6)
                continue
            raise
    else:
        raise SystemExit("сегмент %d: сервис 40 минут держит лимит задач" % i)
    job = ans.get("job_id") or ans.get("id") or (ans.get("job") or {}).get("id") or (ans.get("job") or {}).get("job_id")
    if not job:
        raise SystemExit("сервис не вернул номер задачи дубляжа: %s" % str(ans)[:300])
    deadline = time.time() + 1800
    st = {}
    while time.time() < deadline:
        st = _req("GET", "/api/v1/client/dubbing/%s" % job)
        status = (st.get("status") or (st.get("job") or {}).get("status") or "").lower()
        if status in ("done", "completed", "finished", "success"):
            break
        if status in ("failed", "error", "cancelled", "canceled"):
            raise SystemExit("дубляж сегмента %d не удался: %s" % (i, st.get("error_message") or status))
        time.sleep(4)
    else:
        raise SystemExit("сегмент %d: сервис не отдал результат за 30 мин" % i)
    tracks = st.get("tracks") or (st.get("result") or {}).get("tracks") or (st.get("job") or {}).get("tracks") or []
    tr = next((t for t in tracks if (t.get("language") or "").lower().startswith(lang)), None)
    if not tr or not tr.get("audio_url"):
        raise SystemExit("сегмент %d: в ответе нет дорожки %s: %s" % (i, lang, str(st)[:400]))
    audio = _req("GET", tr["audio_url"], raw=True)
    p = os.path.join(outdir, "seg_%03d.mp3" % i)
    open(p, "wb").write(audio)
    txt = ""
    if tr.get("srt_url"):
        try:
            srt = _req("GET", tr["srt_url"], raw=True).decode("utf-8", "replace")
            txt = " ".join(l.strip() for l in srt.splitlines() if l.strip() and not l.strip().isdigit() and "-->" not in l)
        except SystemExit:
            txt = ""
    elif tr.get("text"):
        txt = tr["text"]
    return i, p, txt, float(tr.get("duration_seconds") or 0.0)


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    lang, outdir = args[0].lower(), args[1]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else 0
    speed = float(args[args.index("--speed") + 1]) if "--speed" in args else float(os.environ.get("DUB_SPEED") or 1.0)
    if not KEY:
        sys.exit("нет VOICEGEN_API_KEY в окружении (секрет репозитория)")
    os.makedirs(outdir, exist_ok=True)
    segs = json.load(open(os.path.join(HERE, "golos", "olga.json"), encoding="utf-8"))
    lines = [l for l in open(os.path.join(HERE, "golos", "olga_text.txt"), encoding="utf-8").read().split("\n") if l.strip()]
    if len(lines) != len(segs):
        print("предупреждение: строк текста %d, сегментов %d — берём текст сегментов whisper там, где строки нет" % (len(lines), len(segs)))
    items = []
    for i, s in enumerate(segs):
        text = (lines[i] if i < len(lines) else s["text"]).strip()
        if text:
            items.append((i, s["t0"], text))
    if limit:
        items = items[:limit]
    master_dur = max(s["t1"] for s in segs) + 1.0
    try:
        from core import master_dur as _md
        master_dur = max(master_dur, float(_md()))
    except Exception:
        pass
    vid = voice_id_of(TEMPLATE)
    print("язык %s, сегментов %d, голос %s, темп %.2f" % (lang, len(items), vid, speed))
    results = {}
    with ThreadPoolExecutor(max_workers=3) as ex:   # лимит сервиса — три активные задачи на ключ
        futs = [ex.submit(dub_one, i, text, lang, vid, speed, outdir) for (i, t0, text) in items]
        for f in futs:
            i, p, txt, d = f.result()
            results[i] = (p, txt, d)
            print("  сегмент %3d готов (%.1f с)" % (i, d or duration(p)))
    # сборка на мастер-шкалу: каждая фраза на своё t0, длиннее слота — atempo до ×1.35, дальше подрез
    inputs = ["-f", "lavfi", "-t", "%.3f" % master_dur, "-i", "anullsrc=r=48000:cl=stereo"]
    flt, names, report = [], ["[0:a]"], []
    k = 1
    for n, (i, t0, text) in enumerate(items):
        p, txt, d_api = results[i]
        d = duration(p)
        t_next = items[n + 1][1] if n + 1 < len(items) else master_dur
        slot = max(0.4, t_next - t0 - 0.08)
        f = d / slot if slot > 0 else 1.0
        tempo = min(MAX_TEMPO, max(1.0, f))
        chain = "aresample=48000,aformat=channel_layouts=stereo"
        tt = tempo
        while tt > 1.0001:
            step = min(tt, 2.0)
            chain += ",atempo=%.4f" % step
            tt /= step
        after = d / tempo
        if after > slot + 0.05:
            chain += ",atrim=0:%.3f,afade=t=out:st=%.3f:d=0.12" % (slot, max(0.0, slot - 0.12))
        chain += ",adelay=%d|%d" % (int(t0 * 1000), int(t0 * 1000))
        inputs += ["-i", p]
        flt.append("[%d:a]%s[d%d]" % (k, chain, k))
        names.append("[d%d]" % k)
        k += 1
        report.append("%3d  t0=%7.2f  слот %5.2f  дубль %5.2f  ×%.2f %s | %s" % (i, t0, slot, d, tempo, "ПОДРЕЗ" if after > slot + 0.05 else "", (txt or "")[:70]))
    flt.append("%samix=inputs=%d:normalize=0:duration=first[a]" % ("".join(names), len(names)))
    out = os.path.join(outdir, "olga_%s.mp3" % lang)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[a]",
                    "-c:a", "libmp3lame", "-q:a", "2", out], check=True)
    open(os.path.join(outdir, "dub_report.txt"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    texts = [results[i][1] for (i, _, _) in items]
    open(os.path.join(outdir, "dub_texts_%s.txt" % lang), "w", encoding="utf-8").write("\n".join(texts) + "\n")
    n_tempo = sum(1 for r in report if "×1.00" not in r)
    n_cut = sum(1 for r in report if "ПОДРЕЗ" in r)
    print("готово: %s (%.1f с); ускорено фраз: %d из %d, подрезано: %d" % (out, duration(out), n_tempo, len(items), n_cut))
    return 0


if __name__ == "__main__":
    sys.exit(main())
