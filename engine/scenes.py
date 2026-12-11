#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 11-12: 8 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Аргентина: гигантский айсберг перевернулся на глазах у туристов (Патагония, Эль-Калафате) — clip_F224EF86.mp4 (30 с)
2 Девушка-робот (ИИ-аватар) очаровала американского блогера на лодочной прогулке в Китае, даже спела — clip_1FDC4E85.mp4 (33 с)
3 Огайо, США: мужчина по ошибке бросил в лотерейный автомат лишние 50$, выиграл 484 145$ — ВИДЕО НЕТ, фото из папки дня
  (photo_1.jpg — автомат лотереи Walmart, photo_2.jpg — экран выбора игр, photo_3.jpg — чек на 484 145$ с победителем)
4 Румыния, Яссы: мужчина в костюме Санты погнался за женщиной, не заплатившей за фото — clip_364178B5.mp4 (всего 8 с — бытовая
  съёмка очевидца, другого материала в сети нет; растянуто замедлением ×0,45 + повтор)
5 Учёные случайно создали пузыри (воздух в тонкой водяной плёнке), которые не лопаются трое суток под вибрацией — clip_1E27056F.mp4
  (29 с, ×10 склеено оригиналом — "Speed up 10x" в кадре, срез)
6 Калифорния, США: лже-Санта застрял в дымоходе частного дома, арестован (был в розыске) — clip_DD1B7E17.mp4 (13 с — растянуто
  замедлением ×0,3 + повтор)
7 Испания, Рути (Кордова): рождественский вертеп из полутора тонн шоколада (Парфенон, Санторини, Тоскана) — clip_7AD6AFE8.mp4 (39 с)
8 Австралия, Пингелли (700 жителей): пряничный город из 1280 зданий побил рекорд Нью-Йорка — clip_05D263C6.mp4 (30 с)

Порядок — как в записи, без перестановок (его правило: порядок новостей не менять без команды).

ОБ ИСХОДНИКАХ: кропы (поля чёрного фона у вертикальных реэкспортов 384×848) — числом из облака
(contact-sheet.yml bands, прогон 48823498828), это первое приближение по границам картинки внутри
контейнера; у части клипов внутри самой картинки — чужие подписи (английские/испанские/румынские) —
смотреть на пробах Fable, срез при необходимости точечной правкой кропа.
Искал лучшее качество (найден YouTube-ролик о вертепе Рути — EK5-BByL65c), но облачный yt-dlp упёрся
в анти-бот проверку YouTube («Sign in to confirm you're not a bot») — оставлен исходный реэкспорт.

СТЫКИ ДУБЛЕЙ — numpy-скан contact-sheet.yml golos (прогон 48823498828): границы ПО ЗВУКУ (самая длинная
RMS-пауза < −50 дБ внутри окна стыка). У головы записи (0–2,5 с) счёта дубля НЕТ — речь начинается чисто
на 0,61 с (в отличие от 05-12/08-12). Между сюжетами 7 и 8 (Испания → Австралия, ~404,9) ретейка-паузы
НЕТ ВООБЩЕ — она продолжает говорить без остановки камеры, прямой монтажный рез без заморозки и без
`S.OLGA_HOLD` (движок это умеет — переход просто идёт по живой ведущей под плашкой `story_open`).
Один слабый ложный срез внутри сюжета 7 (394,73–396,5, пауза 0,06 с — шум, речь впритык) — жест рукой,
не брать, как и в 05-12/08-12.
"""
from PIL import Image, ImageDraw
import math
import random

import core as C
import studio as S
from core import W, H, seg, smoother

_TICKER = {
    1: "Аргентина: турист сняли, как переворачивается гигантский айсберг",
    2: "Девушка-робот очаровала американского блогера в Китае",
    3: "Огайо: ошибка в лотерейном автомате принесла почти полмиллиона долларов",
    4: "Румыния: Санта-Клаус погнался за женщиной, не заплатившей за фото",
    5: "Учёные случайно создали пузыри, которые не лопаются трое суток",
    6: "Калифорния: лже-Санта застрял в дымоходе и был арестован",
    7: "Испания: рождественский вертеп слепили из полутора тонн шоколада",
    8: "Австралия: городок на 700 жителей побил мировой рекорд по пряничным домикам",
}
ORDER = [1, 2, 3, 4, 5, 6, 7, 8]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


END = 461.0  # хвост: «До скорого!» кончается 460,6; явной заставки не видно — смотреть глазами на пробах

# ── стыки дублей — границы ПО ЗВУКУ (olga-golos/styki.json, прогон 48823498828)
HOLD = [(54.46, 55.33), (107.83, 109.6), (147.93, 149.6), (206.93, 208.1),
        (274.63, 276.1), (349.33, 351.0), (445.33, 447.0)]
# (394.73, 396.5) — ложное срабатывание внутри сюжета 7 (пауза 0,06 с), не берём

JOIN = {1: 14.70, 2: 55.06, 3: 108.67, 4: 148.93, 5: 207.64, 6: 275.83, 7: 350.78, 8: 404.90}
ENDP = {2: 54.52, 3: 107.78, 4: 147.81, 5: 206.65, 6: 274.51, 7: 350.45, 8: 404.90, 9: 445.05}
OUTRO_AT = 446.38
START0 = 0.40   # речь с 0,61 (огибающая головы), LEAD ≈ 0,2; счёта дубля в голове нет

SEGMENTS = [
    (START0, JOIN[1]),      # интро → сюжет 1 (без стыка, без выреза)
    (JOIN[1], ENDP[2]),     # сюжет 1 — айсберг
    (JOIN[2], ENDP[3]),     # сюжет 2 — робот-девушка
    (JOIN[3], ENDP[4]),     # сюжет 3 — лотерея
    (JOIN[4], ENDP[5]),     # сюжет 4 — Санта-погоня
    (JOIN[5], ENDP[6]),     # сюжет 5 — пузыри
    (JOIN[6], ENDP[7]),     # сюжет 6 — дымоход
    (JOIN[7], ENDP[8]),     # сюжет 7 — шоколад
    (JOIN[8], ENDP[9]),     # сюжет 8 — пряники (без стыка перед ним, без выреза)
    (OUTRO_AT, END),        # прощание
]
assert all(a <= b for a, b in SEGMENTS) and all(SEGMENTS[i][1] <= SEGMENTS[i + 1][0] for i in range(len(SEGMENTS) - 1)), SEGMENTS
CUTS = [(ENDP[n], JOIN[n] if n <= 8 else OUTRO_AT) for n in (2, 3, 4, 5, 6, 7, 8)] + [(ENDP[9], OUTRO_AT)]
WIPE_IN = 0.55

S.OLGA_HOLD = list(HOLD)
S.CAP_BREAKS = list(CUTS)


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
CH_PHOTO = (540, 700, 590, 60)

SRC_W, SRC_H = 384, 848


def box_for(crop, top, x=84, max_w=1000, max_h=600):
    """окно под полосу: вписывается и по ширине, и по высоте, не растягивает больше 2,9×"""
    pw = (crop[2] - crop[0]) * SRC_W
    ph = (crop[3] - crop[1]) * SRC_H
    scale = min(max_w / pw, max_h / ph, 2.9)
    return (x, top, int(round(pw * scale)), int(round(ph * scale)))


# ── кропы (доли кадра 384×848): полоса КАРТИНКИ по секундам (contact-sheet bands, прогон 48823498828)
# Чужие надписи ВНУТРИ картинки срезаны по пробам (прогон 48827558405), доли — от контейнера 384×848:
CROP_ICEBERG = (0.0, 0.26, 0.97, 0.955)       # clip_F224EF86: картинка 0.04–0.96; испанская врезка «Fuimos de excursión…» на 0.17–0.26 → верх с 0.26; цифра у правого края → 0.97
CROP_ROBOTGIRL = (0.0, 0.140, 1.0, 0.725)     # clip_1FDC4E85: картинка 0.14–0.86; английские слова-«диалоги» на 0.735–0.78 (пробы 80) → низ до 0.725
CROP_SANTACHASE = (0.0, 0.080, 1.0, 0.622)    # clip_364178B5: картинка 0.08–0.92; румынская подпись на 0.63–0.665 (пробы 156/190), значки ниже → низ до 0.622
CROP_BUBBLES = (0.0, 0.412, 1.0, 0.633)       # clip_1E27056F: картинка 0.373–0.633; «Speed up 10x» в верхних 14 % (пустая стена) → верх с 0.412
CROP_CHIMNEY = (0.0, 0.222, 1.0, 0.856)       # clip_DD1B7E17: картинка 0.14–0.86; «via Storyful» + лого abc NEWS в верхних 11 % → верх с 0.222
CROP_CHOCOLATE = (0.0, 0.409, 1.0, 0.556)     # clip_7AD6AFE8: картинка 0.374–0.626; LA VANGUARDIA в верхних 14 %, жёлтые титры в нижних 28 % → 0.409–0.556
CROP_GINGERBREAD = (0.0, 0.27, 1.0, 0.675)    # clip_05D263C6: картинка 0.18–0.82; лого канала 0.23–0.26, белый субтитр 0.684–0.743 (пробы 412: торчал хвост) → 0.27–0.675
# хвосты CapCut (полосы по секундам): период повтора — только чистая часть клипа
USABLE = {"clip_F224EF86.mp4": 27.5, "clip_1FDC4E85.mp4": 30.5, "clip_364178B5.mp4": 7.8, "clip_1E27056F.mp4": 26.5,
          "clip_DD1B7E17.mp4": 12.8, "clip_7AD6AFE8.mp4": 36.5, "clip_05D263C6.mp4": 29.5}

ICEBERG_BOX = box_for(CROP_ICEBERG, top=140, max_h=720)     # 455×720 — портрет, чипы справа от окна
ROBOTGIRL_BOX = box_for(CROP_ROBOTGIRL, top=150)            # 434×600
SANTACHASE_BOX = box_for(CROP_SANTACHASE, top=150)          # 431×600
BUBBLES_BOX = box_for(CROP_BUBBLES, top=220)                # 1000×488
CHIMNEY_BOX = box_for(CROP_CHIMNEY, top=150)                # 428×600
CHOCOLATE_BOX = box_for(CROP_CHOCOLATE, top=280)            # 1000×323 — широкая узкая полоса
GINGERBREAD_BOX = box_for(CROP_GINGERBREAD, top=150)        # 611×600
PHOTO_BOX = (84, 150, 1000, 600)   # лотерея — фото, широкое окно
CH_ICE = (84 + ICEBERG_BOX[2] + 24, 700, 1126 - 84 - ICEBERG_BOX[2] - 24, 60)   # чипы справа от высокого портретного окна


def lp(tl, name, speed=1.0):
    """локальное время по кругу внутри чистой части клипа (без хвоста CapCut); loop=True движка крутит весь файл"""
    return tl % (USABLE[name] / speed)

PHOTO_KIOSK = "photo_1.jpg"
PHOTO_SCREEN = "photo_2.jpg"
PHOTO_CHECK = "photo_3.jpg"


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


def bubble_panel(box, tt):
    """сюжет 5 (пузыри, не лопаются трое суток): где место не главное — предметная графика с движением
    (его правило 08.12): пульсирующий пузырь в воде, пинцет то вводит, то вынимает из него предмет"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    cx, cy, R = x + w * 0.42, y + h * 0.60, min(h * 0.30, 78)
    pulse = 1.0 + 0.03 * math.sin(tt * 2.2)
    for rr, a in ((R * 1.22 * pulse, 40), (R * pulse, 150)):
        d.ellipse([(cx - rr) * ss, (cy - rr) * ss, (cx + rr) * ss, (cy + rr) * ss], outline=(140, 200, 255, a), width=int(2.2 * ss))
    d.ellipse([(cx - R * pulse) * ss, (cy - R * pulse) * ss, (cx + R * pulse) * ss, (cy + R * pulse) * ss], fill=(120, 190, 255, 26))
    # блик
    d.ellipse([(cx - R * 0.5) * ss, (cy - R * 0.6) * ss, (cx - R * 0.1) * ss, (cy - R * 0.2) * ss], fill=(255, 255, 255, 60))
    # пинцет: заходит и выходит из пузыря по циклу 4 с
    ph = (tt % 4.0) / 4.0
    depth = math.sin(ph * math.pi)  # 0→1→0
    tipx = cx + R * 0.15
    tipy = cy - R * (0.9 - 1.5 * depth)
    d.line([(tipx - 10) * ss, (y + 46) * ss, tipx * ss, tipy * ss], fill=(210, 212, 220, 255), width=int(3 * ss))
    d.line([(tipx + 10) * ss, (y + 46) * ss, tipx * ss, tipy * ss], fill=(210, 212, 220, 255), width=int(3 * ss))
    if depth > 0.4:
        rr = 5 * ss
        d.ellipse([tipx * ss - rr, tipy * ss - rr, tipx * ss + rr, tipy * ss + rr], fill=(230, 180, 90, 255))
    C.tracked(d, x * ss, (y + h - 28) * ss, "ТРОЕ СУТОК БЕЗ ЛОПАНЬЯ", C.font("head_r", 16 * ss), C.BLUE + (220,), 0.14)
    return C.done(im)


# ────────────────────────────────────────────────────────────── якоря (мастер-время, из olga.json)
TITLE = 12.0

S1 = JOIN[1] + 0.4
T1_PERVOROT = 32.0
T1_NADVODOY = 40.0

S2 = JOIN[2] + 0.4
T2_LODKA = 65.0
T2_PESNYA = 72.8
T2_ROBOT = 81.9

S3 = JOIN[3] + 0.4
T3_OSHIBKA = 118.6
T3_SDACHI = 121.9
T3_VYIGRYSH = 132.5

S4 = JOIN[4] + 0.4
T4_YARMARKA = 157.9
T4_OTKAZALAS = 160.4
T4_SHTRAF = 193.2

S5 = JOIN[5] + 0.4
T5_USTOYCHIVY = 229.0
T5_MYLO = 254.7
T5_VIBRATSIYA = 260.9

S6 = JOIN[6] + 0.4
T6_KRYSHA = 284.7
T6_ZASTRYAL = 297.6
T6_ARESTOVALI = 327.2

S7 = JOIN[7] + 0.4
T7_RUTI = 368.9
T7_SHOKOLAD = 377.5
T7_POLYUBUYTES = 380.5

S8 = JOIN[8] + 0.4
T8_PINGELLI = 414.1
T8_ZDANIY = 422.7
T8_REKORD = 434.8

_ST = {
    1: ("Гигантский айсберг перевернулся", "Патагония, Аргентина"),
    2: ("Девушка-робот очаровала блогера", "Китай"),
    3: ("Выиграл почти полмиллиона долларов", "Огайо, США"),
    4: ("Санта-Клаус устроил погоню за женщиной", "Яссы, Румыния"),
    5: ("Пузыри, которые не лопаются", "наука"),
    6: ("Лже-Санта застрял в дымоходе", "Калифорния, США"),
    7: ("Рождественский вертеп из шоколада", "Рути, Испания"),
    8: ("Пряничный город побил мировой рекорд", "Пингелли, Австралия"),
}
STORIES = []
for _n in ORDER:
    _title, _place = _ST[_n]
    _t0 = JOIN[_n]
    STORIES.append((_t0, _title, _place, 2.8))   # dur = 2.4 + SHUT, одинаково для всех (первое приближение — Fable правит на пробах)
    ev(_t0, "whoosh", -14)

NUM = {n: i for i, n in enumerate(ORDER, 1)}


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}
NEXT_T0 = {n: (JOIN[ORDER[NUM[n]]] if NUM[n] < len(ORDER) else OUTRO_AT) for n in ORDER}
WINDOW = {n: NEXT_T0[n] - CONTENT_AT[n] for n in ORDER}

# ────────────────────────────────────────────────────────────── холодный старт: три контейнера, хаотичная смена (его правило 08.12)
TEASER_BOXES = [(84, 150, 584, 329), (668, 150, 584, 329), (1252, 150, 584, 329)]
TEASER_CLIPS = [   # (файл, старт, кроп, cy) — по одному на сюжет с видео (лотерея — без видео, в тизер не входит)
    ("clip_F224EF86.mp4", 5.0, CROP_ICEBERG, 0.45),
    ("clip_1FDC4E85.mp4", 3.0, CROP_ROBOTGIRL, 0.5),
    ("clip_364178B5.mp4", 1.0, CROP_SANTACHASE, 0.5),
    ("clip_1E27056F.mp4", 2.0, CROP_BUBBLES, 0.5),
    ("clip_DD1B7E17.mp4", 2.0, CROP_CHIMNEY, 0.5),
    ("clip_7AD6AFE8.mp4", 5.0, CROP_CHOCOLATE, 0.5),
    ("clip_05D263C6.mp4", 3.0, CROP_GINGERBREAD, 0.5),
]
TEASER = []
_rnd = random.Random(11)
_t, _ci, _seen = START0 + 0.05, 0, {}
_boxes_order = [0, 1, 2]
while _t < JOIN[1] - 0.6:
    _b = _boxes_order[len(TEASER) % 3] if len(TEASER) < 3 else _rnd.choice([b for b in range(3) if b != TEASER[-1][1]])
    _n = _seen.get(_ci % 7, 0)
    TEASER.append((round(_t, 2), _b, _ci % 7, _n))
    _seen[_ci % 7] = _n + 1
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


# ────────────────────────────────────────────────── сюжет 1: айсберг (Патагония, Аргентина)
def sc02(t):
    return stinger(stinger_base(t, 1, ("Гигантский айсберг перевернулся", "прямо на глазах у туристов", kick(1, "Патагония"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_PERVOROT, "click", -20)


def sc03(t):
    t0 = CONTENT_AT[1]
    fr = V("clip_F224EF86.mp4", 0.0, ICEBERG_BOX[2:], CROP_ICEBERG, speed=1.0).at(lp(t - t0, "clip_F224EF86.mp4"))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Эль-Калафате"),
             S.map_panel(MAPBOX_T, t - t0, "Argentina", -69.0, -49.0, 20.0, point=(-72.27, -50.34), label="Патагония")]
    chips = S.chips_by_cues(CH_ICE, [("Где", "лодочная экскурсия в Патагонии"), ("Что видно", "над водой — лишь ~10% айсберга"),
                                    ("Опасно", "перевернулся прямо на глазах")],
                             t, [t0 + 0.6, T1_NADVODOY, T1_PERVOROT])
    return vbox(t, t0, fr, "Аргентина · турист снял переворот айсберга", ICEBERG_BOX, right=right, chips=chips)


ev(T1_NADVODOY, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: девушка-робот (Китай)
def sc04(t):
    return stinger(stinger_base(t, 2, ("Девушка-робот очаровала блогера", "и даже спела ему песню", kick(2, "Китай"))), t, 2)


ev(S2, "swoosh", -16); ev(T2_LODKA, "click", -20)


def sc05(t):
    t0 = CONTENT_AT[2]
    fr = V("clip_1FDC4E85.mp4", 0.0, ROBOTGIRL_BOX[2:], CROP_ROBOTGIRL, speed=1.0).at(lp(t - t0, "clip_1FDC4E85.mp4"))
    right = [S.panel(RP, entry(t, t0, 0.5), title="ИИ-аватар"),
             S.map_panel(MAPBOX_T, t - t0, "China", 110.0, 28.0, 30.0, point=(113.0, 23.1), label="Китай")]
    chips = S.chips_by_cues(CH_W, [("Где", "лодочная прогулка, Китай"), ("Кто", "ИИ-аватар с лицом и голосом"),
                                    ("Но", "на самом деле — робот")],
                             t, [t0 + 0.6, T2_PESNYA, T2_ROBOT])
    return vbox(t, t0, fr, "Китай · ИИ-спутница американского блогера", ROBOTGIRL_BOX, right=right, chips=chips)


ev(T2_PESNYA, "tick", -20); ev(T2_ROBOT, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: лотерея (Огайо, США) — без видео, фото
def sc06(t):
    return stinger(stinger_base(t, 3, ("Выиграл почти полмиллиона долларов", "по ошибке бросив лишние 50$", kick(3, "Огайо"))), t, 3)


ev(S3, "swoosh", -16); ev(T3_OSHIBKA, "click", -20)


def _lottery_frame(t, t0):
    dur = WINDOW[3]
    k1, k2 = dur * 0.4, dur * 0.72
    if t - t0 < k1:
        im, lbl, ci = C.foto(PHOTO_KIOSK, PHOTO_BOX[2:]), "лотерейный автомат Walmart", t - t0
    elif t - t0 < k2:
        im, lbl, ci = C.foto(PHOTO_SCREEN, PHOTO_BOX[2:]), "экран выбора игр", t - t0 - k1
    else:
        im, lbl, ci = C.foto(PHOTO_CHECK, PHOTO_BOX[2:]), "чек на 484 145 долларов", t - t0 - k2
    return C.kb(im, ci, zoom=0.08, cx=0.5, cy=0.42, size=PHOTO_BOX[2:], dur=6.0), lbl


def sc07(t):
    t0 = CONTENT_AT[3]
    fr, lbl = _lottery_frame(t, t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Walmart, Огайо"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 50.0, point=(-81.86, 41.14), label="Огайо")]
    chips = S.chips_by_cues(CH_W, [("Где", "штат Огайо, США"), ("Ошибка", "лишние 50 долларов в автомате"),
                                    ("Выигрыш", "484 145 долларов")],
                             t, [t0 + 0.6, T3_SDACHI, T3_VYIGRYSH])
    return vbox(t, t0, fr, "Огайо · " + lbl, PHOTO_BOX, right=right, chips=chips, live=False)


ev(T3_SDACHI, "tick", -20); ev(T3_VYIGRYSH, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: Санта-погоня (Яссы, Румыния)
def sc08(t):
    return stinger(stinger_base(t, 4, ("Санта-Клаус устроил погоню", "за женщиной на ярмарке", kick(4, "Яссы, Румыния"))), t, 4)


ev(S4, "swoosh", -16); ev(T4_YARMARKA, "click", -20)


def sc09(t):
    t0 = CONTENT_AT[4]
    fr = V("clip_364178B5.mp4", 0.0, SANTACHASE_BOX[2:], CROP_SANTACHASE, speed=0.45).at(lp(t - t0, "clip_364178B5.mp4", 0.45))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Рождественская ярмарка"),
             S.map_panel(MAPBOX_T, t - t0, "Romania", 25.0, 46.0, 12.0, point=(27.6, 47.16), label="Яссы")]
    chips = S.chips_by_cues(CH_W, [("Где", "город Яссы, Румыния"), ("Повод", "не заплатила за фото с Сантой"),
                                    ("Итог", "штраф 80 евро от полиции")],
                             t, [t0 + 0.6, T4_OTKAZALAS, T4_SHTRAF])
    return vbox(t, t0, fr, "Румыния · погоня за ярмарочным Сантой", SANTACHASE_BOX, right=right, chips=chips)


ev(T4_OTKAZALAS, "tick", -20); ev(T4_SHTRAF, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: пузыри, которые не лопаются (наука)
def sc10(t):
    return stinger(stinger_base(t, 5, ("Пузыри, которые не лопаются", "учёные создали их случайно", kick(5))), t, 5)


ev(S5, "swoosh", -16); ev(T5_USTOYCHIVY, "click", -20)


def sc11(t):
    t0 = CONTENT_AT[5]
    fr = V("clip_1E27056F.mp4", 0.0, BUBBLES_BOX[2:], CROP_BUBBLES, speed=0.7).at(lp(t - t0, "clip_1E27056F.mp4", 0.7))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Устойчивый пузырь"),
             bubble_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_W, [("Что", "пузырь воздуха в тонкой плёнке воды"), ("Секрет", "вибрация поверхности"),
                                    ("Срок жизни", "не лопается трое суток")],
                             t, [t0 + 0.6, T5_MYLO, T5_VIBRATSIYA])
    return vbox(t, t0, fr, "Наука · эксперимент с устойчивым пузырём", BUBBLES_BOX, right=right, chips=chips)


ev(T5_MYLO, "tick", -20); ev(T5_VIBRATSIYA, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: лже-Санта в дымоходе (Калифорния, США)
def sc12(t):
    return stinger(stinger_base(t, 6, ("Лже-Санта застрял в дымоходе", "спасатели доставали его часами", kick(6, "Калифорния"))), t, 6)


ev(S6, "swoosh", -16); ev(T6_KRYSHA, "click", -20)


def sc13(t):
    t0 = CONTENT_AT[6]
    fr = V("clip_DD1B7E17.mp4", 0.0, CHIMNEY_BOX[2:], CROP_CHIMNEY, speed=0.3).at(lp(t - t0, "clip_DD1B7E17.mp4", 0.3))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Крыша частного дома"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 50.0, point=(-119.4, 36.8), label="Калифорния")]
    chips = S.chips_by_cues(CH_W, [("Где", "штат Калифорния, США"), ("Застрял", "между крышей и гостиной"),
                                    ("Итог", "арестован — был в розыске")],
                             t, [t0 + 0.6, T6_ZASTRYAL, T6_ARESTOVALI])
    return vbox(t, t0, fr, "Калифорния · лже-Санта застрял в дымоходе", CHIMNEY_BOX, right=right, chips=chips)


ev(T6_ZASTRYAL, "tick", -20); ev(T6_ARESTOVALI, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: шоколадный вертеп (Рути, Испания)
def sc14(t):
    return stinger(stinger_base(t, 7, ("Рождественский вертеп из шоколада", "полторы тонны сладкого чуда", kick(7, "Рути, Испания"))), t, 7)


ev(S7, "swoosh", -16); ev(T7_RUTI, "click", -20)


def sc15(t):
    t0 = CONTENT_AT[7]
    fr = V("clip_7AD6AFE8.mp4", 0.0, CHOCOLATE_BOX[2:], CROP_CHOCOLATE, speed=1.0).at(lp(t - t0, "clip_7AD6AFE8.mp4"))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Галлерос Артесанос"),
             S.map_panel(MAPBOX_T, t - t0, "Spain", -4.0, 39.0, 12.0, point=(-4.37, 37.32), label="Рути")]
    chips = S.chips_by_cues(CH_W, [("Где", "город Рути, провинция Кордова"), ("Материал", "полторы тонны шоколада"),
                                    ("Тема года", "Парфенон, Санторини, Тоскана")],
                             t, [t0 + 0.6, T7_SHOKOLAD, T7_POLYUBUYTES])
    return vbox(t, t0, fr, "Испания · вертеп из полутора тонн шоколада", CHOCOLATE_BOX, right=right, chips=chips)


ev(T7_SHOKOLAD, "tick", -20); ev(T7_POLYUBUYTES, "tick", -20)

# ────────────────────────────────────────────────── сюжет 8: пряничный город (Пингелли, Австралия)
def sc16(t):
    return stinger(stinger_base(t, 8, ("Пряничный город побил мировой рекорд", "1280 домиков на 700 жителей", kick(8, "Пингелли"))), t, 8)


ev(S8, "swoosh", -16); ev(T8_PINGELLI, "click", -20)


def sc17(t):
    t0 = CONTENT_AT[8]
    fr = V("clip_05D263C6.mp4", 0.0, GINGERBREAD_BOX[2:], CROP_GINGERBREAD, speed=1.0).at(lp(t - t0, "clip_05D263C6.mp4"))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Пряничная деревня"),
             S.map_panel(MAPBOX_T, t - t0, "Australia", 120.0, -29.0, 26.0, point=(117.07, -32.53), label="Пингелли")]
    chips = S.chips_by_cues(CH_W, [("Где", "городок Пингелли, Австралия"), ("Масштаб", "1280 пряничных зданий"),
                                    ("Рекорд", "побит рекорд Нью-Йорка")],
                             t, [t0 + 0.6, T8_ZDANIY, T8_REKORD])
    return vbox(t, t0, fr, "Австралия · рекордная пряничная деревня", GINGERBREAD_BOX, right=right, chips=chips)


ev(T8_ZDANIY, "tick", -20); ev(T8_REKORD, "tick", -20)


# ────────────────────────────────────────────────────────────── финал
def sc18(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     S.kicker_line(k, "Делитесь впечатлениями в комментариях", x=84, y=230))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO_AT + 1.0, OUTRO_AT + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
    return flash_in(img, t, HOLD[-1][1])


_B0 = [
    (START0, sc01),
    (JOIN[1], sc02), (CONTENT_AT[1], sc03),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15),
    (JOIN[8], sc16), (CONTENT_AT[8], sc17),
    (OUTRO_AT, sc18),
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


ca(0.0, 10.0, "zvuk/intro_upbeat.wav", 0.0, -26.0)

if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
