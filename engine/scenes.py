#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка «ОЛЬГА Дайджест · НОВОСТИ НЕДЕЛИ 1»: 15 лучших сюжетов за 23/24/26-11 на одной шкале.

Мастер-дорожка golos/olga.mp3 и archiv/olga.mov — склейка фрагментов трёх записей ведущей
(порядок и границы — НОВОСТИ НЕДЕЛИ 1/СБОР-ЧИТАТЬ-ПЕРВЫМ.md). Каждая сцена — (id, t0, fn);
fn(t) получает МАСТЕР-время и рисует кадр 1920×1080. Якоря — по словам речи (core.cue),
всегда с after=начало сюжета, потому что одинаковые фразы повторяются в разных днях.

Вставки (archiv/): luna, dron, zhenshchiny, pogonya, vip, poezda, aerotaxi, ulitki, utki,
kanat, deputat — горизонтальная или вертикальная картинка внутри контейнеров, чёрные поля и
чужие знаки срезаны crop долями кадра; фото konusy1/konusy2/papa_cnn/pope_book.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "Гималаи: над вершинами взошла Бобровая суперлуна",
    "Мичиган: дрон Amazon с шампунем рухнул на крышу гаража",
    "Индия: три женщины остановили колонну мотоциклистов",
    "Тулуза: полицейский угнал велосипед ради погони",
    "Калифорния: семейная банда ограбила 36 поездов",
    "Аризона: двухлетняя девочка выжила ночью в пустыне",
    "Токио: метр территории разыграли перетягиванием каната",
    "Ватикан: дневники папы Франциска — три встречи с дьяволом",
    "Лучшее за неделю — все истории в одном выпуске",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


S1 = q("s1", "Мы с вами привыкли")
S2 = q("s2", "А вот некоторым американцам", S1)
S3 = q("s3", "Вот и бывают женщины", S2)
S4 = q("s4", "Ну что друзья мои по ходу", S3)
S5 = q("s5", "А в Индии полицейские", S4)
S6 = q("s6", "Перенесемся в Америку", S5)
S7 = q("s7", "Ну что ж друзья мои посмотрите", S6)
S8 = q("s8", "А сейчас я вас познакомлю", S7)
S9 = q("s9", "А следующее наше", S8)
S10 = q("s10", "А вот история которая заставила", S9)
S11 = q("s11", "Ну а теперь немного отвлечемся", S10)
S12 = q("s12", "Когда я училась в школе", S11)
S13 = q("s13", "А теперь перенесемся к истории", S12)
S14 = q("s14", "Вот это я понимаю ушли", S13)
S15 = q("s15", "Ну и напоследок", S14)
S16 = q("s16", "Ну что друзья вот такой у нас", S15)
END = C.master_dur()

STORIES = [
    (S1, "Над Гималаями взошла Бобровая суперлуна", "Индия"),
    (S2, "Дрон Amazon с шампунем рухнул на крышу гаража", "Мичиган, США"),
    (S3, "Три женщины остановили колонну мотоциклистов", "Индия"),
    (S4, "Полицейский угнал велосипед ради погони", "Тулуза, Франция"),
    (S5, "Почётный караул достался не тому гостю", "Сахаранпур, Индия"),
    (S6, "Семейная банда грабила товарные поезда", "Калифорния, США"),
    (S7, "Аэротакси без пилота подняло человека в небо", "Китай"),
    (S8, "Улитки, которые виляют хвостом", "Южная Африка"),
    (S9, "Кошка сорвала вылет самолёта", "Бостон, США"),
    (S10, "Двухлетняя девочка выжила ночью в пустыне", "Аризона, США"),
    (S11, "Утки прыгнули в замёрзший пруд", "Начало зимы"),
    (S12, "Метр земли разыграли перетягиванием каната", "Токио, Япония"),
    (S13, "Дневники папы Франциска: три встречи с дьяволом", "Ватикан"),
    (S14, "Депутат сделал предложение в зале парламента", "Австралия"),
    (S15, "Говорящие конусы для незрячих футболисток", "Аргентина"),
]

# области картинки внутри контейнеров (доли кадра источника); чужие знаки срезаны
CROP_LUNA = (0, 0.210, 1, 0.788)
CROP_DRON = (0, 0.425, 1, 0.613)        # подпись автора сверху срезана
CROP_ZHEN = (0, 0.224, 1, 0.778)
CROP_POG = (0, 0.340, 0.86, 0.780)      # значок издания сверху и иконки соцсети справа срезаны
CROP_VIP = (0, 0.382, 0.82, 0.618)      # знак агентства справа срезан
CROP_AERO = (0, 0.387, 1, 0.613)
CROP_KANAT = (0, 0.396, 1, 0.606)
CROP_DEP = (0.021, 0.238, 0.99, 0.72)  # титр снизу срезан; первые 12 с клипа не брать — там знак телеканала и подписи
CROP_PAPA = (0.04, 0.35, 0.96, 0.69)    # только иллюстрация, без шапки сайта и белой полосы снизу

OLGA_R = (1276, 100, 560, 315)          # окно Ольги справа сверху
RP = S.RPANEL                           # панель справа под Ольгой (1130, 445, 706, 345)
CH = S.CHIPS                            # ряд чипов под широким окном
V_W = 760                               # ширина вертикальной сцены для портретных вставок
V_LEFT = (84, 120, 440, 660)
V_OLGA = (1396, 120, 440, 248)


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
    """отбивка сюжета n поверх кадра в первые 2,4 с сюжета (заодно прячет склейку записи)"""
    t0, title, place = STORIES[n - 1]
    img = S.over(img, S.story_open(t - t0, n, title, place))
    return S.flash(img, seg(t, t0, t0 + 0.12), 0.5)


def entry(t, t0, d=0.35):
    return seg(t, t0, t0 + d)


def flash_in(img, t, t0):
    return S.flash(img, seg(t, t0, t0 + 0.14), 0.55)


_VC = {}


def V(name, src, size, crop=None, speed=1.0, src_end=None, cx=0.5, cy=0.5, loop=False):
    key = (name, src, size, crop, speed, src_end, cx, cy, loop)
    if key not in _VC:
        _VC[key] = C.Vid(name, src, size=size, crop=crop, speed=speed, src_end=src_end, cx=cx, cy=cy,
                         sharpen=0.35, enhance=(1.12, 1.06), loop=loop)
    return _VC[key]


def wide(t, t0, fr, label, right=(), chips=None, box=S.LSTAGE, olga_box=OLGA_R):
    """широкое окно слева + Ольга справа сверху + слои справа + чипы снизу"""
    img = S.lstage(fr, box, entry(t, t0), label=label)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def vstage(t, t0, fr, label, left=(), right=(), w=V_W, olga_box=V_OLGA, live=True):
    """вертикальная вставка по центру на размытой заливке + панель слева + Ольга справа"""
    img = S.vertical_stage(fr, 1.0, x=(W - w) // 2, w=w, label=label, live=live)
    img = S.over(img, *[l for l in list(left) + list(right) if l is not None], S.olga_window(t, entry(t, t0), box=olga_box))
    img = chrome(img, t)
    return flash_in(img, t, t0)


def vstage_box(t, t0, fr, label, box, left=(), right=(), olga_box=V_OLGA):
    """как vstage, но окно не во всю высоту — для мелких портретных исходников"""
    base = S.blur_fill(fr)
    img = S.over(base, S.framed(fr, box, 1.0, r=10, border=C.LINE, label=label, live=True))
    img = S.over(img, *[l for l in list(left) + list(right) if l is not None], S.olga_window(t, entry(t, t0), box=olga_box))
    img = chrome(img, t)
    return flash_in(img, t, t0)


def chips_y(box):
    return (84, box[1] + box[3] + 38, 1000, 60)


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


def foto_crop(name, frac):
    """фото, обрезанное долями кадра (x0, y0, x1, y1) — чтобы в кадр не попала шапка сайта"""
    key = (name, frac)
    if key not in _FC:
        im = C.foto(name)
        w, h = im.size
        _FC[key] = im.crop((int(w * frac[0]), int(h * frac[1]), int(w * frac[2]), int(h * frac[3])))
    return _FC[key]


_FC = {}


def badge(k, text, x, y, w=150, color=C.RED):
    """маленькая красная плашка с надписью (ПОВТОР, БЕЗ КОММЕНТАРИЕВ и т.п.)"""
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * seg(k, 0, 1))
    d.rounded_rectangle([x * C.SS, y * C.SS, (x + w) * C.SS, (y + 40) * C.SS], radius=6 * C.SS, fill=color + (a,))
    C.tracked(d, (x + w / 2) * C.SS, (y + 29) * C.SS, text, C.font("head", 24 * C.SS), C.WHITE + (a,), 0.14, "ms")
    return C.done(im)


# ────────────────────────────────────────────────────────────── 01 холодный старт
_T_W1, _T_W2, _T_W3 = q("w1", "удивляться"), q("w2", "радоваться"), q("w3", "хвататься")
_T_TITLE = q("title", "Подписывайтесь скорее")
ev(0.3, "rise", -24)
ev(_T_W1, "swoosh"); ev(_T_W2, "swoosh"); ev(_T_W3, "swoosh"); ev(_T_TITLE, "impact", -12)


def sc01(t):
    img = C.studio_bg(t, 1.0)
    ww, wh, y = 580, 326, 330
    xs = [84, 670, 1256]
    teasers = [
        (_T_W1, lambda tt: V("luna.mov", 6.0, (ww, wh), CROP_LUNA, cy=0.35).at(tt), "Гималаи · суперлуна"),
        (_T_W2, lambda tt: V("pogonya.mov", 14.0, (ww, wh), CROP_POG, cy=0.4).at(tt), "Тулуза · погоня"),
        (_T_W3, lambda tt: V("dron.mov", 6.0, (ww, wh), CROP_DRON).at(tt), "Мичиган · дрон на крыше"),
    ]
    k_title = seg(t, _T_TITLE, _T_TITLE + 1.2)
    k_out = smoother(seg(t, _T_TITLE - 0.3, _T_TITLE + 0.3))
    layers = []
    if k_out < 1:
        kk = seg(t, 0.2, 0.8)
        layers.append(S.alpha(S.kicker_line(kk, "Лучшее за неделю", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Пятнадцать историй, которые стоит увидеть", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
    for i, (tw, fn, lab) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5) * (1 - k_out)
        if k <= 0:
            continue
        fr = fn(max(0.0, t - tw))
        layers.append(S.framed(fr, (xs[i], y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_out < 1:
        img = S.over(img, S.olga_window(t, seg(t, 0.0, 0.5) * (1 - k_out), box=(1516, 720, 320, 180)))
    if k_title > 0:
        img = S.over(img, S.title_card(k_title, small="Лучшие новости недели"))
        img = S.flash(img, seg(t, _T_TITLE, _T_TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────────────────── сюжет 1: суперлуна
_T_LT1 = S1 + 3.5
ev(S1, "whoosh", -12); ev(S1 + 0.45, "impact", -10)


def sc02(t):
    img = olga_frame(t, lt=("Восход Бобровой суперлуны", "Гималаи, Индия", "Сюжет 1 · Индия"), lt_k=seg(t, _T_LT1, _T_LT1 + 0.6))
    return stinger(img, t, 1)


_T_03 = q("t03", "Жителю индийского штата", S1)
_T_L1 = [q("l1a", "соснеженных", S1), q("l1b", "просто полюбуйтесь", S1)]
_T_L2M = q("l2m", "2 миллиона", S1)
_T_POD = q("pod", "поднять голубу", S1)
for _x in _T_L1:
    ev(_x, "click", -20)
ev(_T_03, "swoosh", -16); ev(_T_L2M, "rise", -16)


def sc03(t):
    t0 = _T_03
    fr = V("luna.mov", 0.0, (V_W, H), CROP_LUNA, speed=0.85).at(t - t0)
    rows = [("Вершины", "Панчачули, Гималаи"), ("Явление", "Бобровая суперлуна")]
    left = [S.panel(V_LEFT, entry(t, t0), title="Индия · Гималаи"),
            S.map_panel((100, 180, 408, 260), t - t0, "India", 79.5, 24.0, 30.0, point=(80.2, 30.2), label="Панчачули"),
            rows_by_cues((100, 470, 408, 200), rows, t, _T_L1, px=26),
            S.big_number(2000000, "просмотров", seg(t, _T_L2M, _T_L2M + 1.2), 304, 820, px=86, label="набрал ролик", fmt="{:,.0f}")]
    return vstage(t, t0, fr, "Гималаи · восход суперлуны", left)


# ────────────────────────────────────────────────────────────── сюжет 2: дрон Amazon
_T_LT2 = q("lt2", "Представляете друзья мои насколько", S2)
ev(S2, "whoosh", -12); ev(S2 + 0.45, "impact", -10)


def sc04(t):
    img = olga_frame(t, lt=("Доставка шампуня дроном", "закончилась на крыше гаража", "Сюжет 2 · США"), lt_k=seg(t, _T_LT2, _T_LT2 + 0.6))
    return stinger(img, t, 2)


_T_05 = q("t05", "В американском штате", S2)
_T_D = [q("d1", "38 килограмм", S2), q("d2", "зацепился", S2), q("d3", "потерял пропеллер", S2), q("d4", "рухнул на крышу", S2)]
_T_D38 = _T_D[0]
for _x in _T_D:
    ev(_x, "click", -20)
ev(_T_05, "swoosh", -16); ev(_T_D[3] + 0.2, "thud", -12)
DRON_BOX = (84, 100, 1000, 417)


def sc05(t):
    t0 = _T_05
    fr = V("dron.mov", 0.0, (1000, 417), CROP_DRON, speed=0.7, src_end=19.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Мичиган · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -88.0, 40.5, 24.0, point=(-84.5, 43.0), label="Мичиган")]
    chips = S.chips_by_cues(chips_y(DRON_BOX), [("Груз", "38 кг"), ("Зацепил", "интернет-кабель"), ("Потерял", "пропеллер"), ("Упал", "на крышу гаража")], t, _T_D)
    return wide(t, t0, fr, "Мичиган · доставка пошла не по плану", right, chips, box=DRON_BOX)


_T_06 = q("t06", "В результате пострадала", S2)
_T_AMZ = [q("am1", "пообещал оплатить", S2), q("am2", "подарочную карту", S2), q("am3", "К счастью из людей", S2)]
_T_100 = q("usd100", "100 долларов", S2)
for _x in _T_AMZ:
    ev(_x, "click", -20)
ev(_T_100, "rise", -16)


def sc06(t):
    t0 = _T_06
    fr = V("dron.mov", 2.0, (1000, 417), CROP_DRON, speed=0.85, src_end=19.0).at(t - t0)
    rows = [("Ремонт крыши", "оплатит Amazon"), ("Соседям", "подарочная карта"), ("Люди", "никто не пострадал")]
    right = [S.panel(RP, entry(t, t0, 0.5), title="Что сделал Amazon"),
             rows_by_cues((1150, 505, 400, 260), rows, t, _T_AMZ, px=26),
             S.big_number(100, "$", seg(t, _T_100, _T_100 + 1.0), 1690, 640, px=110, label="карта", color=C.BLUE)]
    return wide(t, t0, fr, "Мичиган · последствия", right, None, box=DRON_BOX)


_T_07 = q("t07", "И вот вообще", S2)
_T_PR = [q("pr1", "роботы", S2), q("pr2", "автомобили без водителя", S2), q("pr3", "Нас просто ставят", S2)]
_T_PRG = q("prg", "Я конечно не против", S2)
for _x in _T_PR:
    ev(_x, "tick", -20)
ev(_T_PRG, "pop", -18)


def sc07(t):
    rows = [("Роботы", "и беспилотники"), ("Автомобили", "без водителя"), ("Нас", "просто ставят перед фактом")]
    k_out = 1 - smoother(seg(t, _T_PRG - 0.4, _T_PRG))
    layers = []
    if k_out > 0:
        layers = [S.alpha(S.panel((1276, 120, 560, 440), seg(t, _T_PR[0] - 0.8, _T_PR[0] - 0.3), title="Никто не спрашивает"), k_out),
                  S.alpha(rows_by_cues((1296, 190, 520, 360), rows, t, _T_PR), k_out)]
    kq = seg(t, _T_PRG, _T_PRG + 1.2)
    if kq > 0:
        layers.append(S.quote_card((1200, 150, 636, 300), "Ольга", "ведущая", "Прогресс должен служить человеку, а не превращать его в участника эксперимента.", kq, glyph=True, title="Мнение"))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 3: женщины и мотоциклисты
_T_LT3 = S3 + 4.0
ev(S3, "whoosh", -12); ev(S3 + 0.45, "impact", -10)


def sc08(t):
    img = olga_frame(t, lt=("Три женщины против колонны байкеров", "Индия", "Сюжет 3 · Индия"), lt_k=seg(t, _T_LT3, _T_LT3 + 0.6))
    return stinger(img, t, 3)


_T_09 = q("t09", "В Индии несколько", S3)
_T_ZH = [q("zh1", "пешеходному тротуару", S3), q("zh2", "три дамы", S3), q("zh3", "Мотоциклисты начали сигналить", S3), q("zh4", "даже и не думали", S3)]
_T_NEV = q("nev", "как невозмутимо", S3)
for _x in _T_ZH:
    ev(_x, "click", -20)
ev(_T_09, "swoosh", -16); ev(_T_NEV, "ding", -18)


def sc09(t):
    t0 = _T_09
    fr = V("zhenshchiny.mov", 0.0, (V_W, H), CROP_ZHEN).at(t - t0)
    rows = [("Пробка", "объезжают по тротуару"), ("На пути", "три женщины"), ("Байкеры", "сигналят"), ("Женщины", "не уступают")]
    left = [S.panel(V_LEFT, entry(t, t0), title="Индия · тротуар"),
            S.map_panel((100, 180, 408, 260), t - t0, "India", 79.0, 22.0, 34.0, point=(77.2, 28.6), label="Индия"),
            rows_by_cues((100, 470, 408, 300), rows, t, _T_ZH, px=26)]
    return vstage(t, t0, fr, "Индия · три дамы с железными нервами", left)


_T_10 = q("t10", "Никаких криков", S3)
_T_TRO = q("tro", "Тротуар для пешеходов", S3)
_T_OV = [q("ov1", "разлетелась по интернету", S3), q("ov2", "настоящие овации", S3), q("ov3", "танки", S3)]
_T_BRAVO = q("bravo", "Браво девочки", S3)
for _x in _T_OV:
    ev(_x, "click", -20)
ev(_T_BRAVO, "impact", -14)


def sc10(t):
    t0 = _T_10
    fr = V("zhenshchiny.mov", 8.0, (V_W, H), CROP_ZHEN, speed=0.8).at(t - t0)
    rows = [("Видео", "разлетелось по сети"), ("Пользователи", "устроили овации"), ("Как говорится", "танки грязи не боятся")]
    left = [S.panel((84, 120, 440, 420), seg(t, _T_OV[0] - 0.6, _T_OV[0] - 0.1), title="Реакция сети"),
            rows_by_cues((100, 190, 408, 300), rows, t, _T_OV, px=26),
            S.stamp(seg(t, _T_BRAVO, _T_BRAVO + 0.7), "браво, девочки", 304, 760, angle=-10, px=72)]
    right = [S.callout(seg(t, _T_TRO, _T_TRO + 0.8), 1340, 560, "тротуар", "только для пешеходов", side="right", length=100)]
    return vstage(t, t0, fr, "Индия · замедленно", left, right)


# ────────────────────────────────────────────────────────────── сюжет 4: погоня в Тулузе
_T_LT4 = q("lt4", "Во французской Тулузе", S4)
ev(S4, "whoosh", -12); ev(S4 + 0.45, "impact", -10)


def sc11(t):
    img = olga_frame(t, lt=("GTA по-французски", "полицейский угнал велосипед", "Сюжет 4 · Франция"), lt_k=seg(t, _T_LT4 - 1.0, _T_LT4 - 0.4))
    return stinger(img, t, 4)


_T_12 = q("t12", "уличной демонстрации", S4)
_T_PG = [q("pg1", "бросились в погоню", S4), q("pg2", "оказался слишком", S4), q("pg3", "не пересесть на велосипед", S4), q("pg4", "наотрез", S4)]
_T_GER = q("ger", "Тогда наш герой", S4)
for _x in _T_PG:
    ev(_x, "click", -20)
ev(_T_12, "swoosh", -16); ev(_T_GER, "pop", -18)


def sc12(t):
    t0 = _T_12
    fr = V("pogonya.mov", 0.0, (V_W, H), CROP_POG).at(t - t0)
    rows = [("Повод", "уличная демонстрация"), ("Беглец", "оказался слишком шустрым"), ("Идея", "пересесть на велосипед"), ("Первая дама", "отказала наотрез")]
    left = [S.panel(V_LEFT, entry(t, t0), title="Тулуза · Франция"),
            S.map_panel((100, 180, 408, 260), t - t0, "France", 2.5, 46.5, 12.0, point=(1.44, 43.6), label="Тулуза"),
            rows_by_cues((100, 470, 408, 300), rows, t, _T_PG, px=26)]
    return vstage(t, t0, fr, "Тулуза · камера наблюдения", left)


_T_13 = q("t13", "как все происходило", S4)
_T_HOZ = q("hoz", "на хозяйку велосипеда", S4)
ev(_T_13, "swoosh", -16)


def sc13(t):
    t0 = _T_13
    fr = V("pogonya.mov", 12.0, (V_W, H), CROP_POG).at(t - t0)
    right = [badge(seg(t, t0 + 2.5, t0 + 3.0), "БЕЗ КОММЕНТАРИЕВ", 1396, 400, 260),
             S.callout(seg(t, _T_HOZ, _T_HOZ + 0.8), 1340, 620, "хозяйка", "бежит следом", side="right", length=100)]
    return vstage(t, t0, fr, "Тулуза · погоня целиком", (), right)


_T_14 = q("t14", "Ну как вам такая", S4)
_T_IT4 = [q("it4a", "Полицейский на колесах", S4), q("it4b", "физическая подготовка", S4), q("it4c", "Кстати беглецапы", S4), q("it4d", "двухколесного друга", S4)]
_T_BOEV = q("boev", "вышла женщина спокойно", S4)
for _x in _T_IT4:
    ev(_x, "click", -20)
ev(_T_BOEV, "pop", -18)


def sc14(t):
    rows = [("Полицейский", "на колёсах"), ("Дама", "пешком, не отстаёт"), ("Беглец", "задержан"), ("Велосипед", "вернули хозяйке")]
    layers = [S.panel((1276, 120, 560, 560), seg(t, _T_IT4[0] - 0.6, _T_IT4[0] - 0.1), title="Итог спецоперации"),
              rows_by_cues((1296, 190, 520, 480), rows, t, _T_IT4),
              S.stamp(seg(t, _T_BOEV, _T_BOEV + 0.7), "боевик", 420, 420, angle=-12, px=96)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 5: VIP-путаница
_T_LT5 = q("lt5", "Нет ну вы только представьте", S5)
ev(S5, "whoosh", -12); ev(S5 + 0.45, "impact", -10)


def sc15(t):
    img = olga_frame(t, lt=("Почётный караул не тому гостю", "Сахаранпур, Индия", "Сюжет 5 · Индия"), lt_k=seg(t, _T_LT5, _T_LT5 + 0.6))
    return stinger(img, t, 5)


_T_16 = q("t16", "В индийском городе", S5)
_T_VP = [q("vp1", "ожидали судью", S5), q("vp2", "парадная форма", S5), q("vp3", "почетный караул", S5)]
for _x in _T_VP:
    ev(_x, "click", -20)
ev(_T_16, "swoosh", -16)
VIP_BOX = (84, 100, 860, 546)


def sc16(t):
    t0 = _T_16
    fr = V("vip.mov", 0.0, (860, 546), CROP_VIP).at(t - t0)
    right = [S.panel((1000, 445, 836, 345), entry(t, t0, 0.5), title="Сахаранпур · Индия"),
             S.map_panel((1020, 505, 796, 270), t - t0, "India", 79.0, 24.0, 30.0, point=(77.55, 29.97), label="Сахаранпур")]
    chips = S.chips_by_cues(chips_y(VIP_BOX), [("Ждали", "судью Верховного суда"), ("Форма", "парадная"), ("Строй", "почётный караул")], t, _T_VP)
    return wide(t, t0, fr, "Сахаранпур · встреча по высшему разряду", right, chips, box=VIP_BOX)


_T_17 = q("t17", "вытягиваются по струнке", S5)
_T_NE = q("ne", "совершенно другой человек", S5)
_T_VM = [q("vm1", "Вместо судьи", S5), q("vm2", "спокойно принял", S5)]
for _x in _T_VM:
    ev(_x, "click", -20)
ev(_T_17, "swoosh", -16); ev(_T_NE, "thud", -12)


def sc17(t):
    t0 = _T_17
    fr = V("vip.mov", 8.0, (860, 546), CROP_VIP).at(t - t0)
    rows = [("Из машины вышел", "политик Асадуддин Овайси"), ("Он", "спокойно принял приветствие")]
    right = [S.panel((1000, 445, 836, 345), entry(t, t0, 0.5), title="Маленькая неприятность"),
             rows_by_cues((1020, 515, 796, 240), rows, t, _T_VM, px=28),
             S.stamp(seg(t, _T_NE, _T_NE + 0.7), "не тот гость", 514, 380, angle=-10, px=84)]
    return wide(t, t0, fr, "Сахаранпур · церемония", right, None, box=VIP_BOX)


_T_18 = q("t18", "самое время вспомнить", S5)
_T_CAR = q("tsar", "ненастоящий", S5)
_T_PRV = q("prv", "служебную проверку", S5)
_T_ZACH = q("zach", "Но зачем", S5)
_T_KTO = q("kto5", "кто первый приехал", S5)
ev(_T_CAR, "pop", -18); ev(_T_PRV, "click", -20); ev(_T_KTO, "ding", -18)


def sc18(t):
    layers = []
    kq = seg(t, _T_CAR, _T_CAR + 1.2) * (1 - smoother(seg(t, _T_ZACH + 1.5, _T_ZACH + 2.0)))
    if kq > 0:
        layers.append(S.alpha(S.quote_card((1200, 150, 636, 260), "Иван Васильевич", "классика", "Царь-то ненастоящий!", kq, glyph=True, title="Вспоминается"), kq))
    rows = [("Назначена", "служебная проверка"), ("Выяснить", "как перепутали двух людей"), ("Правило", "кто первый приехал — тому и караул")]
    cues = [_T_PRV, q("vyy", "Теперь предстоит", S5), _T_KTO]
    kp = seg(t, _T_PRV - 0.4, _T_PRV)
    if kp > 0:
        layers += [S.panel((1276, 440, 560, 340), kp, title="Что дальше"), rows_by_cues((1296, 500, 520, 280), rows, t, cues, px=24)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 6: банда грабителей поездов
_T_LT6 = q("lt6", "семейный бизнес", S6)
_T_SEM = q("sem", "сын отец", S6)
ev(S6, "whoosh", -12); ev(S6 + 0.45, "impact", -10); ev(_T_SEM, "pop", -18)


def sc19(t):
    layers = []
    k = seg(t, _T_SEM, _T_SEM + 0.6)
    if k > 0:
        layers = [S.panel((1276, 120, 560, 300), k, title="Семейный подряд"),
                  S.checklist((1310, 200, 500, 200), [("сын", True), ("отец", True), ("два дяди", True)], k * 2, step=0.3)]
    img = olga_frame(t, *layers, lt=("Семейный бизнес — ограбления поездов", "Калифорния, США", "Сюжет 6 · США"), lt_k=seg(t, _T_LT6, _T_LT6 + 0.6))
    return stinger(img, t, 6)


_T_20 = q("t20", "В Калифорнии", S6)
_T_N36 = q("n36", "36 грузовых", S6)
_T_N22 = q("n22", "22 с половиной", S6)
_T_N25 = q("n25", "За два с половиной", S6)
_T_TOV = q("tov", "Брендовые кроссовки", S6)
ev(_T_20, "swoosh", -16); ev(_T_N25, "rise", -18); ev(_T_N36, "rise", -16); ev(_T_N22, "rise", -14); ev(_T_TOV, "click", -20)


def sc20(t):
    t0 = _T_20
    fr = V("poezda.mp4", 0.0, (608, H), None).at(t - t0)
    left = [S.panel(V_LEFT, entry(t, t0), title="Калифорния · США"),
            S.map_panel((100, 180, 408, 260), t - t0, "United States of America", -112.0, 37.5, 30.0, point=(-118.24, 34.05), label="Лос-Анджелес"),
            S.big_number(36, "поездов", seg(t, _T_N36, _T_N36 + 1.0), 304, 560, px=110, label="ограблено"),
            S.big_number(2.5, "года", seg(t, _T_N25, _T_N25 + 1.0), 304, 720, px=80, label="длилось", color=C.BLUE, fmt="{:.1f}")]
    right = [S.big_number(22.5, "млн $", seg(t, _T_N22, _T_N22 + 1.2), 1616, 560, px=118, label="похищено товаров", fmt="{:.1f}"),
             S.chips_by_cues((1340, 700, 496, 120), [("Добыча", "кроссовки, электроника, инструменты")], t, [_T_TOV], px=22)]
    return vstage(t, t0, fr, "Калифорния · кадры ФБР", left, right, w=608)


_T_21 = q("t21", "действовали они", S6)
_T_SH = [q("sh1", "воздушные шланги", S6), q("sh2", "экстренно останавливаться", S6), q("sh3", "вскрывали контейнеры", S6), q("sh4", "перегружали добычу", S6)]
_T_N21 = q("n21", "всего лишь 21", S6)
_T_IMYA = q("imya", "его зовут", S6)
for _x in _T_SH:
    ev(_x, "tick", -20)
ev(_T_N21, "rise", -16)


def sc21(t):
    rows = [("Шаг 1", "перерезали шланги тормозов"), ("Шаг 2", "поезд экстренно останавливался"), ("Шаг 3", "вскрывали контейнеры"), ("Шаг 4", "перегружали в машины")]
    layers = [S.panel((1276, 120, 560, 560), seg(t, _T_SH[0] - 0.8, _T_SH[0] - 0.3), title="Схема ограбления"),
              rows_by_cues((1296, 190, 520, 480), rows, t, _T_SH, px=26),
              S.big_number(21, "год", seg(t, _T_N21, _T_N21 + 1.0), 420, 400, px=150, label="организатору", color=C.RED)]
    k_name = seg(t, _T_IMYA, _T_IMYA + 0.6)
    if k_name > 0:
        layers.append(line(k_name, "Нейтан Энджел", 230, 560, 44, C.WHITE, "head"))
    return olga_frame(t, *layers)


_T_22 = q("t22", "Еще эти товарищи", S6)
_T_SN = [q("sn1", "переписывались", S6), q("sn2", "фотографировали", S6), q("sn3", "снимали свои приключения", S6), q("sn4", "умудрился даже позировать", S6)]
_T_SLAVA = q("slava", "славы хотелось", S6)
for _x in _T_SN:
    ev(_x, "click", -20)
ev(_T_22, "swoosh", -16); ev(_T_SLAVA, "pop", -18)


def sc22(t):
    t0 = _T_22
    fr = V("poezda.mp4", 10.0, (608, H), None).at(t - t0)
    rows = [("Переписка", "в соцсетях"), ("Фото", "награбленного"), ("Видео", "своих ограблений"), ("Один", "позировал прямо в контейнере")]
    left = [S.panel(V_LEFT, entry(t, t0), title="Что у людей в голове"),
            rows_by_cues((100, 190, 408, 400), rows, t, _T_SN, px=26),
            S.stamp(seg(t, _T_SLAVA, _T_SLAVA + 0.7), "славы хотелось", 304, 720, angle=-10, px=64)]
    return vstage(t, t0, fr, "Калифорния · снято самими грабителями", left, w=608)


_T_23 = q("t23", "Награбленное продавали", S6)
_T_N14 = q("n14", "предъявлены 14", S6)
_T_SROK = q("srok", "огромные тюремные", S6)
_T_POZH = q("pozh", "пожизненное", S6)
_T_SEMYA = q("semya", "семья должна держаться", S6)
ev(_T_N14, "rise", -16); ev(_T_POZH, "thud", -12); ev(_T_SEMYA, "pop", -18)


def sc23(t):
    layers = [S.panel((1276, 120, 560, 400), seg(t, _T_N14 - 0.8, _T_N14 - 0.3), title="Итог следствия"),
              S.big_number(14, "обвиняемых", seg(t, _T_N14, _T_N14 + 1.0), 1556, 300, px=120, label="участников схемы"),
              rows_by_cues((1296, 400, 520, 120), [("Грозит", "вплоть до пожизненного")], t, [_T_POZH], px=28),
              S.stamp(seg(t, _T_SEMYA, _T_SEMYA + 0.7), "вместе до конца", 420, 420, angle=-10, px=80)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 7: аэротакси
_T_LT7 = q("lt7", "Ну и как вам такое", S7)
ev(S7, "whoosh", -12); ev(S7 + 0.45, "impact", -10)
AERO_BOX = (84, 100, 1120, 560)


def sc24(t):
    t0 = S7
    fr = V("aerotaxi.mov", 0.0, (1120, 560), CROP_AERO).at(t - t0)
    right = [badge(seg(t, t0 + 3.4, t0 + 3.9), "БЕЗ КОММЕНТАРИЕВ", 1296, 700, 260)]
    img = S.lstage(fr, AERO_BOX, entry(t, t0 + 2.4), label="Китай · аэротакси без пилота")
    img = S.over(img, S.olga_window(t, entry(t, t0 + 2.4), box=OLGA_R), *right)
    img = chrome(img, t)
    return stinger(img, t, 7)


_T_25 = _T_LT7
_T_AE = [q("ae1", "вообще нет пилота", S7), q("ae2", "забрался в кабину", S7), q("ae3", "доверил свою жизнь", S7), q("ae4", "Аппарат самостоятельно", S7)]
_T_380 = q("m380", "380 метров", S7)
for _x in _T_AE:
    ev(_x, "click", -20)
ev(_T_25, "swoosh", -16); ev(_T_380, "rise", -16)
AERO_BOX2 = (84, 100, 1000, 500)


def sc25(t):
    t0 = _T_25
    fr = V("aerotaxi.mov", 20.0, (1000, 500), CROP_AERO).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Китай · испытания"),
             S.map_panel((1150, 505, 666, 270), t - t0, "China", 110.0, 32.0, 40.0, point=(113.26, 23.13), label="Китай"),
             S.big_number(380, "метров", seg(t, _T_380, _T_380 + 1.0), 584, 380, px=150, label="по маршруту")]
    chips = S.chips_by_cues(chips_y(AERO_BOX2), [("Пилот", "отсутствует"), ("Пассажир", "один смельчак"), ("Доверил жизнь", "электронике"), ("Взлёт", "самостоятельно")], t, _T_AE)
    return wide(t, t0, fr, "Китай · полёт без пилота", right, chips, box=AERO_BOX2)


_T_26 = q("t26", "Представляете сидишь", S7)
_T_KB = [q("kb1", "ни одной живой", S7), q("kb2", "героического", S7), q("kb3", "управление на себя", S7)]
_T_KR = q("kr", "сколько времени понадобится", S7)
_T_ZEM = q("zem", "я лично предпочитаю", S7)
for _x in _T_KB:
    ev(_x, "tick", -20)
ev(_T_ZEM, "pop", -18)


def sc26(t):
    rows = [("Рядом", "ни одной живой души"), ("В кабине", "никакого героического лётчика"), ("Никто не крикнет", "«беру управление на себя»")]
    layers = [S.panel((1276, 120, 560, 460), seg(t, _T_KB[0] - 0.8, _T_KB[0] - 0.3), title="В кабине"),
              rows_by_cues((1296, 190, 520, 380), rows, t, _T_KB, px=24),
              S.stamp(seg(t, _T_ZEM, _T_ZEM + 0.7), "с твёрдой земли", 420, 420, angle=-10, px=80)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 8: улитки
_T_LT8 = q("lt8", "Теперь у нас появились", S8)
ev(S8, "whoosh", -12); ev(S8 + 0.45, "impact", -10)


def sc27(t):
    img = olga_frame(t, lt=("Улитки с собачьими повадками", "Южная Африка", "Сюжет 8 · ЮАР"), lt_k=seg(t, _T_LT8, _T_LT8 + 0.6))
    return stinger(img, t, 8)


_T_28 = q("t28", "в Южной Африке", S8)
_T_UL = [q("ul1", "умеют вилять", S8), q("ul2", "радостные щенки", S8), q("ul3", "даже просвали", S8)]
_T_KRO = q("kro", "как эти крохи", S8)
for _x in _T_UL:
    ev(_x, "click", -20)
ev(_T_28, "swoosh", -16); ev(_T_KRO, "sparkle", -16)


def sc28(t):
    t0 = _T_28
    fr = V("ulitki.mp4", 5.0, (608, H), None, speed=0.8, src_end=25.3).at(t - t0)   # первые 4,6 с — английская подпись
    rows = [("Кто", "моллюски"), ("Умеют", "вилять хвостиком"), ("Прозвище", "хвостовиляющие улитки")]
    left = [S.panel(V_LEFT, entry(t, t0), title="ЮАР · удивительные создания"),
            S.map_panel((100, 180, 408, 260), t - t0, "South Africa", 25.0, -29.0, 16.0, point=(28.0, -26.2), label="ЮАР"),
            rows_by_cues((100, 470, 408, 300), rows, t, _T_UL, px=26)]
    return vstage(t, t0, fr, "Южная Африка · улитка машет хвостом", left, w=608)


_T_29 = q("t29", "Ну разве это не прелесть", S8)
_T_ZA = [q("za1", "ученые пока точно", S8), q("za2", "привлечь партнера", S8)]
_T_TAP = q("tap", "тапочки", S8)
_T_NG = q("ng", "к следующему новому", S8)
for _x in _T_ZA:
    ev(_x, "tick", -20)
ev(_T_TAP, "boing", -20); ev(_T_NG, "pop", -18)


def sc29(t):
    rows = [("Учёные", "пока не знают зачем"), ("Версия", "привлечь партнёра")]
    layers = [S.panel((1276, 120, 560, 320), seg(t, _T_ZA[0] - 0.6, _T_ZA[0] - 0.1), title="Зачем им это?"),
              rows_by_cues((1296, 190, 520, 240), rows, t, _T_ZA, px=26),
              S.stamp(seg(t, _T_NG, _T_NG + 0.7), "к Новому году", 420, 420, angle=-10, px=80)]
    k = seg(t, _T_TAP, _T_TAP + 0.5) * (1 - smoother(seg(t, _T_NG + 1.5, _T_NG + 2.0)))
    if k > 0:
        fr = V("ulitki.mp4", 12.0, (300, 533), None, loop=True).at(t - _T_TAP)
        layers.append(S.framed(fr, (1496, 470, 300, 533), k, r=12, label="Тапочки не принесёт", slide=(60, 0)))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 9: кошка в самолёте
_T_LT9 = q("lt9", "кошкин гуляют", S9)
ev(S9, "whoosh", -12); ev(S9 + 0.45, "impact", -10)


def sc30(t):
    img = olga_frame(t, lt=("Кошка сорвала вылет", "Бостон, США", "Сюжет 9 · США"), lt_k=seg(t, _T_LT9, _T_LT9 + 0.6))
    return stinger(img, t, 9)


_T_31 = q("t31", "В американском Бостоне", S9)
_T_KO = [q("ko1", "Самолет компании", S9), q("ko2", "во Флориду", S9), q("ko3", "Пассажиры пристегнули", S9), q("ko4", "Кошечка каким-то", S9)]
_T_PROH = q("proh", "по проходу гуляет", S9)
for _x in _T_KO:
    ev(_x, "click", -20)
ev(_T_PROH, "boing", -20)


def sc31(t):
    t0 = _T_31
    rows = [("Авиакомпания", "Delta"), ("Рейс", "Бостон — Флорида"), ("Пассажиры", "пристёгнуты, готовы к взлёту"), ("Кошка", "выбралась из переноски")]
    layers = [S.panel((1276, 120, 560, 560), entry(t, t0, 0.5), title="Бостон · на борту"),
              S.map_panel((1296, 180, 520, 200), t - t0, "United States of America", -82.0, 35.0, 30.0, point=(-71.06, 42.36), label="Бостон"),
              rows_by_cues((1296, 400, 520, 280), rows, t, _T_KO, px=24),
              S.stamp(seg(t, _T_PROH, _T_PROH + 0.7), "хвостатая пассажирка", 420, 420, angle=-10, px=64)]
    return olga_frame(t, *layers)


_T_32 = q("t32", "Капитану пришлось", S9)
_T_TL9 = [_T_32, q("tl9b", "Вылет приостановили", S9), q("tl9c", "Беглянку наконец-то", S9)]
_T_SMEH = q("smeh", "не удержался от смеха", S9)
_T_MYAU = q("myau", "добавил мяу", S9)
ev(_T_TL9[1], "ding", -18); ev(_T_TL9[2], "ding", -18); ev(_T_MYAU, "boing", -16)


def sc32(t):
    steps = [("Капитан", "связался с диспетчером"), ("Вылет", "приостановлен"), ("Беглянка", "поймана и в переноске")]
    k_tl = sum(seg(t, tc, tc + 0.6) for tc in _T_TL9) / 3.0
    layers = [S.panel((1130, 120, 706, 340), entry(t, _T_32, 0.5), title="Как это было"),
              S.timeline((1170, 250, 626, 180), steps, k_tl)]
    kq = seg(t, _T_SMEH, _T_SMEH + 1.2)
    if kq > 0:
        layers.append(S.quote_card((1200, 470, 636, 300), "Диспетчер", "аэропорт Бостона", "Счастливого пути… и — мяу.", kq, glyph=True, title="В эфире"))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 10: девочка в пустыне
_T_LT10 = q("lt10", "История действительно", S10)
ev(S10, "whoosh", -12); ev(S10 + 0.45, "impact", -10)


def sc33(t):
    img = olga_frame(t, lt=("Семь часов одна в пустыне", "Аризона, США", "Сюжет 10 · США"), lt_k=seg(t, _T_LT10, _T_LT10 + 0.6))
    return stinger(img, t, 10)


_T_34 = q("t34", "штате Аризона", S10)
_T_DV = [q("dv1", "Двухлетняя малышка", S10), q("dv2", "незаметно ушла", S10), q("dv3", "прямо в пустыню", S10), q("dv4", "только подгузник", S10)]
for _x in _T_DV:
    ev(_x, "click", -20)


def sc34(t):
    t0 = _T_34
    rows = [("Белла", "два года"), ("Ушла", "со двора, незаметно"), ("Куда", "прямо в пустыню"), ("На ней", "только подгузник")]
    layers = [S.panel((1276, 120, 560, 560), entry(t, t0, 0.5), title="Аризона · США"),
              S.map_panel((1296, 180, 520, 200), t - t0, "United States of America", -112.0, 36.0, 26.0, point=(-111.9, 34.0), label="Аризона"),
              rows_by_cues((1296, 400, 520, 280), rows, t, _T_DV, px=24)]
    return olga_frame(t, *layers)


_T_35 = q("t35", "родители обнаружили", S10)
_T_75 = q("n75", "75 полицейских", S10)
_T_PO = [q("po1", "служебных собак", S10), q("po2", "дроны с тепловизорами", S10), q("po3", "наступила ночь", S10)]
_T_HOL = q("hol", "резко похолодала", S10)
for _x in _T_PO:
    ev(_x, "tick", -20)
ev(_T_75, "rise", -16); ev(_T_HOL, "thud", -14)


def sc35(t):
    rows = [("Задействованы", "служебные собаки"), ("В воздухе", "дроны с тепловизорами"), ("В пустыне", "наступила ночь и холод")]
    layers = [S.panel((1130, 120, 706, 520), entry(t, _T_35, 0.5), title="Поиски"),
              S.big_number(75, "полицейских", seg(t, _T_75, _T_75 + 1.0), 1483, 250, px=120, label="подняты на ноги"),
              rows_by_cues((1170, 380, 626, 260), rows, t, _T_PO, px=26)]
    return olga_frame(t, *layers)


_T_36 = q("t36", "спустя 7 часов", S10)
_T_ZH2 = [q("zh2a", "Местный житель", S10), q("zh2b", "Посветил фонариком", S10), q("zh2c", "3 километра", S10), q("zh2d", "доставили в больницу", S10)]
_T_CHUD = q("chud", "хочется верить", S10)
for _x in _T_ZH2:
    ev(_x, "click", -20)
ev(_T_36, "rise", -14); ev(_T_CHUD, "sparkle", -16)


def sc36(t):
    rows = [("Нашёл", "местный житель Джей Стерд"), ("Как", "услышал голос, посветил фонариком"), ("От дома", "три километра"), ("В больнице", "переохлаждение, травм нет")]
    layers = [S.big_number(7, "часов", seg(t, _T_36, _T_36 + 1.0), 420, 400, px=170, label="одна в пустыне"),
              S.panel((1276, 120, 560, 560), seg(t, _T_ZH2[0] - 0.6, _T_ZH2[0] - 0.1), title="Чудо"),
              rows_by_cues((1296, 190, 520, 480), rows, t, _T_ZH2, px=24),
              S.stamp(seg(t, _T_CHUD, _T_CHUD + 0.7), "чудеса случаются", 420, 640, angle=-8, px=72)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 11: утки
_T_LT11 = q("lt11", "Вот что значит поторопились", S11)
ev(S11, "whoosh", -12); ev(S11 + 0.45, "impact", -10)


def sc37(t):
    img = olga_frame(t, lt=("Купание отменяется", "утки и замёрзший пруд", "Сюжет 11 · Природа"), lt_k=seg(t, _T_LT11, _T_LT11 + 0.6))
    return stinger(img, t, 11)


_T_38 = q("t38", "Целое семейство", S11)
_T_UT = [q("ut1", "Настроение отличное", S11), q("ut2", "уточки прыгают", S11), q("ut3", "замерзла", S11)]
_T_SIG = q("sig", "как дружно они", S11)
for _x in _T_UT:
    ev(_x, "click", -20)
ev(_T_38, "swoosh", -16); ev(_T_UT[2], "thud", -14)


def sc38(t):
    t0 = _T_38
    fr = V("utki.mp4", 0.0, (1120, 630), None, loop=True).at(t - t0)
    right = [S.panel((1276, 445, 560, 300), entry(t, t0, 0.5), title="Семейство уток"),
             rows_by_cues((1296, 505, 520, 220), [("Настроение", "отличное, все крякают"), ("Проблема", "вода замёрзла")], t, [_T_UT[0], _T_UT[2]], px=26)]
    chips = S.chips_by_cues(chips_y(S.LSTAGE_BIG), [("Прыгнули", "дружно")], t, [_T_SIG])
    return wide(t, t0, fr, "Утиное семейство · купальный сезон", right, chips, box=S.LSTAGE_BIG)


_T_39 = q("t39", "Уточки стоят", S11)
_T_KAT = q("kat", "на каток", S11)
_T_SEZ = q("sez", "Вот вам и начало", S11)
ev(_T_KAT, "boing", -18); ev(_T_SEZ, "pop", -18)


def sc39(t):
    t0 = _T_39
    fr = V("utki.mp4", 5.0, (1000, 562), None, loop=True, speed=0.7).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Итог прогулки"),
             rows_by_cues((1150, 505, 666, 240), [("Шли", "на водные процедуры"), ("Попали", "на каток, бесплатно")], t, [_T_39 + 0.3, _T_KAT], px=26),
             S.stamp(seg(t, _T_SEZ, _T_SEZ + 0.7), "открытие сезона", 584, 400, angle=-10, px=80)]
    return wide(t, t0, fr, "Утки · замедленно", right, None)


# ────────────────────────────────────────────────────────────── сюжет 12: канат в Токио
_T_LT12 = q("lt12", "А вот в Японии", S12)
_T_VOY = q("voy", "все войны начинаются", S12)
ev(S12, "whoosh", -12); ev(S12 + 0.45, "impact", -10); ev(_T_VOY, "pop", -18)


def sc40(t):
    layers = []
    kq = seg(t, _T_VOY, _T_VOY + 1.2) * (1 - smoother(seg(t, _T_LT12 - 0.4, _T_LT12)))
    if kq > 0:
        layers.append(S.alpha(S.quote_card((1200, 150, 636, 280), "Учитель истории", "школьные годы ведущей", "Все войны начинаются из-за территории.", kq, glyph=True, title="Запомнилось"), kq))
    img = olga_frame(t, *layers, lt=("Спор за территорию без единого выстрела", "Токио, Япония", "Сюжет 12 · Япония"), lt_k=seg(t, _T_LT12, _T_LT12 + 0.6))
    return stinger(img, t, 12)


_T_41 = q("t41", "Жители двух районов", S12)
_T_KN = [q("kn1", "перетягивания каната", S12), q("kn2", "происходит это каждый", S12), q("kn3", "метр земли", S12), q("kn4", "получают реванш", S12)]
for _x in _T_KN:
    ev(_x, "click", -20)
ev(_T_41, "swoosh", -16)
KANAT_BOX = (84, 100, 1000, 463)


def sc41(t):
    t0 = _T_41
    fr = V("kanat.mov", 0.0, (1000, 463), CROP_KANAT).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Токио · Япония"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Japan", 138.0, 36.5, 12.0, point=(139.7, 35.68), label="Токио")]
    chips = S.chips_by_cues(chips_y(KANAT_BOX), [("Оружие", "перетягивание каната"), ("Когда", "каждый год"), ("Приз", "символический метр земли"), ("Проигравшим", "реванш через год")], t, _T_KN)
    return wide(t, t0, fr, "Токио · районы Сумида и Тайто", right, chips, box=KANAT_BOX)


_T_42 = q("t42", "И никаких разрушений", S12)
_T_CK = [_T_42, q("ck2", "человеческих жертв", S12), q("ck3", "все довольны", S12)]
_T_KAN = q("kan", "выдать каждому", S12)
_T_GL = q("gl", "Глядишь", S12)
for _x in _T_CK:
    ev(_x, "click", -20)
ev(_T_KAN, "ding", -18); ev(_T_GL, "pop", -18)


def sc42(t):
    items = [("разрушения — нет", True), ("жертвы — нет", True), ("все довольны", True)]
    kk = sum(seg(t, tc, tc + 0.5) for tc in _T_CK) * 0.5
    layers = [S.panel((1276, 120, 560, 330), seg(t, _T_42 - 0.3, _T_42 + 0.2), title="Итог войны за метр"),
              S.checklist((1310, 220, 500, 230), items, kk, step=0.5),
              S.stamp(seg(t, _T_KAN, _T_KAN + 0.7), "по концу каната", 420, 420, angle=-10, px=80)]
    k = seg(t, _T_KAN, _T_KAN + 0.5)
    if k > 0:
        fr = V("kanat.mov", 20.0, (560, 259), CROP_KANAT, loop=True).at(t - _T_KAN)
        layers.append(S.framed(fr, (1276, 500, 560, 259), k, r=12, label="Мировым лидерам на заметку", slide=(60, 0)))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 13: дневники папы Франциска
_T_LT13 = q("lt13", "В своих личных дневниках", S13)
ev(S13, "whoosh", -12); ev(S13 + 0.45, "impact", -10)


def sc43(t):
    img = olga_frame(t, lt=("Дневники папы Франциска", "три встречи с дьяволом", "Сюжет 13 · Ватикан"), lt_k=seg(t, S13 + 2.6, S13 + 3.2))
    return stinger(img, t, 13)


_T_44 = _T_LT13
_T_VS = [q("vs1", "Первое произошло", S13), q("vs2", "второе", _T_LT13), q("vs3", "третий случай", S13)]
_T_OGON = q("ogon", "об огне в глазах", S13)
_T_CHILE = q("chile", "возвращения из Чили", S13)
for _x in _T_VS:
    ev(_x, "tick", -16)
ev(_T_44, "swoosh", -16); ev(_T_CHILE, "ding", -18)
PAPA_BOX = (84, 100, 700, 445)


def sc44(t):
    t0 = _T_44
    pic = C.kb(foto_crop("papa_cnn.jpg", CROP_PAPA), t - t0, 0.10, 0.5, 0.45, (700, 445), 30.0)
    img = S.lstage(pic, PAPA_BOX, entry(t, t0), label="Из дневников понтифика", live=False)
    layers = [S.olga_window(t, entry(t, t0), box=OLGA_R),
              S.panel((820, 100, 416, 445), entry(t, t0, 0.5), title="Три встречи"),
              S.num_list((840, 170, 380, 320), ["в автомобиле", "во время мессы", "2018 год, после Чили"], t - _T_VS[0], step=max(0.3, (_T_VS[2] - _T_VS[0]) / 2.0), px=30),
              S.callout(seg(t, _T_OGON, _T_OGON + 0.8), 400, 300, "огонь в глазах", "и завораживающий взгляд", side="right", length=120)]
    if t >= _T_CHILE:
        layers.append(S.map_panel((1130, 445, 706, 300), t - _T_CHILE, "Chile", -68.0, -30.0, 70.0, point=(-70.65, -33.45), label="Чили · 2018"))
    img = S.over(img, *[l for l in layers if l is not None])
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_45 = q("t45", "сексуальным насилием", S13)
_T_GOL = q("gol", "хриплый голос", S13)
_T_POL = q("pol", "Вот я получила", S13)
_T_OBST = q("obst", "Обратите внимание на обстоятельство", S13)
_T_KRIZ = q("kriz", "кризис", _T_OBST)
ev(_T_GOL, "glitch", -16); ev(_T_POL, "thud", -12); ev(_T_KRIZ, "click", -20)


def sc45(t):
    t0 = _T_45
    bg = C.studio_bg(t, 0.0)
    pic = C.fade(C.cover(foto_crop("papa_cnn.jpg", CROP_PAPA), (W, H), 0.5, 0.45), 0.18).convert("RGBA")
    img = S.over(bg, S.alpha(pic, 0.6))
    kq = seg(t, _T_POL, _T_POL + 1.4)
    layers = [S.kicker_line(seg(t, t0, t0 + 0.5), "2018 · после скандала в Чили", x=84, y=150),
              line(seg(t, _T_GOL, _T_GOL + 0.5), "он услышал хриплый голос", 84, 230, 54, C.WHITE, "head"),
              S.quote_card((84, 300, 760, 260), "Голос", "по записям Франциска", "Вот, я получил всё, что хотел.", kq, glyph=True, title="Дневник") if kq > 0 else None,
              rows_by_cues((84, 620, 760, 120), [("Церковь", "переживала серьёзнейший кризис")], t, [_T_KRIZ], px=28),
              S.olga_window(t, entry(t, t0), box=(1276, 560, 560, 315))]
    img = S.over(img, *[l for l in layers if l is not None])
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_46 = q("t46", "В том же году", S13)
_T_VR = [q("vr1", "врата Ада", S13), q("vr2", "заглянул во внутрь", S13), q("vr3", "в молитве с четками", S13)]
for _x in _T_VR:
    ev(_x, "click", -20)
ev(_T_VR[0], "thud", -12)


def sc46(t):
    rows = [("Увидел", "врата ада"), ("И даже", "заглянул внутрь"), ("Спасение", "молитва с чётками")]
    layers = [S.panel((1276, 120, 560, 460), seg(t, _T_VR[0] - 0.8, _T_VR[0] - 0.3), title="Тот же год"),
              rows_by_cues((1296, 190, 520, 380), rows, t, _T_VR, px=26)]
    k = seg(t, _T_46, _T_46 + 0.5)
    if k > 0:
        pic = C.kb(C.foto("pope_book.jpg"), t - _T_46, 0.08, 0.5, 0.3, (460, 259), 20.0)
        layers.append(S.framed(pic, (84, 330, 460, 259), k, r=12, label="Издание записей", slide=(-60, 0)))
    return olga_frame(t, *layers)


_T_47 = q("t47", "весьма интересный вопрос", S13)
_T_MIST = q("mist", "Мистический опыт", S13)
_T_PSI = q("psi", "реакция психики", S13)
_T_KAK = q("kak", "Как бы там ни было", S13)
ev(_T_MIST, "pop", -18); ev(_T_PSI, "pop", -18)


def sc47(t):
    k_out = 1 - smoother(seg(t, _T_KAK - 0.3, _T_KAK + 0.2))
    layers = []
    if k_out > 0:
        rows = [("Версия первая", "мистический опыт верующего"), ("Версия вторая", "реакция психики на напряжение")]
        layers = [S.alpha(S.panel((1276, 120, 560, 360), seg(t, _T_47, _T_47 + 0.5), title="Что это было?"), k_out),
                  S.alpha(rows_by_cues((1296, 190, 520, 280), rows, t, [_T_MIST, _T_PSI], px=26), k_out)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 14: предложение в парламенте
_T_LT14 = q("lt14", "Австралийский депутат", S14)
ev(S14, "whoosh", -12); ev(S14 + 0.45, "impact", -10)


def sc48(t):
    img = olga_frame(t, lt=("Прощальная речь с кольцом", "парламент Австралии", "Сюжет 14 · Австралия"), lt_k=seg(t, _T_LT14, _T_LT14 + 0.6))
    return stinger(img, t, 14)


_T_49 = q("t49", "Прямо в зале", S14)
_T_DP = [q("dp1", "выйти за него", S14), q("dp2", "Одну главу", S14), q("dp3", "Вот за такие", S14)]
_T_POSM = q("posm", "Вы только посмотрите как это происходило", S14)
for _x in _T_DP:
    ev(_x, "click", -20)
ev(_T_49, "swoosh", -16); ev(_T_DP[0], "sparkle", -16)


def sc49(t):
    t0 = _T_49
    fr = V("deputat.mov", 12.0, (700, 794), CROP_DEP, speed=0.7, src_end=27.0).at(t - t0)
    rows = [("Предложение", "прямо в зале заседаний"), ("Одну главу", "закрыл — другую открыл"), ("Ведущая", "голосовала бы обеими руками")]
    left = [S.panel(V_LEFT, entry(t, t0), title="Австралия · парламент"),
            S.map_panel((100, 180, 408, 260), t - t0, "Australia", 134.0, -27.0, 40.0, point=(149.13, -35.28), label="Канберра"),
            rows_by_cues((100, 470, 408, 300), rows, t, _T_DP, px=26)]
    right = [badge(seg(t, _T_POSM, _T_POSM + 0.5), "ПРЯМО В ЗАЛЕ", 1396, 400, 220)]
    return vstage_box(t, t0, fr, "Австралия · прощальная речь депутата", (610, 120, 700, 760), left, right)


# ────────────────────────────────────────────────────────────── сюжет 15: говорящие конусы
_T_LT15 = q("lt15", "Вот эта история", S15)
ev(S15, "whoosh", -12); ev(S15 + 0.45, "impact", -10)


def sc50(t):
    img = olga_frame(t, lt=("Конусы, которые разговаривают", "Аргентина", "Сюжет 15 · Аргентина"), lt_k=seg(t, _T_LT15, _T_LT15 + 0.6))
    return stinger(img, t, 15)


_T_51 = q("t51", "В Аргентине", S15)
_T_KS = [q("ks1", "спортивные конусы", S15), q("ks2", "звуковые сигналы", S15), q("ks3", "которые не видят", S15)]
for _x in _T_KS:
    ev(_x, "click", -20)
ev(_T_51, "swoosh", -16)
KON_BOX = (84, 100, 1000, 622)


def sc51(t):
    t0 = _T_51
    pic = C.kb(C.foto("konusy1.jpg"), t - t0, 0.10, 0.5, 0.5, (1000, 622), 24.0)
    rows = [("Инженеры", "Агустина Савала и Агустин Перес"), ("Придумали", "говорящие спортивные конусы"), ("Для кого", "для незрячих спортсменов")]
    img = S.lstage(pic, KON_BOX, entry(t, t0), label="Аргентина · авторы разработки", live=False)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((1130, 445, 706, 345), entry(t, t0, 0.5), title="Аргентина"),
                 S.map_panel((1150, 505, 300, 270), t - t0, "Argentina", -64.0, -38.0, 36.0, point=(-58.38, -34.6), label="Буэнос-Айрес"),
                 rows_by_cues((1470, 505, 350, 270), rows, t, _T_KS, px=22))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_52 = q("t52", "Представьте себе футбольное", S15)
_T_PL = [q("pl1", "Обычно незрячим", S15), q("pl2", "А теперь часть этой работы", S15), q("pl3", "Один конус", S15), q("pl4", "настоящие чемпионки", S15)]
_T_SLUH = q("sluh", "по слуху понимает", S15)
for _x in _T_PL:
    ev(_x, "click", -20)
ev(_T_52, "swoosh", -16); ev(_T_SLUH, "ding", -18)


def sc52(t):
    t0 = _T_52
    pic = C.kb(C.foto("konusy2.jpg"), t - t0, 0.10, 0.5, 0.5, (1000, 622), 30.0)
    rows = [("Раньше", "подсказывали тренеры и ассистенты"), ("Теперь", "два звуковых устройства"), ("Принцип", "один конус — один звук"), ("Испытывают", "чемпионки мира")]
    img = S.lstage(pic, KON_BOX, entry(t, t0), label="Аргентина · тренировка незрячих футболисток", live=False)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((1130, 445, 706, 345), entry(t, t0, 0.5), title="Как это работает"),
                 rows_by_cues((1150, 505, 666, 270), rows, t, _T_PL, px=24))
    img = chrome(img, t)
    return flash_in(img, t, t0)


_T_53 = q("t53", "Вот это мне нравится", S15)
_T_NR = [q("nr1", "заменить человека", S15), q("nr2", "дорогущей", S15), q("nr3", "как помочь другим", S15)]
_T_SVOB = q("svob", "больше свободы", S15)
for _x in _T_NR:
    ev(_x, "click", -20)
ev(_T_SVOB, "sparkle", -16)


def sc53(t):
    items = [("не заменяет человека роботом", True), ("не дорогая игрушка", True), ("помогает другим людям", True)]
    kk = sum(seg(t, tc, tc + 0.5) for tc in _T_NR) * 0.5
    layers = [S.panel((1276, 120, 560, 330), seg(t, _T_53, _T_53 + 0.5), title="Почему это нравится"),
              S.checklist((1310, 220, 500, 230), items, kk, step=0.5),
              S.stamp(seg(t, _T_SVOB, _T_SVOB + 0.7), "немножко больше свободы", 480, 420, angle=-8, px=64)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── финал
_T_LIKE = q("like", "поставьте лайк", S16)
_T_COMM = q("comm", "приглашаю в комментарии", S16)
_T_SUB = q("sub", "подписок", S16)
_T_BYE = q("bye", "До скорого", S16)
_T_REC = [S16 + 0.4, S16 + 1.3, S16 + 2.2]
for _x in _T_REC:
    ev(_x, "pop", -18)
ev(_T_LIKE, "ding", -16); ev(_T_COMM, "ding", -16); ev(_T_SUB, "ding", -16); ev(_T_BYE + 0.4, "whoosh", -14)


def sc54(t):
    layers = []
    k_out = 1 - smoother(seg(t, _T_LIKE - 0.4, _T_LIKE))
    if k_out > 0:
        wins = [("luna.mov", 4.0, CROP_LUNA, "суперлуна"), ("pogonya.mov", 16.0, CROP_POG, "погоня"), ("deputat.mov", 13.0, CROP_DEP, "предложение")]
        for i, (nm, src, cr, lab) in enumerate(wins):
            k = seg(t, _T_REC[i], _T_REC[i] + 0.5) * k_out
            if k <= 0:
                continue
            box = (1436, 100 + i * 241, 400, 225)
            fr = V(nm, src, (400, 225), cr, loop=True, cy=0.35).at(t - _T_REC[i])
            layers.append(S.framed(fr, box, k, r=10, label=lab, live=True, slide=(60, 0)))
    items = [("Комментарий", C.BLUE), ("Лайк", C.RED), ("Подписка", C.RED)]
    ks = [seg(t, _T_COMM, _T_COMM + 0.5), seg(t, _T_LIKE, _T_LIKE + 0.5), seg(t, _T_SUB, _T_SUB + 0.5)]
    kk = sum(ks) * 0.6
    if kk > 0:
        layers.append(S.pills(kk, items, cy=H - S.TICKER_H - 250, step=0.6))
    img = olga_frame(t, *layers)
    k_end = seg(t, _T_BYE + 0.5, END - 0.1)
    if k_end > 0:
        fin = S.over(C.studio_bg(t, 0.8), S.title_card(1.0, small="Лучшие новости недели · до новых встреч"))
        img = Image.blend(img.convert("RGB"), fin.convert("RGB"), smoother(k_end)).convert("RGBA")
    return img


# ────────────────────────────────────────────────────────────── список сцен
_B = [
    ("01", 0.0, sc01),
    ("02", S1, sc02), ("03", _T_03, sc03),
    ("04", S2, sc04), ("05", _T_05, sc05), ("06", _T_06, sc06), ("07", _T_07, sc07),
    ("08", S3, sc08), ("09", _T_09, sc09), ("10", _T_10, sc10),
    ("11", S4, sc11), ("12", _T_12, sc12), ("13", _T_13, sc13), ("14", _T_14, sc14),
    ("15", S5, sc15), ("16", _T_16, sc16), ("17", _T_17, sc17), ("18", _T_18, sc18),
    ("19", S6, sc19), ("20", _T_20, sc20), ("21", _T_21, sc21), ("22", _T_22, sc22), ("23", _T_23, sc23),
    ("24", S7, sc24), ("25", _T_25, sc25), ("26", _T_26, sc26),
    ("27", S8, sc27), ("28", _T_28, sc28), ("29", _T_29, sc29),
    ("30", S9, sc30), ("31", _T_31, sc31), ("32", _T_32, sc32),
    ("33", S10, sc33), ("34", _T_34, sc34), ("35", _T_35, sc35), ("36", _T_36, sc36),
    ("37", S11, sc37), ("38", _T_38, sc38), ("39", _T_39, sc39),
    ("40", S12, sc40), ("41", _T_41, sc41), ("42", _T_42, sc42),
    ("43", S13, sc43), ("44", _T_44, sc44), ("45", _T_45, sc45), ("46", _T_46, sc46), ("47", _T_47, sc47),
    ("48", S14, sc48), ("49", _T_49, sc49),
    ("50", S15, sc50), ("51", _T_51, sc51), ("52", _T_52, sc52), ("53", _T_53, sc53),
    ("54", S16, sc54),
]

SCENES = []
for i, (sid, t0, fn) in enumerate(_B):
    t1 = _B[i + 1][1] if i + 1 < len(_B) else END
    f0, f1 = int(round(t0 * C.FPS)), int(round(t1 * C.FPS))
    SCENES.append({"id": sid, "t0": f0 / C.FPS, "t1": f1 / C.FPS, "f0": f0, "f1": f1, "fn": fn})
BY_ID = {s["id"]: s for s in SCENES}


if __name__ == "__main__":
    bad = [k for k, v in Q.items() if v is None]
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец", END, "событий звука:", len(EVENTS))
    # якоря, не найденные в речи: cue() вернул after — такие совпадают со своим сюжетом/после
    import collections
    dup = collections.Counter(round(v, 2) for v in Q.values())
    print("якорей:", len(Q), "подозрительных (совпали с другим якорем):", [k for k, v in Q.items() if dup[round(v, 2)] > 1])
