#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 04-12: 8 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Китайское ТВ показало военные учения: человекоподобный робот-солдат и стаи роботов-волков — china_robot_army.mp4 (CGTN, 27,17 с)
2 Сорока по кличке Баньгит в уэльском посёлке «крышует» район — magpie_pet.mp4 (соцсети, 58,3 с, хвост с 56,3 — чёрный экран)
3 В Индии отец вместо свадьбы подарил несостоявшимся сватам игрушечный внедорожник — india_toy_gift.mp4 (58,6 с)
4 В Китае электромобиль сам парковался всю ночь, 868 раз — ai_self_parking_car.mp4 (камера паркинга, англ. титр, 15,3 с)
5 Санта-Моника: рождественская деревушка в швейцарском стиле, споры про «ненастоящий» снег/ИИ — santa_monica_pier.mp4 (62,4 с)
6 Две американки едут на детских электромобилях из Филадельфии в Бостон (~800 км, благотворительность) — tiny_car_record.mp4 (94,7 с, хвост с 92,8 — чёрный экран)
7 Куропатка в британском нацпарке (Йоркшир) бросается на туристов — grouse_attack.mp4 (50,4 с)
8 Лемингтон: машина по навигатору заехала на край набережной и зависла — night_highway.mp4 (25,8 с, тёмная ночная съёмка, картинка нечитаема)

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст).

ПОРЯДОК СЮЖЕТОВ — его команда 04.12.2026: самопаркующийся автомобиль (4) вперёд, затем роботы-солдаты (1),
затем сорока (2), «ну и дальше так, как оно есть» — остальные (3, 5, 6, 7, 8) в порядке записи.
ORDER = [4, 1, 2, 3, 5, 6, 7, 8].

Запись — один непрерывный дубль со стыками ВНУТРИ; стыки найдены numpy-сканом (python3 proverka.py perehody
golos/olga.mov — МИНА 04.12: без явного пути скрипт брал archiv/olga.mov, которым был вчерашний файл):
49.56–51.63 / 105.83–107.90 / 170.06–172.13 / 221.96–224.00 / 267.33–267.80(слабый, внутри сюжета 5) /
277.23–279.30 / 329.63–331.70 / 360.06–362.10 / 406.83–408.90 — перед сюжетами 2,3,4,5(,слабый внутри),6,7,8
и перед прощанием. Между интро и сюжетом 1 стыка нет (запись начинается одним дублём).
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Китайское телевидение показало военные учения: робота-солдата и стаи роботов-волков",
    2: "Уэльс: сорока по кличке Баньгит «крышует» свой район — заходит в магазины, собирает дань",
    3: "Индия: отец вместо свадьбы подарил несостоявшимся сватам игрушечный внедорожник",
    4: "Китай: электромобиль всю ночь сам парковался — система сработала 868 раз",
    5: "Санта-Моника: рождественская деревушка в швейцарском стиле — споры из-за «ненастоящего» снега",
    6: "Две американки едут на детских электромобилях из Филадельфии в Бостон ради благотворительности",
    7: "Британия: куропатка в национальном парке Йоркшира бросается на туристов",
    8: "Лемингтон: машина по указанию навигатора заехала на край набережной и зависла",
}
ORDER = [4, 1, 2, 3, 6, 5, 7, 8]   # его команда 04.12.2026: самопаркующийся вперёд, роботы, сорока, Индия; отсмотр v1: машинки (6) перед ярмаркой (5)
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

END = 427.6   # хвост записи: с 427,9 чёрный экран; речь («До скорого!») кончается 426,68 — промер яркости по 0,3 с

# Отрезки мастера в ПОРЯДКЕ ЗАПИСИ. Границы — НАЧАЛО стыка дублей (numpy-скан), не первые слова после него: его отсмотр v1 04.12
# («при переходах она замирает, некрасиво… прикрыть затемняющейся частью») — замершие 1–2 с кадра из приложения иначе остаются в хвосте
# предыдущего сюжета в полном кадре; теперь они целиком под отбивкой (dur = 2,4 + (S_n − стык), 3,2–4,0 с). Перед прощанием — стык
# 406,83–407,60 выброшен (тишина, речи нет), финал стартует со вспышкой на 407,60.
# Его слово 04.12 (три раза подряд): «на стыках ведущая не должна замирать… вообще». Поэтому неподвижные кадры стыка (цифровая тишина
# от начала стыка до её первого слова, 0,8–1,3 с) ВЫБРОШЕНЫ из шкалы (CUTS), отрезок стартует за 0,25 с до первого слова, а остаток
# перехода (до конца окна OLGA_HOLD) — под отбивкой на студийном фоне БЕЗ ведущей (stinger_base). Предыдущий отрезок кончается на начале стыка.
SPL = {2: (49.56, 51.63), 3: (105.83, 107.90), 4: (170.06, 172.13), 5: (221.96, 224.00), 6: (277.23, 279.30), 7: (329.63, 331.70),
       8: (360.06, 362.10), 9: (406.83, 408.90)}          # стыки дублей (numpy-скан), ключ — сюжет ПОСЛЕ стыка (9 — прощание)
SFIRST = {2: 50.60, 3: 107.06, 4: 170.86, 5: 223.14, 6: 278.12, 7: 330.74, 8: 361.62, 9: 407.94}   # её первое слово по whisper (справочно)
# Его отсмотр v2 04.12 («обрубаешь слова, обрезаешь буквы»): границы — ПО ЗВУКУ, не по картинке и не по whisper. Самая длинная пауза
# (RMS 10 мс < −50 дБ) внутри каждого стыка; конец отрезка = начало паузы + 0,12, старт следующего = конец паузы − 0,08.
# Речь на пяти стыках кончается ПОЗЖЕ начала визуального перехода (до 0,9 с) — этот хвост с белой рамкой приложения закрывает красная
# шторка RED_WIPE, которая входит в конце отрезка и перетекает в отбивку следующего сюжета (story_open стартует уже с вошедшей шторкой).
ENDP = {2: 50.12, 3: 106.18, 4: 170.71, 5: 222.88, 6: 277.42, 7: 329.99, 8: 360.45, 9: 407.39}   # конец отрезка ПЕРЕД стыком n
START = {2: 50.78, 3: 107.06, 4: 171.01, 5: 223.62, 6: 278.10, 7: 330.73, 8: 361.85, 9: 407.95}  # старт отрезка ПОСЛЕ стыка n
SEG = {
    0: (0.0, 11.52),               # холодный старт (стыка перед сюжетом 1 нет)
    1: (11.52, ENDP[2]),           # роботы-солдаты Китая
    2: (START[2], ENDP[3]),        # сорока Баньгит
    3: (START[3], ENDP[4]),        # Индия, игрушечный внедорожник
    4: (START[4], ENDP[5]),        # самопаркующийся автомобиль
    5: (START[5], ENDP[6]),        # Санта-Моника
    6: (START[6], ENDP[7]),        # Филадельфия → Бостон
    7: (START[7], ENDP[8]),        # куропатка, Йоркшир
    8: (START[8], ENDP[9]),        # Лемингтон, набережная
    9: (START[9], END),            # прощание
}
SEGMENTS = [SEG[0]] + [SEG[n] for n in ORDER] + [SEG[9]]
OUTRO_AT = SEG[9][0]
CUTS = [(ENDP[n], START[n]) for n in SPL]   # выброшенные паузы стыков (тишина, речи нет); сюжеты не вырезались
WIPE_IN = 0.55   # красная шторка входит за столько до конца отрезка (и не позже начала визуального стыка)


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
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками), не выверенный текст.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "вы пока подписывайтесь на канал", 3)

# ── сюжет 1: роботы-солдаты и роботы-волки Китая
S1 = q("s1", "мы с вами видели как роботы", TITLE)
T1_LOOK = q("t1_look", "а теперь полюбуйтесь", S1)
T1_SHOW = q("t1_show", "китайское телевидение показало", T1_LOOK)
T1_WOLVES = q("t1_wolves", "целые стаи роботов волков", T1_SHOW)
T1_OATH = q("t1_oath", "присягу кому не давать будут государству", T1_WOLVES)
T1_ORDERS = q("t1_orders", "будет отдавать приказы", T1_OATH)

# ── сюжет 2: сорока Баньгит (Уэльс)
S2 = q("s2", "ну вот не зря же говорят", T1_ORDERS)
T2_PLACE = q("t2_place", "в одном из поселков уэльса", S2)
T2_NAME = q("t2_name", "сорока по кличке баньгит", T2_PLACE)
T2_SHOPS = q("t2_shops", "безцеремонно заходит в магазины", T2_NAME)
T2_COINS = q("t2_coins", "блестящими монетами", T2_SHOPS)
T2_TRIBUTE = q("t2_tribute", "дань с местных предпринимателей", T2_COINS)
T2_AUTHORITY = q("t2_authority", "пернатой криминальный авторитет", T2_TRIBUTE)

# ── сюжет 3: Индия — игрушечный внедорожник вместо свадьбы
S3 = q("s3", "папа может все что угодно", T2_AUTHORITY)
T3_INDIA = q("t3_india", "в индии мужчина собирался выдать замуж", S3)
T3_LAND = q("t3_land", "продал земельный участок стоимостью 4 миллиона", T3_INDIA)
T3_SUV = q("t3_suv", "потребовали еще и внедорожник", T3_LAND)
T3_10PM = q("t3_10pm", "продержал их с утра до 10 часов вечера", T3_SUV)
T3_TOY = q("t3_toy", "вручил им игрушечный внедорожник", T3_10PM)
T3_CANCEL = q("t3_cancel", "отменил свадьбу", T3_TOY)

# ── сюжет 4: самопаркующийся электромобиль (Китай, 868 раз)
S4 = q("s4", "нет ну я понимаю что конечно", T3_CANCEL)
T4_PROVINCE = q("t4_province", "в китайской провинции электромобиль", S4)
T4_NIGHT = q("t4_night", "ночные тренировки на парковке", T4_PROVINCE)
T4_868 = q("t4_868", "868 раз", T4_NIGHT)
T4_GUARD = q("t4_guard", "удивление охранника", T4_868)

# ── сюжет 5: Санта-Моника, рождественская деревушка
S5 = q("s5", "не друзья мои ну если есть желание", T4_GUARD)
T5_CALIF = q("t5_calif", "в калифорнии организовали рождественскую", S5)
T5_SWISS = q("t5_swiss", "в швейцарском стиле", T5_CALIF)
T5_AI = q("t5_ai", "при помощи нейросети", T5_SWISS)

# ── сюжет 6: детские электромобили, Филадельфия → Бостон
S6 = q("s6", "нет ну я понимаю при нынешней стоимости бензина", T5_AI)
T6_PHILLY = q("t6_philly", "две американки отправились из филадельфии", S6)
T6_800KM = q("t6_800km", "почти 800 километров", T6_PHILLY)
T6_50DAYS = q("t6_50days", "почти 50 дней в дороге", T6_800KM)
T6_20K = q("t6_20k", "собрали 20 тысяч долларов", T6_50DAYS)

# ── сюжет 7: куропатка, Йоркшир
S7 = q("s7", "так а помните нашу начало выпуска", T6_20K)
T7_PARK = q("t7_park", "в британском национальном парке куропатка", S7)
T7_PHONE = q("t7_phone", "так она и на телефон бросилась", T7_PARK)

# ── сюжет 8: Лемингтон, машина на краю набережной
S8 = q("s8", "помните друзья финальную сцену", T7_PHONE)
T8_FILM = q("t8_film", "из знаменитого фильма 1969 года", S8)
T8_LEAM = q("t8_leam", "в британском лимингтоне разыгралась", T8_FILM)
T8_EDGE = q("t8_edge", "заехать на самый край набережной", T8_LEAM)
T8_NAV = q("t8_nav", "навигатор сообщил что до пункта назначения", T8_EDGE)

OUTRO = q("outro", "а теперь друзья мои ваша очередь", T8_NAV)

# стыки записи (JOIN[n] — перед сюжетом n)
JOIN = {n: SEG[n][0] for n in ORDER}
S.OLGA_HOLD = [(49.56, 51.63), (105.83, 107.90), (170.06, 172.13), (221.96, 224.00), (267.33, 267.80),
               (277.23, 279.30), (329.63, 331.70), (360.06, 362.10), (406.83, 408.90)]
S.CAP_BREAKS = list(CUTS)

OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
MAPBOX_T = (1150, 495, 666, 285)
CH = (84, 700, 1000, 60)

# ── кропы (доли кадра), полосы промерены ЧИСЛОМ (max яркости строк/столбцов по 8 кадрам, порог 14) + листы ×2 по секунде
CROP_ROBOT = (0.0, 0.235, 1.0, 0.846)    # china_robot_army: картинка 0.156–0.846, бейдж CGTN до 0.222 (промер циана по 8 кадрам) → срез до 0.235; англ. титр 0–5,5 с → src 5.5
CROP_MAG = (0.344, 0.396, 0.667, 0.629)  # magpie_pet: полоса 124×217 в центре (BBC), сверху знак BBC и имена авторов → ещё 9 % полосы; 0–2 с титр → src 2.5
CROP_IND = (0.012, 0.205, 0.988, 0.795)  # india_toy_gift: полосы сверху/снизу + красные кромки по бокам; 0–4 с размыто → src 4.5
CROP_SM = (0.0, 0.381, 1.0, 0.620)       # santa_monica_pier: полоса 384×203; «Santa Monica Pier»/SM©U 0–5 с → src 5.5
CROP_TC = (0.0, 0.375, 1.0, 0.627)       # tiny_car_record: полоса 384×214; стикеры 0–4, карта 16–19, реклама игры 42–51, титры 73–79 — обходим отрезками
CROP_NH = (0.0, 0.401, 1.0, 0.626)       # night_highway: полоса 384×208 (BBC), знак BBC сверху слева → ещё 8 %
CROP_PARK = (0.0, 0.21, 1.0, 1.0)        # ai_self_parking_car 836×720: белая плашка-титр сверху 0–6 с; бейдж ANHUI 7–11 с — обходим отрезком 11–15,2
SRC_W, SRC_H = 384, 848


def strip_box(crop, x=84, top=160, scale=2.6, srcw=SRC_W, srch=SRC_H, maxw=1000):
    """окно под полосу внутри контейнера: ширина ≤2,6× исходной полосы, пропорции полосы"""
    pw, ph = (crop[2] - crop[0]) * srcw, (crop[3] - crop[1]) * srch
    w = int(min(maxw, round(pw * scale)))
    h = int(round(w * ph / pw))
    return (x, top, w, h)


ROBOT_BOX = (690, 130, 528, 713)   # портрет 384×518 → ×1,38
IND_BOX = (690, 130, 535, 713)     # портрет 375×500 → ×1,43
MAG_BOX = (600, 130, 447, 713)   # его слово 04.12 (отсмотр v1): «сороку побольше, чуть влево, пускай плохое качество» — ×3,6, во всю высоту
SM_BOX = strip_box(CROP_SM)                      # 998×528
TC_BOX = strip_box(CROP_TC, top=140)             # 998×556
NH_BOX = strip_box(CROP_NH)                      # 998×~497
WIDE_BOX = (84, 140, 1000, 580)    # ландшафтные (паркинг 836×569 после кропа, куропатка 640×360) — слева, чтобы не лезть под панель/карту
CH_W = (84, 760, 1000, 60)         # чипы под широким окном

_ST = {
    1: (S1, "Робот-солдат и стаи роботов-волков", "Китай"),
    2: (S2, "Сорока «крышует» район", "Уэльс, Великобритания"),
    3: (S3, "Игрушечный внедорожник вместо свадьбы", "Индия"),
    4: (S4, "Электромобиль сам парковался 868 раз", "Китай"),
    5: (S5, "Рождественская деревушка — «ненастоящий» снег", "Санта-Моника, США"),
    6: (S6, "На детских машинках из Филадельфии в Бостон", "США"),
    7: (S7, "Куропатка нападает на туристов", "Йоркшир, Великобритания"),
    8: (S8, "Машина зависла на краю набережной", "Лемингтон, Великобритания"),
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
    return seg(t, t0 + dur + SHUT, t0 + dur + SHUT + 0.6)   # плита уходит до dur+SHUT (шторка вошла заранее, red_wipe)


SHUT = 0.45   # время входа шторки в story_open (k1)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    # шторка уже вошла в конце предыдущего отрезка (red_wipe) — отбивка стартует с tt = SHUT, красное непрерывно через склейку
    return S.over(img, S.story_open(t - t0 + SHUT, NUM[n], title, place or "", dur=dur + SHUT))


def red_wipe(img, k):
    """красная шторка story_open (та же геометрия, k 0..1 — вход слева направо) поверх кадра: закрывает хвост отрезка перед склейкой"""
    if k <= 0:
        return img
    im = C.layer()
    d = ImageDraw.Draw(im)
    x_in = C.lerp(-W * 0.6, W * 1.3, C.out_cubic(min(1.0, k))) * C.SS
    x_out = -W * 0.6 * C.SS
    d.polygon([(x_out - 380 * C.SS, 0), (x_in, 0), (x_in - 380 * C.SS, H * C.SS), (x_out - 760 * C.SS, H * C.SS)], fill=C.RED + (255,))
    return S.over(img, C.done(im))


def wipe_k(m):
    """доля входа шторки для мастер-времени m: в конце каждого отрезка, кроме последнего"""
    for i, (a, b) in enumerate(SEGMENTS[:-1]):
        if a <= m < b:
            w0 = min(b - WIPE_IN, next((s0 for (s0, _) in SPL.values() if s0 <= b <= s0 + 3.0), b))
            return seg(m, w0, b - 0.12)
    return 0.0


def stinger_base(t, n, lt):
    """кадр под отбивкой: пока тянется хвост перехода дублей (OLGA_HOLD) — студийный фон без ведущей (его слово 04.12:
    «на стыках ведущая не должна замирать… вообще»); дальше — ведущая живьём с нижней третью после ухода шторки"""
    if S.olga_hold(t) is not None:
        return chrome(C.studio_bg(t, 1.0), t)
    return olga_frame(t, lt=lt, lt_k=lt_after(t, n))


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
        layers.append(S.alpha(line(kk, "От роботов-солдат до хулиганки-сороки", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
    ww, wh, y = 540, 304, 330
    # тизер бежит ~11 с: паркинг 0–6,5 ×0,6 без плашки; роботы с 6 с (после англ. титра); куропатка с 12-й с (сорока — полоса 124 px, в окно не годится)
    teasers = [(0.3, "ai_self_parking_car.mp4", 0.0, CROP_PARK, 0.6, "Китай · самопаркующийся авто"),
               (0.8, "china_robot_army.mp4", 6.0, CROP_ROBOT, 1.0, "Китай · роботы-солдаты"),
               (1.3, "grouse_attack.mp4", 12.0, None, 1.0, "Йоркшир · куропатка на тропе")]
    for i, (tw, nm, src, cr, sp, lab) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5)
        if k <= 0:
            continue
        fr = V(nm, src, (ww, wh), cr, speed=sp).at(max(0.0, t - tw))
        layers.append(S.framed(fr, (84 + i * 576, y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
    layers.append(S.olga_window(t, seg(t, 0.0, 0.5), box=(1516, 720, 320, 180)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0:
        img = S.over(img, S.title_card(k_title, cy=790))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────── сюжет: самопаркующийся автомобиль (Китай, 868 раз)
def sc02(t):
    return stinger(stinger_base(t, 4, ("Электромобиль сам парковался 868 раз", "подземный паркинг, Китай", kick(4, "Китай"))), t, 4)


ev(S4, "swoosh", -16); ev(T4_868, "click", -20)


# клип 15,2 с на окно 47,4 с: три прохода — 0–6,5 без плашки (×0,65) → 11–15,2 чистый хвост (×0,6) → повтор 1–6,5 ×0,5 (O29);
# бейдж ANHUI (7–11 с) не показываем вовсе
PARK_A1, PARK_B0, PARK_B1 = 6.5, 11.0, 15.2
T4_P1 = CONTENT_AT[4] + PARK_A1 / 0.65
T4_P2 = T4_P1 + (PARK_B1 - PARK_B0) / 0.6
T4_VIDEO_END = T4_P2 + (PARK_A1 - 1.0) / 0.5


def sc03(t):
    t0 = CONTENT_AT[4]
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


def sc03b(t):
    t0 = T4_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Итог ночи"),
              rows_by_cues((1306, 180, 500, 140), [("Утром", "машина как ни в чём не бывало стояла у соседней")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T4_PROVINCE, "tick", -20)

# ────────────────────────────────────────────────── сюжет: роботы-солдаты и роботы-волки (Китай)
def sc04(t):
    return stinger(stinger_base(t, 1, ("Китай показал армию будущего", "робот-солдат и стаи роботов-волков", kick(1, "Китай"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_SHOW, "click", -20)


T1_VIDEO_END = CONTENT_AT[1] + (27.1 - 5.5)   # чистый отрезок 5,5–27,1 = 21,6 с, окно 34,2 с — добиваем панелью


def sc05(t):
    t0 = CONTENT_AT[1]
    fr = V("china_robot_army.mp4", 5.5, ROBOT_BOX[2:], CROP_ROBOT, src_end=27.1).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Кадры учений"),
             rows_by_cues((1180, 575, 620, 180), [("В строю", "человекоподобный робот-солдат"), ("Рядом", "стаи роботов-волков")],
                          t, [t0 + 0.3, max(t0 + 0.9, T1_WOLVES)], px=22, label_px=15)]
    chips = S.chips_by_cues(CH, [("В строю", "робот-солдат и стаи роботов-волков"), ("Вопрос без ответа", "кому присягают — государству или разработчику")],
                             t, [T1_WOLVES, T1_OATH])
    return vbox(t, t0, fr, "Китай · военные учения", ROBOT_BOX, right=right, chips=chips)


def sc05b(t):
    t0 = T1_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 200), k, title="Без ответа"),
              rows_by_cues((1306, 180, 500, 140), [("Вопрос", "кому присягать — государству или программисту")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T1_WOLVES, "impact", -16); ev(T1_ORDERS, "tick", -20)

# ────────────────────────────────────────────────── сюжет: сорока Баньгит (Уэльс)
def sc06(t):
    return stinger(stinger_base(t, 2, ("Сорока Баньгит «крышует» свой район", "заходит в магазины, собирает дань", kick(2, "Уэльс"))), t, 2)


ev(S2, "swoosh", -16); ev(T2_NAME, "click", -20)

MAGPIE_END = 55.8   # хвост с 56,5 — чёрный экран CapCut (промер яркости по 0,5 с)


def sc07(t):
    t0 = CONTENT_AT[2]
    fr = V("magpie_pet.mp4", 2.5, MAG_BOX[2:], CROP_MAG, src_end=MAGPIE_END).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Баньгит в деле"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 52.9, 14.0, point=(-3.5, 52.3), label="Уэльс")]
    chips = S.chips_by_cues(CH, [("Повадки", "заходит в магазины, гоняет животных"), ("Ловят", "только на блестящие монеты")],
                             t, [T2_SHOPS, T2_COINS])
    return vbox(t, t0, fr, "Уэльс · пернатый авторитет", MAG_BOX, right=right, chips=chips)


ev(T2_TRIBUTE, "tick", -20); ev(T2_AUTHORITY, "tick", -20)

# ────────────────────────────────────────────────── сюжет: Индия, игрушечный внедорожник
def sc08(t):
    return stinger(stinger_base(t, 3, ("Вместо свадьбы — игрушечный внедорожник", "сваты требовали настоящий как приданое", kick(3, "Индия"))), t, 3)


ev(S3, "swoosh", -16); ev(T3_SUV, "click", -20)


T3_VIDEO_END = CONTENT_AT[3] + (58.5 - 8.5)   # 0–8 с размыто/темно; 50 с видео, окно 58,9 — хвост панелью-развязкой


def sc09(t):
    t0 = CONTENT_AT[3]
    fr = V("india_toy_gift.mp4", 8.5, IND_BOX[2:], CROP_IND, src_end=58.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Несостоявшаяся свадьба"),
             S.map_panel(MAPBOX_T, t - t0, "India", 78.9, 22.6, 22.0, point=(78.9, 22.6), label="Индия")]
    chips = S.chips_by_cues(CH, [("Продал землю", "почти 4 миллиона рублей на свадьбу"), ("Сваты просили", "внедорожник в придачу")],
                             t, [T3_LAND, T3_SUV])
    return vbox(t, t0, fr, "Индия · отменённая свадьба", IND_BOX, right=right, chips=chips)


def sc09b(t):
    t0 = T3_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Развязка"),
              rows_by_cues((1306, 180, 500, 140), [("Вручил", "игрушечный внедорожник"), ("И", "отменил свадьбу")],
                           t, [t0 + 0.3, t0 + 0.9], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T3_10PM, "tick", -20); ev(T3_CANCEL, "tick", -20)

# ────────────────────────────────────────────────── сюжет: Санта-Моника, рождественская деревушка
def sc10(t):
    return stinger(stinger_base(t, 5, ("Рождественская деревушка под вопросом", "лёд и венки — «ненастоящие»?", kick(5, "Санта-Моника"))), t, 5)


ev(S5, "swoosh", -16); ev(T5_SWISS, "click", -20)


def sc11(t):
    t0 = CONTENT_AT[5]
    fr = V("santa_monica_pier.mp4", 5.5, SM_BOX[2:], CROP_SM, src_end=62.3).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Зимняя деревня"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 70.0, point=(-118.497, 34.01), label="Санта-Моника")]
    chips = S.chips_by_cues(CH, [("Жалобы", "лёд ненастоящий, часть вывесок — от нейросети"), ("Атмосфера", "ярко, красочно, празднично")],
                             t, [T5_AI, T5_SWISS])
    return vbox(t, t0, fr, "Калифорния · спорный праздник", SM_BOX, right=right, chips=chips)


ev(T5_AI, "tick", -20)

# ────────────────────────────────────────────────── сюжет: детские электромобили, Филадельфия → Бостон
def sc12(t):
    return stinger(stinger_base(t, 6, ("На детских машинках из Филадельфии в Бостон", "~800 км ради благотворительности", kick(6, "США"))), t, 6)


ev(S6, "swoosh", -16); ev(T6_800KM, "click", -20)

TINY_END = 92.8   # хвост с 93,0 — чёрный экран


# чистые отрезки по листу: 5–16 (две машинки, девушка), 20–42 (кошелёк, город), 63–69,5 (обе машут), 80–89,5 (мост Франклина)
TC_SEG = [(5.0, 16.0), (20.0, 31.0), (35.0, 42.0), (63.0, 69.5), (80.0, 92.5)]   # 31–34 стикеры-эмодзи, 42–51 реклама


def sc13(t):
    t0 = CONTENT_AT[6]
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

# ────────────────────────────────────────────────── сюжет: куропатка, Йоркшир
def sc14(t):
    return stinger(stinger_base(t, 7, ("Куропатка объявила охоту на туристов", "бросается даже на телефоны", kick(7, "Йоркшир"))), t, 7)


ev(S7, "swoosh", -16); ev(T7_PHONE, "impact", -16)


def sc15(t):
    t0 = CONTENT_AT[7]
    fr = V("grouse_attack.mp4", 8.0, WIDE_BOX[2:], None, src_end=50.4).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Защитница болот"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 54.0, 14.0, point=(-1.9, 54.2), label="Йоркшир")]
    chips = S.chips_by_cues(CH_W, [("Территория", "вересковый луг национального парка"), ("Атакует", "и велосипедистов, и телефоны туристов")],
                             t, [T7_PARK, T7_PHONE])
    return vbox(t, t0, fr, "Йоркшир · куропатка на тропе", WIDE_BOX, right=right, chips=chips)


ev(T7_PARK, "tick", -20)

# ────────────────────────────────────────────────── сюжет: Лемингтон, машина на краю набережной
def sc16(t):
    return stinger(stinger_base(t, 8, ("Машина зависла на краю набережной", "виноват навигатор", kick(8, "Лемингтон"))), t, 8)


ev(S8, "swoosh", -16); ev(T8_EDGE, "impact", -16)


T8_VIDEO_END = CONTENT_AT[8] + 25.7   # клип 25,7 с короче окна 41,4 с — добиваем панелью про фильм-аналогию


def sc17(t):
    t0 = CONTENT_AT[8]
    fr = V("night_highway.mp4", 0.0, NH_BOX[2:], CROP_NH, src_end=25.7).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Ночной манёвр"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 52.9, 14.0, point=(-1.53, 52.29), label="Лемингтон")]   # его слово 04.12: точка ближе к центру карты
    chips = S.chips_by_cues(CH, [("Как в кино", "сцена напомнила «Ограбление по-итальянски» (1969)"), ("Причина", "навигатор повёл до последнего метра")],
                             t, [T8_FILM, T8_NAV])
    return vbox(t, t0, fr, "Лемингтон · ночная набережная", NH_BOX, right=right, chips=chips)


def sc17b(t):
    t0 = T8_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Без каскадёров"),
              rows_by_cues((1306, 180, 500, 140), [("Разница с кино", "в сценарии хотя бы было золото")], t, [t0 + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T8_NAV, "tick", -20)

# ────────────────────────────────────────────────────────────── финал
def sc18(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     line(k, "Что удивило, рассмешило, возмутило — в комментарии", 84, 230, 54, C.WHITE, "head"))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO + 1.0, OUTRO + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
    return flash_in(img, t, SPL[9][1])


_B0 = [
    (0.0, sc01),
    (JOIN[4], sc02), (CONTENT_AT[4], sc03), (T4_VIDEO_END, sc03b),
    (JOIN[1], sc04), (CONTENT_AT[1], sc05), (T1_VIDEO_END, sc05b),
    (JOIN[2], sc06), (CONTENT_AT[2], sc07),
    (JOIN[3], sc08), (CONTENT_AT[3], sc09), (T3_VIDEO_END, sc09b),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15),
    (JOIN[8], sc16), (CONTENT_AT[8], sc17), (T8_VIDEO_END, sc17b),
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


# куропатка: родной звук луга и крыльев тихо под голосом (его правило: вставка с животными — не в тишине)
ca(CONTENT_AT[7], CONTENT_AT[7] + 26.0, "grouse_attack.mp4", 8.0, -30.0)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
