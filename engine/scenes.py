#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 16-12 («мяу») — 7 сюжетов про животных на единой шкале речи Ольги.

Его слово 16.12.2026: это по-прежнему «ОЛЬГА Дайджест» (тот же движок, та же механика), но ролик
целиком про животных — он хочет, чтобы ДАЛЬШЕ, на шаге Fable, визуальность (цветовая гамма,
дополнительные приёмы/эффектики) была своей, отличной от обычных дневных выпусков. Здесь — только
база: раскадровка, якоря, кропы, панели стандартного вида (карта+факты). Цвет и добавочные эффекты —
решение Fable, намеренно не предрешаю.

Сюжеты (порядок — как в записи, видео найдено и сопоставлено по контактным листам + расшифровке):
1 США, Бруклайн (Массачусетс): поймали сову, которая нападала на прохожих сзади — но, похоже, не ту;
  нападения продолжились. Видео — copy_CB696735 (11 с, сова крупным планом + труп птицы, AP) и
  copy_4328A6B3 (12 с, царапины на руке + дом ночью, AP) по кругу.
2 Польша: спасённого из болота зубра спасатели вытаскивали три часа (9 голов), один в благодарность
  бросился на спасателей. Видео — copy_1EB1C415 (53 с, Meteoprog Poland, спасательная операция).
3 Гондурас: корова разняла драку двух водителей мототакси. Видео — copy_EFD87B07 (46 с, запись с
  видеорегистратора — корова выбегает на дорогу и бодает дерущихся).
4 Индия, Ченнаи (зоопарк Вандалур): 12-летний тигр (T37/GFD-22) сбежал и 8 дней прятался в лесу —
  70 камер-ловушек, тепловизионные дроны, слоны-поводыри; пойман дротиком со снотворным (источники:
  NPR, NBC News, Wikipedia «2026 Vandalur Zoo tiger escape»). Видео — copy_112469AF (27,5 с чистых из
  30 — с 28-й с чёрный/смазанный хвост CapCut, обрезан; похоже на съёмку камеры-ловушки/соцсетей).
5 Австралия: учёные закрепили камеры на спинных плавниках китовых акул и открыли 6 новых способов
  охоты за 20+ часов записи. Видео — copy_2F35E0F0 (107 с, подводная съёмка, точка на «посмотреть
  на подводный мир глазами акулы» закрыта видео — гейт «призыв=картинка» выполнен).
6 США, Канзас-Сити (Миссури): лабрадор Джава (5 лет) поставил рекорд Гиннесса — 8 прищепок на
  верёвке за минуту, знает 200+ команд (источник: Guinness World Records Kids, UPI). Видео —
  copy_B094B414 (33 с; с 31-й с — хвост CapCut «Made with CapCut», обрезан до 30,5 с).
7 Вьетнам: утки делают «педикюрный» массаж ног — на ноги посетителей насыпают корм. Видео —
  copy_CE997BBC (57 с, вьетнамский телеканал Thanh Nien, вьетнамские подписи в кадре — это сам
  источник, не контейнер; крупный план рук/лиц в начале — к делу не относится, берём с уток).

НЕ ИСПОЛЬЗУЮТСЯ (его правило «чего нет в озвучке — не брать вообще»): в папке дня лежали ещё
copy_1BCEE122 (медведи, Rancho Cucamonga, Калифорния — в тексте о медведях нет ни слова) и
copy_7809D970 + два фото альбатросов (Мидуэй, нацресурс США — тоже не упомянуты в речи). Исключены
целиком, не иллюстрируют ни один из 7 сюжетов.

СТЫКИ ДУБЛЕЙ — contact-sheet.yml golos (прогон 49800349864, golos/styki.json): 7 стыков, ровно по
одному перед каждым сюжетом 2–7 и перед прощанием; перед сюжетом 1 стыка нет (живая речь без остановки).

ВЫВЕРКА ТЕКСТА: опечатки whisper исправлены в golos/olga_text.txt (смысл не трогая) — «Пирнатые,
хвостатые, махнатые»→«Пернатые, хвостатые, мохнатые», «пирнату и хулиганку»→«пернатую хулиганку»,
«ородует»→«орудует», «отказавшись на свободе»→«оказавшись на свободе», «Обпринялась»→«Принялась»,
«зоопарга»→«зоопарка», «тигром умудрились попать»→«тигра умудрились попасть», «заменувшую ночь»→«за
минувшую ночь», «восьм дней... свободной график»→«восемь дней... свободный график», «тигры все-таки
поймали и вернули за парк»→«тигра всё-таки поймали и вернули в парк», «20 двух часов»→«20 часов»,
«Гайдеж нам еще не такое покажут»→«Глядишь, нам ещё не такое покажут», «хвостатые пернаты»→«хвостатые-
пернатые», «по кричке Джава»→«по кличке Джава».

КАЧЕСТВО ИСТОЧНИКОВ (его слово 16.12: «если есть видео получше — поищи»): тигр Вандалур и собака
Джава — реальные, подтверждённые сетью истории (NPR/NBC/Wikipedia; Guinness World Records Kids/UPI),
прямых ссылок на видеофайл найти не удалось (см. СОСТОЯНИЕ-ЧИТАТЬ-ПЕРВЫМ.md дня). Оба клипа (112469AF,
B094B414) — слабое место: короче нужного окна, с хвостом CapCut. Fable: при пробах проверить, не
найдётся ли оригинал почище (видео камеры-ловушки тигра, видео самой рекордной попытки Джавы), иначе —
работать тем, что есть (цикл/панель, см. ниже).
"""
from PIL import Image, ImageDraw
import math

import core as C
import studio as S
from core import W, H, seg, smoother

# ── ПАЛИТРА «ЗВЕРИНОГО» ВЫПУСКА (его слово 16.12.2026: выпуск про животных должен визуально отличаться,
# цвет и приёмы — на Fable; логика и механика те же). «Ночной лес + янтарь»: вместо ночного синего —
# глубокий зелёный, вместо красного акцента — янтарь, данные и активное слово субтитров — мятный шалфей,
# световое пятно студии — тёплое. Всё через переопределение палитры core/studio, движок не трогается:
# функции читают цвета на лету. Для обычного дневного выпуска этот блок просто не копируется.
C.BG, C.BG2, C.PANEL = (9, 17, 12), (18, 34, 22), (20, 34, 24)
C.LINE = (70, 96, 60)
C.RED, C.RED2 = (232, 146, 36), (176, 100, 18)
C.BLUE, C.BLUE2 = (118, 206, 150), (60, 140, 96)
C.SPOT = (1.15, 1.0, 0.55)
S.PANEL_FILL = (12, 24, 16, 225)
S.BUG_SUB = "ЗВЕРИНЫЙ ВЫПУСК"
PAW = C.RED      # след лапы — янтарный, как акцент
PAW_DIM = (92, 110, 84)

_TICKER = {
    1: "В США поймали сову, которая нападала на прохожих, — но, похоже, не ту",
    2: "В Польше спасённый из болота зубр погнался за своими спасателями",
    3: "В Гондурасе корова разняла дерущихся мужчин",
    4: "В Индии тигр восемь дней прятался от поисковой группы с дронами и слонами",
    5: "Китовые акулы сами показали учёным новые способы охоты",
    6: "Лабрадор Джава поставила мировой рекорд по развешиванию прищепок",
    7: "Во Вьетнаме утки делают пернатый педикюрный массаж",
}
ORDER = [1, 2, 3, 4, 5, 6, 7]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


END = 397.95  # «до скорого!» кончается 397,6; с 398,3 — заставка CapCut (пробы №1, кадры 398,3/398,9/399,5) — хвост отрезан

# ── стыки дублей — границы ПО ЗВУКУ (golos/styki.json, прогон 49800349864)
HOLD = [(56.93, 58.7), (107.23, 108.6), (160.33, 162.0), (235.93, 237.7),
        (291.73, 293.5), (339.03, 340.8), (383.93, 385.7)]

# границы ТОЛЬКО по RMS-паузе из styki.json (ENDP/START), не по визуальному переходу — правило 04.12/12.12
JOIN = {1: 13.74, 2: 57.98, 3: 108.26, 4: 161.56, 5: 236.13, 6: 292.80, 7: 339.87}
ENDP = {2: 57.12, 3: 107.41, 4: 160.65, 5: 235.70, 6: 292.00, 7: 339.31, 8: 384.26}
OUTRO_AT = 384.57
START0 = 0.0  # речь с 0,0 — без счёта дубля в голове («Пернатые, хвостатые, мохнатые…»)

SEGMENTS = [
    (START0, JOIN[1]),     # интро (без стыка, без выреза — живая речь)
    (JOIN[1], ENDP[2]),    # сюжет 1 — сова, Бруклайн
    (JOIN[2], ENDP[3]),    # сюжет 2 — зубр, Польша
    (JOIN[3], ENDP[4]),    # сюжет 3 — корова, Гондурас
    (JOIN[4], ENDP[5]),    # сюжет 4 — тигр, Индия
    (JOIN[5], ENDP[6]),    # сюжет 5 — китовые акулы, Австралия
    (JOIN[6], ENDP[7]),    # сюжет 6 — собака-рекордсмен, США
    (JOIN[7], ENDP[8]),    # сюжет 7 — утки-массажисты, Вьетнам
    (OUTRO_AT, END),       # прощание
]
assert all(a <= b for a, b in SEGMENTS) and all(SEGMENTS[i][1] <= SEGMENTS[i + 1][0] for i in range(len(SEGMENTS) - 1)), SEGMENTS
CUTS = [(ENDP[n], JOIN[n]) for n in (2, 3, 4, 5, 6, 7)] + [(ENDP[8], OUTRO_AT)]
WIPE_IN = 0.55

S.OLGA_HOLD = list(HOLD)
S.CAP_BREAKS = list(CUTS)

# ГЕЙТ (его слово 12.12.2026): каждый вырез обязан лежать внутри звуковой паузы из golos/styki.json,
# иначе импорт падает. Границы руками из perehody/визуального перехода — никогда.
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

# панель справа при ведущей в ПОЛНОМ кадре (без видео) — не заходит в зону лица
FP = (1290, 300, 546, 440)
FP_ROWS = (1306, 356, 516, 370)


def box_for(src, crop, top, x=84, max_w=1000, max_h=600):
    """окно под исходник произвольного разрешения: вписывается и по ширине, и по высоте,
    не растягивает больше 2,9×; src=(w,h) исходника, crop — доли кадра (x0,y0,x1,y1)"""
    sw, sh = src
    pw = (crop[2] - crop[0]) * sw
    ph = (crop[3] - crop[1]) * sh
    scale = min(max_w / pw, max_h / ph, 2.9)
    return (x, top, int(round(pw * scale)), int(round(ph * scale)))


# ── исходники (все 384×848, вертикальные контейнеры с узкой полосой картинки посередине —
# contact-sheet.yml bands, прогон 49797968259) и черновые кропы — уточнить на пробах Fable
SRC_V = (384, 848)

# пробы №1 (прогон 49804661965): внутри полос — чужие плашки, срезаны долями
CROP_OWL = (0.0, 0.406, 1.0, 0.562)   # полоса 0.37–0.63; низ 26 % — чайрон WBZ News Boston + бегущая строка, верх 14 % — ярлык Brookline Animal Control (пробы №2: 8 % было мало)
CROP_BISON = (0.0, 0.417, 1.0, 0.61)  # полоса 0.37–0.63; верх 18 % — подписи имён/места и логотип euronews No Comment, низ 8 % — титр-кредит общества охраны природы
CROP_COW = (0.0, 0.10, 1.0, 0.90)     # полоса почти во весь контейнер (0.11–0.89) — вертикальная съёмка с телефона, чисто
# тигр — копия 112469AF (белый тигр из тамильского телесюжета, логотип канала, 384 px) ОТБРАКОВАНА по пробам №1;
# взяты оригиналы из X (контакт-лист fetched, прогон 49806053478): посты министра лесов Тамилнада @RvRanjithtvk и ANI
TIGER_SRC = (640, 360)
CROP_TIGER = (0.0, 0.0, 1.0, 0.90)      # tiger_trap_centre / tiger_road: внизу 10 % — служебная строка камеры-ловушки (дата, °F)
CROP_TIGER_ANI = (0.0, 0.30, 1.0, 0.90)  # tiger_ani (1280×720): герб Tamil Nadu Forest Department слева сверху — верх 30 % срезан; строка камеры снизу
# НЕ взяты: tiger_trap_morning, tiger_dart (тепловизор), tiger_health — водяной знак TNFD посередине кадра, кропом не убрать
CROP_SHARK = (0.0, 0.37, 0.80, 0.575)   # общие планы: правые 20 % — логотипы AIMS/Murdoch, низ 21 % — китайские субтитры реаплоада (две строки, пробы №3)
# кадры с камеры на плавнике (16–79, 90–107 с) не берём вовсе: англ. подписи поведения («circling», «gliding slow feeding») сидят
# посреди кадра, кропом не убираются (пробы №2–№3)
CROP_DOG = (0.0, 0.43, 1.0, 0.64)     # полоса 0.36–0.64; верх 25 % — англ. подпись Guinness и значок
CROP_DUCK = (0.0, 0.37, 0.85, 0.578)  # полоса 0.37–0.63; низ 20 % — вьетнамские субтитры, правые 15 % — логотип Thanh Nien
TIGER_NM = "tiger_trap_centre.mp4"
DUCK_NM = "copy_CE997BBC-6ACF-44CE-A867-11583524C190.mp4"
COW_NM = "copy_EFD87B07-9E62-45DF-9E6E-8499C221A4FA.mp4"

OWL_BOX = box_for(SRC_V, CROP_OWL, top=240)
BISON_BOX = box_for(SRC_V, CROP_BISON, top=240)
COW_BOX = box_for(SRC_V, CROP_COW, top=150, max_h=650)
TIGER_BOX = box_for(TIGER_SRC, CROP_TIGER, top=230, max_h=560)
SHARK_BOX = box_for(SRC_V, CROP_SHARK, top=240)
DOG_BOX = box_for(SRC_V, CROP_DOG, top=240)
DUCK_BOX = box_for(SRC_V, CROP_DUCK, top=240)

# usable-длины — хвосты CapCut/заставок обрезаны по bands (прогон 49797968259):
# 112469AF: кадры 28–29 из 30 — полоса схлопнулась в 0.47–0.47 (чёрный/логотип); B094B414: кадры 31–32
# из 33 — полоса 0.89–0.91 (белый текст «Made with CapCut» на чёрном, как и на прошлых днях)
USABLE = {
    "copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4": 11.0,
    "copy_4328A6B3-4686-4DCD-ACE8-04D9E10B2EC8.mp4": 12.0,
    "copy_1EB1C415-8C9C-4EFA-AA2B-45A59CD36E07.mp4": 53.0,
    "copy_EFD87B07-9E62-45DF-9E6E-8499C221A4FA.mp4": 46.0,
    "copy_112469AF-89FA-491F-9EB0-23CAAA404332.mp4": 27.5,
    "copy_2F35E0F0-0F4E-4156-B0C3-3A3634C17912.mp4": 107.0,
    "copy_B094B414-6556-4E8A-8666-B914209F3317.mp4": 30.5,
    "copy_CE997BBC-6ACF-44CE-A867-11583524C190.mp4": 57.0,
}
OWL_CYCLE = USABLE["copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4"] + USABLE["copy_4328A6B3-4686-4DCD-ACE8-04D9E10B2EC8.mp4"]


def lp(tl, name, speed=1.0):
    """локальное время по кругу внутри чистой части клипа (без хвоста)"""
    return tl % (USABLE[name] / speed)


def paw(d, x, y, r, ang=0.0, col=PAW, a=255):
    """след лапы кодом: подушечка + четыре пальца; (x, y) — центр подушечки в px кадра, r — её радиус,
    ang — поворот (0 — пальцы вверх)"""
    ss = C.SS
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return ((x + dx * ca - dy * sa) * ss, (y + dx * sa + dy * ca) * ss)

    px0, py0 = P(0, 0)
    d.ellipse([px0 - r * ss, py0 - r * 0.85 * ss, px0 + r * ss, py0 + r * 0.85 * ss], fill=col + (a,))
    for dx, dy, rr in ((-0.95, -1.15, 0.42), (-0.33, -1.48, 0.46), (0.33, -1.48, 0.46), (0.95, -1.15, 0.42)):
        cx, cy = P(dx * r, dy * r)
        d.ellipse([cx - rr * r * ss, cy - rr * r * ss, cx + rr * r * ss, cy + rr * r * ss], fill=col + (a,))


def paw_strip(t, k=1.0):
    """шкала выпуска под знаком канала: семь следов — пройденные сюжеты янтарные, текущий пульсирует,
    будущие приглушены; живёт весь ролик (его правило: в кадре всегда что-то движется)"""
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    cur = next((NUM[n] for n in ORDER if JOIN[n] <= t < NEXT_T0[n]), 0)
    if t >= OUTRO_AT:
        cur = len(ORDER) + 1
    for i in range(len(ORDER)):
        idx = i + 1
        x, y = S.SAFE_X + 10 + i * 34, 134 + (3 if i % 2 else 0)
        ang = 0.22 if i % 2 else -0.22
        if idx < cur:
            paw(d, x, y, 6.5, ang, PAW, int(255 * k))
        elif idx == cur:
            p = 0.55 + 0.45 * C.pulse(t, 1.4)
            paw(d, x, y, 7.5, ang, PAW, int(255 * k * p))
        else:
            paw(d, x, y, 6.0, ang, PAW_DIM, int(150 * k))
    return C.done(im)


def paw_trail(tt, dur, a_plate):
    """отбивка сюжета: четыре следа «пробегают» по тёмной подложке снизу-слева вверх-вправо, по одному,
    с прыжком масштаба; гаснут вместе с подложкой"""
    if a_plate <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = W - 560, H * 0.84, W - 150, H * 0.58
    ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    for i in range(4):
        kk = C.out_back(seg(tt, 0.72 + i * 0.17, 0.72 + i * 0.17 + 0.28))
        if kk <= 0:
            continue
        f = i / 3.0
        side = 16 if i % 2 else -16
        x = x0 + (x1 - x0) * f + side * math.cos(ang)
        y = y0 + (y1 - y0) * f + side * math.sin(ang)
        paw(d, x, y, 15 * max(0.2, kk), ang, C.WHITE, int(a_plate * 235 * min(1.0, kk)))
    return C.done(im)


def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    img = S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                   t_ticker=OUT(t) if t_ticker is None else t_ticker)
    return S.over(img, paw_strip(t))


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], y=H - S.TICKER_H - 224, kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


SHUT = 0.45


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    tt, d = t - t0 + SHUT, dur + SHUT
    # непрозрачность тёмной подложки отбивки — та же формула, что в studio.story_open (k3 0.35–0.7, уход к dur−0.2)
    a_plate = smoother(seg(tt, 0.35, 0.7)) * (1 - smoother(seg(tt, d - 0.55, d - 0.2)))
    return S.over(img, S.story_open(tt, NUM[n], title, place or "", dur=d), paw_trail(tt, d, a_plate))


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


# ── КАРТА СМЫСЛА КЛИПОВ И ГЕЙТ КУЛЬМИНАЦИИ (его слово 16.12.2026 после отсмотра v1: «в сюжете, где корова, где зубры и где
# тигр, ты обрезал смысловые куски… самые сочные моменты оказались вырезанными… надо понять, почему, и чтобы дальше ты так
# не обрезал»). Причина v1: клипы раскладывались С НАЧАЛА под окно сюжета по мелкому контактному листу, кульминация клипа не
# искалась и не привязывалась к её фразе. Правило: клип читается ПО СЕКУНДАМ и С КОНЦА — сначала найти кульминацию, положить её
# на её фразу, потом заполнять начало. CLIP_MAP — отрезки каждого клипа с ролью; PLAN — что и когда играет в окне сюжета;
# check_kulminaciya() при импорте: каждый отрезок с ролью «кульминация» обязан играть в плане своего сюжета не меньше чем на 60 %,
# иначе пробы, клипы и сборка падают (как styki_gate).
BISON_NM = "copy_1EB1C415-8C9C-4EFA-AA2B-45A59CD36E07.mp4"
OWL1_NM, OWL2_NM = "copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4", "copy_4328A6B3-4686-4DCD-ACE8-04D9E10B2EC8.mp4"
DOG_NM = "copy_B094B414-6556-4E8A-8666-B914209F3317.mp4"
SHARK_NM = "copy_2F35E0F0-0F4E-4156-B0C3-3A3634C17912.mp4"
CLIP_MAP = {
    # по листам полос по секундам (bands, прогон 49797968259) и листу fetched (49806053478)
    OWL1_NM: [(0, 6, "сова крупно на камере", "кульминация"), (6, 11, "труп птицы у кондиционера", "развитие")],
    OWL2_NM: [(0, 5, "царапины на руке", "кульминация"), (5, 12, "дом ночью, фонарь", "развитие")],
    BISON_NM: [(0, 9, "спасатели в грязи у зубра, тросы", "завязка"), (10, 12, "вставка ТВ в синей рамке", "мусор"),
               (12, 16, "зубры в болоте", "развитие"), (16, 19, "экскаватор и пожарные", "развитие"), (20, 23, "лес", "мусор"),
               (23, 29, "колонна пикапов, люди", "развитие"), (29, 36, "тянут зубра тросами", "развитие"),
               (36, 42, "пожарные с тросами, красный шлем", "развитие"),
               (42, 46, "зубр выбирается из грязи", "кульминация"), (46, 53, "зубр идёт на спасателей, те за деревьями", "кульминация")],
    COW_NM: [(0, 14, "драка двух водителей", "завязка"), (14, 20, "корова появляется сзади и бежит", "развитие"),
             (20, 25, "первый удар рогами", "кульминация"), (25, 36, "корова гоняет его у машины, бодает ещё", "кульминация"),
             (36, 40, "он убегает по дороге, корова следом", "развязка"), (40, 46, "кусты, подъезжают мототакси", "мусор")],
    "tiger_trap_centre.mp4": [(0, 10, "камера-ловушка у центра: тигр уходит в заросли", "кульминация")],
    "tiger_road.mp4": [(0, 4, "тигр переходит дорогу", "кульминация"), (4, 10, "пустая дорога", "мусор")],
    "tiger_dart.mp4": [(0, 7, "тепловизор дрона: тигр в лесу", "кульминация"), (8, 18.6, "ночь, IR: момент дротика", "кульминация")],
    "tiger_health.mp4": [(0, 20, "пойманный тигр в клетке — знак TNFD во весь кадр, не берём", "мусор")],
    SHARK_NM: [(0, 16, "дайвер и акула, общий план", "кульминация"), (16, 80, "камера на плавнике, англ. подписи поведения", "мусор"),
               (80, 89, "акула сбоку в синеве", "кульминация"), (89, 107, "камера на плавнике, подписи", "мусор")],
    DOG_NM: [(0, 30.5, "попытка рекорда: Джава вешает прищепки", "кульминация"), (30.5, 33, "хвост CapCut", "мусор")],
    DUCK_NM: [(0, 1.5, "бампер с водяным знаком", "мусор"), (1.5, 5.5, "утки на ногах крупно", "кульминация"),
              (5.5, 12, "люди у хижины", "развитие"), (12, 18, "утки у воды и ног", "кульминация"), (18, 57, "интервью", "мусор")],
}
PLAN = {}   # номер сюжета → [(имя, src, speed, dur)] — заполняется у сцен ниже


def plan_frame(plan, tl, box, crop, cx=0.5):
    """кадр по плану показа: отрезки подряд, последний держится до конца окна"""
    acc = 0.0
    for name, src, sp, d in plan:
        if tl < acc + d:
            return V(name, src, box[2:], crop, speed=sp, cx=cx).at(tl - acc)
        acc += d
    name, src, sp, d = plan[-1]
    return V(name, src, box[2:], crop, speed=sp, cx=cx).at(d - 0.05)


def plan_item(plan, tl):
    acc = 0.0
    for i, (name, src, sp, d) in enumerate(plan):
        if tl < acc + d:
            return i, name, src, sp
        acc += d
    return len(plan) - 1, plan[-1][0], plan[-1][1], plan[-1][2]


def check_kulminaciya():
    """планы одного сюжета (ключи 4, 4.3, 4.5 → сюжет 4) считаются вместе: кульминация может играть в любой его подсцене"""
    bad = []
    by_story = {}
    for key, plan in PLAN.items():
        by_story.setdefault(int(key), []).extend(plan)
    for n, plan in by_story.items():
        names = {p[0] for p in plan}
        for nm in names:
            for a, b, what, role in CLIP_MAP.get(nm, []):
                if role != "кульминация":
                    continue
                cov = 0.0
                for name, src, sp, d in plan:
                    if name != nm:
                        continue
                    s0, s1 = src, src + d * sp
                    cov += max(0.0, min(b, s1) - max(a, s0))
                if cov < 0.6 * (b - a):
                    bad.append("сюжет %d: %s %g–%g «%s» играет %.1f с из %g" % (n, nm, a, b, what, cov, b - a))
    if bad:
        raise SystemExit("ГЕЙТ КУЛЬМИНАЦИИ (его слово 16.12): вырезан смысловой кусок клипа —\n  " + "\n  ".join(bad))


def owl_frame(tl):
    """сюжет 1: два коротких клипа совы по кругу (11 с + 12 с = 23 с), окно сюжета длиннее — цикл"""
    tl = tl % OWL_CYCLE
    if tl < 11.0:
        return V("copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4", 0.0, OWL_BOX[2:], CROP_OWL).at(tl)
    return V("copy_4328A6B3-4686-4DCD-ACE8-04D9E10B2EC8.mp4", 0.0, OWL_BOX[2:], CROP_OWL).at(tl - 11.0)


# ────────────────────────────────────────────────────────────── якоря (мастер-время, из golos/olga.json)
TITLE = 10.0

T1_DETECTIVE = 21.78     # «разыгрался настоящий детектив»
T1_ZHALOVALIS = 24.82    # «местные жители жаловались на сову»
T1_ZADERZHALI = 34.24    # «удалось задержать»
T1_NE_TU = 45.58         # «подозревают, что поймали не ту сову»

T2_DEVYAT = 72.88        # «а целых девять»
T2_LOVUSHKA = 74.9       # «целая стада зубров угодила... ловушку»
T2_TRI_CHASA = 78.6      # «на протяжении трёх часов спасатели»
T2_SPASLI = 85.64        # «всех девятерых удалось спасти»
T2_NEBLAGODARNOST = 97.98  # «какая просто неблагодарность»

T3_GONDURAS = 116.0      # «в Гондурасе обнаружился»
T3_DRAKA = 120.72        # «два водителя мототакси»
T3_KOROVA = 135.5        # «оказалось корова»
T3_TUMAKI = 141.98       # «раздавать тумаки обоим»
T3_MEDAL = 155.78        # «медаль за миротворческую»

T4_IMYA = 168.22         # «12-летний тигр»
T4_POISK = 174.44        # «на поиске полосатого беглеца»
T4_DROTIK = 181.22       # «попасть дротиком со снотворным»
T4_KAMERY = 192.32       # «шесть раз попал в объективы»
T4_ZDOROV = 206.34       # «выглядит он здоровым»
T4_POYMALI = 233.96      # «и вернули в парк» (горячая вставка — «пока я писала этот выпуск»)

T5_POSMOTRET = 241.7     # «посмотреть на подводный мир глазами акулы» — ПРИЗЫВ=ВИДЕО, гейт posmotrite
T5_KAMERY = 249.02       # «закрепили видеокамеры на спинных»
T5_6_SPOSOBOV = 264.42   # «обнаружили целых 6 ранее неизвестных»
T5_TAYNY = 277.06        # «сколько ещё тайн скрывают глубины»

T6_DZHAVA = 307.62       # «лабрадорша по кличке Джава»
T6_GINNESS = 317.36      # «книгу рекордов Гиннесса»
T6_8_PRISHCHEPOK = 319.04  # «развесив 8 прищепок»
T6_200_KOMAND = 323.84   # «знает более 200 команд»

T7_VIETNAM = 345.5       # «во Вьетнаме решили воплотить»
T7_UTKI = 353.64         # «привлекли уток»
T7_PROTSEDURA = 360.6    # «стая пернатых массажистов приступает»
T7_BIZNES = 364.9        # «какой замечательный бизнес»

_ST = {
    1: ("Сову-хулиганку поймали — но, похоже, не ту", "Бруклайн, США"),
    2: ("Спасённый из болота зубр погнался за спасателями", "Польша"),
    3: ("Корова разняла дерущихся мужчин", "Гондурас"),
    4: ("Тигр восемь дней прятался от зоопарка", "Ченнаи, Индия"),
    5: ("Китовые акулы раскрыли учёным секреты охоты", "Австралия"),
    6: ("Собака поставила мировой рекорд по прищепкам", "Канзас-Сити, США"),
    7: ("Утки устроили педикюрный массаж", "Вьетнам"),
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
    ("copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4", 3.0, CROP_OWL, 0.5),
    ("copy_1EB1C415-8C9C-4EFA-AA2B-45A59CD36E07.mp4", 15.0, CROP_BISON, 0.5),
    ("copy_EFD87B07-9E62-45DF-9E6E-8499C221A4FA.mp4", 17.0, CROP_COW, 0.5),
    (TIGER_NM, 0.0, CROP_TIGER, 0.5),
    ("copy_2F35E0F0-0F4E-4156-B0C3-3A3634C17912.mp4", 2.0, CROP_SHARK, 0.5),
    (DUCK_NM, 2.0, CROP_DUCK, 0.5),
]
TEASER = []
_rnd = C.random.Random(13) if hasattr(C, "random") else __import__("random").Random(13)
_t, _ci = START0 + 0.05, 0
_boxes_order = [0, 1, 2]
_cur = {}   # окно → клип в нём сейчас: один клип не стоит в двух окнах одновременно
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
        img = S.over(img, S.alpha(S.title_card(k_title, small="ЗВЕРИНЫЙ ВЫПУСК", cy=790), 1 - k_gone))
        kp = seg(k_title, 0.7, 1.0)
        if kp > 0:
            pl = C.layer()
            dd = ImageDraw.Draw(pl)
            paw(dd, 296, 790, 24 * C.out_back(kp), -0.35, C.WHITE, int(255 * kp * (1 - k_gone)))
            paw(dd, 1624, 790, 24 * C.out_back(kp), 0.35, C.WHITE, int(255 * kp * (1 - k_gone)))
            img = S.over(img, C.done(pl))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)), paw_strip(t, seg(t, 0.3, 0.9)))
    if t < TITLE:
        img = S.over(img, S.captions(t, y=S.CAP_Y + 40, a=1 - smoother(seg(t, TITLE - 0.25, TITLE))))
    return img


# ────────────────────────────────────────────────── сюжет 1: сова-хулиганка (Бруклайн, США)
def sc02(t):
    return stinger(stinger_base(t, 1, ("Сову-хулиганку поймали", "но нападения продолжились — похоже, не ту", kick(1, "Бруклайн"))), t, 1)


ev(JOIN[1], "swoosh", -16); ev(T1_DETECTIVE, "click", -20)


def sc03(t):
    t0 = CONTENT_AT[1]
    fr = owl_frame(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Сова-хулиганка"),
             S.map_panel(MAPBOX_T, t - t0, "United States", -71.12, 42.33, 8.0, point=(-71.12, 42.33), label="Бруклайн")]
    chips = S.chips_by_cues(CH_W, [("Где", "Бруклайн, Массачусетс, США"), ("Что натворила", "нападала на прохожих сзади и царапала голову"),
                                    ("Но", "похоже, поймали не ту сову")],
                             t, [t0 + 0.6, T1_ZHALOVALIS, T1_NE_TU])
    return vbox(t, t0, fr, "США · сова терроризирует прохожих", OWL_BOX, right=right, chips=chips)


ev(T1_ZHALOVALIS, "tick", -20); ev(T1_ZADERZHALI, "tick", -20); ev(T1_NE_TU, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: спасённый зубр (Польша)
def sc04(t):
    return stinger(stinger_base(t, 2, ("Спасённый зубр погнался за спасателями", "неблагодарность чистой воды", kick(2))), t, 2)


ev(JOIN[2], "swoosh", -16); ev(T2_TRI_CHASA, "click", -20)


# окно 44,1 с: спасение сжато, вторая половина — хвост клипа с погоней (v1 обрезала 44–53 с — его замечание);
# 42–53 ложится на «решил своеобразно отблагодарить… бросился в их сторону» (85,6–96,9), повтор ×0,5 — на «неблагодарность»
PLAN[2] = [(BISON_NM, 0.0, 1.0, 9.0), (BISON_NM, 12.0, 1.0, 7.0), (BISON_NM, 29.0, 1.0, 6.0),
           (BISON_NM, 42.0, 1.0, 11.0), (BISON_NM, 46.0, 0.5, 12.0)]


def sc05(t):
    t0 = CONTENT_AT[2]
    fr = plan_frame(PLAN[2], t - t0, BISON_BOX, CROP_BISON)
    i, _, _, sp = plan_item(PLAN[2], t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Спасение зубров"),
             S.map_panel(MAPBOX_T, t - t0, "Poland", 19.1, 52.1, 16.0, point=(19.1, 52.1), label="Польша")]
    chips = S.chips_by_cues(CH_W, [("Сколько спасли", "9 зубров за три часа"), ("Вес каждого", "почти тонна"),
                                    ("Благодарность", "один бросился на спасателей")],
                             t, [t0 + 0.6, T2_SPASLI, T2_NEBLAGODARNOST])
    label = "Польша · повтор, замедленно" if sp < 1.0 else "Польша · спасение зубров из болота"
    return vbox(t, t0, fr, label, BISON_BOX, right=right, chips=chips)


ev(T2_DEVYAT, "tick", -20); ev(T2_SPASLI, "tick", -20); ev(T2_NEBLAGODARNOST, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: корова-миротворец (Гондурас)
def sc06(t):
    return stinger(stinger_base(t, 3, ("Корова разняла дерущихся мужчин", "без переговоров, без посредников", kick(3))), t, 3)


ev(JOIN[3], "swoosh", -16); ev(T3_GONDURAS, "click", -20)


# окно 47,1 с: клип целиком до 40-й с без склеек (v1 обрывала на 26-й и повторяла начало — его замечание: «долгий процесс,
# как она им давала» — это 20–39 с); первый удар (20 с) ложится на «оказалось корова» (135,5), бодание у машины — на
# «тумаки обоим» (142,0); повтор удара ×0,6 — на «медаль за миротворческую миссию» (155,8)
PLAN[3] = [(COW_NM, 0.0, 1.0, 40.0), (COW_NM, 20.0, 0.6, 7.5)]


def sc07(t):
    t0 = CONTENT_AT[3]
    fr = plan_frame(PLAN[3], t - t0, COW_BOX, CROP_COW)
    i, _, _, sp = plan_item(PLAN[3], t - t0)
    label = "Гондурас · повтор, замедленно" if i > 0 else "Гондурас · корова разнимает драку"
    right = [S.panel(RP, entry(t, t0, 0.5), title="Корова-миротворец"),
             S.map_panel(MAPBOX_T, t - t0, "Honduras", -86.6, 14.8, 10.0, point=(-86.6, 14.8), label="Гондурас")]
    chips = S.chips_by_cues(CH_W, [("Из-за чего", "подрались два водителя мототакси"), ("Кто разнял", "корова — рогами"),
                                    ("Итог", "медаль за миротворческую миссию")],
                             t, [t0 + 0.6, T3_KOROVA, T3_MEDAL])
    return vbox(t, t0, fr, label, COW_BOX, right=right, chips=chips)


ev(T3_DRAKA, "tick", -20); ev(T3_TUMAKI, "tick", -20); ev(T3_MEDAL, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: тигр-беглец (Ченнаи, Индия) — видео + панель поиска
def sc08(t):
    return stinger(stinger_base(t, 4, ("Тигр восемь дней прятался от зоопарка", "70 камер-ловушек, дроны и слоны не помогали", kick(4))), t, 4)


ev(JOIN[4], "swoosh", -16); ev(T4_IMYA, "click", -20)

TIGER_PHASE = 36.0  # первые ~36 с окна — видео, остаток — панель поиска (клип короче окна)


def rows_by_cues(box, rows, t, cues):
    """строки фактов, каждая появляется на своём якоре (fact_rows умеет только общий ход)"""
    x, y, w, h = box
    base = C.layer()
    layers = [S.fact_rows((x, y + i * 78, w, 78), [row], seg(t, tc, tc + 0.4)) for i, (row, tc) in enumerate(zip(rows, cues))]
    return S.over(C.done(base), *[l for l in layers if l is not None])


# v2 (его слово: «тигр там не всё»): операция целиком — камера-ловушка (сбежал, 12-летний) → тепловизор дрона («беспилотники»,
# 174,4) → ночной дротик («попасть дротиком… сумел скрыться», 181,2) → тигр переходит дорогу («шесть раз попал в объективы»,
# 192,3) → камера-ловушка ×0,5; после 36 с — панель розыска (её монолог про «не намерен возвращаться»), слоны («делегация на
# слонах», 217,3) и пойманный тигр у ветеринаров на «поступила новость, что поймали» (229,1). Ролики лесного департамента
# tiger_dart/tiger_health несут водяной знак TNFD посередине — взяты сознательно (его решение после разбора v1: материал важнее),
# tiger_ani с диагональным знаком через весь кадр — нет.
CROP_DART_THERMAL = (0.125, 0.0, 0.875, 1.0)   # тепловизор 0–7 с — картинка 4:3 с чёрными полями по бокам (пробы v2: 0,10 мало)
CROP_DART = (0.0, 0.0, 1.0, 1.0)
PLAN[4] = [("tiger_trap_centre.mp4", 0.0, 1.0, 10.0), ("tiger_dart.mp4", 0.0, 1.0, 6.0), ("tiger_dart.mp4", 8.0, 1.0, 6.5),
           ("tiger_road.mp4", 0.0, 1.0, 4.0), ("tiger_trap_centre.mp4", 0.0, 0.5, 9.5)]
T4_NOVOST = 229.1        # «Но хочу добавить, пока я писала этот выпуск, поступила новость»
T4_SLONY = 217.3         # «а тут целая делегация на слонах приехала»
# развязка «поймали» — момент усыпления (IR, 12–18,6 с того же ролика); tiger_health (тигр в клетке) снят после проб v2:
# водяной знак TNFD во весь кадр + служебная строка камеры сверху
PLAN[4.5] = [("tiger_dart.mp4", 9.0, 1.0, 6.6)]   # окно развязки 6,6 с (229,1–235,7); с 12-й с тигр в IR почти не виден (пробы), с 9-й — в кадре
# слоны-кумки Бомман и Гири (любительское видео из X @mageshkumar27, 854×480, без логотипов; ролик ANI — только грузовики
# с логотипом, не взят): слон на грузовике у ворот зоопарка, полиция, толпа — на «целая делегация на слонах приехала» (217,3)
ELEPH_NM = "tiger_elephants_2.mp4"
ELEPH_SRC = (854, 480)
CROP_ELEPH = (0.0, 0.0, 1.0, 1.0)
ELEPH_BOX = box_for(ELEPH_SRC, CROP_ELEPH, top=230, max_h=560)
PLAN[4.3] = [(ELEPH_NM, 0.0, 1.0, 12.0)]   # окно 217,3–229,1 = 11,8 с
CLIP_MAP[ELEPH_NM] = [(0, 18, "слон-кумки на грузовике у ворот зоопарка, полиция, толпа", "кульминация"), (18, 30, "деревья, кузов", "мусор")]


def _tiger_crop(name, src):
    if name == "tiger_dart.mp4":
        return CROP_DART_THERMAL if src < 7.0 else CROP_DART
    return CROP_TIGER


def tiger_frame(tl):
    i, name, src, sp = plan_item(PLAN[4], tl)
    acc = sum(p[3] for p in PLAN[4][:i])
    return V(name, src, TIGER_BOX[2:], _tiger_crop(name, src), speed=sp).at(min(tl - acc, PLAN[4][i][3] - 0.05))


def sc09(t):
    t0 = CONTENT_AT[4]
    fr = tiger_frame(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Тигр T37 в розыске"),
             S.map_panel(MAPBOX_T, t - t0, "India", 80.27, 12.9, 10.0, point=(80.27, 12.9), label="Ченнаи")]
    chips = S.chips_by_cues(CH_W, [("Кто", "12-летний тигр из зоопарка Вандалур"), ("Сколько искали", "8 дней"),
                                    ("Чем искали", "70 камер-ловушек, дроны, слоны")],
                             t, [t0 + 0.6, T4_POISK, T4_DROTIK])
    i, name, _, sp = plan_item(PLAN[4], t - t0)
    label = {"tiger_dart.mp4": "Индия, Ченнаи · тепловизор дрона и дротик со снотворным",
             "tiger_road.mp4": "Индия, Ченнаи · камера-ловушка: тигр переходит дорогу"}.get(name, "Индия, Ченнаи · камера-ловушка лесного департамента")
    if sp < 1.0:
        label += ", замедленно"
    return vbox(t, t0, fr, label, TIGER_BOX, right=right, chips=chips)


def sc09d(t):
    """«а тут целая делегация на слонах приехала» — слоны-кумки у ворот зоопарка"""
    t0 = T4_SLONY
    fr = plan_frame(PLAN[4.3], t - t0, ELEPH_BOX, CROP_ELEPH)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Делегация на слонах"),
             S.map_panel(MAPBOX_T, t - t0, "India", 80.27, 12.9, 10.0, point=(80.27, 12.9), label="Ченнаи")]
    chips = S.chips_by_cues(CH_W, [("Кто приехал", "слоны-кумки Бомман и Гири"), ("Откуда", "лагерь Теппакаду, заповедник Мудумалай"),
                                    ("Итог переговоров", "тупик")],
                             t, [t0 + 0.6, t0 + 2.5, 223.4])
    return vbox(t, t0, fr, "Индия, Ченнаи · слоны-кумки прибыли на поиски", ELEPH_BOX, right=right, chips=chips)


def sc09c(t):
    """развязка: «поступила новость, что тигра всё-таки поймали и вернули в парк» — пойманный тигр у ветеринаров"""
    t0 = T4_NOVOST
    fr = plan_frame(PLAN[4.5], t - t0, TIGER_BOX, CROP_DART)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Тигра поймали"),
             S.map_panel(MAPBOX_T, t - t0, "India", 80.27, 12.9, 10.0, point=(80.27, 12.9), label="Ченнаи")]
    chips = S.chips_by_cues(CH_W, [("Когда", "13 декабря, на девятый день"), ("Как", "дротик со снотворным в 4:31 утра"),
                                    ("Итог", "жив, здоров, вернули в парк")],
                             t, [t0 + 0.6, t0 + 2.0, T4_POYMALI])
    return vbox(t, t0, fr, "Индия, Ченнаи · момент усыпления: тигр пойман", TIGER_BOX, right=right, chips=chips)


def sc09b(t):
    """окно сюжета (69 с) длиннее клипа (27,5 с) — после TIGER_PHASE переходим на панель без видео"""
    t0 = CONTENT_AT[4] + TIGER_PHASE
    # развязку («поймали») не выдавать раньше её слов (пробы №1): заголовок — «розыск», строки по якорям
    right = [S.panel((1290, 300, 546, 320), entry(t, t0, 0.5), title="Розыск тигра"),
             S.map_panel((1290, 650, 546, 220), t - t0, "India", 80.27, 12.9, 10.0, point=(80.27, 12.9), label="Ченнаи")]
    rows = rows_by_cues(FP_ROWS, [("За ночь", "шесть раз попал в объективы камер"), ("Самочувствие", "здоров и активен"),
                                  ("Делегация", "слоны-кумки Бомман и Гири из Мудумалая")],
                        t, [t0 + 0.3, T4_ZDOROV, T4_SLONY])
    return olga_frame(t, *right, rows)


ev(T4_POISK, "tick", -20); ev(T4_KAMERY, "tick", -20); ev(T4_ZDOROV, "tick", -20); ev(T4_POYMALI, "ding", -18)

# ────────────────────────────────────────────────── сюжет 5: китовые акулы (Австралия)
def sc10(t):
    return stinger(stinger_base(t, 5, ("Китовые акулы раскрыли учёным секреты", "камеры на спинном плавнике сняли всё сами", kick(5))), t, 5)


ev(JOIN[5], "swoosh", -16); ev(T5_POSMOTRET, "click", -20)


# общие планы без подписей — только 0–16 (дайвер и акула) и 80–89 (акула сбоку в синеве; 89–90 — подпись «gill cl…»);
# на окно 50,6 с — замедлением (под водой это естественно): 0–16 ×0,6 = 26,7 с → 80–89 ×0,5 = 18 с → снова 0–6 ×1
PLAN[5] = [(SHARK_NM, 0.0, 0.6, 16.0 / 0.6), (SHARK_NM, 80.0, 0.5, 18.0), (SHARK_NM, 0.0, 1.0, 6.0)]


def sc11(t):
    t0 = CONTENT_AT[5]
    fr = plan_frame(PLAN[5], t - t0, SHARK_BOX, CROP_SHARK)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Секреты китовых акул"),
             S.map_panel(MAPBOX_T, t - t0, "Australia", 118.0, -24.0, 28.0, point=(113.9, -22.6), label="Риф Нингалу")]
    chips = S.chips_by_cues(CH_W, [("Как", "камеры на спинном плавнике акулы"), ("Сняли", "более 22 часов подводного видео"),
                                    ("Нашли", "6 неизвестных способов охоты")],
                             t, [t0 + 0.6, T5_6_SPOSOBOV, T5_TAYNY])
    return vbox(t, t0, fr, "Австралия · подводная съёмка китовой акулы", SHARK_BOX, right=right, chips=chips)


ev(T5_KAMERY, "tick", -20); ev(T5_6_SPOSOBOV, "tick", -20); ev(T5_TAYNY, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: собака-рекордсмен (Канзас-Сити, США)
def sc12(t):
    return stinger(stinger_base(t, 6, ("Собака поставила мировой рекорд", "8 прищепок на верёвке за минуту", kick(6))), t, 6)


ev(JOIN[6], "swoosh", -16); ev(T6_DZHAVA, "click", -20)


def sc13(t):
    t0 = CONTENT_AT[6]
    nm = "copy_B094B414-6556-4E8A-8666-B914209F3317.mp4"
    fr = V(nm, 0.0, DOG_BOX[2:], CROP_DOG, speed=1.0, loop=True).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Рекорд Гиннесса"),
             S.map_panel(MAPBOX_T, t - t0, "United States", -94.58, 39.1, 8.0, point=(-94.58, 39.1), label="Канзас-Сити")]
    chips = S.chips_by_cues(CH_W, [("Кто", "лабрадор Джава, 5 лет"), ("Рекорд", "8 прищепок за минуту"),
                                    ("Ещё умеет", "более 200 команд и трюков")],
                             t, [t0 + 0.6, T6_8_PRISHCHEPOK, T6_200_KOMAND])
    return vbox(t, t0, fr, "США · собака ставит рекорд Гиннесса", DOG_BOX, right=right, chips=chips)


ev(T6_GINNESS, "tick", -20); ev(T6_8_PRISHCHEPOK, "ding", -18); ev(T6_200_KOMAND, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: утки-массажисты (Вьетнам)
def sc14(t):
    return stinger(stinger_base(t, 7, ("Утки устроили педикюрный массаж", "клиенты платят, сотрудники работают за еду", kick(7))), t, 7)


ev(JOIN[7], "swoosh", -16); ev(T7_VIETNAM, "click", -20)


def duck_frame(tl):
    """по листу: 0–1,5 бампер с водяным знаком, ~1,5–6 утки на ногах крупно, 6–12 люди у хижины, ~12–17 утки у
    воды/ног, дальше интервью. Берём два утиных куска по кругу, людей и бампер — нет"""
    c = tl % 10.5
    if c < 4.0:   # пробы №2: на 5,8-й с клипа уже люди у хижины — первый кусок короче
        return V(DUCK_NM, 1.5, DUCK_BOX[2:], CROP_DUCK, speed=1.0).at(c)
    return V(DUCK_NM, 12.0, DUCK_BOX[2:], CROP_DUCK, speed=1.0).at(c - 4.0)


def sc15(t):
    t0 = CONTENT_AT[7]
    fr = duck_frame(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Массаж утками"),
             S.map_panel(MAPBOX_T, t - t0, "Vietnam", 106.0, 16.0, 14.0, point=(106.0, 16.0), label="Вьетнам")]
    chips = S.chips_by_cues(CH_W, [("Где", "Вьетнам"), ("Как это работает", "на ноги насыпают корм"),
                                    ("Итог", "массаж — бесплатно, еда — вместо зарплаты")],
                             t, [t0 + 0.6, T7_PROTSEDURA, T7_BIZNES])
    return vbox(t, t0, fr, "Вьетнам · утки делают педикюрный массаж", DUCK_BOX, right=right, chips=chips)


ev(T7_UTKI, "tick", -20); ev(T7_PROTSEDURA, "tick", -20); ev(T7_BIZNES, "tick", -20)


def sc16(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        # кикеры ниже шкалы следов (y≈134) — на пробах №1–№3 первая плашка налезала на неё
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=210, color=C.RED),
                     S.kicker_line(k, "Какой сюжет понравился больше всего?", x=84, y=290, color=C.RED))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO_AT + 1.0, OUTRO_AT + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Пишите в комментариях, у кого есть такой же герой-питомец", x=84, y=860, color=C.RED))
    return flash_in(img, t, HOLD[-1][1])


_B0 = [
    (START0, sc01),
    (JOIN[1], sc02), (CONTENT_AT[1], sc03),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09), (CONTENT_AT[4] + TIGER_PHASE, sc09b), (T4_SLONY, sc09d), (T4_NOVOST, sc09c),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15),
    (OUTRO_AT, sc16),
]


check_kulminaciya()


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


# родной звук вставок — тихо под голосом (правило 29.11), кроме призыва «посмотреть» (акула) — там
# непрерывная подводная съёмка без выраженного звука по сюжету, тихий эмбиент достаточно
ca(CONTENT_AT[1], NEXT_T0[1], "copy_CB696735-CBE2-4AAD-AA17-FED42A6C5CA2.mp4", 0.0, -30.0, avail=WINDOW[1])
ca(CONTENT_AT[2], NEXT_T0[2], "copy_1EB1C415-8C9C-4EFA-AA2B-45A59CD36E07.mp4", 0.0, -30.0, avail=WINDOW[2])
ca(CONTENT_AT[3], NEXT_T0[3], "copy_EFD87B07-9E62-45DF-9E6E-8499C221A4FA.mp4", 0.0, -30.0, avail=WINDOW[3])
ca(CONTENT_AT[5], NEXT_T0[5], "copy_2F35E0F0-0F4E-4156-B0C3-3A3634C17912.mp4", 0.0, -32.0, avail=WINDOW[5])
ca(CONTENT_AT[6], NEXT_T0[6], "copy_B094B414-6556-4E8A-8666-B914209F3317.mp4", 0.0, -30.0, avail=WINDOW[6])
ca(CONTENT_AT[7], NEXT_T0[7], "copy_CE997BBC-6ACF-44CE-A867-11583524C190.mp4", 0.0, -30.0, avail=WINDOW[7])

if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
