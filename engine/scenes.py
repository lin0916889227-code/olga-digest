#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 25-11: 31 сцена на единой шкале речи Ольги.

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue), кадры тайлятся по номерам без зазоров.

Исходники: клипы Боинг/Стамбул/Турин — широкая картинка 384×216 внутри
вертикального контейнера (чёрные поля срезаны crop), Нью-Йорк — 384×484,
автомобиль — настоящий вертикальный 720×1280.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "Британец закопал Боинг 737 в собственном саду",
    "Стамбул: загадочный зверь переполошил мегаполис",
    "Китай: автомобиль без крыльев и винтов поднялся в воздух",
    "Нью-Йорк: политик опроверг слухи о рептилоидах",
    "Турин: Древний Египет ожил на тридцатиметровых экранах",
    "Ватикан: в личных записях папы Франциска — три встречи с дьяволом",
    "Завтра — новая порция свежих событий",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


S1 = q("s1", "Что у вас например")
S2 = q("s2", "А вот жителям", 90)
S3 = q("s3", "Кстати", 170)
S4 = q("s4", "Пока китайцы", 235)
S5 = q("s5", "А теперь ненадолго", 320)
S6 = q("s6", "А напоследок", 420)
S7 = q("s7", "Ну что друзья", 505)
END = C.master_dur()

STORIES = [
    (S1, "Британец закопал Боинг 737 в собственном саду", "Дербишир, Англия"),
    (S2, "Стамбул поднят по тревоге: в лесу видели львицу", "Стамбул, Турция"),
    (S3, "Автомобиль без крыльев и винтов поднялся в воздух", "Чанша, Китай"),
    (S4, "Политика заподозрили в том, что он рептилоид", "Нью-Йорк, США"),
    (S5, "Древний Египет ожил на тридцатиметровых экранах", "Турин, Италия"),
    (S6, "Личные записи папы Франциска: три встречи с дьяволом", "Ватикан"),
]

# области картинки внутри контейнеров (доли кадра источника)
CROP_BOE = (0, 0.382, 1, 0.637)
CROP_IST = (0, 0.435, 1, 0.630)      # плюс плашка euronews и знак DHA сверху
CROP_TUR = (0, 0.373, 1, 0.627)
CROP_NYC = (0, 0.215, 1, 0.72)       # низ с субтитрами срезан
CROP_CAR = (0, 0.11, 1, 0.70)        # знак сверху, английские подписи снизу
CAR_W = 856

OLGA_R = (1276, 100, 560, 315)       # окно Ольги справа сверху
RP = S.RPANEL                        # панель справа под Ольгой (1130, 445, 706, 345)
CH = S.CHIPS                         # ряд чипов под широким окном


# ────────────────────────────────────────────────────────────── общие сборки кадра
def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y)


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


def stinger(img, t, n):
    """отбивка сюжета n поверх кадра в первые 2,4 с сюжета"""
    t0, title, place = STORIES[n - 1]
    return S.over(img, S.story_open(t - t0, n, title, place))


def entry(t, t0, d=0.35):
    return seg(t, t0, t0 + d)


def flash_in(img, t, t0):
    return S.flash(img, seg(t, t0, t0 + 0.14), 0.55)


_VC = {}


def V(name, src, size, crop=None, speed=1.0, src_end=None, cx=0.5, cy=0.5):
    key = (name, src, size, crop, speed, src_end, cx, cy)
    if key not in _VC:
        _VC[key] = C.Vid(name, src, size=size, crop=crop, speed=speed, src_end=src_end, cx=cx, cy=cy, sharpen=0.35)
    return _VC[key]


def wide(t, t0, fr, label, right=(), chips=None, box=S.LSTAGE, olga_box=OLGA_R):
    """широкое окно слева + Ольга справа сверху + слои справа + чипы снизу"""
    img = S.lstage(fr, box, entry(t, t0), label=label)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def rows_by_cues(box, rows, t, cues, px=30, label_px=18):
    """строки фактов появляются каждая на своём якоре"""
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


def line(k, text, x, y, px=34, color=C.GREY, kind="head_l"):
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * smoother(k))
    C.tracked(d, x * C.SS, y * C.SS, text, C.font(kind, px * C.SS), color + (a,), 0.02)
    return C.done(im)


# ────────────────────────────────────────────────────────────── 01 холодный старт
_T_W1, _T_W2, _T_W3, _T_TITLE = q("w1", "британец закопал"), q("w2", "кто переполошил"), q("w3", "какие тайны"), q("title", "Подписывайтесь скорее")
ev(0.3, "rise", -14)
ev(_T_W1, "swoosh"); ev(_T_W2, "swoosh"); ev(_T_W3, "swoosh"); ev(_T_TITLE, "impact", -12)


def sc01(t):
    img = C.studio_bg(t, 1.0)
    ww, wh, y = 580, 326, 330
    xs = [84, 670, 1256]
    teasers = [
        (_T_W1, lambda tt: V("boeing.mov", 29.0, (ww, wh), CROP_BOE).at(tt), "Англия · Боинг в саду", True),
        (_T_W2, lambda tt: V("istanbul.mov", 30.0, (ww, wh), CROP_IST).at(tt), "Стамбул · поиски зверя", True),
        (_T_W3, lambda tt: C.kb(C.foto("pope_book.jpg"), tt, 0.10, 0.5, 0.35, (ww, wh), 8.0), "Ватикан · дневник папы", False),
    ]
    k_title = seg(t, _T_TITLE, _T_TITLE + 1.2)
    k_out = smoother(seg(t, _T_TITLE - 0.3, _T_TITLE + 0.3))
    layers = []
    if k_out < 1:
        kk = seg(t, 0.2, 0.8)
        layers.append(S.alpha(S.kicker_line(kk, "Сегодня в выпуске", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Три истории, которым трудно поверить", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
    for i, (tw, fn, lab, live) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5) * (1 - k_out)
        if k <= 0:
            continue
        fr = fn(max(0.0, t - tw))
        layers.append(S.framed(fr, (xs[i], y, ww, wh), k, r=12, label=lab, live=live, slide=(0, 50)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_out < 1:
        img = S.over(img, S.olga_window(t, seg(t, 0.0, 0.5) * (1 - k_out), box=(1516, 720, 320, 180)))
    if k_title > 0:
        img = S.over(img, S.title_card(k_title))
        img = S.flash(img, seg(t, _T_TITLE, _T_TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────────────────── сюжет 1: Боинг
_T_LT1 = S1 + 5.0
ev(S1, "whoosh", -12); ev(S1 + 0.45, "impact", -10)


def sc02(t):
    img = olga_frame(t, lt=("Британец купил Боинг 737", "не для того, чтобы летать", "Сюжет 1 · Англия"), lt_k=seg(t, _T_LT1, _T_LT1 + 0.6))
    return stinger(img, t, 1)


_T_03 = q("t03", "Житель британского")
_T_F1 = [q("f1a", "тысячи фунтов"), q("f1b", "закопать его"), q("f1c", "яму глубиной"), q("f1d", "подъёмный кран")]
for _x in _T_F1:
    ev(_x, "click", -20)
ev(_T_03, "swoosh", -16)


def sc03(t):
    t0 = _T_03
    fr = V("boeing.mov", 3.0, (1000, 562), CROP_BOE).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Дербишир · Англия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United Kingdom", -1.6, 53.2, 10.5, point=(-1.47, 53.1), label="Дербишир")]
    chips = S.chips_by_cues(CH, [("Цена", "4 000 фунтов"), ("Замысел", "закопать в саду"), ("Котлован", "глубже 4 метров"), ("Техника", "подъёмный кран")], t, _T_F1)
    return wide(t, t0, fr, "Дербишир · Дейв и его Боинг", right, chips)


_T_04 = q("t04", "Вы только посмотрите как этот")
_T_VERT = q("vert", "Причём строго")
ev(_T_04, "swoosh", -16); ev(_T_VERT, "ding", -18)


def sc04(t):
    t0 = _T_04
    fr = V("boeing.mov", 29.0, (1120, 630), CROP_BOE).at(t - t0)
    right = [S.callout(seg(t, _T_VERT, _T_VERT + 0.8), 1130, 560, "90°", "строго вертикально", side="right", length=100),
             S.panel((1276, 445, 560, 200), entry(t, t0, 0.5), title="Последний рейс"),
             S.fact_rows((1296, 505, 520, 120), [("Фюзеляж", "опускают краном в котлован")], t - t0, start=0.4)]
    return wide(t, t0, fr, "Дербишир · последний рейс", right, None, box=S.LSTAGE_BIG)


_T_05 = q("t05", "Но самое интересное")
_T_PLAN = [q("p1", "подземный бар"), q("p2", "комнату для вечеринок"), q("p3", "бункер на"), q("p4", "красную телефонную")]
_T_VHOD = q("vhod", "А вход в это")
for _x in _T_PLAN:
    ev(_x, "click", -20)


def sc05(t):
    rows = [("Под землёй", "бар"), ("Там же", "комната для вечеринок"), ("На случай войны", "бункер"), ("Вход", "красная телефонная будка")]
    k_panel = seg(t, _T_PLAN[0] - 0.6, _T_PLAN[0] - 0.1)
    layers = [S.panel((1276, 120, 560, 560), k_panel, title="План Дейва"),
              rows_by_cues((1296, 190, 520, 480), rows, t, _T_PLAN)]
    kv = seg(t, _T_VHOD, _T_VHOD + 0.5)
    if kv > 0:
        fr = V("boeing.mov", 9.0, (460, 259), CROP_BOE).at(t - _T_VHOD)
        layers.append(S.framed(fr, (84, 330, 460, 259), kv, r=12, label="Будка в саду", slide=(-60, 0)))
    return olga_frame(t, *layers)


_T_06 = q("t06", "Вот это я понимаю предусмотрительный")
_T_SOSED = q("sosed", "Правда представляю лица")
_T_STU = q("stu", "Интересно а стюардессу")
ev(_T_SOSED, "pop", -18)


def sc06(t):
    k = seg(t, _T_SOSED, _T_SOSED + 0.5) * (1 - smoother(seg(t, _T_STU - 0.4, _T_STU)))
    layers = []
    if k > 0:
        fr = V("boeing.mov", 26.0, (560, 315), CROP_BOE).at(t - _T_SOSED)
        layers.append(S.framed(fr, (1276, 380, 560, 315), k, r=12, label="За забором", slide=(60, 0)))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 2: Стамбул
_T_LT2 = q("lt2", "Представляете вечером")
ev(S2, "whoosh", -12); ev(S2 + 0.45, "impact", -10)


def sc07(t):
    img = olga_frame(t, lt=("Львица на вечерней прогулке?", "Стамбул, Турция", "Сюжет 2 · Турция"), lt_k=seg(t, _T_LT2, _T_LT2 + 0.6))
    return stinger(img, t, 2)


_T_08 = q("t08", "Именно там местные")
_T_SNY = q("sny", "сняли на видео")
_T_HISH = q("hish", "опасную хищницу")
ev(_T_08, "swoosh", -16)


def sc08(t):
    t0 = _T_08
    fr = V("istanbul.mov", 0.0, (1000, 562), CROP_IST).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Стамбул · Турция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Turkey", 29.2, 40.6, 7.0, point=(28.97, 41.1), label="Стамбул")]
    chips = S.chips_by_cues(CH, [("На видео", "животное, похожее на львицу"), ("Приняли за", "опасную хищницу")], t, [_T_SNY, _T_HISH])
    return wide(t, t0, fr, "Стамбул · кадры очевидцев", right, chips)


_T_09 = q("t09", "Турецкие власти")
_T_OP = [q("op1", "Мобилизовали жандармов"), q("op2", "подняли беспилотники"), q("op3", "Для посетителей закрыли"), q("op4", "а население призвали")]
_T_54 = q("km54", "площадью", 130)
for _x in _T_OP:
    ev(_x, "click", -20)
ev(_T_54, "rise", -16)


def sc09(t):
    t0 = _T_09
    fr = V("istanbul.mov", 11.0, (1000, 562), CROP_IST).at(t - t0)
    rows = [("Подняты", "жандармы, военные, ветеринары"), ("В воздухе", "беспилотники с тепловизорами"),
            ("Закрыт", "Белградский лес"), ("Жителям", "соблюдать осторожность")]
    right = [S.panel(RP, entry(t, t0, 0.5), title="Белградский лес"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Turkey", 28.95, 41.17, 1.3, point=(28.92, 41.2), label="Белградский лес",
                         zone_r=70 if t >= _T_OP[2] else 0, zone_label="лес закрыт"),
             S.big_number(54, "км²", seg(t, _T_54, _T_54 + 1.2), 584, 420, px=170, label="леса закрыто")]
    chips = S.chips_by_cues(CH, [("Силы", "жандармы · военные · ветеринары"), ("В воздухе", "дроны с тепловизорами"), ("Жителям", "осторожность")], t, [_T_OP[0], _T_OP[1], _T_OP[3]])
    return wide(t, t0, fr, "Стамбул · ночные поиски", right, chips)


_T_10 = q("t10", "Однако почти спустя")
_T_TL = [_T_10, q("tl2", "что специалисты"), q("tl3", "исключили принадлежность")]
_T_KTO = q("kto", "И вот кого именно", 150)
ev(_T_TL[2] + 0.3, "thud", -12)


def sc10(t):
    t0 = _T_10
    fr = V("istanbul.mov", 30.0, (1000, 562), CROP_IST).at(t - t0)
    steps = [("Вечер", "очевидцы снимают «львицу»"), ("Ночь", "жандармы, дроны, лес закрыт"), ("Сутки спустя", "губернатор: не кошачьи")]
    k_tl = sum(seg(t, tc, tc + 0.6) for tc in _T_TL) / 3.0
    right = [S.panel(RP, entry(t, t0, 0.5), title="Как это было"),
             S.timeline((1170, 590, 626, 180), steps, k_tl),
             S.stamp(seg(t, _T_TL[2] + 0.3, _T_TL[2] + 1.0), "не кошачьи", 584, 380, angle=-10, px=84)]
    chips = S.chips_by_cues(CH, [("Вердикт", "не крупные кошачьи"), ("Кто это был", "установить не удалось")], t, [_T_TL[2], _T_KTO])
    return wide(t, t0, fr, "Стамбул · тепловизор", right, chips)


_T_11 = q("t11", "Получается неизвестный")
_T_IT = [_T_11, q("it2", "переполошить весь"), q("it3", "закрыть огромный"), q("it4", "целую армию")]
for _x in _T_IT:
    ev(_x, "tick", -20)


def sc11(t):
    rows = [("Зверь", "один, неизвестный"), ("Переполошен", "весь мегаполис"), ("Закрыт", "огромный лес"), ("Мобилизована", "целая армия специалистов")]
    layers = [S.panel((1276, 120, 560, 560), entry(t, _T_11), title="Итог прогулки"), rows_by_cues((1296, 190, 520, 480), rows, t, _T_IT)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 3: летающий автомобиль
_T_LT3 = q("lt3", "Похоже скоро автомобилистам")
ev(S3, "whoosh", -12); ev(S3 + 0.45, "impact", -10)


def sc12(t):
    img = olga_frame(t, lt=("Автомобиль без крыльев", "первый полёт в Чанше", "Сюжет 3 · Китай"), lt_k=seg(t, _T_LT3, _T_LT3 + 0.6))
    return stinger(img, t, 3)


_T_13 = q("t13", "ноября в китайском")
_T_CAR = [q("c1", "городе Чанша"), q("c2", "первый испытательный"), q("c3", "Причём у него нет"), q("c4", "Подъёмную силу")]
for _x in _T_CAR:
    ev(_x, "click", -20)
ev(_T_13, "swoosh", -16)
CAR_LEFT = (84, 120, 440, 660)
CAR_OLGA = (1396, 120, 440, 248)


def vstage(t, t0, fr, label, left=(), right=(), w=CAR_W, olga_box=CAR_OLGA):
    img = S.vertical_stage(fr, 1.0, x=(W - w) // 2, w=w, label=label)
    img = S.over(img, *[l for l in list(left) + list(right) if l is not None], S.olga_window(t, entry(t, t0), box=olga_box))
    img = chrome(img, t)
    return flash_in(img, t, t0)


def sc13(t):
    t0 = _T_13
    fr = V("car.mp4", 0.0, (CAR_W, H), CROP_CAR, speed=0.5).at(t - t0)
    rows = [("Город", "Чанша, провинция Хунань"), ("Событие", "первый испытательный полёт"),
            ("Конструкция", "ни крыльев, ни винтов"), ("Подъёмная сила", "вентиляторы в корпусе")]
    left = [S.panel(CAR_LEFT, entry(t, t0), title="Чанша · Китай"),
            S.map_panel((100, 180, 408, 260), t - t0, "China", 108.0, 31.0, 40.0, point=(112.94, 28.23), label="Чанша"),
            rows_by_cues((100, 470, 408, 320), rows, t, _T_CAR, px=26)]
    return vstage(t, t0, fr, "Чанша · первый полёт (замедлено)", left)


_T_14 = q("t14", "Вы только посмотрите как это")
_T_N = [q("n150", "разгоняться до"), q("n80", "а на земле"), q("n300", "Заявленный запас")]
for _x in _T_N:
    ev(_x, "rise", -18)


def sc14(t):
    t0 = _T_14
    fr = V("car.mp4", 9.0, (CAR_W, H), CROP_CAR).at(t - t0)
    right = [S.big_number(150, "км/ч", seg(t, _T_N[0], _T_N[0] + 1.0), 1616, 470, px=118, label="в воздухе"),
             S.big_number(80, "км/ч", seg(t, _T_N[1], _T_N[1] + 1.0), 1616, 660, px=118, label="на земле"),
             S.big_number(300, "км", seg(t, _T_N[2], _T_N[2] + 1.0), 1616, 850, px=118, label="запас хода", color=C.BLUE)]
    left = [S.panel((84, 120, 440, 300), entry(t, t0), title="Летающий автомобиль"),
            S.fact_rows((100, 180, 408, 220), [("Испытание", "Чанша, первый полёт"), ("Двигатели", "вентиляторы в корпусе")], t - t0, start=0.4, step=0.8, px=26)]
    return vstage(t, t0, fr, "Чанша · в воздухе", left, right)


_T_15 = q("t15", "Представляете вы стоите")
_T_NEBO = q("nebo", "Главное чтобы потом")
ev(_T_15 + 0.3, "tick", -20); ev(_T_NEBO, "boing", -20)


def sc15(t):
    rows = [("В пробке", 0.04, "0 км/ч"), ("В воздухе", 1.0, "150 км/ч")]
    if t >= _T_NEBO:
        rows.append(("Пробки в небе", 0.3, "?"))
    layers = [S.panel((1276, 120, 560, 420), entry(t, _T_15), title="Пробка или полёт"),
              S.bars((1306, 200, 500, 300), rows, t - _T_15 - 0.3, step=1.2, maxv=1.0)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 4: рептилоид
_T_LT4 = S4 + 4.5
_T_REQ = q("req", "Раньше от политиков")
_T_CHK = [q("ch1", "честности"), q("ch2", "порядочности"), q("ch3", "профессиональной"), q("ch4", "подтверждение принадлежности")]
ev(S4, "whoosh", -12); ev(S4 + 0.45, "impact", -10)
for _x in _T_CHK:
    ev(_x, "click", -20)


def sc16(t):
    layers = []
    if t >= _T_REQ - 0.3:
        items = [("честность", True), ("порядочность", True), ("профпригодность", True), ("принадлежность к людям", None)]
        kk = sum(seg(t, tc, tc + 0.5) for tc in _T_CHK) * 0.5
        layers = [S.panel((1276, 120, 560, 400), seg(t, _T_REQ - 0.3, _T_REQ + 0.2), title="Требования к политику"),
                  S.checklist((1310, 220, 500, 300), items, kk, step=0.5)]
    img = olga_frame(t, *layers, lt=("Джордан Райт", "политик, Нью-Йорк", "Сюжет 4 · США"), lt_k=seg(t, _T_LT4, _T_LT4 + 0.6) * (1 - seg(t, _T_REQ - 0.5, _T_REQ)))
    return stinger(img, t, 4)


_T_17 = q("t17", "В США")
_T_JR = [q("jr1", "32-летний"), q("jr2", "политик Джордан"), q("jr3", "Во время"), q("jr4", "весьма необычно закатил")]
for _x in _T_JR:
    ev(_x, "click", -20)
ev(_T_17, "swoosh", -16)
NYC_BOX = (84, 100, 560, 622)


def sc17(t):
    t0 = _T_17
    fr = V("nyc.mov", 2.6, (560, 622), CROP_NYC, speed=0.65, src_end=12.9).at(t - t0)
    rows = [("Возраст", "32 года"), ("Кто", "политик, Нью-Йорк"), ("Где", "пресс-конференция мэра Зохрана Мамдани"), ("Что", "закатил глаза за спиной мэра")]
    img = S.lstage(fr, NYC_BOX, entry(t, t0), label="Нью-Йорк · пресс-конференция мэра")
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((680, 100, 560, 622), entry(t, t0, 0.5), title="Джордан Райт"),
                 S.map_panel((700, 160, 520, 220), t - t0, "United States of America", -85.0, 38.5, 52.0, point=(-74.0, 40.71), label="Нью-Йорк"),
                 rows_by_cues((700, 410, 520, 320), rows, t, _T_JR, px=26))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_18 = q("t18", "Вы только внимательно")
_T_REPT = q("rept", "настоящий рептилоид")
_T_SEE = q("see", "Ну что разглядели")
ev(_T_18, "glitch", -16); ev(_T_REPT, "thud", -12)


def sc18(t):
    t0 = _T_18
    box = (84, 90, 900, 700)
    fr = V("nyc.mov", 9.8, (900, 700), (0.08, 0.215, 0.92, 0.5), speed=0.3, src_end=12.9).at(t - t0)
    img = S.lstage(fr, box, entry(t, t0), label="Повтор · замедлено в 3 раза")
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * seg(t, t0, t0 + 0.4))
    d.rounded_rectangle([824 * C.SS, 110 * C.SS, 968 * C.SS, 150 * C.SS], radius=6 * C.SS, fill=C.RED + (a,))
    C.tracked(d, 896 * C.SS, 139 * C.SS, "ПОВТОР", C.font("head", 28 * C.SS), C.WHITE + (a,), 0.16, "ms")
    img = S.over(img, C.done(im))
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((1130, 445, 706, 300), seg(t, _T_SEE, _T_SEE + 0.4), title="Что увидели в сети"),
                 S.fact_rows((1150, 515, 666, 200), [("Версия конспирологов", "рептилоид потерял контроль над обликом")], t, start=_T_REPT - 1.0, step=1, px=28),
                 S.stamp(seg(t, _T_REPT, _T_REPT + 0.7), "рептилоид?", 534, 440, angle=-14, px=96))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_19 = q("t19", "Кадры разлетелись")
_T_Q1 = q("q1", "что Райт был")
_T_Q2 = q("q2", "Он заявил что лично")
ev(_T_Q1, "pop", -18); ev(_T_Q2, "pop", -18)


def sc19(t):
    layers = []
    k1 = seg(t, _T_Q1, _T_Q1 + 1.2) * (1 - smoother(seg(t, _T_Q2 - 0.4, _T_Q2)))
    k2 = seg(t, _T_Q2, _T_Q2 + 1.2)
    if k1 > 0:
        layers.append(S.alpha(S.quote_card((1200, 150, 636, 330), "Джордан Райт", "политик, Нью-Йорк", "Публично опроверг домыслы о своей нечеловеческой природе.", k1, glyph=False, title="Ответ"), k1))
    if k2 > 0:
        layers.append(S.quote_card((1200, 150, 636, 380), "Отец Джордана Райта", "по его словам", "Лично присутствовал при рождении сына и совершенно точно знает, что это человек.", k2, glyph=False, title="Свидетель"))
    return olga_frame(t, *layers)


_T_20 = q("t20", "Такими темпами")
_T_SPR = [q("sp1", "декларацию о доходах"), q("sp2", "хвост"), q("sp3", "чешуя")]
for _x in _T_SPR:
    ev(_x, "click", -20)


def sc20(t):
    items = [("декларация о доходах", True), ("хвост", False), ("чешуя", False)]
    kk = sum(seg(t, tc, tc + 0.5) for tc in _T_SPR) * 0.5
    layers = [S.panel((1276, 120, 560, 330), seg(t, _T_SPR[0] - 0.8, _T_SPR[0] - 0.3), title="Для вступления в должность"),
              S.checklist((1310, 220, 500, 230), items, kk, step=0.5)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 5: Турин
_T_YEARS = q("years", "перенестись на несколько")
_T_LT5 = q("lt5", "А вы бы хотели")
ev(S5, "whoosh", -12); ev(S5 + 0.45, "impact", -10); ev(_T_YEARS, "rise", -14)


def sc21(t):
    k_cnt = seg(t, _T_YEARS - 0.2, _T_YEARS + 2.6)
    k_hide = smoother(seg(t, _T_LT5 - 0.3, _T_LT5 + 0.1))
    if k_cnt > 0 and k_hide < 1:
        bg = C.studio_bg(t, 0.3)
        img = S.over(bg, S.big_number(5000, "лет назад", k_cnt, W * 0.42, H * 0.5, px=220, color=C.WHITE, label="перенесёмся", fmt="{:,.0f}"),
                     S.olga_window(t, 1.0, box=OLGA_R))
        img = chrome(img, t)
        if k_hide > 0:
            img = Image.blend(img.convert("RGB"), olga_frame(t).convert("RGB"), k_hide).convert("RGBA")
    else:
        img = olga_frame(t, lt=("Древний Египет ожил", "Египетский музей, Турин", "Сюжет 5 · Италия"), lt_k=seg(t, _T_LT5 + 0.3, _T_LT5 + 0.9))
    return stinger(img, t, 5)


_T_22 = q("t22", "Так вот теперь")
_T_TUR = [q("tu1", "В итальянском Турине"), q("tu2", "знаменитом Египетском"), q("tu3", "Здесь установили")]
_T_30 = q("m30", "около 30")
for _x in _T_TUR:
    ev(_x, "click", -20)
ev(_T_30, "rise", -16); ev(_T_22, "swoosh", -16)


def sc22(t):
    t0 = _T_22
    fr = V("turin.mov", 0.0, (1000, 562), CROP_TUR).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Турин · Италия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Italy", 11.0, 43.0, 16.0, point=(7.68, 45.07), label="Турин"),
             S.big_number(30, "метров", seg(t, _T_30, _T_30 + 1.0), 584, 420, px=170, label="длина экранов")]
    chips = S.chips_by_cues(CH, [("Город", "Турин"), ("Музей", "Египетский музей"), ("Экраны", "шесть, около 30 метров")], t, _T_TUR)
    return wide(t, t0, fr, "Турин · Египетский музей", right, chips)


_T_23 = q("t23", "Благодаря масштабным")
_T_OZH = q("ozh", "словно оживают")
_T_POGR = q("pogr", "погружаются в атмосферу")
ev(_T_23, "swoosh", -16)


def sc23(t):
    t0 = _T_23
    fr = V("turin.mov", 16.0, (1120, 630), CROP_TUR, speed=0.7).at(t - t0)
    right = [S.panel((1276, 445, 560, 300), entry(t, t0, 0.5), title="Как это работает"),
             rows_by_cues((1296, 505, 520, 220), [("Проекции и звук", "артефакты оживают"), ("Эффект", "погружение в исчезнувший мир")], t, [_T_OZH, _T_POGR], px=26)]
    return wide(t, t0, fr, "Турин · иммерсивная экспозиция", right, None, box=S.LSTAGE_BIG)


_T_24 = q("t24", "Самое удивительное")
_T_12 = q("sm12", "12 сантиметров")
_T_VAZ = q("vaz", "Представляете маленькая")
_T_CIV = q("civ", "историю целой")
ev(_T_12, "sparkle", -16)


def sc24(t):
    t0 = _T_24
    fr = V("turin.mov", 3.5, (1000, 562), CROP_TUR, speed=0.3).at(t - t0)
    rows = [("Экран", 1.0, "30 м"), ("Сосуд", 0.004, "12 см")]
    right = [S.panel(RP, entry(t, t0, 0.5), title="Масштаб"),
             S.bars((1160, 510, 646, 240), rows, t - _T_12 + 0.6, step=0.9, maxv=1.0),
             S.big_number(12, "см", seg(t, _T_12, _T_12 + 1.0), 584, 420, px=170, label="высота сосуда", color=C.BLUE)]
    chips = S.chips_by_cues(CH, [("Начало пути", "крошечный древний сосуд"), ("Возраст", "тысячи лет"), ("Рассказывает", "историю цивилизации")], t, [_T_24 + 0.5, _T_VAZ, _T_CIV])
    return wide(t, t0, fr, "Турин · древний сосуд", right, chips)


_T_25 = q("t25", "Причём при создании")
_T_HOW = [q("h1", "искусственный интеллект"), q("h2", "как менялся климат"), q("h3", "бесплатные вечерние")]
_T_OST = q("ost", "Осталось только")
for _x in _T_HOW:
    ev(_x, "click", -20)


def sc25(t):
    rows = [("Технология", "искусственный интеллект"), ("Данные", "климат и природа Древнего Египта"), ("Вход", "бесплатные вечерние посещения")]
    k_out = 1 - smoother(seg(t, _T_OST - 0.4, _T_OST))
    layers = []
    if k_out > 0:
        layers = [S.alpha(S.panel((1276, 120, 560, 440), seg(t, _T_HOW[0] - 0.8, _T_HOW[0] - 0.3), title="Как это сделано"), k_out),
                  S.alpha(rows_by_cues((1296, 190, 520, 360), rows, t, _T_HOW), k_out)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 6: дневник папы
_T_LT6 = q("lt6", "Оказывается покойный")
ev(S6, "whoosh", -12); ev(S6 + 0.45, "impact", -10)


def sc26(t):
    img = olga_frame(t, lt=("Дневник папы Франциска", "личные записи 1992–2024", "Сюжет 6 · Ватикан"), lt_k=seg(t, _T_LT6, _T_LT6 + 0.6))
    return stinger(img, t, 6)


_T_27 = q("t27", "ноября вышла книга")
_T_BK = [_T_27 + 0.2, q("bk2", "1992"), q("bk3", "Издание подготовил"), q("bk4", "с разрешения")]
for _x in _T_BK:
    ev(_x, "click", -20)
ev(_T_27, "swoosh", -16)


def sc27(t):
    t0 = _T_27
    pic = C.kb(C.foto("pope_book.jpg"), t - t0, 0.12, 0.5, 0.3, (860, 655), 18.0)
    rows = [("Вышла", "книга личных записей"), ("Период записей", "1992 — 2024"), ("Составитель", "кардинал Виктор Мануэль Фернандес"), ("Разрешение", "папа Лев XIV")]
    img = S.lstage(pic, (84, 100, 860, 655), entry(t, t0), label="Издание Ватикана", live=False)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((1000, 445, 836, 345), entry(t, t0, 0.6), title="Дневник папы Франциска"),
                 rows_by_cues((1020, 515, 380, 260), rows[:2], t, _T_BK[:2], px=28),
                 rows_by_cues((1420, 515, 400, 260), rows[2:], t, _T_BK[2:], px=24))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_28 = q("t28", "И вот что особенно")
_T_TRI = q("tri", "три случая")
_T_DEV = q("dev", "встречи с дьяволом")
_T_CHILE = q("chile", "Одно из таких")
ev(_T_TRI, "tick", -16); ev(_T_TRI + 0.9, "tick", -16); ev(_T_TRI + 1.8, "tick", -16); ev(_T_CHILE, "ding", -18)


def sc28(t):
    t0 = _T_28
    bg = C.studio_bg(t, 0.0)
    pic = C.fade(C.cover(C.foto("pope_book.jpg"), (W, H), 0.5, 0.3), 0.18).convert("RGBA")
    img = S.over(bg, S.alpha(pic, 0.6))
    img = S.over(img, S.kicker_line(seg(t, t0, t0 + 0.5), "В записях понтифика", x=84, y=150),
                 S.num_list((84, 200, 760, 400), ["случай первый", "случай второй", "случай третий"], t - _T_TRI, step=0.9),
                 line(seg(t, _T_DEV, _T_DEV + 0.5), "которые он сам воспринимал как встречи с дьяволом", 84, 580),
                 S.map_panel((1000, 100, 836, 420), t - _T_CHILE, "Chile", -68.0, -30.0, 70.0, point=(-70.65, -33.45), label="Чили · 2016") if t >= _T_CHILE else None,
                 S.olga_window(t, entry(t, t0), box=(1276, 560, 560, 315)))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_29 = q("t29", "В своих записях")
_T_12Y = q("y12", "который на протяжении")
_T_SOGL = q("sogl", "Согласитесь")
ev(_T_29, "pop", -18); ev(_T_12Y, "rise", -16)


def sc29(t):
    layers = []
    kq = seg(t, _T_29, _T_29 + 1.4) * (1 - smoother(seg(t, _T_SOGL - 0.4, _T_SOGL)))
    if kq > 0:
        layers.append(S.alpha(S.quote_card((1200, 150, 636, 400), "Папа Франциск", "личные записи", "Обращался к образу врат ада, осмысливая масштабы насилия со стороны духовенства.", kq, glyph=True, title="Из дневника"), kq))
    layers.append(S.big_number(12, "лет", seg(t, _T_12Y, _T_12Y + 1.0), 1520, 400, px=170, label="во главе церкви"))
    return olga_frame(t, *layers)


_T_30 = q("t30", "Интересно какие")


def sc30(t):
    return olga_frame(t)


# ────────────────────────────────────────────────────────────── финал
_T_REC = [q("r1", "слетали в прошлое"), q("r2", "заглянули в будущее"), q("r3", "коснулись")]
_T_LIKE = q("like", "Ставьте лайк")
_T_COMM = q("comm", "пишите")
_T_SUB = q("sub", "подписывайтесь на канал")
_T_BYE = q("bye", "До скорого")
for _x in _T_REC:
    ev(_x, "pop", -18)
ev(_T_LIKE, "ding", -16); ev(_T_COMM, "ding", -16); ev(_T_SUB, "ding", -16); ev(_T_BYE + 0.4, "whoosh", -14)


def sc31(t):
    layers = []
    k_out = 1 - smoother(seg(t, _T_LIKE - 0.4, _T_LIKE))
    if k_out > 0:
        wins = [("turin.mov", 10.0, CROP_TUR, "прошлое"), ("car.mp4", 12.0, (0, 0.3, 1, 0.7), "будущее"), (None, 0, None, "Ватикан")]
        for i, (nm, src, cr, lab) in enumerate(wins):
            k = seg(t, _T_REC[i], _T_REC[i] + 0.5) * k_out
            if k <= 0:
                continue
            box = (1436, 100 + i * 241, 400, 225)
            fr = V(nm, src, (400, 225), cr).at(t - _T_REC[i]) if nm else C.cover(C.foto("pope_book.jpg"), (400, 225), 0.5, 0.3)
            layers.append(S.framed(fr, box, k, r=10, label=lab, live=bool(nm), slide=(60, 0)))
    items = [("Лайк", C.RED), ("Комментарий", C.BLUE), ("Подписка", C.RED)]
    ks = [seg(t, _T_LIKE, _T_LIKE + 0.5), seg(t, _T_COMM, _T_COMM + 0.5), seg(t, _T_SUB, _T_SUB + 0.5)]
    kk = sum(ks) * 0.6
    if kk > 0:
        layers.append(S.pills(kk, items, cy=H - S.TICKER_H - 250, step=0.6))
    img = olga_frame(t, *layers)
    k_end = seg(t, _T_BYE + 0.5, END - 0.1)
    if k_end > 0:
        fin = S.over(C.studio_bg(t, 0.8), S.title_card(1.0, small="До встречи завтра"))
        img = Image.blend(img.convert("RGB"), fin.convert("RGB"), smoother(k_end)).convert("RGBA")
    return img


# ────────────────────────────────────────────────────────────── список сцен
_B = [
    ("01", 0.0, sc01), ("02", S1, sc02), ("03", _T_03, sc03), ("04", _T_04, sc04), ("05", _T_05, sc05), ("06", _T_06, sc06),
    ("07", S2, sc07), ("08", _T_08, sc08), ("09", _T_09, sc09), ("10", _T_10, sc10), ("11", _T_11, sc11),
    ("12", S3, sc12), ("13", _T_13, sc13), ("14", _T_14, sc14), ("15", _T_15, sc15),
    ("16", S4, sc16), ("17", _T_17, sc17), ("18", _T_18, sc18), ("19", _T_19, sc19), ("20", _T_20, sc20),
    ("21", S5, sc21), ("22", _T_22, sc22), ("23", _T_23, sc23), ("24", _T_24, sc24), ("25", _T_25, sc25),
    ("26", S6, sc26), ("27", _T_27, sc27), ("28", _T_28, sc28), ("29", _T_29, sc29), ("30", _T_30, sc30),
    ("31", S7, sc31),
]

SCENES = []
for i, (sid, t0, fn) in enumerate(_B):
    t1 = _B[i + 1][1] if i + 1 < len(_B) else END
    f0, f1 = int(round(t0 * C.FPS)), int(round(t1 * C.FPS))
    SCENES.append({"id": sid, "t0": f0 / C.FPS, "t1": f1 / C.FPS, "f0": f0, "f1": f1, "fn": fn})
BY_ID = {s["id"]: s for s in SCENES}


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец", END, "событий звука:", len(EVENTS))
