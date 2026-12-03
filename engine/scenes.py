#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 03-12: 9 сюжетов на единой шкале речи Ольги
(сюжет 9 вырезан целиком — видеоисточник не нашёлся, см. CUTS ниже).

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 серебряная супница Мейссонье ушла на лондонском аукционе за 16 млн долларов — tureen_meissonnier.mp4
  (англоязычный документальный ролик о предмете, 58,97 с; собственные подписи внутри кадра не трогаем)
2 кошка случайно уехала в коробке-возврате с Amazon из Южной Дакоты в Небраску — cat_amazon_return.mp4
  (видео из соцсетей/со склада, 37,77 с, женщина держит кошку, клетка в кадре)
3 робот-выпускник в мантии падает в обморок от радости — robot_graduate_fall.mp4
  (вирусное видео, 15,47 с, Viral Press)
4 в сети вирусное видео: робот Tesla Optimus несёт багаж Илона Маска у трапа самолёта — musk_optimus_check.mp4
  (фактчек-ролик с штампом FAKE поверх самого клипа, используем с 12,6 с)
5 в Берне (Швейцария) старую пожарную часть 1958 года целиком переставили на рельсах на 50 м — bern_firehouse_relocation.mp4
  (вебкамера bayecam.ch, таймлапс дня, 31,83 с, видна компания Hebetec)
6 в Далласе мусоровозы с ИИ-камерами штрафуют жителей за нарушения на участке — garbage_truck_ai_violations.mp4
  (репортаж NBC 5, 57,17 с)
7 президента Уганды на выступлении достала муха — приказал солдату её прихлопнуть — uganda_president_fly.mp4
  (сплит-скрин видео, 20,57 с, CapCut-знак с 18,5 с — берём только до 18,3 с)
8 черепаха утащила со двора хозяйственную стремянку — tortoise_ladder.mp4
  (камера видеонаблюдения, 33,93 с, Viral Press, таймстамп 2026/11/18)
9 бронзового ежа (7000 фунтов) посетитель британской галереи украл, спрятав в штаны — видео НЕ найдено
  (искали целенаправленно, 25+ запросов — слишком свежая новость, 2 декабря); СЮЖЕТ ВЫРЕЗАН вместе с речью
  (правило 28.11.2026: без видео в выпуск не идёт).

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст).

ПОРЯДОК СЮЖЕТОВ — порядок её записи, 1→9 минус вырезанный 9-й (его правило 01.12/02.12.2026: ничего
своего не менять). Запись — один непрерывный дубль со стыками ВНУТРИ; стыки найдены numpy-сканом
(python3 proverka.py perehody): 13.83–15.53 / 62.63–64.40 / 121.93–123.70 / 155.53–157.30 / 204.03–204.73 /
265.43–267.20 / 332.33–334.10 / 378.43–380.20 / 411.13–412.90 / 463.63–465.30 — по одному перед сюжетами
1–9 и перед прощанием; ещё 4 слабых (466.53–467.50 / 468.43–469.00 / 476.53–477.10 / 477.76–478.30) —
внутри закрытия, в S.OLGA_HOLD. Вырез сюжета 9 (CUTS) съедает стыки 9 и перед прощанием разом.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Великобритания: серебряную супницу работы Мейссонье продали в Лондоне за 16 млн долларов",
    2: "США: кошка случайно уехала в возвратной коробке с Amazon из Южной Дакоты в Небраску",
    3: "Робот-выпускник так обрадовался окончанию учёбы, что рухнул в обморок на сцене",
    4: "В сети обсуждают вирусное видео: робот Tesla Optimus несёт багаж Илона Маска у трапа самолёта",
    5: "Швейцария: в Берне старую пожарную часть 1958 года целиком переставили на рельсах на 50 метров",
    6: "США: в Далласе мусоровозы с ИИ-камерами штрафуют жителей за нарушения на участке",
    7: "Уганда: муха помешала речи президента — солдату приказали её прихлопнуть",
    8: "Черепаха утащила со двора хозяйственную стремянку, несмотря на её размеры",
}
ORDER = [7, 2, 4, 5, 8, 3, 1]   # ЕГО ПОРЯДОК на этот выпуск (03.12.2026, отсмотр v1): генерал → кошка → Маск → домик → черепаха → робот → супница;
                                # мусоровозы (6) не названы → вырезаны с речью, как ёж (9)
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

END = min(C.master_dur(), 485.3)   # хвост записи ведущей: с 485,45 с чёрный экран, с 486,0 — логотип CapCut (промер яркости); речь кончается 484,67
# Отрезки мастера в порядке ролика (его команда 03.12): границы — в тишине по RMS 20 мс (не по концам слов whisper).
# Мусоровозы (266,00–333,05) и ёж (411,90–464,72) вырезаны целиком вместе с речью.
SEG = {
    0: (0.0, 14.55),       # холодный старт: «…я начинаю» кончается 14,00, тишина 14,10–14,92
    7: (333.05, 379.10),   # Уганда: тишина 332,92–333,20 / 378,82–379,44
    2: (63.60, 122.50),    # кошка: 63,10–63,66 / 122,18–122,82
    4: (156.45, 204.26),   # Маск: 156,20–156,76 / 204,18–204,34
    5: (204.26, 266.00),   # Берн: 204,18–204,34 / 265,94–266,04
    8: (379.10, 411.90),   # черепаха: 378,82–379,44 / 411,66–411,96
    3: (122.50, 156.45),   # робот
    1: (14.55, 63.60),     # супница
    9: (464.72, 485.30),   # прощание: тишина 464,08–464,74, «Ну что» с 464,76
}
SEGMENTS = [SEG[0]] + [SEG[n] for n in ORDER] + [SEG[9]]
OUTRO_AT = SEG[9][0]
CUTS = [(266.00, 333.05), (411.90, 464.72)]   # для разрывов субтитров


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


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками и опечатками), не выверенный текст.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "скорее подписывайтесь я начинаю", 3)

# ── сюжет 1: супница Мейссонье (Лондон)
S1 = q("s1", "интересно каким супом", TITLE)   # первые слова после стыка 13.83
T_TU_SUM = q("tu_sum", "16 миллионов долларов", S1)
T_TU_AUCTION = q("tu_auction", "именно за такую сумму на аукционе в лондоне", T_TU_SUM)
T_TU_300 = q("tu_300", "почти 300 лет назад", T_TU_AUCTION)
T_TU_WEIGHT = q("tu_weight", "посудина почти 20 килограмм", T_TU_300)
T_TU_SWAN = q("tu_swan", "лебедь рак и щука", T_TU_WEIGHT)
T_TU_ANIMALS = q("tu_animals", "серебряная утка краб рыба устрица и улитка", T_TU_SWAN)
T_TU_MINUTES = q("tu_minutes", "торги продолжали всего лишь 15 минут", T_TU_ANIMALS)
T_TU_RECORD = q("tu_record", "супница стала самым дорогим изделием", T_TU_MINUTES)
T_TU_ALARM = q("tu_alarm", "сигнализацию подключить", T_TU_RECORD)
T_TU_PLATE = q("tu_plate", "из обыкновенной тарелки", T_TU_ALARM)

# ── сюжет 2: кошка в коробке Amazon (Южная Дакота → Небраска)
S2 = q("s2", "я конечно знаю", T_TU_PLATE)   # первые слова после стыка 62.63
T_CAT_WEIRD = q("cat_weird", "произошло за гранью", S2)
T_CAT_RETURN = q("cat_return", "жительница южной докоты решила вернуть товар", T_CAT_WEIRD)
T_CAT_PACKED = q("cat_packed", "упаковала заклеила и отправила", T_CAT_RETURN)
T_CAT_1000KM = q("cat_1000km", "преодолел почти 1000 километров", T_CAT_PACKED)
T_CAT_FOUND = q("cat_found", "обнаружили котика сотрудники службы доставки", T_CAT_1000KM)
T_CAT_SURPRISE = q("cat_surprise", "меня больше всего удивило в этой истории", T_CAT_FOUND)
T_CAT_CALL = q("cat_call", "охранник позвонил с женщине хозяйки", T_CAT_SURPRISE)
T_CAT_24H = q("cat_24h", "24 часа она даже не заметила", T_CAT_CALL)
T_CAT_HOME = q("cat_home", "котика благополучно вернули хозяйки", T_CAT_24H)

# ── сюжет 3: робот-выпускник падает в обморок
S3 = q("s3", "образование нынче доступно", T_CAT_HOME)   # первые слова после стыка 121.93
T_RG_LOOK = q("rg_look", "вы только посмотрите на этого выпускника", S3)
T_RG_FAINT = q("rg_faint", "бедняга от радости в обморок", T_RG_LOOK)
T_RG_FREE = q("rg_free", "ни тебе лекции ни тебе экзаменов", T_RG_FAINT)
T_RG_FEET = q("rg_feet", "он сам у ног всего мира", T_RG_FREE)

# ── сюжет 4: Tesla Optimus несёт багаж Маска (вирусное видео)
S4 = q("s4", "но пока одни роботы", T_RG_FEET)   # первые слова после стыка 155.53
T_MO_JOB = q("mo_job", "весьма на неплохую работу", S4)
T_MO_FUTURE = q("mo_future", "друзья мои будущие о котором", T_MO_JOB)
T_MO_VIRAL = q("mo_viral", "распространяется весьма любопытное видео", T_MO_FUTURE)
T_MO_MUSK = q("mo_musk", "из частного самолета выходит илон маск", T_MO_VIRAL)
T_MO_OPTIMUS = q("mo_optimus", "человекоподобный робот оптимус тесла", T_MO_MUSK)
T_MO_LOOK = q("mo_look", "вы только посмотрите", T_MO_OPTIMUS)
T_MO_HELPER = q("mo_helper", "от такого помощника пожалуй бы", T_MO_LOOK)
T_MO_SOON = q("mo_soon", "осталось сжидать совсем недолго", T_MO_HELPER)

# ── сюжет 5: пожарная часть в Берне переехала на рельсах
S5 = q("s5", "ну что ж а теперь", T_MO_SOON)   # первые слова после стыка 204.03
T_BN_MOVE = q("bn_move", "переезжать на новое место жительства", S5)
T_BN_BERN = q("bn_bern", "швейлсарском берни решили освободить", T_BN_MOVE)
T_BN_1958 = q("bn_1958", "построенная оно еще было в 1958 году", T_BN_BERN)
T_BN_RAILS = q("bn_rails", "положили на специальную рельсовую дорогу", T_BN_1958)
T_BN_50M = q("bn_50m", "переместили его на 50 метров", T_BN_RAILS)
T_BN_90DEG = q("bn_90deg", "развернули на 90 градусов", T_BN_50M)
T_BN_LOOK = q("bn_look", "посмотрите как это происходило", T_BN_90DEG)
T_BN_HOUSE = q("bn_house", "превратят в жилой дом на 8 человек", T_BN_LOOK)

# ── сюжет 6: мусоровозы с ИИ-камерами в Далласе
S6 = q("s6", "так ну до чего мы", T_BN_HOUSE)   # первые слова после стыка 265.43
T_GT_COMPROMAT = q("gt_compromat", "теперь еще и за компроматом", S6)
T_GT_DALLAS = q("gt_dallas", "в американском далося мусоровозы", T_GT_COMPROMAT)
T_GT_PHOTO = q("gt_photo", "они фотографируют дома", T_GT_DALLAS)
T_GT_LAWN = q("gt_lawn", "не успели газон постричь", T_GT_PHOTO)
T_GT_100 = q("gt_100", "более 100 видов потенциальных нарушений", T_GT_LAWN)
T_GT_SCALE = q("gt_scale", "по четырехбалльной шкале", T_GT_100)
T_GT_FINE = q("gt_fine", "домовладельцу могут выписать штраф", T_GT_SCALE)
T_GT_BUDGET = q("gt_budget", "экономия бюджетных средств", T_GT_FINE)

# ── сюжет 7: муха на выступлении президента Уганды
S7 = q("s7", "похоже что у", T_GT_BUDGET)   # первые слова после стыка 332.33
T_UG_TASK = q("ug_task", "новая боевая задача", S7)
T_UG_FLY = q("ug_fly", "стало досаждать обыкновенное муха", T_UG_TASK)
T_UG_ORDER = q("ug_order", "приказал военнослужащему ликвидировать", T_UG_FLY)
T_UG_SWATTER = q("ug_swatter", "вооружившись электрической мухобойкой", T_UG_ORDER)
T_UG_LOOK = q("ug_look", "вы только посмотрите на это", T_UG_SWATTER)
T_UG_AWARD = q("ug_award", "хотя бы представят к награде", T_UG_LOOK)

# ── сюжет 8: черепаха и стремянка
S8 = q("s8", "главное в жизни верить", T_UG_AWARD)   # первые слова после стыка 378.43
T_TR_LADDER = q("tr_ladder", "решила утащить хозяйственную стремянку", S8)
T_TR_SIZE = q("tr_size", "размеры лестницы ее совершенно не смутили", T_TR_LADDER)
T_TR_LOOK = q("tr_look", "посмотрите на целеустремленность", T_TR_SIZE)
T_TR_YEARS = q("tr_years", "впереди еще сто лет жизни", T_TR_LOOK)

OUTRO = q("outro", "на сегодня все хотя я уверена", 464.55)
BYE = q("bye", "ставьте лайк этому выпуску", OUTRO)

# стыки записи (JOIN[n] — перед сюжетом n)
JOIN = {n: SEG[n][0] for n in ORDER}   # отбивка каждого сюжета — на начале его отрезка
S.OLGA_HOLD = [(13.83, 15.53), (62.63, 64.40), (121.93, 123.70), (155.53, 157.30), (204.03, 204.73), (265.43, 267.20), (332.33, 334.10),
               (378.43, 380.20), (411.13, 411.90, 411.08), (464.72, 465.30), (466.53, 467.50), (468.43, 469.00), (476.53, 477.10), (477.76, 478.30)]
S.CAP_BREAKS = list(CUTS)

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# Полосы промерены ЧИСЛОМ (max яркости строк по 5–8 кадрам каждого файла, порог 14) — у пяти из семи
# вертикальных контейнеров 384×848 внутри широкая картинка ~384×200 в середине (пробы 03-12 это показали,
# на контактных листах с чёрным фоном поля сливались). Окна под такие полосы — strip_box(): ≤2,6× по ширине.
CROP_TU = (0.0, 0.371, 1.0, 0.572)      # tureen_meissonnier.mp4: полоса 0.371–0.631, низ с англ. подписями срезан
CROP_CAT = (0.0, 0.485, 1.0, 0.723)     # cat_amazon_return.mp4: полоса 384×202
CROP_UG = (0.039, 0.389, 0.997, 0.612)  # uganda_president_fly.mp4: полоса 368×189 (сплит-скрин)
CROP_TR = (0.0, 0.373, 1.0, 0.629)      # tortoise_ladder.mp4: полоса 384×217 (камера двора, таймстамп оставлен)
CROP_GT = (0.0, 0.369, 1.0, 0.584)      # garbage_truck_ai_violations.mp4: полоса 0.369–0.631, светлая плашка NBC по низу (y 0.587–0.627, промер) срезана
CROP_RG = (0.0, 0.104, 1.0, 0.897)      # robot_graduate_fall.mp4: вертикальная картинка 384×673 с полями сверху/снизу
CROP_MO = (0.307, 0.27, 0.613, 0.76)   # фигуры в полный рост (его слово 03.12: «безобразно отрезана»); штамп FAKE (y<0.27) срезан, подписи поверх ног — остаются    # musk_optimus_check.mp4 (640×360, запись телефона в фактчеке): только зона без штампа FAKE и подписей, ~196×108
SRC_W, SRC_H = 384, 848


def strip_box(crop, x=84, top=160, scale=2.6, srcw=SRC_W, srch=SRC_H, maxw=1000):
    """окно под полосу внутри контейнера: ширина ≤2,6× исходной полосы, пропорции полосы"""
    pw, ph = (crop[2] - crop[0]) * srcw, (crop[3] - crop[1]) * srch
    w = int(min(maxw, round(pw * scale)))
    h = int(round(w * ph / pw))
    return (x, top, w, h)


OLGA_R = (1276, 100, 560, 315)
MAPBOX_T = (1150, 495, 666, 285)   # карта под заголовком панели RPANEL — масштаб страны (его замечание 4)
RP = (1150, 505, 666, 270)
CH = (84, 700, 1000, 60)

_ST = {
    1: (S1, "Супницу Мейссонье продали за 16 млн $", "Лондон, Великобритания"),
    2: (S2, "Кошка уехала с возвратом на Amazon", "Южная Дакота → Небраска, США"),
    3: (S3, "Робот-выпускник рухнул в обморок от радости", None),
    4: (S4, "Робот Tesla Optimus несёт багаж Маска", "вирусное видео"),
    5: (S5, "Пожарную часть переставили на рельсах", "Берн, Швейцария"),
    6: (S6, "Мусоровозы с ИИ-камерами штрафуют жителей", "Даллас, США"),
    7: (S7, "Муха помешала речи президента", "Уганда"),
    8: (S8, "Черепаха утащила стремянку", None),
}
STORIES = []
for _old in ORDER:
    _s, _title, _place = _ST[_old]
    _t0 = JOIN[_old]
    STORIES.append((_t0, _title, _place, 2.4 + max(0.0, _s - _t0)))
    ev(_t0, "whoosh", -14)


NUM = {old: i for i, old in enumerate(ORDER, 1)}


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}


def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                    t_ticker=OUT(t) if t_ticker is None else t_ticker)


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], y=H - S.TICKER_H - 224, kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


def lt_after(t, n):
    t0, _, _, dur = STORIES[NUM[n] - 1]
    return seg(t, t0 + dur, t0 + dur + 0.6)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    return S.over(img, S.story_open(t - t0, NUM[n], title, place or "", dur=dur))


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


def wide(t, t0, fr, label, right=(), chips=None, box=S.LSTAGE, olga_box=OLGA_R):
    img = S.lstage(fr, box, entry(t, t0), label=label)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def vbox(t, t0, fr, label, box, left=(), right=(), chips=None, olga_box=OLGA_R):
    k = entry(t, t0)
    img = S.over(S.blur_fill(fr), S.framed(fr, box, k, r=10, label=label, live=True, slide=(0, 40)))
    img = S.over(img, *[l for l in left if l is not None], S.olga_window(t, k, box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def rows_by_cues(box, rows, t, cues, px=30, label_px=18):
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


# ────────────────────────────────────────────────────────────── холодный старт
def sc01(t):
    img = C.studio_bg(t, 1.0)
    k_title = seg(t, TITLE, TITLE + 1.2)
    k_out = smoother(seg(t, TITLE - 0.3, TITLE + 0.3))
    layers = []
    kk = seg(t, 0.2, 0.8)
    if k_out < 1:
        layers.append(S.alpha(S.kicker_line(kk, "Сегодня в выпуске", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Истории, в которые трудно поверить", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
    ww, wh, y = 540, 304, 330
    teasers = [(0.3, "uganda_president_fly.mp4", 0.5, CROP_UG, "Уганда · муха и президент"),   # с 0,5: тизер идёт 14 с, а чистого клипа только до 17,8 (с 9-й упирался в CapCut)
               (0.8, "bern_firehouse_relocation.mp4", 30.0, None, "Швейцария · дом на рельсах"),
               (1.3, "tortoise_ladder.mp4", 10.0, CROP_TR, "Черепаха и стремянка")]
    for i, (tw, nm, src, cr, lab) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5)
        if k <= 0:
            continue
        fr = V(nm, src, (ww, wh), cr).at(max(0.0, t - tw))
        layers.append(S.framed(fr, (84 + i * 576, y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
    layers.append(S.olga_window(t, seg(t, 0.0, 0.5), box=(1516, 720, 320, 180)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0:
        img = S.over(img, S.title_card(k_title, cy=790))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────── сюжет 1: супница Мейссонье (Лондон)
def sc02(t):
    img = olga_frame(t, lt=("Серебряную супницу продали за 16 млн $", "аукцион в Лондоне, Мейссонье", kick(1, "Лондон")), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(S1, "swoosh", -16); ev(T_TU_SUM, "click", -20)

TU_BOX = strip_box(CROP_TU)
T_TU_VIDEO_END = CONTENT_AT[1] + 27.0   # чистые отрезки по листу: 11–31 и 41–48; 0–10,5 заставка, 31–41 титр «DESIGNED BY», с 48 портрет с титром «COMMISSIONED BY»


def sc03(t):
    t0 = CONTENT_AT[1]
    e = t - t0
    if e < 20.0:
        fr = V("tureen_meissonnier.mp4", 11.0, TU_BOX[2:], CROP_TU, src_end=31.0).at(e)
    else:
        fr = V("tureen_meissonnier.mp4", 41.0, TU_BOX[2:], CROP_TU, src_end=48.0).at(e - 20.0)
    right = [S.panel(S.RPANEL, entry(t, t0, 0.5), title="Лондон"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 54.0, 14.0, point=(-0.1278, 51.5074), label="Лондон")]
    chips = S.chips_by_cues(CH, [("Возраст", "изготовлена почти 300 лет назад"), ("Торги", "всего 15 минут, рекорд для серебра")],
                             t, [T_TU_300, T_TU_MINUTES])
    return vbox(t, t0, fr, "Лондон · аукцион серебра", TU_BOX, right=right, chips=chips)


def sc03b(t):
    """крышка супницы: лебедь-рак-щука / утка-краб-рыба-устрица-улитка — её шутка про зверинец на крышке"""
    t0 = T_TU_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Зверинец на крышке"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Вес", "почти 20 килограммов"), ("На крышке", "утка, краб, рыба, устрица, улитка"),
                            ("Рекорд", "самое дорогое серебряное изделие на аукционе")],
                           t, [t0 + 0.3, t0 + 0.9, max(t0 + 1.5, T_TU_RECORD)], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers, lt=("Хотите подключить сигнализацию?", "суп безопаснее есть из обычной тарелки"),
                                lt_k=seg(t, T_TU_ALARM, T_TU_ALARM + 3.0)), t, t0)


ev(T_TU_SWAN, "tick", -20); ev(T_TU_ALARM, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: кошка в коробке Amazon
def sc04(t):
    img = olga_frame(t, lt=("Кошка уехала в коробке-возврате на Amazon", "Южная Дакота → Небраска, США", kick(2, "США")), lt_k=lt_after(t, 2))
    return stinger(img, t, 2)


ev(S2, "swoosh", -16); ev(T_CAT_RETURN, "click", -20)

CAT_BOX = strip_box(CROP_CAT)
T_CAT_VIDEO_END = CONTENT_AT[2] + 27.0   # чисто до 35,7 с, берём 27 с


def sc05(t):
    t0 = CONTENT_AT[2]
    fr = V("cat_amazon_return.mp4", 0.0, CAT_BOX[2:], CROP_CAT, src_end=27.0).at(t - t0)
    right = [S.panel(S.RPANEL, entry(t, t0, 0.5), title="Путь кота"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 43.0, 70.0, point=(-99.9, 41.5), label="Небраска"),   # 70° — оба побережья и Великие озёра, Америка узнаваема (его замечание 1/4)
             S.route_icon(MAPBOX_T, t - t0, -98.0, 43.0, 70.0, (-100.3, 44.3), (-99.9, 41.5), kind="ship", t0=1.0, dur=14.0, bulge=0.1, keep=True)]
    chips = S.chips_by_cues(CH, [("Путь", "почти 1000 километров в закрытой коробке"), ("Хозяйка", "24 часа не замечала пропажи")],
                             t, [T_CAT_1000KM, T_CAT_24H])
    return vbox(t, t0, fr, "США · путешествие кота", CAT_BOX, right=right, chips=chips)


def sc05b(t):
    t0 = T_CAT_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 260), k, title="Нашли на складе"),
              rows_by_cues((1306, 180, 500, 180),
                           [("Кто нашёл", "сотрудники службы доставки"), ("Реакция хозяйки", "кот благополучно вернулся домой")],
                           t, [t0 + 0.3, T_CAT_HOME], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_CAT_FOUND, "tick", -20); ev(T_CAT_CALL, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: робот-выпускник в обмороке
def sc06(t):
    img = olga_frame(t, lt=("Робот-выпускник рухнул в обморок", "от радости за окончание учёбы", kick(3)), lt_k=lt_after(t, 3))
    return stinger(img, t, 3)


ev(S3, "swoosh", -16); ev(T_RG_FAINT, "impact", -16)

RG_BOX = (740, 130, 440, 713)


RG_CLEAN = 13.6                      # с 13,8 с — чёрный экран CapCut (лист по секунде)
RG_PASS1 = (RG_CLEAN - 0.05) / 0.6    # ≈22,6 с первого прохода ×0,6; дальше повтор падения ×0,5 (O29) под «он сам у ног всего мира»


def sc07(t):
    t0 = CONTENT_AT[3]
    e = t - t0
    if e < RG_PASS1:
        fr = V("robot_graduate_fall.mp4", 0.0, (440, 713), CROP_RG, speed=0.6, src_end=RG_CLEAN).at(e)
        label = "Выпускной робота"
    else:
        fr = V("robot_graduate_fall.mp4", 1.0, (440, 713), CROP_RG, speed=0.5, src_end=4.2).at(e - RG_PASS1)
        label = "Повтор, замедленно"
    chips = S.chips_by_cues(CH, [("Церемония", "выпускник в академической мантии"), ("Итог", "весь мир у его ног — в буквальном смысле")],
                             t, [T_RG_LOOK, T_RG_FEET])
    return vbox(t, t0, fr, label, RG_BOX, chips=chips)


ev(T_RG_FREE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: Tesla Optimus несёт багаж Маска
def sc08(t):
    img = olga_frame(t, lt=("Робот Tesla Optimus несёт багаж Маска", "вирусное видео облетело соцсети", kick(4)), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(S4, "swoosh", -16); ev(T_MO_VIRAL, "click", -20)

MO_BOX = strip_box(CROP_MO, top=176, scale=2.9, srcw=640, srch=360)   # 568×510, фигуры целиком
MO_SRC0, MO_SRC1 = 13.6, 20.8                     # сам клип внутри фактчека
T_MO_VIDEO_AT = T_MO_MUSK                         # его замечание 3: ролик — ровно когда она описывает «из самолёта выходит Илон Маск»
T_MO_PASS1 = T_MO_VIDEO_AT + (MO_SRC1 - MO_SRC0 - 0.05) / 0.6   # ≈186: первый проход ×0,6
T_MO_VIDEO_END = T_MO_PASS1 + (19.5 - MO_SRC0) / 0.5            # ≈198: повтор ×0,5 накрывает «вы только посмотрите» и «от такого помощника»


def sc09a(t):
    """от отбивки до её описания — ведущая в полном кадре с панелью «Что в кадре»"""
    t0 = CONTENT_AT[4]
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 260), k, title="Что в кадре"),
              rows_by_cues((1306, 180, 500, 180),
                           [("Где", "трап частного самолёта"), ("Кто", "Илон Маск и робот с двумя чемоданами")],
                           t, [t0 + 0.3, T_MO_VIRAL], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc09(t):
    t0 = T_MO_VIDEO_AT
    e = t - t0
    if t < T_MO_PASS1:
        fr = V("musk_optimus_check.mp4", MO_SRC0, MO_BOX[2:], CROP_MO, speed=0.6, src_end=MO_SRC1).at(e)
        label = "Вирусное видео · Optimus"
    else:
        fr = V("musk_optimus_check.mp4", MO_SRC0, MO_BOX[2:], CROP_MO, speed=0.5, src_end=19.5).at(t - T_MO_PASS1)
        label = "Повтор, замедленно"
    chips = S.chips_by_cues(CH, [("В сети спорят", "подлинное видео или ИИ-подделка"), ("Пока без ответа", "официального подтверждения от Tesla нет")],
                             t, [T_MO_LOOK, T_MO_HELPER])
    return vbox(t, t0, fr, label, MO_BOX, chips=chips)


def sc09b(t):
    """хвост сюжета — её мечты о помощнике, панелью"""
    t0 = T_MO_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 260), k, title="Мечты о помощнике"),
              rows_by_cues((1306, 180, 500, 180),
                           [("Хотелось бы", "чтобы разобрал чемоданы и приготовил ужин"), ("Реальность", "по темпам технологий — уже скоро")],
                           t, [t0 + 0.3, max(t0 + 0.9, T_MO_SOON)], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_MO_MUSK, "tick", -20); ev(T_MO_LOOK, "whoosh", -18)

# ────────────────────────────────────────────────── сюжет 5: пожарная часть в Берне на рельсах
def sc10(t):
    img = olga_frame(t, lt=("Пожарную часть переставили на рельсах", "Берн, Швейцария, здание 1958 года", kick(5, "Швейцария")), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(S5, "swoosh", -16); ev(T_BN_RAILS, "click", -20)

BN_BOX = S.LSTAGE
T_BN_PASS1 = CONTENT_AT[5] + 31.0                 # вебкамера целиком 0–31,8
T_BN_VIDEO_END = T_BN_PASS1 + (21.0 - 12.0) / 0.5  # повтор самого переезда 12–21 с ×0,5 = 18 с → накрывает «посмотрите, как это происходило» (гейт posmotrite)


def sc11(t):
    t0 = CONTENT_AT[5]
    if t < T_BN_PASS1:
        fr = V("bern_firehouse_relocation.mp4", 0.0, (BN_BOX[2], BN_BOX[3]), None, src_end=31.8).at(t - t0)
        label = "Берн · здание на рельсах"
    else:
        fr = V("bern_firehouse_relocation.mp4", 12.0, (BN_BOX[2], BN_BOX[3]), None, speed=0.5, src_end=21.0).at(t - T_BN_PASS1)
        label = "Повтор, замедленно"
    right = [S.panel(S.RPANEL, entry(t, t0, 0.5), title="Берн"),
             S.map_panel(MAPBOX_T, t - t0, "Switzerland", 8.2, 46.8, 9.0, point=(7.4474, 46.9480), label="Берн")]
    chips = S.chips_by_cues(CH, [("Построено", "1958 год, старая пожарная станция"), ("Переезд", "на 50 метров с разворотом на 90°")],
                             t, [T_BN_1958, T_BN_90DEG])
    return wide(t, t0, fr, label, right=right, chips=chips, box=BN_BOX)


def sc11b(t):
    t0 = T_BN_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Новая жизнь здания"),
              rows_by_cues((1306, 180, 500, 140), [("Будущее", "жилой дом на 8 человек")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_BN_LOOK, "whoosh", -18); ev(T_BN_HOUSE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: мусоровозы с ИИ-камерами в Далласе
def sc12(t):
    img = olga_frame(t, lt=("Мусоровозы с ИИ-камерами штрафуют жителей", "Даллас, США", kick(6, "США")), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(S6, "swoosh", -16); ev(T_GT_DALLAS, "click", -20)

GT_BOX = S.LSTAGE
T_GT_VIDEO_END = CONTENT_AT.get(6, 0.0) + 36.0   # сюжет вырезан его командой 03.12; сцены сохранены на случай возврата


def sc13(t):
    t0 = CONTENT_AT[6]
    if t < T_GT_PHOTO:
        fr = V("garbage_truck_ai_violations.mp4", 0.0, (GT_BOX[2], GT_BOX[3]), CROP_GT, src_end=16.0).at(t - t0)        # мусоровоз на улице, затем сводка
    elif t < T_GT_100:
        fr = V("garbage_truck_ai_violations.mp4", 24.0, (GT_BOX[2], GT_BOX[3]), CROP_GT, src_end=55.0).at(t - T_GT_PHOTO)  # дома, крыши, трубы — «фотографируют дома»
    else:
        fr = V("garbage_truck_ai_violations.mp4", 17.0, (GT_BOX[2], GT_BOX[3]), CROP_GT, src_end=55.0).at(t - T_GT_100)   # таблица → чайрон «4-WORST» ложится на «четырёхбалльной шкале»
    right = [S.panel(RP, entry(t, t0, 0.5), title="Даллас"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Dallas", -96.7970, 32.7767, 5.0, point=(-96.7970, 32.7767), label="Даллас")]
    chips = S.chips_by_cues(CH, [("ИИ различает", "более 100 видов нарушений"), ("Шкала", "от 1 — наименее тяжкое до 4 — самое тяжкое")],
                             t, [T_GT_100, T_GT_SCALE])
    return wide(t, t0, fr, "Даллас · мусоровоз-инспектор", right=right, chips=chips, box=GT_BOX)


def sc13b(t):
    t0 = T_GT_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 260), k, title="Экономия на штрафах"),
              rows_by_cues((1306, 180, 500, 180),
                           [("Та же машина", "и мусор собирает, и ищет нарушения"), ("Её вывод", "«всё ради нашего с вами благополучия»")],
                           t, [t0 + 0.3, T_GT_BUDGET], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_GT_PHOTO, "tick", -20); ev(T_GT_FINE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: муха на выступлении президента Уганды
def sc14(t):
    img = olga_frame(t, lt=("Муха помешала речи президента", "Уганда — новая боевая задача для армии", kick(7, "Уганда")), lt_k=lt_after(t, 7))
    return stinger(img, t, 7)


ev(S7, "swoosh", -16); ev(T_UG_FLY, "click", -20)

UG_BOX = strip_box(CROP_UG)
T_UG_PASS1 = CONTENT_AT[7] + 17.5                 # клип целиком 0–17,8 (с 18-й — другая сцена)
T_UG_VIDEO_END = T_UG_PASS1 + (16.5 - 8.0) / 0.5  # повтор 8–16,5 ×0,5 = 17 с → накрывает «вы только посмотрите на это» (его правило 03.12)


def sc15(t):
    t0 = CONTENT_AT[7]
    if t < T_UG_PASS1:
        fr = V("uganda_president_fly.mp4", 0.0, UG_BOX[2:], CROP_UG, src_end=17.8).at(t - t0)
        label = "Уганда · муха и президент"
    else:
        fr = V("uganda_president_fly.mp4", 8.0, UG_BOX[2:], CROP_UG, speed=0.5, src_end=16.5).at(t - T_UG_PASS1)
        label = "Повтор, замедленно"
    right = [S.panel(S.RPANEL, entry(t, t0, 0.5), title="Уганда"),
             S.map_panel(MAPBOX_T, t - t0, "Uganda", 32.5, 1.5, 18.0, point=(32.5825, 0.3476), label="Кампала")]
    chips = S.chips_by_cues(CH, [("Приказ", "ликвидировать муху электрической мухобойкой"), ("Исполнитель", "военнослужащий, по прямому приказу")],
                             t, [T_UG_ORDER, T_UG_SWATTER])
    return vbox(t, t0, fr, label, UG_BOX, right=right, chips=chips)


def sc15b(t):
    t0 = T_UG_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Итог операции"),
              rows_by_cues((1306, 180, 500, 140), [("Муха", "даже не подозревала о масштабе своей дерзости")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_UG_LOOK, "whoosh", -18); ev(T_UG_AWARD, "tick", -20)

# ────────────────────────────────────────────────── сюжет 8: черепаха и стремянка
def sc16(t):
    img = olga_frame(t, lt=("Черепаха утащила хозяйственную стремянку", "размеры её не смутили", kick(8)), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(S8, "swoosh", -16); ev(T_TR_LADDER, "click", -20)

TR_BOX = strip_box(CROP_TR)


def sc17(t):
    t0 = CONTENT_AT[8]
    fr = V("tortoise_ladder.mp4", 5.0, TR_BOX[2:], CROP_TR, src_end=33.9).at(t - t0)   # 0–4 с — кнопки плеера поверх записи
    chips = S.chips_by_cues(CH, [("Камера", "зафиксировала похищение во дворе"), ("Цель", "хозяйственная стремянка в рост человека")],
                             t, [T_TR_LOOK, T_TR_LADDER])
    return vbox(t, t0, fr, "Черепаха-похитительница", TR_BOX, chips=chips)


ev(T_TR_SIZE, "tick", -20); ev(T_TR_YEARS, "tick", -20)

# ────────────────────────────────────────────────────────────── финал
def sc18(t):
    k = seg(t, OUTRO, OUTRO + 1.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
    return flash_in(img, t, OUTRO_AT)   # склейка на прощание — вспышка 0,14 с


_B0 = [
    (0.0, sc01),
    (JOIN[1], sc02), (CONTENT_AT[1], sc03), (T_TU_VIDEO_END, sc03b),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05), (T_CAT_VIDEO_END, sc05b),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09a), (T_MO_VIDEO_AT, sc09), (T_MO_VIDEO_END, sc09b),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11), (T_BN_VIDEO_END, sc11b),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15), (T_UG_VIDEO_END, sc15b),
    (JOIN[8], sc16), (CONTENT_AT[8], sc17),
    (OUTRO_AT, sc18),
]


def _wrap_master(fn):
    w = lambda o, fn=fn: fn(MASTER(o))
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


# ── для sborka.py: всё в ВРЕМЕНИ РОЛИКА
EVENTS_OUT = [(OUT(t), snd, db) for (t, snd, db) in EVENTS if IN(t)]
VOICE_PIECES = [(OUT(_a), _a, _b - _a) for _a, _b in SEGMENTS]
VOICE_DUCKS_OUT = []
CLIP_AUDIO = []


def ca(m0, m1, nm, ss, db=-30.0, avail=None):
    """родной звук вставки под голосом (дефолт −30 дБ); мастер-время → время ролика"""
    if m1 <= m0 or not IN(m0):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


# tortoise/мусоровоз — Viral Press/NBC, интершум естественный, уровни правятся сведением при надобности;
# ролик Маск-фактчек с штампом FAKE несёт закадровый голос фактчекера — приглушаем:
ca(T_MO_VIDEO_AT, T_MO_PASS1, "musk_optimus_check.mp4", MO_SRC0, -28.0, avail=MO_SRC1 - MO_SRC0)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
