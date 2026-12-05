#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка СВОДНОГО выпуска «ОЛЬГА ДАЙДЖЕСТ» — НЕДЕЛЯ 2 (01-04.12.2026).

Собран из уже одобренных сцен дневных выпусков (01-12, 02-12, 03-12, 04-12) — графика/крупы/якоря
переносятся буквально, меняется только порядок и шкала времени (внутри недельной шкалы вырезов нет,
т.к. нужные отрезки речи уже вырезаны и склеены на этапе сборки композитного мастера, см. cut_list.json).

Порядок (его слово, предварительный для сюжетов 8-12 — не рассортированы окончательно):
1 бык против фургона ПСОЕ, Севилья (01-12) 2 самопаркующийся электромобиль, Китай (04-12)
3 сорока Баньгит, Уэльс (04-12) 4 чемоданы на тележке, Франция (01-12) 5 заключённый вышел из тюрьмы, Индия (02-12)
6 муха на выступлении президента Уганды (03-12) 7 детские электромобили Филадельфия-Бостон (04-12)
8 макаки воруют вещи, Таиланд (01-12) 9 кот-гвардеец (01-12) 10 пожарная часть в Берне на рельсах (03-12)
11 мусоровозы с ИИ-камерами, Даллас (03-12, не выходил в эфир 03-12 — его прямое поручение добавить в сводный)
12 черепаха и стремянка (03-12)

Вступление (0-25,47 с) — отдельная запись ведущей (archiv/intro.mp4), не входит в нумерацию STORIES.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Испания: бык протаранил рогами фургон партии ПСОЕ у избирательного участка в Севилье",
    2: "Китай: электромобиль всю ночь сам парковался — система сработала 868 раз",
    3: "Уэльс: сорока по кличке Баньгит «крышует» свой район — заходит в магазины, собирает дань",
    4: "Франция: в аэропорту сняли, как чемоданы на багажной тележке переворачиваются и теряют колёса",
    5: "Индия: заключённый, приговорённый к пожизненному, спокойно вышел из тюрьмы через главный вход",
    6: "Уганда: муха помешала речи президента — солдату приказали её прихлопнуть",
    7: "Две американки едут на детских электромобилях из Филадельфии в Бостон ради благотворительности",
    8: "Таиланд: макаки воруют у туристов телефоны и очки, меняя добычу на бананы",
    9: "Видео: кот ежедневно «патрулирует» дом хозяйки, маршируя по комнатам как гвардеец",
    10: "Швейцария: в Берне старую пожарную часть 1958 года целиком переставили на рельсах на 50 метров",
    11: "США: в Далласе мусоровозы с ИИ-камерами штрафуют жителей за нарушения на участке",
    12: "Черепаха утащила со двора хозяйственную стремянку, несмотря на её размеры",
}
ORDER = list(range(1, 13))
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []
END = C.master_dur()

# Сводная шкала уже без вырезов внутри себя (нужные отрезки речи вырезаны и склеены раньше,
# на этапе сборки композитного мастера) — OUT/MASTER тождественны, _wrap_master ниже не меняет время.
CUTS = []
SEGMENTS = [(0.0, END)]


def IN(m):
    return True


def OUT(m):
    return m


def MASTER(o):
    return o


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


# ────────────────────────────────────────────────────────────── якоря по сюжетам
# JOIN[n] — накопленное начало сюжета n в сводном ролике (сумма длительностей предыдущих кусков,
# включая вступление 0-кусок) — читается из week2/cut_list.final.json, который пишет облачный
# week2/sborka_mastera.py (границы по звуку); руками не дублировать.
import json as _json
import os as _os
_CUT = {c["n"]: c for c in _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                                                         "week2", "cut_list.final.json"), encoding="utf-8"))}
JOIN = {n: _CUT[n]["offset"] for n in ORDER}
INTRO_END = _CUT[0]["dur"]
FAREWELL_AT = _CUT[13]["offset"]                      # прощание (04-12): «а теперь, друзья мои, ваша очередь…»
PIECES = [(c["offset"], c["offset"] + c["dur"]) for _, c in sorted(_CUT.items())]   # склейки композитного мастера
S.CAP_BREAKS = [(a, a) for a, _ in PIECES[1:]]       # строка субтитров не пересекает склейку кусков

# Хвост каждого куска перед склейкой закрывает красная шторка (правило 04.12: переход приложения на стыке не виден,
# красное непрерывно через склейку), отбивка следующего сюжета стартует с уже вошедшей шторкой (SHUT).
SHUT = 0.45
WIPE_IN = {"04-12": 0.9, "03-12": 0.75, "01-12": 0.6, "02-12": 0.6, "intro": 0.6}
_PIECE_DAY = {c["offset"]: c["day"] for c in _CUT.values()}


# Переходы приложения в ГОЛОВЕ куска (конец окна стыка в мастер-времени дня — SPL 04-12, OLGA_HOLD 03-12, скан 01-12):
# под отбивкой в этом окне — студийный фон без ведущей (его слово 04.12: «на стыках ведущая не должна замирать… вообще»).
_HEAD_WIN_END = {1: 13.10, 2: 172.13, 3: 51.63, 4: 79.20, 6: 334.10, 7: 279.30, 8: 130.60, 9: 290.00,
                 10: 204.73, 11: 267.20, 12: 380.20, 13: 408.90}
S.OLGA_HOLD = [(_CUT[n]["offset"], _CUT[n]["offset"] + (e - _CUT[n]["from"]))
               for n, e in _HEAD_WIN_END.items() if e > _CUT[n]["from"] + 0.05]
FAREWELL_HOLD_END = _CUT[13]["offset"] + (408.90 - _CUT[13]["from"])


def wipe_k(t):
    for a, b in PIECES[:-1]:
        if a <= t < b:
            return seg(t, b - WIPE_IN.get(_PIECE_DAY[a], 0.6), b - 0.12)
    return 0.0


def red_wipe(img, k):
    if k <= 0:
        return img
    im = C.layer()
    d = ImageDraw.Draw(im)
    x_in = C.lerp(-W * 0.6, W * 1.3, C.out_cubic(min(1.0, k))) * C.SS
    x_out = -W * 0.6 * C.SS
    d.polygon([(x_out - 380 * C.SS, 0), (x_in, 0), (x_in - 380 * C.SS, H * C.SS), (x_out - 760 * C.SS, H * C.SS)], fill=C.RED + (255,))
    return S.over(img, C.done(im))

# ── сюжет 1: бык против фургона ПСОЕ (Севилья, Испания)
S_BULL = q("s1", "быки высказывали свою", JOIN[1])
T_BL_CITY = q("bl_city", "испанской провинции севилья", S_BULL)
T_BL_VAN = q("bl_van", "фургон испанской социалистической рабочей", T_BL_CITY)
T_BL_ARG = q("bl_arg", "аргументы как видеть", T_BL_VAN)
T_BL_WEIGHT = q("bl_weight", "когда у тебя вес", T_BL_ARG)
T_BL_LOOK = q("bl_look", "какой настойчивый посмотрите", T_BL_WEIGHT)   # «посмотрите» — видео обязано идти (его слово 01.12)
T_BL_VOTE = q("bl_vote", "я проголосовал следующий", T_BL_LOOK)

# ── сюжет 4: самопаркующийся электромобиль (Китай, 868 раз)
S_PARK = q("s4", "нет ну я понимаю что конечно", JOIN[2])
T4_PROVINCE = q("t4_province", "в китайской провинции электромобиль", S_PARK)
T4_NIGHT = q("t4_night", "ночные тренировки на парковке", T4_PROVINCE)
T4_868 = q("t4_868", "868 раз", T4_NIGHT)
T4_GUARD = q("t4_guard", "удивление охранника", T4_868)

# ── сюжет 2: сорока Баньгит (Уэльс)
S_MAGPIE = q("s2", "ну вот не зря же говорят", JOIN[3])
T2_PLACE = q("t2_place", "в одном из поселков уэльса", S_MAGPIE)
T2_NAME = q("t2_name", "сорока по кличке баньгит", T2_PLACE)
T2_SHOPS = q("t2_shops", "безцеремонно заходит в магазины", T2_NAME)
T2_COINS = q("t2_coins", "блестящими монетами", T2_SHOPS)
T2_TRIBUTE = q("t2_tribute", "дань с местных предпринимателей", T2_COINS)
T2_AUTHORITY = q("t2_authority", "пернатой криминальный авторитет", T2_TRIBUTE)

# ── сюжет 2: чемоданы на багажной тележке (аэропорт, Франция)
S_LUGGAGE = q("s2", "а во франции чемоданам устроили", JOIN[4])
T_FR_AIRPORT = q("fr_airport", "в одном из французских аэропортов", S_LUGGAGE)
T_FR_BAGGAGE = q("fr_baggage", "разгрузку в огожа", T_FR_AIRPORT)
T_FR_SALTO = q("fr_salto", "крутое сальто", T_FR_BAGGAGE)
T_FR_PRINCIPLE = q("fr_principle", "главным принцип", T_FR_SALTO)
T_FR_TICKET = q("fr_ticket", "в стоимость авиабилета", T_FR_PRINCIPLE)
T_FR_GLAD = q("fr_glad", "в пору радоваться", T_FR_TICKET)

# ── сюжет 1: заключённый вышел из тюрьмы (Индия)
S_PRISON = q("s1", "ведь сколько усилий пришлось", JOIN[5])   # первые слова сюжета, не суть — отбивка короче
T_IN_INDIA = q("in_india", "а в индии оказывается все", S_PRISON)
T_IN_TIRED = q("in_tired", "я устал я выхожу", T_IN_INDIA)
T_IN_SENTENCE = q("in_sentence", "мужчина приговоренный к пожизненному", T_IN_TIRED)
T_IN_EXIT = q("in_exit", "через главный вход который", T_IN_SENTENCE)
T_IN_WAVE = q("in_wave", "помахал охраннику на прощание", T_IN_EXIT)
T_IN_SEARCH = q("in_search", "теперь беглезар разыскивает полиция", T_IN_WAVE)
T_IN_STAFF = q("in_staff", "сотрудников исправительного учреждения", T_IN_SEARCH)
T_IN_NOTICE = q("in_notice", "тюремщики за заключенными", T_IN_STAFF)
T_IN_SCARY = q("in_scary", "если бы не было так страшно", T_IN_NOTICE)

# ── сюжет 7: муха на выступлении президента Уганды
S_FLY = q("s7", "похоже что у", JOIN[6])   # первые слова после стыка 332.33
T_UG_TASK = q("ug_task", "новая боевая задача", S_FLY)
T_UG_FLY = q("ug_fly", "стало досаждать обыкновенное муха", T_UG_TASK)
T_UG_ORDER = q("ug_order", "приказал военнослужащему ликвидировать", T_UG_FLY)
T_UG_SWATTER = q("ug_swatter", "вооружившись электрической мухобойкой", T_UG_ORDER)
T_UG_LOOK = q("ug_look", "вы только посмотрите на это", T_UG_SWATTER)
T_UG_AWARD = q("ug_award", "хотя бы представят к награде", T_UG_LOOK)

# ── сюжет 6: детские электромобили, Филадельфия → Бостон
S_TINYCAR = q("s6", "нет ну я понимаю при нынешней стоимости бензина", JOIN[7])
T6_PHILLY = q("t6_philly", "две американки отправились из филадельфии", S_TINYCAR)
T6_800KM = q("t6_800km", "почти 800 километров", T6_PHILLY)
T6_50DAYS = q("t6_50days", "почти 50 дней в дороге", T6_800KM)
T6_20K = q("t6_20k", "собрали 20 тысяч долларов", T6_50DAYS)

# ── сюжет 3: макаки воруют вещи за бананы (Таиланд)
S_MACAQUE = q("s3", "обещала что обезьяны освоили", JOIN[8])
T_TH_STEAL = q("th_steal", "макаки воруют айфоны", S_MACAQUE)
T_TH_BACKPACK = q("th_backpack", "рюкзаки туристов", T_TH_STEAL)
T_TH_TRADE = q("th_trade", "обменивают свою добычу", T_TH_BACKPACK)
T_TH_PRICE = q("th_price", "свои расценки имеются", T_TH_TRADE)
T_TH_BONUS = q("th_bonus", "премия полагается", T_TH_PRICE)
T_TH_CLIENT = q("th_client", "клиент имеется приступаем", T_TH_BONUS)   # она комментирует кадры — второй заход клипа
T_TH_LOOK = q("th_look", "посмотрите какие целеустремленные", T_TH_CLIENT)
T_TH_ISLAND = q("th_island", "туристы сталкиваются на островах", T_TH_LOOK)
T_TH_QUESTION = q("th_question", "предприниматели уже поделили", T_TH_ISLAND)

# ── сюжет 5: кот-«гвардеец»
S_CAT = q("s5", "у каждого в доме свои", JOIN[9])
T_CT_GUY = q("ct_guy", "этот очаровательный товарищ", S_CAT)
T_CT_MARCH = q("ct_march", "правый фланг проверил", T_CT_GUY)
T_CT_OWNER = q("ct_owner", "по словам хозяйки", T_CT_MARCH)
T_CT_PATROL = q("ct_patrol", "патрулирует дом", T_CT_OWNER)
T_CT_SERVICE = q("ct_service", "не мешайте несению", T_CT_PATROL)   # «гражданочка, не мешайте» — хозяйка в кадре, второй заход
T_CT_CUTE = q("ct_cute", "какая же прелесть", T_CT_SERVICE)
T_CT_PAYOK = q("ct_payok", "хозяйка выдает", T_CT_CUTE)

# ── сюжет 5: пожарная часть в Берне переехала на рельсах
S_BERN = q("s5", "ну что ж а теперь", JOIN[10])   # первые слова после стыка 204.03
T_BN_MOVE = q("bn_move", "переезжать на новое место жительства", S_BERN)
T_BN_BERN = q("bn_bern", "швейлсарском берни решили освободить", T_BN_MOVE)
T_BN_1958 = q("bn_1958", "построенная оно еще было в 1958 году", T_BN_BERN)
T_BN_RAILS = q("bn_rails", "положили на специальную рельсовую дорогу", T_BN_1958)
T_BN_50M = q("bn_50m", "переместили его на 50 метров", T_BN_RAILS)
T_BN_90DEG = q("bn_90deg", "развернули на 90 градусов", T_BN_50M)
T_BN_LOOK = q("bn_look", "посмотрите как это происходило", T_BN_90DEG)
T_BN_HOUSE = q("bn_house", "превратят в жилой дом на 8 человек", T_BN_LOOK)

# ── сюжет 6: мусоровозы с ИИ-камерами в Далласе
S_GARBAGE = q("s6", "так ну до чего мы", JOIN[11])   # первые слова после стыка 265.43
T_GT_COMPROMAT = q("gt_compromat", "теперь еще и за компроматом", S_GARBAGE)
T_GT_DALLAS = q("gt_dallas", "в американском далося мусоровозы", T_GT_COMPROMAT)
T_GT_PHOTO = q("gt_photo", "они фотографируют дома", T_GT_DALLAS)
T_GT_LAWN = q("gt_lawn", "не успели газон постричь", T_GT_PHOTO)
T_GT_100 = q("gt_100", "более 100 видов потенциальных нарушений", T_GT_LAWN)
T_GT_SCALE = q("gt_scale", "по четырехбалльной шкале", T_GT_100)
T_GT_FINE = q("gt_fine", "домовладельцу могут выписать штраф", T_GT_SCALE)
T_GT_BUDGET = q("gt_budget", "экономия бюджетных средств", T_GT_FINE)

# ── сюжет 8: черепаха и стремянка
S_TURTLE = q("s8", "главное в жизни верить", JOIN[12])   # первые слова после стыка 378.43
T_TR_LADDER = q("tr_ladder", "решила утащить хозяйственную стремянку", S_TURTLE)
T_TR_SIZE = q("tr_size", "размеры лестницы ее совершенно не смутили", T_TR_LADDER)
T_TR_LOOK = q("tr_look", "посмотрите на целеустремленность", T_TR_SIZE)
T_TR_YEARS = q("tr_years", "впереди еще сто лет жизни", T_TR_LOOK)


# ────────────────────────────────────────────────────────────── сборка таблицы сюжетов
_ST = {
    1: (S_BULL, "Бык протаранил фургон партии", "Испания"),
    2: (S_PARK, "Электромобиль сам парковался", "Китай"),
    3: (S_MAGPIE, "Сорока Баньгит «крышует» район", "Уэльс"),
    4: (S_LUGGAGE, "Чемоданы кувыркаются на тележке", "Франция"),
    5: (S_PRISON, "Заключённый вышел из тюрьмы", "Индия"),
    6: (S_FLY, "Муха помешала речи президента", "Уганда"),
    7: (S_TINYCAR, "На детских машинках в Бостон", "США"),
    8: (S_MACAQUE, "Макаки воруют у туристов вещи", "Таиланд"),
    9: (S_CAT, "Кот «патрулирует» дом", ""),
    10: (S_BERN, "Пожарную часть переставили на рельсах", "Швейцария"),
    11: (S_GARBAGE, "Мусоровозы с ИИ-камерами в Далласе", "США"),
    12: (S_TURTLE, "Черепаха утащила стремянку", ""),
}
STORIES = []
for _old in ORDER:
    _s, _title, _place = _ST[_old]
    _t0 = JOIN[_old]
    STORIES.append((_t0, _title, _place, 2.4 + (_s - _t0)))
    ev(_t0, "whoosh", -14)

NUM = {n: n for n in ORDER}
LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}



# ────────────────────────────────────────────── общие боксы/кропы (без изменений из дневного кода)
OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
MAPBOX_T = (1150, 495, 666, 285)
CH = (84, 700, 1000, 60)
SRC_W, SRC_H = 384, 848


def strip_box(crop, x=84, top=160, scale=2.6, srcw=SRC_W, srch=SRC_H, maxw=1000):
    pw, ph = (crop[2] - crop[0]) * srcw, (crop[3] - crop[1]) * srch
    w = int(min(maxw, round(pw * scale)))
    h = int(round(w * ph / pw))
    return (x, top, w, h)


CROP_IN = (0.0238, 0.10, 0.9762, 1.0)
CROP_GT = (0.0, 0.369, 1.0, 0.584)
CROP_UG = (0.039, 0.389, 0.997, 0.612)
CROP_TR = (0.0, 0.373, 1.0, 0.629)
CROP_MAG = (0.344, 0.396, 0.667, 0.629)
CROP_PARK = (0.0, 0.21, 1.0, 1.0)
CROP_TC = (0.0, 0.375, 1.0, 0.627)

IN_BOX = (740, 130, 440, 713)
BN_BOX = S.LSTAGE
GT_BOX = S.LSTAGE
UG_BOX = strip_box(CROP_UG)
TR_BOX = strip_box(CROP_TR)
TH_BOX = (S.SAFE_X, 150, 608, 532)
CT_BOX = (S.SAFE_X, 110, 1000, 562)
MAG_BOX = (600, 130, 447, 713)
TC_BOX = strip_box(CROP_TC, top=140)
WIDE_BOX = (84, 140, 1000, 580)
CH_W = (84, 760, 1000, 60)


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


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
    return seg(t, t0 + dur + SHUT, t0 + dur + SHUT + 0.6)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    if S.olga_hold(t) is not None:   # хвост перехода приложения — студийный фон без ведущей (04.12)
        img = chrome(C.studio_bg(t, 1.0), t)
    return S.over(img, S.story_open(t - t0 + SHUT, NUM[n], title, place or "", dur=dur + SHUT))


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


def stinger_base(t, n, lt):
    """кадр под отбивкой: студийный фон без ведущей, если идёт OLGA_HOLD (в сводном таких окон нет — всегда
    попадает в обычную ветку), иначе ведущая живьём с нижней третью"""
    if S.olga_hold(t) is not None:
        return chrome(C.studio_bg(t, 1.0), t)
    return olga_frame(t, lt=lt, lt_k=lt_after(t, n))


# ────────────────────────────────────────────────── сюжет 1: бык против фургона (Севилья)
def sc_bull(t):
    img = olga_frame(t, lt=("Бык протаранил фургон партии", "в день выборов, Севилья", kick(1, "Испания")), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(T_BL_CITY, "swoosh", -16); ev(T_BL_VAN, "click", -20)

T_BL_VIDEO_END = T_BL_CITY + 24.0   # клип 24,6 с — короче сюжета; на «посмотрите» (T_BL_LOOK) второй заход с 8-й секунды


def sc_bull_b(t):
    t0 = T_BL_CITY   # стинг sc06 держит экран от JOIN[1] до сюда — хватает времени на шторку+нижнюю треть
    fr = V("bull_psoe_van.mp4", 0.0, (1000, 562), src_end=24.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Севилья · Испания"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Spain", -5.9845, 37.3886, 7.0, point=(-5.9845, 37.3886), label="Севилья")]
    chips = S.chips_by_cues(CH, [("День", "выборы, у избирательного участка"), ("Пострадал", "фургон партии ПСОЕ")],
                             t, [T_BL_CITY, T_BL_VAN])
    return wide(t, t0, fr, "Севилья · бык против фургона", right, chips, box=(S.SAFE_X, 110, 1000, 562))


def sc_bull_c(t):
    """между заходами клипа — её шутка про вес и рога, панель справа"""
    t0 = T_BL_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её комментарий"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Аргументы", "весьма весомы"), ("Вес и рога", "красноречие не требуется")],
                           t, [T_BL_ARG, T_BL_WEIGHT], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc_bull_d(t):
    """«посмотрите, до последнего отстаивает» → второй заход: последние удары и уход быка под «я проголосовал, следующий»"""
    t0 = T_BL_LOOK
    fr = V("bull_psoe_van.mp4", 8.0, (1000, 562), src_end=24.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Севилья · повтор"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Spain", -5.9845, 37.3886, 7.0, point=(-5.9845, 37.3886), label="Севилья")]
    chips = S.chips_by_cues(CH, [("Настойчивый", "до последнего отстаивает позицию"), ("Голос подан", "«следующий!»")],
                             t, [t0 + 0.3, T_BL_VOTE])
    return wide(t, t0, fr, "Севилья · контрольный аргумент", right, chips, box=(S.SAFE_X, 110, 1000, 562))


ev(T_BL_ARG, "tick", -20); ev(T_BL_LOOK, "swoosh", -16); ev(T_BL_VOTE, "tick", -20)

# ────────────────────────────────────────────────── сюжет: самопаркующийся автомобиль (Китай, 868 раз)
def sc_park(t):
    return stinger(stinger_base(t, 2, ("Электромобиль сам парковался 868 раз", "подземный паркинг, Китай", kick(2, "Китай"))), t, 2)


ev(S_PARK, "swoosh", -16); ev(T4_868, "click", -20)


# клип 15,2 с на окно 47,4 с: три прохода — 0–6,5 без плашки (×0,65) → 11–15,2 чистый хвост (×0,6) → повтор 1–6,5 ×0,5 (O29);
# бейдж ANHUI (7–11 с) не показываем вовсе
PARK_A1, PARK_B0, PARK_B1 = 6.5, 11.0, 15.2
T4_P1 = CONTENT_AT[2] + PARK_A1 / 0.65
T4_P2 = T4_P1 + (PARK_B1 - PARK_B0) / 0.6
T4_VIDEO_END = T4_P2 + (PARK_A1 - 1.0) / 0.5


def sc_park_b(t):
    t0 = CONTENT_AT[2]
    if t < T4_P1:
        fr = V("ai_self_parking_car.mp4", 0.0, WIDE_BOX[2:], CROP_PARK, speed=0.65, src_end=PARK_A1).at(t - t0)
        label = "Китай · автопаркинг без водителя (замедленно)"
    elif t < T4_P2:
        fr = V("ai_self_parking_car.mp4", PARK_B0, WIDE_BOX[2:], None, speed=0.6, src_end=PARK_B1).at(t - T4_P1)
        label = "Китай · автопаркинг без водителя (замедленно)"
    else:
        fr = V("ai_self_parking_car.mp4", 1.0, WIDE_BOX[2:], CROP_PARK, speed=0.5, src_end=PARK_A1).at(t - T4_P2)
        label = "Повтор, замедленно"
    right = [S.panel((1150, 505, 666, 290), entry(t, t0, 0.5), title="Ночной рейс по паркингу"),
             rows_by_cues((1180, 575, 620, 220), [("Где", "подземный паркинг, провинция Аньхой"), ("Срабатываний за ночь", "868 раз"),
                                                  ("За рулём", "никого — машина сама")],
                          t, [t0 + 0.3, T4_868, T4_GUARD], px=22, label_px=15)]
    chips = S.chips_by_cues(CH_W, [("Хозяин", "мирно спал дома"), ("Итог", "угомонился и припарковался сам")],
                             t, [T4_NIGHT, T4_GUARD])
    return vbox(t, t0, fr, label, WIDE_BOX, right=right, chips=chips)


def sc_park_c(t):
    t0 = T4_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Итог ночи"),
              rows_by_cues((1306, 180, 500, 140), [("Утром", "машина как ни в чём не бывало стояла у соседней")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T4_PROVINCE, "tick", -20)

# ────────────────────────────────────────────────── сюжет: сорока Баньгит (Уэльс)
def sc_magpie(t):
    return stinger(stinger_base(t, 3, ("Сорока Баньгит «крышует» свой район", "заходит в магазины, собирает дань", kick(3, "Уэльс"))), t, 3)


ev(S_MAGPIE, "swoosh", -16); ev(T2_NAME, "click", -20)

MAGPIE_END = 55.8   # хвост с 56,5 — чёрный экран CapCut (промер яркости по 0,5 с)


def sc_magpie_b(t):
    t0 = CONTENT_AT[3]
    fr = V("magpie_pet.mp4", 2.5, MAG_BOX[2:], CROP_MAG, src_end=MAGPIE_END).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Баньгит в деле"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 52.9, 14.0, point=(-3.5, 52.3), label="Уэльс")]
    chips = S.chips_by_cues(CH, [("Повадки", "заходит в магазины, гоняет животных"), ("Ловят", "только на блестящие монеты")],
                             t, [T2_SHOPS, T2_COINS])
    return vbox(t, t0, fr, "Уэльс · пернатый авторитет", MAG_BOX, right=right, chips=chips)


ev(T2_TRIBUTE, "tick", -20); ev(T2_AUTHORITY, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: чемоданы в аэропорту (Франция)
def sc_luggage(t):
    img = olga_frame(t, lt=("Чемоданы кувыркаются на тележке", "аэропорт, Франция", kick(4, "Франция")), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(T_FR_AIRPORT, "swoosh", -16); ev(T_FR_BAGGAGE, "click", -20)

T_FR_VIDEO_END = T_FR_AIRPORT + 23.0


def sc_luggage_b(t):
    t0 = T_FR_AIRPORT   # стинг sc08 держит экран от JOIN[2] до сюда
    fr = V("airport_luggage.mp4", 0.0, (444, 788), src_end=23.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Франция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "France", 2.5479, 49.0097, 7.0, point=(2.5479, 49.0097), label="Франция")]
    chips = S.chips_by_cues(CH, [("Снято", "в одном из аэропортов"), ("Колёсики", "в самостоятельное путешествие"),
                                  ("Принцип", "«не моё — не жалко»")], t, [T_FR_AIRPORT, T_FR_SALTO, T_FR_PRINCIPLE])
    return vbox(t, t0, fr, "Франция · разгрузка багажа", (684, 125, 444, 788), right=right, chips=chips)


def sc_luggage_c(t):
    """клип закончился — её рассуждение про авиабилет и аттракцион, панель справа"""
    t0 = T_FR_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Аттракцион в цене билета"),
              rows_by_cues((1306, 180, 500, 220),
                           [("В стоимость билета", "входит аттракцион для чемодана"), ("Радоваться", "что чемодан вообще прилетел")],
                           t, [T_FR_TICKET, T_FR_GLAD], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_FR_TICKET, "tick", -20)

# ────────────────────────────────────────────────── сюжет 1: тюрьма в Индии
def sc_prison(t):
    img = olga_frame(t, lt=("Заключённый спокойно вышел из тюрьмы", "через главный вход, Индия", kick(5, "Индия")), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(S_PRISON, "swoosh", -16); ev(T_IN_INDIA, "click", -20)

IN_BOX = (740, 130, 440, 713)
T_IN_VIDEO_END = CONTENT_AT[5] + 21.0   # клип 21,56 с целиком


def sc_prison_b(t):
    t0 = CONTENT_AT[5]   # стинг sc02 + нижняя треть держат экран от JOIN[1] до сюда; клип идёт с первого кадра
    fr = V("india_prison_walkout.mp4", 0.0, (440, 713), CROP_IN, src_end=21.56).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Индия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "India", 77.2090, 28.6139, 10.0, point=(77.2090, 28.6139), label="Индия")]
    chips = S.chips_by_cues(CH, [("Приговор", "пожизненное заключение, убийство"), ("Ушёл", "через главный вход, помахав охраннику")],
                             t, [T_IN_SENTENCE, T_IN_WAVE])
    return vbox(t, t0, fr, "Индия · побег через главный вход", IN_BOX, right=right, chips=chips)


def sc_prison_c(t):
    """дальше — её ирония про тюремщиков и полицию, панель справа"""
    t0 = T_IN_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Нашли виноватых"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Беглец", "разыскивает полиция"), ("Двое сотрудников", "отстранены от работы"),
                            ("Её вывод", "«не тюрьма, а проходной двор»")],
                           t, [t0 + 0.3, T_IN_STAFF, T_IN_NOTICE], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_IN_SEARCH, "tick", -20); ev(T_IN_SCARY, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: муха на выступлении президента Уганды
def sc_fly(t):
    img = olga_frame(t, lt=("Муха помешала речи президента", "Уганда — новая боевая задача для армии", kick(6, "Уганда")), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(S_FLY, "swoosh", -16); ev(T_UG_FLY, "click", -20)

UG_BOX = strip_box(CROP_UG)
T_UG_PASS1 = CONTENT_AT[6] + 17.5                 # клип целиком 0–17,8 (с 18-й — другая сцена)
T_UG_VIDEO_END = T_UG_PASS1 + (16.5 - 8.0) / 0.5  # повтор 8–16,5 ×0,5 = 17 с → накрывает «вы только посмотрите на это» (его правило 03.12)


def sc_fly_b(t):
    t0 = CONTENT_AT[6]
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


def sc_fly_c(t):
    t0 = T_UG_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Итог операции"),
              rows_by_cues((1306, 180, 500, 140), [("Муха", "даже не подозревала о масштабе своей дерзости")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_UG_LOOK, "whoosh", -18); ev(T_UG_AWARD, "tick", -20)

# ────────────────────────────────────────────────── сюжет: детские электромобили, Филадельфия → Бостон
def sc_tinycar(t):
    return stinger(stinger_base(t, 7, ("На детских машинках из Филадельфии в Бостон", "~800 км ради благотворительности", kick(7, "США"))), t, 7)


ev(S_TINYCAR, "swoosh", -16); ev(T6_800KM, "click", -20)

TINY_END = 92.8   # хвост с 93,0 — чёрный экран


# чистые отрезки по листу: 5–16 (две машинки, девушка), 20–42 (кошелёк, город), 63–69,5 (обе машут), 80–89,5 (мост Франклина)
TC_SEG = [(5.0, 16.0), (20.0, 31.0), (35.0, 42.0), (63.0, 69.5), (80.0, 92.5)]   # 31–34 стикеры-эмодзи, 42–51 реклама


def sc_tinycar_b(t):
    t0 = CONTENT_AT[7]
    e = t - t0
    for a, b in TC_SEG:
        if e < b - a:
            fr = V("tiny_car_record.mp4", a, TC_BOX[2:], CROP_TC, src_end=b).at(e)
            break
        e -= b - a
    else:
        fr = V("tiny_car_record.mp4", 80.0, TC_BOX[2:], CROP_TC, src_end=92.5).at(12.4)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Марафон на игрушках"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 70.0, point=(-71.06, 42.36), label="Бостон"),
             S.route_icon(MAPBOX_T, t - t0, -98.0, 40.0, 70.0, (-75.16, 39.95), (-71.06, 42.36), kind="truck", t0=1.0, dur=14.0, bulge=0.12, keep=True)]
    chips = S.chips_by_cues(CH, [("Путь", "почти 800 км, около 50 дней в дороге"), ("Собрали", "20 тысяч долларов на благотворительность")],
                             t, [T6_50DAYS, T6_20K])
    return vbox(t, t0, fr, "США · Филадельфия — Бостон", TC_BOX, right=right, chips=chips)


ev(T6_50DAYS, "tick", -20); ev(T6_20K, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: макаки воруют вещи (Таиланд)
def sc_macaque(t):
    img = olga_frame(t, lt=("Макаки воруют у туристов вещи", "меняют добычу на бананы, Таиланд", kick(8, "Таиланд")), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(T_TH_STEAL, "swoosh", -16); ev(T_TH_BACKPACK, "click", -20)

T_TH_VIDEO_END = T_TH_STEAL + 9.0       # первый заход: макака на рюкзаке мужчины (0–9 с клипа)
T_TH_VIDEO2_END = T_TH_CLIENT + 14.5    # второй заход на «клиент имеется… гражданочка»: макака и женщина с сумкой (7–21,9 с)
TH_BOX = (S.SAFE_X, 150, 608, 532)


def sc_macaque_b(t):
    t0 = T_TH_STEAL   # стинг sc10 держит экран от JOIN[3] до сюда
    fr = V("macaque_backpack.mp4", 0.0, (608, 532), src_end=9.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Таиланд"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Thailand", 98.7784, 7.7407, 8.0, point=(98.7784, 7.7407), label="Пхи-Пхи")]
    chips = S.chips_by_cues(CH, [("Воруют", "очки, деньги, телефоны")], t, [T_TH_BACKPACK])
    return wide(t, t0, fr, "Таиланд · макаки-карманники", right, chips, box=TH_BOX)


def sc_macaque_c(t):
    """факты про расценки — ведущая в кадре, панель справа"""
    t0 = T_TH_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Расценки макак"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Добычу меняют", "на бананы у местных"), ("Тариф", "за каждый трофей — банан"),
                            ("Ценная добыча", "ещё и премия")],
                           t, [t0 + 0.3, T_TH_PRICE, T_TH_BONUS], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc_macaque_d(t):
    """она комментирует кадры («клиент имеется… гражданочка… посмотрите») — второй заход клипа с 7-й секунды"""
    t0 = T_TH_CLIENT
    fr = V("macaque_backpack.mp4", 7.0, (608, 532), src_end=21.9).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Таиланд · «клиент имеется»"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Thailand", 98.7784, 7.7407, 8.0, point=(98.7784, 7.7407), label="Пхи-Пхи")]
    chips = S.chips_by_cues(CH, [("Гражданочка", "мы с вами ещё не закончили"), ("Сотрудники", "ни минуты без дела")],
                             t, [t0 + 5.0, T_TH_LOOK])
    return wide(t, t0, fr, "Таиланд · за работой", right, chips, box=TH_BOX)


def sc_macaque_e(t):
    """где встречаются и её вопрос про конкуренцию — панель"""
    t0 = T_TH_VIDEO2_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Где встречаются"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Чаще всего", "острова Пхи-Пхи, реже Паттайя"), ("Её вопрос", "территории поделили или конкуренция?")],
                           t, [t0 + 0.3, T_TH_QUESTION], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_TH_PRICE, "tick", -20); ev(T_TH_CLIENT, "swoosh", -16); ev(T_TH_ISLAND, "tick", -20); ev(T_TH_QUESTION, "click", -20)

# ────────────────────────────────────────────────── сюжет 5: кот-«гвардеец»
def sc_cat(t):
    img = olga_frame(t, lt=("Кот «патрулирует» дом как гвардеец", "ежедневный обход комнат", kick(9)), lt_k=lt_after(t, 9))
    return stinger(img, t, 9)


ev(T_CT_GUY, "swoosh", -16); ev(T_CT_MARCH, "click", -20)

T_CT_VIDEO_END = T_CT_GUY + 11.5        # первый заход: марш по комнате (0–11,5 с)
T_CT_VIDEO2_END = T_CT_SERVICE + 6.0    # второй заход на «гражданочка, не мешайте»: кот и хозяйка (11,5–17,5 с; «ByeBye!» с ~18 с не берём)
CT_BOX = (S.SAFE_X, 110, 1000, 562)


def sc_cat_b(t):
    t0 = T_CT_GUY   # стинг sc12 держит экран от JOIN[5] до сюда
    fr = V("cat_patrol.mp4", 0.0, (1000, 562), src_end=11.5).at(t - t0)
    chips = S.chips_by_cues(CH, [("Раз-два", "правый фланг, левый фланг"), ("Походочка", "настоящий гвардеец")],
                             t, [T_CT_MARCH, T_CT_MARCH + 5.0])
    return wide(t, t0, fr, "Видео · кот на «патрулировании»", chips=chips, box=CT_BOX)


def sc_cat_c(t):
    t0 = T_CT_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Несение службы"),
              rows_by_cues((1306, 180, 500, 220),
                           [("По словам хозяйки", "патрулирует дом ежедневно"), ("Не отвлекают", "ни мячик, ни еда")],
                           t, [t0 + 0.4, T_CT_PATROL + 3.5], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc_cat_d(t):
    """«гражданочка, не мешайте несению службы» — хозяйка в кадре, второй заход клипа"""
    t0 = T_CT_SERVICE
    fr = V("cat_patrol.mp4", 11.5, (1000, 562), src_end=17.5).at(t - t0)
    chips = S.chips_by_cues(CH, [("Гражданочка", "не мешайте несению службы")], t, [t0 + 0.3])
    return wide(t, t0, fr, "Видео · «продолжаем патрулирование»", chips=chips, box=CT_BOX)


def sc_cat_e(t):
    t0 = T_CT_VIDEO2_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Какая прелесть"),
              rows_by_cues((1306, 180, 500, 140), [("Надеемся", "хозяйка выдаёт паёк за службу")], t, [t0 + 0.4], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_CT_OWNER, "tick", -20); ev(T_CT_SERVICE, "swoosh", -16); ev(T_CT_PAYOK, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: пожарная часть в Берне на рельсах
def sc_bern(t):
    img = olga_frame(t, lt=("Пожарную часть переставили на рельсах", "Берн, Швейцария, здание 1958 года", kick(10, "Швейцария")), lt_k=lt_after(t, 10))
    return stinger(img, t, 10)


ev(S_BERN, "swoosh", -16); ev(T_BN_RAILS, "click", -20)

BN_BOX = S.LSTAGE
T_BN_PASS1 = CONTENT_AT[10] + 31.0                 # вебкамера целиком 0–31,8
T_BN_VIDEO_END = T_BN_PASS1 + (21.0 - 12.0) / 0.5  # повтор самого переезда 12–21 с ×0,5 = 18 с → накрывает «посмотрите, как это происходило» (гейт posmotrite)


def sc_bern_b(t):
    t0 = CONTENT_AT[10]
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


def sc_bern_c(t):
    t0 = T_BN_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Новая жизнь здания"),
              rows_by_cues((1306, 180, 500, 140), [("Будущее", "жилой дом на 8 человек")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_BN_LOOK, "whoosh", -18); ev(T_BN_HOUSE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: мусоровозы с ИИ-камерами в Далласе
def sc_garbage(t):
    img = olga_frame(t, lt=("Мусоровозы с ИИ-камерами штрафуют жителей", "Даллас, США", kick(11, "США")), lt_k=lt_after(t, 11))
    return stinger(img, t, 11)


ev(S_GARBAGE, "swoosh", -16); ev(T_GT_DALLAS, "click", -20)

GT_BOX = S.LSTAGE
T_GT_VIDEO_END = CONTENT_AT.get(11, 0.0) + 36.0   # сюжет вырезан его командой 03.12; сцены сохранены на случай возврата


def sc_garbage_b(t):
    t0 = CONTENT_AT[11]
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


def sc_garbage_c(t):
    t0 = T_GT_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 260), k, title="Экономия на штрафах"),
              rows_by_cues((1306, 180, 500, 180),
                           [("Та же машина", "и мусор собирает, и ищет нарушения"), ("Её вывод", "«всё ради нашего с вами благополучия»")],
                           t, [t0 + 0.3, T_GT_BUDGET], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_GT_PHOTO, "tick", -20); ev(T_GT_FINE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 8: черепаха и стремянка
def sc_turtle(t):
    img = olga_frame(t, lt=("Черепаха утащила хозяйственную стремянку", "размеры её не смутили", kick(12)), lt_k=lt_after(t, 12))
    return stinger(img, t, 12)


ev(S_TURTLE, "swoosh", -16); ev(T_TR_LADDER, "click", -20)

TR_BOX = strip_box(CROP_TR)


def sc_turtle_b(t):
    t0 = CONTENT_AT[12]
    fr = V("tortoise_ladder.mp4", 5.0, TR_BOX[2:], CROP_TR, src_end=33.9).at(t - t0)   # 0–4 с — кнопки плеера поверх записи
    chips = S.chips_by_cues(CH, [("Камера", "зафиксировала похищение во дворе"), ("Цель", "хозяйственная стремянка в рост человека")],
                             t, [T_TR_LOOK, T_TR_LADDER])
    return vbox(t, t0, fr, "Черепаха-похитительница", TR_BOX, chips=chips)


ev(T_TR_SIZE, "tick", -20); ev(T_TR_YEARS, "tick", -20)

# ────────────────────────────────────────────────────────────── финал


# ────────────────────────────────────────────────────────────── вступление и прощание
T_INTRO_SUB = q("intro_sub", "подписывайтесь на канал", 0.0)   # вступление: плита на «подписывайтесь на канал» (как TITLE в дневных)
T_INTRO_SWAP = 12.0                                           # смена тройки тизеров


def sc_intro(t):
    """холодный старт как в дневных (его правило 28.11: окна-тизеры с первой секунды): шесть тизеров слева двумя тройками,
    ведущая окном справа внизу, плита «ОЛЬГА ДАЙДЖЕСТ» ниже окон на «подписывайтесь на канал»"""
    img = C.studio_bg(t, 1.0)
    k_title = seg(t, T_INTRO_SUB, T_INTRO_SUB + 1.2)
    k_out = smoother(seg(t, T_INTRO_SUB - 0.3, T_INTRO_SUB + 0.3))
    layers = []
    kk = seg(t, 0.2, 0.8)
    if k_out < 1:
        layers.append(S.alpha(S.kicker_line(kk, "Итоги недели", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "От быка на выборах до черепахи со стремянкой", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
    ww, wh, y = 540, 304, 330
    set_a = [(0.3, "bull_psoe_van.mp4", 8.0, None, 1.0, "Севилья · бык против фургона"),
             (0.8, "ai_self_parking_car.mp4", 0.0, CROP_PARK, 0.55, "Китай · самопаркующийся авто"),
             (1.3, "cat_patrol.mp4", 0.0, None, 1.0, "Кот на «патрулировании»")]
    set_b = [(T_INTRO_SWAP + 0.3, "macaque_backpack.mp4", 0.0, None, 1.0, "Таиланд · макаки-карманники"),
             (T_INTRO_SWAP + 0.8, "garbage_truck_ai_violations.mp4", 0.0, CROP_GT, 1.0, "Даллас · мусоровоз-инспектор"),
             (T_INTRO_SWAP + 1.3, "tortoise_ladder.mp4", 5.0, CROP_TR, 1.0, "Черепаха и стремянка")]
    teasers = set_a if t < T_INTRO_SWAP else set_b
    for i, (tw, nm, src, cr, sp, lab) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5)
        if k <= 0:
            continue
        fr = V(nm, src, (ww, wh), cr, speed=sp).at(max(0.0, t - tw))
        layers.append(S.framed(fr, (84 + i * 576, y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
    layers.append(S.olga_window(t, seg(t, 0.0, 0.5), box=(1516, 720, 320, 180)))
    img = S.over(img, *[l for l in layers if l is not None])
    img = S.flash(img, seg(t, T_INTRO_SWAP, T_INTRO_SWAP + 0.14), 0.5)
    if k_title > 0:
        img = S.over(img, S.title_card(k_title, small="ИТОГИ НЕДЕЛИ", cy=790))
        img = S.flash(img, seg(t, T_INTRO_SUB, T_INTRO_SUB + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


def sc_bye(t):
    """прощание из 04-12: шторка уходит, ведущая в полном кадре, кикер-призыв к комментариям (как sc18 04-12)"""
    if S.olga_hold(t) is not None:   # хвост перехода приложения в голове прощания — студийный фон + «Ваша очередь» (как sc18 04-12)
        k = seg(t, FAREWELL_AT, FAREWELL_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     line(k, "Что удивило, рассмешило, возмутило — в комментарии", 84, 230, 54, C.WHITE, "head"))
        img = chrome(img, t)
    else:
        img = olga_frame(t)
        k = seg(t, FAREWELL_HOLD_END + 1.0, FAREWELL_HOLD_END + 2.0)
        if k > 0:
            img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
        img = flash_in(img, t, FAREWELL_HOLD_END)
    return red_wipe(img, 1.0 - seg(t, FAREWELL_AT, FAREWELL_AT + 0.4))




# ────────────────────────────────────────────────────────────── список сцен
_B0 = [
    (0.0, sc_intro),
    (JOIN[1], sc_bull), (T_BL_CITY, sc_bull_b), (T_BL_VIDEO_END, sc_bull_c), (T_BL_LOOK, sc_bull_d),
    (JOIN[2], sc_park), (CONTENT_AT[2], sc_park_b), (T4_VIDEO_END, sc_park_c),
    (JOIN[3], sc_magpie), (CONTENT_AT[3], sc_magpie_b),
    (JOIN[4], sc_luggage), (T_FR_AIRPORT, sc_luggage_b), (T_FR_VIDEO_END, sc_luggage_c),
    (JOIN[5], sc_prison), (CONTENT_AT[5], sc_prison_b), (T_IN_VIDEO_END, sc_prison_c),
    (JOIN[6], sc_fly), (CONTENT_AT[6], sc_fly_b), (T_UG_VIDEO_END, sc_fly_c),
    (JOIN[7], sc_tinycar), (CONTENT_AT[7], sc_tinycar_b),
    (JOIN[8], sc_macaque), (T_TH_STEAL, sc_macaque_b), (T_TH_VIDEO_END, sc_macaque_c),
    (T_TH_CLIENT, sc_macaque_d), (T_TH_VIDEO2_END, sc_macaque_e),
    (JOIN[9], sc_cat), (T_CT_GUY, sc_cat_b), (T_CT_VIDEO_END, sc_cat_c), (T_CT_SERVICE, sc_cat_d), (T_CT_VIDEO2_END, sc_cat_e),
    (JOIN[10], sc_bern), (CONTENT_AT[10], sc_bern_b), (T_BN_VIDEO_END, sc_bern_c),
    (JOIN[11], sc_garbage), (CONTENT_AT[11], sc_garbage_b), (T_GT_VIDEO_END, sc_garbage_c),
    (JOIN[12], sc_turtle), (CONTENT_AT[12], sc_turtle_b),
    (FAREWELL_AT, sc_bye),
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
VOICE_PIECES = [(OUT(_a), _a, _b - _a) for _a, _b in SEGMENTS]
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
