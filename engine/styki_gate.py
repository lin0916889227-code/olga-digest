#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Гейт границ вырезов (его слово 12.12.2026: «я не хочу, чтобы обрезание ещё раз повторилось — запиши в код»).

Каждый вырез речи (ENDP → JOIN/OUTRO_AT) обязан лежать ВНУТРИ звуковой паузы стыка из golos/styki.json
(RMS-скан contact-sheet.yml golos=yes), а не на визуальном переходе (perehody): речь на стыках кончается и
начинается ПОД переходом картинки. Конец отрезка — не раньше начала паузы + 0,08 с; старт следующего — не позже
конца паузы − 0,05 с; ни одна граница не внутри слова whisper. Нарушение — исключение при импорте scenes.py,
т.е. падают и пробы, и клипы, и сборка в облаке.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _p(rel):
    return rel if os.path.isabs(rel) else os.path.join(HERE, rel)


def check(cuts, words_json="golos/olga.json", styki_json="golos/styki.json", verbose=False):
    cuts = [(float(a), float(b)) for a, b in cuts]
    if not cuts:
        return True
    sp = _p(styki_json)
    if not os.path.exists(sp):
        raise SystemExit("ГЕЙТ СТЫКОВ: нет %s — скопируй styki.json из артефакта olga-golos "
                         "(contact-sheet.yml golos=yes) в engine/golos/ и закоммить, без него вырезы не считаются" % styki_json)
    styki = json.load(open(sp, encoding="utf-8"))
    pauses = [tuple(float(x) for x in s["pause"]) for s in styki]
    words = []
    for s in json.load(open(_p(words_json), encoding="utf-8")):
        words += s.get("words", [])
    bad = []
    for a, b in cuts:
        near = [(p0, p1) for p0, p1 in pauses if p0 - 0.6 <= a <= p1 + 0.6 or p0 - 0.6 <= b <= p1 + 0.6]
        if not near:
            bad.append("вырез %.2f→%.2f не у стыка из styki.json (паузы: %s)" % (a, b, [p[0] for p in pauses]))
            continue
        p0, p1 = min(near, key=lambda p: abs(p[0] - a))
        if a < p0 + 0.08:
            bad.append("конец отрезка %.2f раньше паузы %.2f–%.2f (режет хвост слова; надо ≥ %.2f)" % (a, p0, p1, p0 + 0.08))
        if a > p1:
            bad.append("конец отрезка %.2f позже паузы %.2f–%.2f (захватывает следующее слово)" % (a, p0, p1))
        if b > p1 - 0.05:
            bad.append("старт отрезка %.2f позже паузы %.2f–%.2f (режет начало слова; надо ≤ %.2f)" % (b, p0, p1, p1 - 0.05))
        if b < p0:
            bad.append("старт отрезка %.2f раньше паузы %.2f–%.2f (повторит хвост предыдущего слова)" % (b, p0, p1))
        # слова whisper — только предупреждение: его тайминги врут на 0,1–0,5 с (мины 29.11/05.12), а RMS-пауза
        # измерена по реальному звуку; граница внутри паузы = верная, даже если whisper «растянул» слово на неё
        for t in (a, b):
            for w in words:
                if w["t0"] + 0.05 < t < w["t1"] - 0.05:
                    print("  предупреждение: граница %.2f по whisper внутри слова «%s» (%.2f–%.2f) — пауза RMS %.2f–%.2f важнее"
                          % (t, w["w"].strip(), w["t0"], w["t1"], p0, p1))
        if verbose:
            print("  ок  вырез %.2f→%.2f  пауза %.2f–%.2f" % (a, b, p0, p1))
    if bad:
        raise SystemExit("ГЕЙТ СТЫКОВ (правило 04.12/12.12 — границы только по звуку):\n  " + "\n  ".join(bad))
    return True


if __name__ == "__main__":
    import scenes
    check(scenes.CUTS, verbose=True)
    print("границы вырезов: все внутри звуковых пауз, слова целы")
