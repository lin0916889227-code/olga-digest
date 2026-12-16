#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ГЕЙТ КУЛЬМИНАЦИИ — смысловые куски клипов не вырезаются.

Его слово 16.12.2026 (отсмотр 16-12 v1): «в сюжете, где корова, где зубры и где тигр, ты обрезал смысловые куски…
самые сочные моменты оказались вырезанными… надо понять, почему, и чтобы дальше ты так не обрезал» и после v2:
«надо сделать так, чтобы такого сто процентов не повторялось… нужно их понимать и ловить эту логику… записать в скиллы,
в код, в память, во всё».

Причина v1: клипы раскладывались С НАЧАЛА под окно сюжета по мелкому контактному листу; кульминация клипа не искалась
и не привязывалась к её фразе. Правило: КЛИП ЧИТАЕТСЯ С КОНЦА — сначала по посекундному листу найти кульминацию, положить
её на её фразу, потом заполнять начало.

Что проверяет `check(clip_map, plan, scenes_src, skip=())` при импорте scenes.py (падает, как styki_gate):
  1. У КАЖДОГО видеофайла, упомянутого в scenes.py (строки '….mp4'/'….mov'/'.webm'), есть карта смысла в CLIP_MAP —
     список (от, до, что это, роль), роль ∈ {завязка, развитие, кульминация, развязка, мусор}. Нет карты = клип не разобран
     по секундам = нельзя раскладывать.
  2. У каждого клипа, который играет в планах, есть хотя бы один отрезок «кульминация» (клип без кульминации — либо не нужен,
     либо не прочитан).
  3. Каждая кульминация клипа играет в планах СВОЕГО сюжета не меньше чем на 60 % длины (подсцены одного сюжета — ключи
     4, 4.3, 4.5 — считаются вместе).
  4. Клип, у которого есть карта с кульминацией, но который не стоит ни в одном плане, — предупреждение (материал есть,
     а не использован: это и была беда тигра).
Планы: PLAN[сюжет] = [(имя, src, speed, dur)] — отрезки подряд в окне сюжета; именно по ним считается покрытие.
"""
import re

ROLES = {"завязка", "развитие", "кульминация", "развязка", "мусор"}
MIN_COVER = 0.6


def _names_in_source(src_text, skip):
    names = set(re.findall(r"['\"]([^'\"\s]+\.(?:mp4|mov|webm|m4v))['\"]", src_text))
    return {n for n in names if n not in skip}


def coverage(plan, nm, a, b):
    cov = 0.0
    for name, src, sp, d in plan:
        if name != nm:
            continue
        s0, s1 = src, src + d * sp
        cov += max(0.0, min(b, s1) - max(a, s0))
    return cov


def check(clip_map, plan, scenes_path, skip=("olga.mov",)):
    errors, warns = [], []
    try:
        src_text = open(scenes_path, encoding="utf-8").read()
    except OSError:
        src_text = ""
    mentioned = _names_in_source(src_text, skip)
    # 1. карта смысла есть у каждого упомянутого клипа, роли валидны
    for nm in sorted(mentioned):
        if nm not in clip_map:
            errors.append("нет карты смысла (CLIP_MAP) у клипа %s — разбери его по секундам, пока не раскладывал" % nm)
            continue
        for a, b, what, role in clip_map[nm]:
            if role not in ROLES:
                errors.append("%s %g–%g: роль «%s» не из {%s}" % (nm, a, b, role, ", ".join(sorted(ROLES))))
    # планы по сюжетам
    by_story = {}
    for key, items in plan.items():
        by_story.setdefault(int(key), []).extend(items)
    used = {name for items in by_story.values() for (name, _, _, _) in items}
    # 2–3. у играющего клипа есть кульминация, и она играет
    for n, items in sorted(by_story.items()):
        for nm in sorted({p[0] for p in items}):
            segs = clip_map.get(nm, [])
            kul = [s for s in segs if s[3] == "кульминация"]
            if segs and not kul:
                errors.append("сюжет %d: у клипа %s в карте нет ни одной «кульминации» — либо прочитай клип заново, либо он не нужен" % (n, nm))
            for a, b, what, role in kul:
                cov = coverage(items, nm, a, b)
                if cov < MIN_COVER * (b - a):
                    errors.append("сюжет %d: вырезан смысловой кусок — %s %g–%g «%s» играет %.1f с из %g" % (n, nm, a, b, what, cov, b - a))
    # 4. есть карта с кульминацией, но клип нигде не играет
    for nm, segs in clip_map.items():
        if nm in used:
            continue
        if any(s[3] == "кульминация" for s in segs) and nm in mentioned:
            warns.append("клип %s с кульминацией упомянут в раскадровке, но ни в одном PLAN не играет — проверь, не потерян ли" % nm)
    for w in warns:
        print("  предупреждение (кульминация):", w)
    if errors:
        raise SystemExit("ГЕЙТ КУЛЬМИНАЦИИ (его слово 16.12.2026 — «чтобы смысловые куски не вырезались»):\n  " + "\n  ".join(errors))
    return True


def table(clip_map, plan, content_at=None):
    """таблица планов: сюжет → отрезки клипов с мастер-временем (для глаз координатора и Fable)"""
    rows = []
    for key in sorted(plan, key=float):
        n = int(key)
        t = content_at.get(key, content_at.get(n, 0.0)) if content_at else 0.0
        for name, src, sp, d in plan[key]:
            role = ""
            for a, b, what, r in clip_map.get(name, []):
                if a <= src < b:
                    role = "%s: %s" % (r, what)
                    break
            rows.append("  сюжет %-4s %7.2f–%7.2f  %-44s %6.1f→%6.1f ×%.2f  %s" % (key, t, t + d, name[:44], src, src + d * sp, sp, role))
            t += d
    return "\n".join(rows)
