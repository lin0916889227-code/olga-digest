#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЯЗЫКОВЫЕ ВЕРСИИ ВЫПУСКА (его слово 16.12.2026): тот же монтаж и шкала, но дубляж её клоном на другом языке,
русский оригинал еле слышно снизу, ВСЕ надписи/субтитры/карты на языке версии и ДРУГОЙ «костюм» (палитра, шрифт,
знак) — «видеоряд вроде бы тот же, основа та же, но он английский».

Механика без правок раскадровки: `OLGA_LANG=en` → `yazyk.install(DAY)` при импорте scenes.py
  1. словарь строк: `lang/common-<lang>.json` (общие слова движка) + `lang/<день>-<lang>.json` (строки выпуска);
     ключ — русская строка как она написана в scenes.py, значение — перевод;
  2. все текстовые аргументы функций оболочки (панели, чипы, нижние трети, отбивки, карты, бегущая строка, заставка,
     подписи окон, кикеры…) переводятся на лету через обёртки над studio — раскадровка не знает о языке;
  3. скин языка (`skins.py`): палитра, шрифт заголовков, знак;
  4. субтитры читаются из `golos/olga_<lang>.json` + `golos/olga_<lang>_text.txt` (дубляж, расшифрованный в облаке);
  5. чего нет в словаре — остаётся по-русски и пишется в `lang/missing-<lang>.txt` (гейт `check` это ловит).

Команды:
    python3 yazyk.py extract <день> <lang>   — собрать все русские строки раскадровки в lang/<день>-<lang>.json (перевод дописать)
    python3 yazyk.py check <день> <lang>     — непереведённые строки и подозрительно длинные переводы (плашки)
"""
import functools
import json
import os
import re
import sys

import core as C
import studio as S

HERE = C.HERE
LANG = os.environ.get("OLGA_LANG", "ru").lower()
LANG_DIR = os.path.join(HERE, "lang")
_DICT = {}
_MISSING = set()
_DAY = None
_CYR = re.compile("[А-Яа-яЁё]")


def _dict_paths(day, lang):
    return [os.path.join(LANG_DIR, "common-%s.json" % lang), os.path.join(LANG_DIR, "%s-%s.json" % (day, lang))]


def _load(day, lang=None):
    global _DICT, _DAY
    lang = lang or LANG
    _DAY = day
    _DICT = {}
    for p in _dict_paths(day, lang):
        if os.path.exists(p):
            d = json.load(open(p, encoding="utf-8"))
            _DICT.update({k: v for k, v in d.items() if isinstance(v, str) and v.strip()})
    return _DICT


def tr(s):
    """перевод строки по словарю; составные «A · B» — по частям; непереведённое остаётся и пишется в missing"""
    if LANG == "ru" or not isinstance(s, str) or not s:
        return s
    if s in _DICT:
        return _DICT[s]
    if " · " in s:
        parts = s.split(" · ")
        if any(p in _DICT for p in parts):
            return " · ".join(_DICT.get(p, p) for p in parts)
    if _CYR.search(s) and s not in _MISSING:
        _MISSING.add(s)
        os.makedirs(LANG_DIR, exist_ok=True)
        with open(os.path.join(LANG_DIR, "missing-%s.txt" % LANG), "a", encoding="utf-8") as f:
            f.write(s + "\n")
    return s


def _tr_any(x):
    if isinstance(x, str):
        return tr(x)
    if isinstance(x, tuple):
        return tuple(_tr_any(v) for v in x)
    if isinstance(x, list):
        return [_tr_any(v) for v in x]
    return x


def _wrap(fn, pos=(), kw=()):
    @functools.wraps(fn)
    def w(*a, **k):
        a = list(a)
        for i in pos:
            if i < len(a):
                a[i] = _tr_any(a[i])
        for n in kw:
            if n in k:
                k[n] = _tr_any(k[n])
        return fn(*a, **k)
    return w


# (имя функции studio, позиционные индексы с текстом, именованные аргументы с текстом)
_PATCH = [
    ("panel", (2,), ("title",)),
    ("chips_by_cues", (1,), ("items",)),
    ("fact_rows", (1,), ("rows",)),
    ("lower_third", (1, 2), ("title", "sub", "kicker")),
    ("story_open", (2, 3), ("title", "place")),
    ("kicker_line", (1,), ("text",)),
    ("map_panel", (7, 8, 10), ("label", "title", "zone_label")),
    ("title_card", (1, 2), ("big", "small")),
    ("framed", (6,), ("label",)),
    ("ticker", (1,), ("items",)),
    ("bug", (2,), ("label",)),
    ("num_list", (1,), ("items",)),
    ("checklist", (1,), ("items",)),
    ("quote_card", (1, 2, 3), ("who", "role", "text", "title")),
    ("timeline", (1,), ("steps",)),
    ("stamp", (1,), ("text",)),
    ("callout", (3, 4), ("text", "sub")),
    ("bars", (1,), ("rows",)),
    ("pills", (1,), ("items",)),
    ("big_number", (1,), ("unit", "label")),
    ("vertical_stage", (), ("label",)),
    ("lstage", (), ("label",)),
]


def install(day):
    """вызывать из scenes.py сразу после палитры дня: OLGA_LANG=ru — ничего не делает"""
    if LANG == "ru":
        return
    _load(day)
    import skins
    skin = skins.apply(LANG)
    for name, pos, kw in _PATCH:
        fn = getattr(S, name, None)
        if fn is not None and not getattr(fn, "_yazyk", False):
            w = _wrap(fn, pos, kw)
            w._yazyk = True
            setattr(S, name, w)
    S.GOLOS_SUFFIX = "_" + LANG
    sub = tr(S.BUG_SUB)
    S.BUG_SUB = sub if not _CYR.search(sub) else skin.get("BUG_SUB", sub)
    S.BUG_LABEL = skin.get("BUG_LABEL", S.BUG_LABEL)
    S.TXT_TODAY = skin.get("TODAY", tr("СЕГОДНЯ"))
    S.TXT_VIDEO = skin.get("VIDEO", tr("ВИДЕО"))
    S.CAP_MAX = skin.get("CAP_MAX", 44)


# ────────────────────────────────────────────────────────────── извлечение строк и проверка
_STUDIO_WORDS = ["СЕГОДНЯ", "ВИДЕО", "ОЛЬГА ДАЙДЖЕСТ", "ВЫПУСК НОВОСТЕЙ", "Сюжет", ", замедленно", "повтор, замедленно"]


def extract_strings(scenes_path):
    src = open(scenes_path, encoding="utf-8").read()
    # вырезаем докстринги и комментарии — там русский текст не для экрана
    src = re.sub(r'"""[\s\S]*?"""', "", src)
    src = re.sub(r"#[^\n]*", "", src)
    # карта смысла клипов (CLIP_MAP) — служебные описания, на экран не идут
    src = re.sub(r"CLIP_MAP\s*=\s*\{[\s\S]*?\n\}", "", src)
    src = re.sub(r"CLIP_MAP\[[^\n]*(?:\n[ \t]+\([^\n]*)*", "", src)
    src = re.split(r'\nif __name__ == "__main__":', src)[0]   # печать таблиц в консоль — не экран
    found = []
    for m in re.finditer(r"""(['"])((?:(?!\1).)*[А-Яа-яЁё](?:(?!\1).)*)\1""", src):
        s = m.group(2)
        if s not in found:
            found.append(s)
    return found


def extract(day, lang):
    p = os.path.join(LANG_DIR, "%s-%s.json" % (day, lang))
    old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    strings = extract_strings(os.path.join(HERE, "scenes.py"))
    common_p = os.path.join(LANG_DIR, "common-%s.json" % lang)
    common = json.load(open(common_p, encoding="utf-8")) if os.path.exists(common_p) else {}
    out = {}
    for s in strings:
        if s in common:
            continue
        out[s] = old.get(s, "")
    os.makedirs(LANG_DIR, exist_ok=True)
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    empty = [k for k, v in out.items() if not v]
    print("%s: %d строк, без перевода %d → %s" % (day, len(out), len(empty), p))
    for k in empty:
        print("   ", k)
    return out


def check(day, lang):
    _load(day, lang)
    strings = extract_strings(os.path.join(HERE, "scenes.py")) + _STUDIO_WORDS
    missing = [s for s in strings if s not in _DICT and not any(part in _DICT for part in s.split(" · "))]
    long_ = []
    for s in strings:
        t = _DICT.get(s)
        if t and len(s) <= 48 and len(t) > 1.4 * len(s) + 4:
            long_.append("%s → %s (%d/%d)" % (s, t, len(t), len(s)))
    bad = False
    if missing:
        bad = True
        print("НЕ ПЕРЕВЕДЕНО (%d):" % len(missing))
        for s in missing:
            print("   ", s)
    if long_:
        print("ДЛИННЕЕ ОРИГИНАЛА >40 %% — проверить на пробе, влезает ли в плашку (%d):" % len(long_))
        for s in long_:
            print("   ", s)
    if not bad:
        print("словарь %s/%s полный: %d строк" % (day, lang, len(_DICT)))
    return not bad


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("extract", "check"):
        sys.exit(__doc__)
    cmd, day, lang = sys.argv[1], sys.argv[2], sys.argv[3].lower()
    if cmd == "extract":
        extract(day, lang)
    else:
        sys.exit(0 if check(day, lang) else 1)
