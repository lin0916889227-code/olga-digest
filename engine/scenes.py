#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 12-12: 6 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Евросоюз согласовал цифровой евро (Парламент + Совет, 6 лет разработки); глава ЕЦБ Кристин Лагард —
  цифровой евро дополнит, не заменит наличные — copy_BD09D62D-...mp4 (37 с, вертикальный портрет её цитаты)
2 Япония к 2030 году внедрит 350 тысяч роботов с ИИ (нехватка рабочих рук) — 52168653-...mp4 (75 с,
  японский репортаж «Physical AI», робот бежит марафон 1500 м, встаёт после падения)
3 США (Техас), Amazon — роботы-курьеры учатся подниматься по лестницам — copy_6A356621-...mp4 (21 с,
  репортаж KTLA 5)
4 США — спутник NASA обнаружил из космоса загрязнение (870 кг оксидов азота в час) от газовых турбин
  дата-центра Илона Маска «Колоссус-2» — ВИДЕО НЕ ПО ТЕМЕ (вставка copy_7CC72E51 — это чужой сюжет про
  тепловизионную съёмку домов в снегу, не про спутник/дата-центр) → предметная графика кодом (`satellite_panel`,
  как `telescope_panel`/`moon_panel` 08.12 для NASA-тем без подходящего видео)
5 NASA завершила 25-летнюю миссию аппарата «Марс Одиссей» (запущен в 2001) — copy_77DC52A4-...mp4 (115 с,
  англоязычный поясняющий ролик «THE LONGEST MISSION ENDS», кадры Марса/аппарата)
6 Испания, Кантабрия — ресторан ограбили трижды за две недели, владельцы ответили шуточными стихами —
  copy_1864D319-...mp4 (30 с, запись экрана испанского новостного приложения, низкое качество)

Порядок — как в записи (его правило: порядок новостей не менять без команды).
Седьмой файл дня (фото лотереи Cash 5, Северная Каролина) в выпуск НЕ идёт — в речи ведущей
об этом вообще ничего нет (его прямое слово 12.12: «то, чего нет в озвучке у диктора — не надо
брать вообще»).

ОБ ИСХОДНИКАХ: все вставки — экспорт CapCut (384×848, у всех в хвосте лого CapCut), кроп — числом
из облака (contact-sheet.yml bands, прогон 49015146334): «МЕДИАНА картинки по кадрам» даёт долю
высоты контейнера, занятую реальной картинкой (у японского/марсианского роликов и у Spain — узкая
средняя полоса ~26% высоты, типичный для вертикального реэкспорта ТВ-ролика в рамке; у Amazon/Lagarde —
почти вся высота). Английские/испанские/японские надписи внутри этой полосы (чужие титры, чайрон) —
смотреть на пробах Fable, точечно резать дальше при необходимости.
Запись ведущей (copy_FD8B1ADB-...mp4, 848×464, 7:26) — ошибочно принята в начале дня за вставку
(файл без префикса `copy_`, 52168653-...mp4, оказался японским сюжетом про робота-марафонца) —
гейт на будущее: определять ведущую не по имени файла, а по содержанию (контактный лист/длительность).

СТЫКИ ДУБЛЕЙ — numpy-скан contact-sheet.yml golos (прогон 49015146334): 6 стыков, ровно по одному
перед каждым сюжетом 2–6 и перед прощанием — границы ПО ЗВУКУ (самая длинная RMS-пауза < −50 дБ
внутри окна стыка). Перед сюжетом 1 (сразу после интро) стыка нет — живая речь без остановки записи.
Два слабых срабатывания у самого хвоста (439.03–439.60, 439.53–440.00, макс. разница 7 и 10) —
жест рукой, не берём (см. правило 05-12/08-12/11-12: слабые — глянуть глазами, не резать).
"""
from PIL import Image, ImageDraw
import math
import random

import core as C
import studio as S
from core import W, H, seg, smoother

_TICKER = {
    1: "Евросоюз согласовал цифровой евро — Лагард обещает не отменять наличные",
    2: "Япония к 2030 году внедрит 350 тысяч роботов с искусственным интеллектом",
    3: "Роботы-курьеры Amazon в Техасе научились подниматься по лестницам",
    4: "Спутник NASA заметил из космоса загрязнение от дата-центра Илона Маска «Колоссус-2»",
    5: "NASA простилась с аппаратом «Марс Одиссей» после 25 лет работы",
    6: "В Испании трижды ограбленный ресторан ответил грабителям шуточными стихами",
}
ORDER = [1, 2, 3, 4, 5, 6]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


END = 444.0  # «До скорого.» кончается 443.70 — хвост записи (CapCut?) смотреть на пробах Fable

# ── стыки дублей — границы ПО ЗВУКУ (olga-golos/styki.json, прогон 49015146334)
HOLD = [(180.53, 182.30), (224.83, 226.50), (256.83, 258.60), (326.53, 328.30), (379.03, 380.70), (429.73, 431.50)]
# (439.03,439.60) и (439.53,440.00) — слабые срабатывания у хвоста, не берём

# v2 (его отсмотр v1: «обрезается последняя буква… и начало тоже»): границы ТОЛЬКО по RMS-паузе из styki.json
# (ENDP = начало паузы + 0,12; START = конец паузы − 0,08), а не по началу визуального перехода (perehody) — правило 04.12
JOIN = {1: 16.06, 2: 181.41, 3: 225.20, 4: 258.09, 5: 327.08, 6: 380.47}
ENDP = {2: 181.13, 3: 224.99, 4: 257.37, 5: 326.80, 6: 380.01, 7: 430.40}
OUTRO_AT = 430.83
START0 = 0.0   # речь с 0,0 — без счёта дубля в голове (первая фраза «Ну что, друзья мои…»)

SEGMENTS = [
    (START0, JOIN[1]),      # интро → сюжет 1 (без стыка, без выреза — живая речь)
    (JOIN[1], ENDP[2]),     # сюжет 1 — цифровой евро
    (JOIN[2], ENDP[3]),     # сюжет 2 — Япония, роботизация
    (JOIN[3], ENDP[4]),     # сюжет 3 — Amazon, роботы-курьеры
    (JOIN[4], ENDP[5]),     # сюжет 4 — Маск, загрязнение
    (JOIN[5], ENDP[6]),     # сюжет 5 — NASA, Марс Одиссей
    (JOIN[6], ENDP[7]),     # сюжет 6 — Испания, ограбленный ресторан
    (OUTRO_AT, END),        # прощание
]
assert all(a <= b for a, b in SEGMENTS) and all(SEGMENTS[i][1] <= SEGMENTS[i + 1][0] for i in range(len(SEGMENTS) - 1)), SEGMENTS
CUTS = [(ENDP[n], JOIN[n]) for n in (2, 3, 4, 5, 6)] + [(ENDP[7], OUTRO_AT)]
WIPE_IN = 0.55

S.OLGA_HOLD = list(HOLD)
S.CAP_BREAKS = list(CUTS)

# ГЕЙТ (его слово 12.12.2026, после обрезанных букв на стыках v1): каждый вырез обязан лежать внутри звуковой паузы
# из golos/styki.json, иначе импорт падает — и пробы, и клипы, и сборка. Границы руками из perehody — никогда.
import styki_gate
styki_gate.check(CUTS, "golos/olga.json", "golos/styki.json")


def IN(m):
    return any(a <= m < b for a, b in SEGMENTS)


def OUT(m):
    off = 0.0
    for a, b in SEGMENTS:
        if a <= m < b:
            return off + (m - a)
        off += b - a
    return off


def MASTER(o):
    off = 0.0
    for a, b in SEGMENTS:
        if o < off + (b - a) - 1e-9:
            return a + (o - off)
        off += b - a
    return END


OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
MAPBOX_T = (1150, 495, 666, 285)
CH = (84, 700, 1000, 60)
CH_W = (84, 760, 1000, 60)

SRC_W, SRC_H = 384, 848


def box_for(crop, top, x=84, max_w=1000, max_h=600):
    """окно под полосу: вписывается и по ширине, и по высоте, не растягивает больше 2,9×"""
    pw = (crop[2] - crop[0]) * SRC_W
    ph = (crop[3] - crop[1]) * SRC_H
    scale = min(max_w / pw, max_h / ph, 2.9)
    return (x, top, int(round(pw * scale)), int(round(ph * scale)))


# ── кропы (доли кадра 384×848): МЕДИАНА картинки по кадрам (contact-sheet bands, прогон 49015146334) —
# это полоса ВСЕЙ картинки включая ТВ-рамку; чужие надписи внутри полосы срезаны по пробам 49018296637:
CROP_JAPAN = (0.0, 0.421, 1.0, 0.556)     # 52168653: полоса 0.369–0.629; красный японский заголовок сверху (20 %) и субтитры снизу (28 %) срезаны
CROP_SPAIN = (0.34, 0.393, 0.69, 0.557)   # copy_1864D319: полоса 0.373–0.629 — это экран приложения; берём только плитку самого видео (девушка у разбитого окна), без шапки, лого и красного чайрона
CROP_AMAZON = (0.0, 0.145, 1.0, 0.64)     # copy_6A356621: полоса 0.008–0.729; лого KTLA 5 сверху справа (хвост «5» торчал при 0.11 — пробы №2) и серая подпись снизу срезаны
CROP_MARS = (0.0, 0.401, 1.0, 0.574)      # copy_77DC52A4: полоса 0.369–0.616; плашка «THE LONGEST MISSION ENDS» сверху и англ. титры снизу срезаны
CROP_LAGARDE = (0.0, 0.093, 1.0, 0.565)   # copy_BD09D62D: полоса 0.093–0.909; ниже 0.565 — значок ЕС и пословные англ. титры → голова и плечи
CROP_TEMPO = (0.0, 0.17, 1.0, 1.0)        # tempo_soil.mp4 (NASA SVS 5566, 3840×2160): легенда в верхних 15 % срезана
CROP_TEMPO_H = (0.0, 0.17, 1.0, 0.86)     # tempo_houston.mp4: штампы даты «02 Aug 2024 … CDT» в нижних 14 % срезаны (пробы №2)
SRC_TEMPO = (3840, 2160)

USABLE = {
    "52168653-E148-4539-A240-8D98C4635328.mp4": 73.0,
    "copy_1864D319-D817-4FEA-A57A-BD4528BEE508.mp4": 28.0,
    "copy_6A356621-0968-4333-90C3-8A4CDB977030.mp4": 19.0,
    "copy_77DC52A4-7577-47CC-9692-D5271E7470A0.mp4": 113.0,
    "copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4": 35.0,
    "tempo_soil.mp4": 24.5,
    "tempo_houston.mp4": 24.5,
}
TEMPO_SOIL = "tempo_soil.mp4"
TEMPO_HOUSTON = "tempo_houston.mp4"

JAPAN_BOX = box_for(CROP_JAPAN, top=230)
SPAIN_BOX = box_for(CROP_SPAIN, top=150)
AMAZON_BOX = box_for(CROP_AMAZON, top=150)
MARS_BOX = box_for(CROP_MARS, top=220)
LAGARDE_BOX = box_for(CROP_LAGARDE, top=150)
TEMPO_BOX = (84, 170, 1000, int(round(1000 * SRC_TEMPO[1] * (CROP_TEMPO[3] - CROP_TEMPO[1]) / SRC_TEMPO[0])))   # 1000×467
# панель справа при ведущей в ПОЛНОМ кадре — не заходит в зону лица (x ≥ 1276, САМОПРОВЕРКА п.2)
FP = (1290, 300, 546, 440)
FP_ROWS = (1306, 356, 516, 370)


def rows_by_cues(box, rows, t, cues, px=26, label_px=16):
    im = C.layer()
    d = ImageDraw.Draw(im)
    x, y, w, h = box
    fl = C.font("head_r", label_px * C.SS)
    yy = y * C.SS
    for (lab, val), tc in zip(rows, cues):
        kk = smoother(seg(t, tc, tc + 0.4))
        a = int(255 * kk)
        dx = (1 - kk) * 30 * C.SS
        if a > 0:
            d.rectangle([x * C.SS + dx, yy, x * C.SS + dx + 4 * C.SS, yy + (label_px + px + 8) * C.SS], fill=C.BLUE + (a,))
            C.tracked(d, x * C.SS + 18 * C.SS + dx, yy + label_px * C.SS, lab.upper(), fl, C.GREY + (a,), 0.2)
            vpx = C.fit_px(val, "head", px, w - 30)
            C.tracked(d, x * C.SS + 18 * C.SS + dx, yy + (label_px + vpx + 4) * C.SS, val, C.font("head", vpx * C.SS), C.WHITE + (a,), 0.01)
        yy += (label_px + px + 30) * C.SS
    return C.done(im)


def lp(tl, name, speed=1.0):
    """локальное время по кругу внутри чистой части клипа (без хвоста CapCut); loop=True движка крутит весь файл"""
    return tl % (USABLE[name] / speed)


def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                     t_ticker=OUT(t) if t_ticker is None else t_ticker)


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], y=H - S.TICKER_H - 224, kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


SHUT = 0.45


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    return S.over(img, S.story_open(t - t0 + SHUT, NUM[n], title, place or "", dur=dur + SHUT))


def lt_after(t, n):
    t0, _, _, dur = STORIES[NUM[n] - 1]
    return seg(t, t0 + dur + SHUT, t0 + dur + SHUT + 0.6)


def stinger_base(t, n, lt):
    if S.olga_hold(t) is not None:
        return chrome(C.studio_bg(t, 1.0), t)
    return olga_frame(t, lt=lt, lt_k=lt_after(t, n))


def red_wipe(img, k):
    if k <= 0:
        return img
    im = C.layer()
    d = ImageDraw.Draw(im)
    x_in = C.lerp(-W * 0.6, W * 1.3, C.out_cubic(min(1.0, k))) * C.SS
    x_out = -W * 0.6 * C.SS
    d.polygon([(x_out - 380 * C.SS, 0), (x_in, 0), (x_in - 380 * C.SS, H * C.SS), (x_out - 760 * C.SS, H * C.SS)], fill=C.RED + (255,))
    return S.over(img, C.done(im))


def wipe_k(m):
    for a, b in SEGMENTS[:-1]:
        if a <= m < b:
            w0 = min(b - WIPE_IN, next((s0 for (s0, _) in HOLD if s0 <= b <= s0 + 3.0), b))
            return seg(m, w0, b - 0.12)
    return 0.0


def entry(t, t0, d=0.35):
    return seg(t, t0, t0 + d)


def flash_in(img, t, t0):
    return S.flash(img, seg(t, t0, t0 + 0.14), 0.55)


_VC = {}


def V(name, src, size, crop=None, speed=1.0, src_end=None, cx=0.5, cy=0.5, loop=False):
    key = (name, src, size, crop, speed, src_end, cx, cy, loop)
    if key not in _VC:
        _VC[key] = C.Vid(name, src, size=size, crop=crop, speed=speed, src_end=src_end, cx=cx, cy=cy, sharpen=0.15, loop=loop)
    return _VC[key]


def vbox(t, t0, fr, label, box, left=(), right=(), chips=None, olga_box=OLGA_R, live=True):
    k = entry(t, t0)
    img = S.over(S.blur_fill(fr), S.framed(fr, box, k, r=10, label=label, live=live, slide=(0, 40)))
    img = S.over(img, *[l for l in left if l is not None], S.olga_window(t, k, box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def satellite_panel(box, tt):
    """сюжет 4 (спутник NASA обнаружил загрязнение от дата-центра Колоссус-2): видео не по теме —
    предметная графика (как telescope_panel/moon_panel 08.12): Земля, спутник по орбите, счётчик выбросов"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    cx, cy, R = x + w * 0.64, y + h * 0.52, min(h * 0.30, 150)
    d.ellipse([(cx - R) * ss, (cy - R) * ss, (cx + R) * ss, (cy + R) * ss], fill=(30, 70, 120, 255), outline=(90, 150, 210, 255), width=int(2 * ss))
    for dx, dy, rr in ((-R * 0.35, -R * 0.25, R * 0.30), (R * 0.25, R * 0.10, R * 0.22), (-R * 0.05, R * 0.4, R * 0.18)):
        d.ellipse([(cx + dx - rr) * ss, (cy + dy - rr) * ss, (cx + dx + rr) * ss, (cy + dy + rr) * ss], fill=(60, 120, 70, 230))
    ang = tt * 0.9
    orx, ory = R * 1.55, R * 1.2
    sx, sy = cx + orx * math.cos(ang), cy + ory * math.sin(ang) * 0.55
    d.ellipse([(cx - orx) * ss, (cy - ory * 0.55) * ss, (cx + orx) * ss, (cy + ory * 0.55) * ss], outline=(90, 150, 210, 110), width=int(1.6 * ss))
    d.ellipse([(sx - 6) * ss, (sy - 6) * ss, (sx + 6) * ss, (sy + 6) * ss], fill=(230, 230, 235, 255))
    d.line([(sx - 14) * ss, sy * ss, (sx + 14) * ss, sy * ss], fill=(200, 200, 210, 255), width=int(2.4 * ss))
    pulse = 0.5 + 0.5 * math.sin(tt * 1.4)
    for rr, a in ((R * 0.5, int(40 + 30 * pulse)), (R * 0.3, int(60 + 40 * pulse))):
        d.ellipse([(cx + R * 0.25 - rr) * ss, (cy + R * 0.1 - rr) * ss, (cx + R * 0.25 + rr) * ss, (cy + R * 0.1 + rr) * ss],
                   fill=(210, 90, 60, a))
    val = 870 + int(40 * math.sin(tt * 2.0))
    C.tracked(d, (x + 22) * ss, (y + h - 58) * ss, "ВЫБРОСЫ NOx", C.font("head_r", 15 * ss), C.BLUE + (220,), 0.14)
    C.tracked(d, (x + 22) * ss, (y + h - 30) * ss, "%d КГ/ЧАС" % val, C.font("head", 24 * ss), C.WHITE + (255,), 0.06)
    return C.done(im)


def orbit_panel(box, tt, years=25):
    """сюжет 5 (NASA, Марс Одиссей — 25 лет на орбите): красная планета + аппарат по орбите, счётчик лет"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    cx, cy, R = x + w * 0.46, y + h * 0.58, min(h * 0.26, 110)
    d.ellipse([(cx - R) * ss, (cy - R) * ss, (cx + R) * ss, (cy + R) * ss], fill=(150, 70, 40, 255), outline=(200, 110, 70, 255), width=int(2 * ss))
    rnd = random.Random(7)
    for _ in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.15, 0.85) * R
        crx, cry = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        cr = rnd.uniform(4, 10)
        d.ellipse([(crx - cr) * ss, (cry - cr) * ss, (crx + cr) * ss, (cry + cr) * ss], fill=(110, 55, 35, 160))
    ang = tt * 0.7
    orx, ory = R * 1.5, R * 1.15
    sx, sy = cx + orx * math.cos(ang), cy + ory * math.sin(ang) * 0.6
    d.ellipse([(cx - orx) * ss, (cy - ory * 0.6) * ss, (cx + orx) * ss, (cy + ory * 0.6) * ss], outline=(200, 140, 100, 110), width=int(1.6 * ss))
    d.ellipse([(sx - 7) * ss, (sy - 7) * ss, (sx + 7) * ss, (sy + 7) * ss], fill=(230, 230, 235, 255))
    d.line([(sx - 16) * ss, sy * ss, (sx + 16) * ss, sy * ss], fill=(210, 210, 215, 255), width=int(2.4 * ss))
    C.tracked(d, (x + 22) * ss, (y + h - 58) * ss, "НА ОРБИТЕ МАРСА", C.font("head_r", 15 * ss), C.BLUE + (220,), 0.14)
    C.tracked(d, (x + 22) * ss, (y + h - 30) * ss, "%d ЛЕТ" % years, C.font("head", 24 * ss), C.WHITE + (255,), 0.06)
    return C.done(im)


# ────────────────────────────────────────────────────────────── якоря (мастер-время, из golos/olga.json)
TITLE = 10.0

S1 = JOIN[1] + 0.4
T1_SOGLASHENIE = 26.62     # «Европейский парламент и Совет Евросоюза достигли соглашения»
T1_2020 = 33.58            # «с 2020 года, шесть лет»
T1_NALICHNYE = 42.02       # «закрепить право расплачиваться наличными»
T1_LAGARD = 55.50          # «А сейчас послушайте… Кристин Лагард» — клип с её голосом ОБЯЗАН идти с этой секунды
T1_DOPOLNIT = 62.14        # «не заменит наличные, а лишь дополнит»
T1_ZAKON = 74.42           # «как можно скорее принять законодательство»
T1_SVOBODA = 85.98         # «нам обещают свободу выбора»
T1_AVIA = 96.54            # «сбои в американской авиации»
T1_NET_NALICHNYH = 107.62  # «наличных денег не станет»
T1_NULI = 116.86           # «открываем телефон, а там нули»
T1_OTVETIT = 125.74        # «кто за это ответит»
T1_VOPROS = 136.26         # «насколько мы принимали участие»
T1_ROBOT = 151.30          # «роботизация замещает рабочие места»
T1_CIFRA = 154.92          # «цифровизация — наши деньги»
T1_DEMOKRATIYA = 162.76    # «демократия предполагает право выбора»
T1_KOMMENT = 175.76        # «напишите мне в комментариях»
T1_DOVERIT = 178.44

S2 = JOIN[2] + 0.4
T2_CIFRA = 193.90
T2_NEHVATKA = 211.58
T2_RABOCHIE = 221.90

S3 = JOIN[3] + 0.4
T3_CHETVERONOGIE = 241.18
T3_STUPENKI = 247.94
T3_SOBAKA = 253.90

S4 = JOIN[4] + 0.4
T4_SPUTNIK = 276.62
T4_VYBROS = 294.00
T4_SMOG = 305.32

S5 = JOIN[5] + 0.4
T5_2001 = 338.46
T5_LED = 358.20
T5_OTDYH = 376.82

S6 = JOIN[6] + 0.4
T6_TRIZHDY = 391.48
T6_STIHI = 406.16
T6_POSLUSHAYTE = 407.08    # «Вы только послушайте» — второй заход клипа с начала + его родной звук
T6_PEREVOD = 412.28
T6_BIS = 429.54

_ST = {
    1: ("Евросоюз согласовал цифровой евро", "Брюссель"),
    2: ("Япония внедрит 350 тысяч роботов", "Токио"),
    3: ("Роботы-курьеры Amazon учатся подниматься по лестницам", "Техас, США"),
    4: ("ИИ Илона Маска заметили из космоса", "США"),
    5: ("NASA простилась с «Марс Одиссеем»", "25 лет на орбите"),
    6: ("Ограбленный ресторан ответил грабителям стихами", "Кантабрия, Испания"),
}
STORIES = []
for _n in ORDER:
    _title, _place = _ST[_n]
    _t0 = JOIN[_n]
    STORIES.append((_t0, _title, _place, 2.8))
    ev(_t0, "whoosh", -14)

NUM = {n: i for i, n in enumerate(ORDER, 1)}


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}
NEXT_T0 = {n: (JOIN[ORDER[NUM[n]]] if NUM[n] < len(ORDER) else OUTRO_AT) for n in ORDER}
WINDOW = {n: NEXT_T0[n] - CONTENT_AT[n] for n in ORDER}

# ────────────────────────────────────────────────────────────── холодный старт: три контейнера, хаотичная смена
TEASER_BOXES = [(84, 150, 584, 329), (668, 150, 584, 329), (1252, 150, 584, 329)]
TEASER_CLIPS = [
    ("copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4", 3.0, CROP_LAGARDE, 0.5),
    ("52168653-E148-4539-A240-8D98C4635328.mp4", 5.0, CROP_JAPAN, 0.5),
    ("copy_6A356621-0968-4333-90C3-8A4CDB977030.mp4", 1.0, CROP_AMAZON, 0.45),
    ("tempo_soil.mp4", 9.0, CROP_TEMPO, 0.5),
    ("copy_77DC52A4-7577-47CC-9692-D5271E7470A0.mp4", 8.0, CROP_MARS, 0.5),
    ("copy_1864D319-D817-4FEA-A57A-BD4528BEE508.mp4", 2.0, CROP_SPAIN, 0.5),
]
TEASER = []
_rnd = random.Random(12)
_t, _ci = START0 + 0.05, 0
_boxes_order = [0, 1, 2]
_cur = {}   # окно → клип в нём сейчас: один клип не стоит в двух окнах одновременно (пробы №2: две Лагард рядом)
_seen = {}
while _t < JOIN[1] - 0.6:
    _b = _boxes_order[len(TEASER) % 3] if len(TEASER) < 3 else _rnd.choice([b for b in range(3) if b != TEASER[-1][1]])
    _busy = {c for bb, c in _cur.items() if bb != _b}
    while _ci % len(TEASER_CLIPS) in _busy:
        _ci += 1
    _c = _ci % len(TEASER_CLIPS)
    TEASER.append((round(_t, 2), _b, _c, _seen.get(_c, 0)))
    _seen[_c] = _seen.get(_c, 0) + 1
    _cur[_b] = _c
    _ci += 1
    _t += 0.5 if len(TEASER) < 3 else _rnd.choice([0.8, 0.9, 1.0, 1.1, 1.3])


def teaser_windows(t, dim):
    layers = []
    for b, box in enumerate(TEASER_BOXES):
        ev_ = [e for e in TEASER if e[0] <= t]
        ev_ = [e for e in ev_ if e[1] == b]
        if not ev_:
            continue
        t_sw, _, ci, n = ev_[-1]
        nm, src, cr, cy = TEASER_CLIPS[ci]
        fr = V(nm, src + 2.0 * n, box[2:], cr, speed=1.0, cy=cy).at(t - t_sw)
        k = seg(t, t_sw, t_sw + 0.25)
        lay = S.framed(fr, box, k, r=10, live=True, slide=(0, 30))
        if lay is not None:
            layers.append(S.alpha(lay, dim) if dim < 1 else lay)
    return layers


def sc01(t):
    img = C.studio_bg(t, 1.0)
    k_title = seg(t, TITLE, TITLE + 0.4)
    k_gone = smoother(seg(t, JOIN[1] - 0.45, JOIN[1] - 0.1))
    dim = 1 - 0.55 * k_title
    img = S.over(img, *teaser_windows(t, dim))
    for e in TEASER:
        if e[0] <= t < e[0] + 0.14:
            img = S.flash(img, seg(t, e[0], e[0] + 0.14), 0.35)
    layers = [S.olga_window(t, seg(t, 0.0, 0.5) * (1 - seg(t, JOIN[1] - 0.3, JOIN[1])) * dim, box=(1516, 720, 320, 180))]
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0 and k_gone < 1:
        img = S.over(img, S.alpha(S.title_card(k_title, cy=790), 1 - k_gone))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    if t < TITLE:
        img = S.over(img, S.captions(t, y=S.CAP_Y + 40, a=1 - smoother(seg(t, TITLE - 0.25, TITLE))))
    return img


# ────────────────────────────────────────────────── сюжет 1: Евросоюз, цифровой евро (Брюссель)
def sc02(t):
    return stinger(stinger_base(t, 1, ("Евросоюз согласовал цифровой евро", "шесть лет разработки позади", kick(1, "Брюссель"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_SOGLASHENIE, "click", -20)


def _full_with_rows(t, t0, title, rows, cues):
    """ведущая в полном кадре + панель фактов справа от зоны лица (длинная речь без видео — не одна карточка, 29.11)"""
    k = entry(t, t0, 0.5)
    img = olga_frame(t, S.panel(FP, k, title=title), rows_by_cues(FP_ROWS, rows, t, cues))
    return flash_in(img, t, t0)


def sc03a(t):
    # 21,4–55,5: факты соглашения — ведущая в кадре, панель справа
    t0 = CONTENT_AT[1]
    return _full_with_rows(t, t0, "Цифровой евро",
                           [("Что случилось", "соглашение по цифровому евро"), ("Кто договорился", "Европарламент и Совет ЕС"),
                            ("Разработка", "с 2020 года — шесть лет"), ("Наличные", "право платить закрепят законом")],
                           [t0 + 0.3, T1_SOGLASHENIE, T1_2020, T1_NALICHNYE])


def sc03b(t):
    # 55,5–90,5: «послушайте… Кристин Лагард» — её клип с родным звуком (один проход, 35 с)
    t0 = T1_LAGARD
    nm = "copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4"
    fr = V(nm, 0.0, LAGARDE_BOX[2:], CROP_LAGARDE, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Кристин Лагард"),
             S.map_panel(MAPBOX_T, t - t0, "Belgium", 10.0, 50.0, 24.0, point=(4.35, 50.85), label="Брюссель")]
    chips = S.chips_by_cues(CH_W, [("Кто", "глава Европейского центрального банка"), ("Обещает", "цифровой евро дополнит наличные"),
                                    ("Призыв", "скорее принять законодательство")],
                             t, [t0 + 0.6, T1_DOPOLNIT, T1_ZAKON])
    return vbox(t, t0, fr, "Евросоюз · глава ЕЦБ о цифровом евро", LAGARDE_BOX, right=right, chips=chips)


def sc03c(t):
    # 90,5–136,3: «а что если сбой» — ведущая в кадре, панель сценария
    t0 = T1_LAGARD + USABLE["copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4"]
    return _full_with_rows(t, t0, "А если сбой?",
                           [("Обещают", "свобода выбора: цифра или наличные"), ("Пример", "технические сбои в авиации США"),
                            ("Сценарий", "наличных нет — только цифры в телефоне"), ("Однажды утром", "нули или нет доступа к деньгам"),
                            ("Вопрос", "кто ответит за наши деньги")],
                           [t0 + 0.3, T1_AVIA, T1_NET_NALICHNYH, T1_NULI, T1_OTVETIT])


def sc03d(t):
    # 136,3–180,6: «кто нас спросил» — ведущая в кадре, панель тезисов, на «напишите в комментариях» — строка-призыв
    t0 = T1_VOPROS
    img = _full_with_rows(t, t0, "Кто нас спросил?",
                          [("Вопрос", "кто согласовал цифровой евро с нами"), ("Роботизация", "замещает рабочие места"),
                           ("Цифровизация", "замещает наши деньги"), ("Демократия", "право выбора и влияния")],
                          [t0 + 0.3, T1_ROBOT, T1_CIFRA, T1_DEMOKRATIYA])
    kk = seg(t, T1_KOMMENT, T1_KOMMENT + 0.5)
    if kk > 0:
        img = S.over(img, S.kicker_line(kk, "Вы готовы доверить деньги цифровым технологиям?", x=84, y=150))
    return img


ev(T1_2020, "tick", -20); ev(T1_NALICHNYE, "tick", -20); ev(T1_LAGARD, "swoosh", -18); ev(T1_DOPOLNIT, "tick", -20); ev(T1_ZAKON, "tick", -20)
ev(T1_AVIA, "click", -20); ev(T1_NET_NALICHNYH, "tick", -20); ev(T1_NULI, "tick", -20); ev(T1_OTVETIT, "tick", -20)
ev(T1_VOPROS, "click", -20); ev(T1_ROBOT, "tick", -20); ev(T1_CIFRA, "tick", -20); ev(T1_DEMOKRATIYA, "tick", -20); ev(T1_KOMMENT, "pop", -20)

# ────────────────────────────────────────────────── сюжет 2: Япония, роботизация (Токио)
def sc04(t):
    return stinger(stinger_base(t, 2, ("Япония внедрит 350 тысяч роботов", "решают нехватку рабочих рук", kick(2, "Токио"))), t, 2)


ev(S2, "swoosh", -16); ev(T2_CIFRA, "click", -20)


def sc05(t):
    t0 = CONTENT_AT[2]
    nm = "52168653-E148-4539-A240-8D98C4635328.mp4"
    fr = V(nm, 0.0, JAPAN_BOX[2:], CROP_JAPAN, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Роботизация"),
             S.map_panel(MAPBOX_T, t - t0, "Japan", 139.69, 35.68, 20.0, point=(139.69, 35.68), label="Токио")]
    chips = S.chips_by_cues(CH_W, [("Цель", "350 тысяч роботов с ИИ к 2030 году"), ("Причина", "нехватка рабочих рук, старение населения"),
                                    ("Вопрос", "не возникнет ли нехватка рабочих мест")],
                             t, [t0 + 0.6, T2_NEHVATKA, T2_RABOCHIE])
    return vbox(t, t0, fr, "Япония · государство и бизнес внедряют роботов", JAPAN_BOX, right=right, chips=chips)


ev(T2_NEHVATKA, "tick", -20); ev(T2_RABOCHIE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: Amazon, роботы-курьеры (Техас, США)
def sc06(t):
    return stinger(stinger_base(t, 3, ("Роботы-курьеры Amazon поднимаются по лестницам", "испытания начались в Техасе", kick(3, "Техас"))), t, 3)


ev(S3, "swoosh", -16); ev(T3_CHETVERONOGIE, "click", -20)


def sc07(t):
    t0 = CONTENT_AT[3]
    nm = "copy_6A356621-0968-4333-90C3-8A4CDB977030.mp4"
    fr = V(nm, 0.0, AMAZON_BOX[2:], CROP_AMAZON, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Робот-курьер"),
             S.map_panel(MAPBOX_T, t - t0, "United States", -98.0, 33.0, 40.0, point=(-97.7, 30.3), label="Техас")]
    chips = S.chips_by_cues(CH_W, [("Кто", "робот-курьер Amazon на четырёх лапах"), ("Умеет", "бордюры и ступеньки"),
                                    ("А если", "собаке привезут корм")],
                             t, [t0 + 0.6, T3_STUPENKI, T3_SOBAKA])
    return vbox(t, t0, fr, "Техас, США · роботы-курьеры учатся ходить по лестницам", AMAZON_BOX, right=right, chips=chips)


ev(T3_STUPENKI, "tick", -20); ev(T3_SOBAKA, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: Маск, загрязнение от Колоссус-2 (США)
def sc08(t):
    return stinger(stinger_base(t, 4, ("Спутник NASA заметил загрязнение", "от дата-центра Илона Маска", kick(4))), t, 4)


ev(S4, "swoosh", -16); ev(T4_SPUTNIK, "click", -20)


def sc09(t):
    # видео — визуализации NASA спутника TEMPO (svs.gsfc.nasa.gov/5566, качано раннером): наезд из космоса на США →
    # карта выбросов NO₂; «давайте посмотрим, какой ценой» (270,2) — картинка уже на экране. Справа — предметная графика.
    t0 = CONTENT_AT[4]
    # порядок отрезков (пробы №2): наезд из космоса на США (soil 0–5,5, до появления английских подписей штатов) →
    # Хьюстон NO₂ с 6-й с (подписи только «Houston», даты срезаны) → он же замедленно → карта soil с данными
    tl = t - t0
    if tl < 5.5:
        fr = V(TEMPO_SOIL, 0.0, TEMPO_BOX[2:], CROP_TEMPO, speed=1.0).at(tl)
    elif tl < 24.0:
        fr = V(TEMPO_HOUSTON, 6.0, TEMPO_BOX[2:], CROP_TEMPO_H, speed=1.0).at(tl - 5.5)
    elif tl < 50.4:
        fr = V(TEMPO_HOUSTON, 6.0, TEMPO_BOX[2:], CROP_TEMPO_H, speed=0.7).at(tl - 24.0)
    else:
        fr = V(TEMPO_SOIL, 10.0, TEMPO_BOX[2:], CROP_TEMPO, speed=1.0).at(tl - 50.4)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Колоссус-2"),
             satellite_panel(MAPBOX_T, tl)]
    chips = S.chips_by_cues(CH_W, [("Что нашли", "870 кг оксидов азота в час"), ("За сутки", "это около 21 тонны"),
                                    ("Чем грозит", "смог, кислотные дожди")],
                             t, [t0 + 0.6, T4_VYBROS, T4_SMOG])
    return vbox(t, t0, fr, "США · спутник NASA TEMPO видит загрязнение воздуха из космоса", TEMPO_BOX, right=right, chips=chips)


ev(T4_VYBROS, "tick", -20); ev(T4_SMOG, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: NASA, «Марс Одиссей» (25 лет на орбите)
def sc10(t):
    return stinger(stinger_base(t, 5, ("NASA простилась с «Марс Одиссеем»", "аппарат отработал 25 лет", kick(5))), t, 5)


ev(S5, "swoosh", -16); ev(T5_2001, "click", -20)


def sc11(t):
    t0 = CONTENT_AT[5]
    nm = "copy_77DC52A4-7577-47CC-9692-D5271E7470A0.mp4"
    fr = V(nm, 0.0, MARS_BOX[2:], CROP_MARS, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Марс Одиссей"),
             orbit_panel(MAPBOX_T, t - t0, years=25)]
    chips = S.chips_by_cues(CH_W, [("Запуск", "2001 год"), ("Служба", "25 лет на орбите Марса"),
                                    ("Задачи", "искал водяной лёд, передавал данные марсоходов")],
                             t, [t0 + 0.6, T5_LED, T5_OTDYH])
    return vbox(t, t0, fr, "NASA · завершена 25-летняя миссия «Марс Одиссей»", MARS_BOX, right=right, chips=chips)


ev(T5_LED, "tick", -20); ev(T5_OTDYH, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: Испания, ограбленный ресторан (Кантабрия)
def sc12(t):
    return stinger(stinger_base(t, 6, ("Ограбленный ресторан ответил стихами", "трижды обокраден за две недели", kick(6, "Кантабрия"))), t, 6)


ev(S6, "swoosh", -16); ev(T6_TRIZHDY, "click", -20)


def sc13(t):
    t0 = CONTENT_AT[6]
    nm = "copy_1864D319-D817-4FEA-A57A-BD4528BEE508.mp4"
    # «Вы только послушайте» (407,08) — второй заход клипа с начала, под него родной звук (ca ниже)
    tl = t - t0 if t < T6_POSLUSHAYTE else t - T6_POSLUSHAYTE
    fr = V(nm, 0.0, SPAIN_BOX[2:], CROP_SPAIN, speed=1.0).at(lp(tl, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Ответ грабителям"),
             S.map_panel(MAPBOX_T, t - t0, "Spain", -4.03, 43.2, 10.0, point=(-4.03, 43.2), label="Кантабрия")]
    chips = S.chips_by_cues(CH_W, [("Что случилось", "ограбили трижды за две недели"), ("Ответ", "шуточное видео со стихами"),
                                    ("Смысл", "вор получит битое стекло вместо сладостей")],
                             t, [t0 + 0.6, T6_STIHI, T6_BIS])
    return vbox(t, t0, fr, "Испания, Кантабрия · ресторан ответил грабителям стихами", SPAIN_BOX, right=right, chips=chips)


ev(T6_STIHI, "tick", -20); ev(T6_BIS, "tick", -20)


# ────────────────────────────────────────────────────────────── финал
def sc14(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     S.kicker_line(k, "Пишите в комментариях своё мнение", x=84, y=230))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO_AT + 1.0, OUTRO_AT + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Доверили бы вы деньги цифровым технологиям?", x=84, y=860))
    return flash_in(img, t, HOLD[-1][1])


_B0 = [
    (START0, sc01),
    (JOIN[1], sc02), (CONTENT_AT[1], sc03a), (T1_LAGARD, sc03b),
    (T1_LAGARD + USABLE["copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4"], sc03c), (T1_VOPROS, sc03d),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (OUTRO_AT, sc14),
]


def _wrap_master(fn):
    def w(o, fn=fn):
        m = MASTER(o)
        return red_wipe(fn(m), wipe_k(m))
    w.__name__ = fn.__name__
    return w


_B = []
for i, (t0, fn) in enumerate(sorted(_B0, key=lambda x: OUT(x[0]))):
    _B.append(("%02d" % (i + 1), OUT(t0), _wrap_master(fn)))
END_OUT = OUT(END)

SCENES = []
for i, (sid, t0, fn) in enumerate(_B):
    t1 = _B[i + 1][1] if i + 1 < len(_B) else END_OUT
    f0, f1 = int(round(t0 * C.FPS)), int(round(t1 * C.FPS))
    SCENES.append({"id": sid, "t0": f0 / C.FPS, "t1": f1 / C.FPS, "f0": f0, "f1": f1, "fn": fn})
BY_ID = {s["id"]: s for s in SCENES}

EVENTS_OUT = [(OUT(t), snd, db) for (t, snd, db) in EVENTS if IN(t)]
VOICE_PIECES = [(OUT(a), a, b - a) for a, b in SEGMENTS]
VOICE_DUCKS_OUT = []
CLIP_AUDIO = []


def ca(m0, m1, nm, ss, db=-30.0, avail=None):
    if m1 <= m0 or not IN(m0):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


# музыка под вступление убрана — его слово 12.12 («в начале музыка не нужна»)
# «послушайте» = родной звук вставки тихо под голосом (ЕГО РАМКИ 29.11/01.12): Лагард с 55,5, испанские стихи с 407,1
ca(T1_LAGARD, T1_LAGARD + USABLE["copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4"],
   "copy_BD09D62D-86C7-4532-B397-8A9386AA5773.mp4", 0.0, -30.0)
ca(T6_POSLUSHAYTE, T6_POSLUSHAYTE + USABLE["copy_1864D319-D817-4FEA-A57A-BD4528BEE508.mp4"],
   "copy_1864D319-D817-4FEA-A57A-BD4528BEE508.mp4", 0.0, -26.0)

if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
