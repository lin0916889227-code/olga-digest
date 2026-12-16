#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""СКИНЫ ЯЗЫКОВЫХ ВЕРСИЙ (его слово 16.12.2026: «не один к одному — поменять фон, другим цветом, шрифт другой,
другого цвета плашки; основа та же, но он английский»).

Скин — палитра core, заливка панелей, шрифт заголовков (файл из engine/fonts), знак и служебные слова оболочки.
Применяется `yazyk.install()` ПОСЛЕ палитры дня, то есть перекрывает и обычный ночной синий, и тематический скин
(как «ночной лес + янтарь» 16-12). Новый язык — новая запись здесь + словарь lang/common-<lang>.json.

  ru — движок как есть (ночной синий, красный акцент, Oswald)
  en — «сталь и коралл»: графитово-синий фон, коралловый акцент, небесно-голубые данные, Arimo (гротеск вместо узкого Oswald)
  es — «терракота»: тёплый тёмно-коричневый фон, терракотовый акцент, песочные данные, PT Serif (антиква)
"""
import os

import core as C
import studio as S

SKINS = {
    "en": dict(
        BG=(12, 14, 20), BG2=(24, 28, 40), PANEL=(22, 26, 38), LINE=(62, 70, 96),
        RED=(236, 92, 76), RED2=(176, 58, 46), BLUE=(118, 180, 240), BLUE2=(60, 110, 180),
        SPOT=(0.9, 0.95, 1.15), PANEL_FILL=(14, 18, 30, 225),
        HEAD_TTF={"head": "Arimo-Bold.ttf", "head_m": "Arimo-Bold.ttf", "head_r": "Arimo-Regular.ttf", "head_l": "Arimo-Regular.ttf"},
        BUG_LABEL="OLGA DIGEST", BUG_SUB="NEWS DIGEST", TODAY="TODAY", VIDEO="VIDEO", CAP_MAX=46,
    ),
    "es": dict(
        BG=(24, 14, 10), BG2=(42, 26, 18), PANEL=(38, 24, 18), LINE=(100, 68, 50),
        RED=(214, 110, 52), RED2=(160, 74, 30), BLUE=(236, 200, 120), BLUE2=(180, 140, 70),
        SPOT=(1.2, 1.0, 0.7), PANEL_FILL=(30, 18, 12, 225),
        HEAD_TTF={"head": "PTSerif-Bold.ttf", "head_m": "PTSerif-Bold.ttf", "head_r": "PTSerif-Regular.ttf", "head_l": "PTSerif-Regular.ttf"},
        BUG_LABEL="OLGA DIGEST", BUG_SUB="RESUMEN DE NOTICIAS", TODAY="HOY", VIDEO="VÍDEO", CAP_MAX=44,
    ),
}


def apply(lang):
    skin = SKINS.get(lang)
    if not skin:
        return {}
    for key in ("BG", "BG2", "PANEL", "LINE", "RED", "RED2", "BLUE", "BLUE2", "SPOT"):
        if key in skin:
            setattr(C, key, skin[key])
    if "PANEL_FILL" in skin:
        S.PANEL_FILL = skin["PANEL_FILL"]
    if "HEAD_TTF" in skin:
        ttf = skin["HEAD_TTF"]
        ok = {k: v for k, v in ttf.items() if os.path.exists(os.path.join(C.FONTS, v))} if isinstance(ttf, dict) else ttf
        if ok:
            C.HEAD_TTF = ok
            C._fc.clear()
    C._bg_cache.clear() if hasattr(C, "_bg_cache") else None
    return skin
