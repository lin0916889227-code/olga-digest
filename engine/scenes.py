#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 13-12: 7 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Япония: с 2028 года — новый налог для владельцев электромобилей (компенсация выпадающих
  налогов на бензин) — copy_81646162-...mp4 (31,2 с, вертикальная запись японского ТВ-эфира
  про авторынок электромобилей — дилерский центр, зарядка; точного видео про сам закон
  о налоге не нашлось, это ближайшее по теме; лупится)
2 США: аппарат «Вояджер-1» (запущен в 1977, 49 лет в пути, 26 млрд км от Земли) починили
  с помощью архивных документов 1981 года — copy_0F5AD387-...mp4 (52 с, архивные кадры
  запуска/телескопа + Юпитер/Сатурн); справа — предметная графика (deep_space_panel),
  карта не нужна (место не главное — дальний космос)
3 Европа: учёные создали рождественскую ёлку из молекулы 39 атомов углерода + 17 водорода
  (56 всего), высота 1,3 нм, 50 тысяч таких ёлочек — толщина человеческого волоса —
  -5224050784017419352.mp4 (72,3 с, официальное видео института, 1280×720, без кропа);
  справа — предметная графика (molecule_panel), карта не нужна (место не локализовано)
4 США: американский блогер устроил человеку забег и соревнование по прыжкам против
  робота-андроида — 6623524595503386362.mp4 (119,2 с, 640×352, без кропа); «Вы только
  посмотрите» (236,53) — видео уже идёт на экране, гейт закрыт
5 США, Майами: кот сел на дорогу и на две минуты остановил беспилотное такси Tesla —
  cat_tesla_miami.mp4 (115,1 с, 480×852, найден в сети — твит очевидца Dylan Burkett,
  качан раннером через yt-dlp после правки contact-sheet.yml под x.com)
6 Великобритания: семья доела рождественский пудинг, приготовленный в 1974 году (52 года) —
  copy_61DA4230-...mp4 (48,4 с, запись эфира BBC Breakfast, лупится)
7 Германия, Дельбрюк: полиция поймала Санта-Клауса на камеру контроля скорости — видео в
  сети не нашлось (только фото с радара — «если там фото, пусть будет фото»), оригинал
  радар-снимка полиции Падерборна через статью t-online.de — santa_speed_photo.jpg (800×450)

Порядок — как в записи (его правило: порядок новостей не менять без команды).

СТЫКИ ДУБЛЕЙ — contact-sheet.yml golos (прогон 49161475795, golos/styki.json): 7 стыков,
ровно по одному перед каждым сюжетом 2–7 и перед прощанием; перед сюжетом 1 (сразу после
интро) стыка нет — живая речь без остановки записи.

ВЫВЕРКА ТЕКСТА: несколько опечаток whisper исправлены в golos/olga_text.txt (смысл не
трогая) — «крутить увеска»→«у виска», «простители»→«сторонники» (далее «за красивые
глаза» вместо бессмысленного «от цветового духа» — идиома по контексту), «затказ»→«за
отказ», «Вайджер»→«Вояджер», «30 атомов углерода»→«39» (сверено с подписью исходного
видео «39 carbon atoms plus 17 hydrogens» = 56, совпадает с «56 атомов» в начале сюжета),
«полаковиться»→«полакомиться», «упредреблением»/«хорошенечка»→«употреблением»/«хорошенько»,
«венозгодами»→«вино с годами», «за столи»→«за столом»/«застолье», «происходящим мостам
юморов»→«происходящему с юмором».
"""
from PIL import Image, ImageDraw
import math
import random

import core as C
import studio as S
from core import W, H, seg, smoother

_TICKER = {
    1: "Япония с 2028 года введёт налог для владельцев электромобилей",
    2: "«Вояджер-1» почти полвека летит и всё ещё передаёт данные на Землю",
    3: "Европейские учёные создали рождественскую ёлку из 56 атомов",
    4: "Американский блогер устроил забег человека против робота",
    5: "Кот на дороге в Майами на две минуты остановил беспилотное такси Tesla",
    6: "Британская семья доела рождественский пудинг 52-летней выдержки",
    7: "Немецкая полиция поймала на камеру Санта-Клауса, превысившего скорость",
}
ORDER = [1, 2, 3, 4, 5, 6, 7]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


END = 453.0  # «До скорого!» кончается 452.61; на 453,8 уже заставка CapCut (пробы №2) — хвост отрезан

# ── стыки дублей — границы ПО ЗВУКУ (olga-golos/styki.json, прогон 49161475795)
HOLD = [(86.53, 88.20), (164.63, 166.40), (218.73, 220.50), (272.86, 273.80),
        (330.73, 332.40), (395.53, 397.20), (439.73, 441.60)]

# границы ТОЛЬКО по RMS-паузе из styki.json (ENDP/START), не по визуальному переходу — правило 04.12/12.12
JOIN = {1: 13.71, 2: 87.65, 3: 165.34, 4: 220.19, 5: 273.83, 6: 331.85, 7: 396.35}
ENDP = {2: 86.92, 3: 164.99, 4: 219.91, 5: 273.42, 6: 331.37, 7: 396.11, 8: 439.74}
OUTRO_AT = 440.46
START0 = 0.0   # речь с 0,0 — без счёта дубля в голове («Пока одни творят чудеса…»)

SEGMENTS = [
    (START0, JOIN[1]),     # интро → сюжет 1 (без стыка, без выреза — живая речь)
    (JOIN[1], ENDP[2]),    # сюжет 1 — Япония, налог на электромобили
    (JOIN[2], ENDP[3]),    # сюжет 2 — США, «Вояджер-1»
    (JOIN[3], ENDP[4]),    # сюжет 3 — Европа, квантовая ёлка
    (JOIN[4], ENDP[5]),    # сюжет 4 — человек против робота
    (JOIN[5], ENDP[6]),    # сюжет 5 — кот и беспилотное такси
    (JOIN[6], ENDP[7]),    # сюжет 6 — рождественский пудинг
    (JOIN[7], ENDP[8]),    # сюжет 7 — Санта-Клаус и камера скорости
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

# панель справа при ведущей в ПОЛНОМ кадре — не заходит в зону лица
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


# ── исходники и кропы (черновые — доли по контактным листам, уточнить на пробах Fable)
SRC_JAPAN = (384, 848)
SRC_VOYAGER = (384, 848)
SRC_QUANTUM = (1280, 720)
SRC_ROBOT = (640, 352)
SRC_PUDDING = (384, 848)
SRC_CAT = (480, 852)

CROP_JAPAN = (0.0, 0.406, 1.0, 0.557)  # japan_ev: полоса картинки 0.37–0.63 (bands); красная шапка ТВ сверху (14 % полосы) и субтитры/зелёные плашки снизу (28 %) срезаны
CROP_VOYAGER = (0.0, 0.325, 0.90, 0.73)  # copy_0F5AD387: полоса 0.27–0.73 (bands), белый бейдж канала в правом верхнем углу — срезаны верх полосы 12 % и правые 10 %
CROP_QUANTUM = (0.0, 0.14, 1.0, 0.80)  # англ. заголовок сверху и подписи/вольты снизу срезаны; отрезки с числами «50,000» (12–19 с) и шкалой NEEDLE VOLTAGE (43–50 с) пропускаются в sc07
CROP_ROBOT = (0.0, 0.10, 1.0, 0.88)    # мелкий бейдж сверху слева и двухстрочные англ. подписи снизу срезаны
CROP_PUDDING = (0.0, 0.35, 1.0, 0.566)  # copy_61DA4230: полоса 0.35–0.65 (bands); субтитры BBC, красная бегущая строка и плашка BBC BREAKFAST в нижних 28 % полосы срезаны
CROP_CAT = (0.0, 0.0, 1.0, 1.0)        # без обрезки — экран такси и кот оба в кадре

JAPAN_BOX = box_for(SRC_JAPAN, CROP_JAPAN, top=260)
VOYAGER_BOX = box_for(SRC_VOYAGER, CROP_VOYAGER, top=150)
QUANTUM_BOX = box_for(SRC_QUANTUM, CROP_QUANTUM, top=250, max_h=560)
ROBOT_BOX = box_for(SRC_ROBOT, CROP_ROBOT, top=230, max_h=560)
PUDDING_BOX = box_for(SRC_PUDDING, CROP_PUDDING, top=240)
CAT_BOX = box_for(SRC_CAT, CROP_CAT, top=150)
SANTA_BOX = (84, 170, 900, 506)  # фото 800×450 — окно 16:9, cover-заполнение

USABLE = {
    "japan_ev.mp4": 27.5,                                    # 31,2 с; с 28-й — тёмный кадр с японским текстом (лист 4 с), не показываем; = copy_81646162
    "copy_0F5AD387-B819-4426-8B2F-B5084FF778C8.mp4": 49.5,    # 52,0 с; с 50,5 — кнопки плеера поверх Сатурна
    "copy_61DA4230-F118-477A-8961-2CCCFC0B8B11.mp4": 27.5,    # берём отрезок 20–47,5 (фото Дафны → пудинг); 3–19 — студия BBC с чужими ведущими, не показываем
}
PUDDING_SRC = 20.0


def lp(tl, name, speed=1.0):
    """локальное время по кругу внутри чистой части клипа (без хвоста); для клипов длиннее
    нужного окна (квантовая ёлка, робот, кот) луп не нужен — играются с 0 напрямую"""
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


def deep_space_panel(box, tt):
    """сюжет 2 (NASA, «Вояджер-1»): Земля слева, пунктирная траектория, аппарат-точка справа,
    сигнал-импульсы, счётчик расстояния/лет — место не локализовано, карта тут не нужна"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    ex, ey, er = x + w * 0.14, y + h * 0.5, min(h * 0.16, 60)
    d.ellipse([(ex - er) * ss, (ey - er) * ss, (ex + er) * ss, (ey + er) * ss], fill=(40, 90, 150, 255), outline=(110, 170, 220, 255), width=int(2 * ss))
    px, py = x + w * 0.80 + 8 * math.sin(tt * 0.6), y + h * 0.42 + 6 * math.cos(tt * 0.5)
    n = 22
    for i in range(n):
        kx = ex + (px - ex) * (i / n)
        ky = ey + (py - ey) * (i / n)
        if i % 2 == 0:
            d.ellipse([(kx - 2) * ss, (ky - 2) * ss, (kx + 2) * ss, (ky + 2) * ss], fill=(150, 190, 230, 160))
    d.ellipse([(px - 6) * ss, (py - 6) * ss, (px + 6) * ss, (py + 6) * ss], fill=(230, 230, 235, 255))
    d.line([(px - 16) * ss, py * ss, (px + 16) * ss, py * ss], fill=(210, 210, 215, 255), width=int(2.2 * ss))
    pulse = 0.5 + 0.5 * math.sin(tt * 1.6)
    for rr, a in ((22, int(50 + 40 * pulse)), (34, int(30 + 25 * pulse))):
        d.ellipse([(px - rr) * ss, (py - rr) * ss, (px + rr) * ss, (py + rr) * ss], outline=(210, 170, 90, a), width=int(1.6 * ss))
    C.tracked(d, (x + 22) * ss, (y + h - 58) * ss, "ОТ ЗЕМЛИ", C.font("head_r", 15 * ss), C.BLUE + (220,), 0.14)
    C.tracked(d, (x + 22) * ss, (y + h - 30) * ss, "26 МЛРД КМ", C.font("head", 24 * ss), C.WHITE + (255,), 0.06)
    return C.done(im)


def molecule_panel(box, tt):
    """сюжет 3 (Европа, квантовая ёлка): стилизованная решётка из шестиугольников-колец
    (как на видео-источнике), мерцание огоньков, счётчик атомов/размера"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    cx, cy = x + w * 0.42, y + h * 0.46
    rnd = random.Random(3)
    rings = [(0, 0), (-1, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2), (-1, 3), (1, 3), (0, 4)]
    rr = min(h * 0.07, 28)
    for i, (gx, gy) in enumerate(rings):
        px, py = cx + gx * rr * 1.6, cy + gy * rr * 1.1 - h * 0.14
        twinkle = 0.5 + 0.5 * math.sin(tt * 2.2 + i * 1.3)
        col = (90 + int(80 * twinkle), 200, 130 + int(90 * twinkle))
        d.ellipse([(px - rr) * ss, (py - rr) * ss, (px + rr) * ss, (py + rr) * ss], outline=col + (220,), width=int(2 * ss))
        if rnd.random() < 0.5:
            d.ellipse([(px - 3) * ss, (py - 3) * ss, (px + 3) * ss, (py + 3) * ss], fill=(255, 255, 255, int(180 * twinkle)))
    C.tracked(d, (x + 22) * ss, (y + h - 58) * ss, "РАЗМЕР МОЛЕКУЛЫ", C.font("head_r", 15 * ss), C.BLUE + (220,), 0.14)
    C.tracked(d, (x + 22) * ss, (y + h - 30) * ss, "1,3 НАНОМЕТРА", C.font("head", 24 * ss), C.WHITE + (255,), 0.06)
    return C.done(im)


# ────────────────────────────────────────────────────────────── якоря (мастер-время, из golos/olga.json)
TITLE = 10.0

S1 = JOIN[1] + 0.4
T1_NALOG = 23.57       # «с 2028 года вести новый налог»
T1_PRICHINA = 32.23    # «чем больше людей пересаживается на электрический»
T1_ZARYADKA = 49.79    # «для электричества тоже люди платят»
T1_VYVOD = 62.87       # «за электричество заплати, а за бензин доплати»

S2 = JOIN[2] + 0.4
T2_ZAPUSK = 99.77       # «Вояджер-1, запущенный ещё в 1977 году»
T2_NEISPRAVNOST = 110.27  # «14 ноября неожиданно перестал передавать»
T2_ARHIV = 122.41       # «архивные технические документы 1981 года»
T2_SUTKI = 139.03       # «команда добирается до аппарата целые сутки»

S3 = JOIN[3] + 0.4
T3_ATOMY = 185.17       # «39 атомов углерода и 17 атомов водорода»
T3_NANOMETR = 190.81    # «высота всего 1,3 нанометра»
T3_VOLOS = 198.15       # «50 тысяч таких ёлочек — толщина человеческого волоса»

S4 = JOIN[4] + 0.4
T4_VYZOV = 229.03       # «блогер решил бросить вызов человекоподобному роботу»
T4_POSMOTRITE = 236.53  # «Вы только посмотрите» — призыв, видео уже на экране
T4_PRYZHKI = 242.43     # «в соревнованиях по прыжкам робот оказался проворнее»
T4_OLIMPIADA = 247.47   # «на олимпийских играх... железные спортсмены»

S5 = JOIN[5] + 0.4
T5_MAYAMI = 284.01      # «в Майами обыкновенный кот уселся посреди дороги»
T5_NET_RULYA = 298.37   # «в этой модели нет ни руля, ни педали»
T5_MASK = 306.17        # «отреагировал даже сам Илон Маск»
T5_SCHET = 324.03       # «счёт пока один-ноль не в пользу искусственного интеллекта»

S6 = JOIN[6] + 0.4
T6_1974 = 348.85        # «родственница приготовила ещё в далёком 1974 году»
T6_BRENDI = 361.55      # «пропитывали бренди»
T6_DOBAVKI = 370.05     # «один из правнуков попросил добавки»

S7 = JOIN[7] + 0.4
T7_DELBRUK = 408.83     # «в немецком Дельбрюке камера контроля скорости»
T7_YUMOR = 415.39       # «полицейские отнеслись к происходящему с юмором»
T7_SHTRAF = 428.37      # «штраф ему куда отправят — на северный полюс?»

_ST = {
    1: ("Японию ждёт новый налог на электромобили", "Токио"),
    2: ("«Вояджер-1» починили за 26 млрд км", "Дальний космос"),
    3: ("Рождественская ёлка из 56 атомов", "Европа"),
    4: ("Человек против робота: кто быстрее?", "США"),
    5: ("Кот остановил беспилотное такси Tesla", "Майами"),
    6: ("Рождественский пудинг пролежал 52 года", "Великобритания"),
    7: ("Санта-Клауса поймали на превышении скорости", "Германия"),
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
    ("copy_0F5AD387-B819-4426-8B2F-B5084FF778C8.mp4", 22.0, CROP_VOYAGER, 0.5),
    ("-5224050784017419352.mp4", 4.0, CROP_QUANTUM, 0.5),
    ("6623524595503386362.mp4", 56.0, CROP_ROBOT, 0.5),
    ("cat_tesla_miami.mp4", 10.0, CROP_CAT, 0.5),
    ("copy_61DA4230-F118-477A-8961-2CCCFC0B8B11.mp4", 34.0, CROP_PUDDING, 0.5),
    ("japan_ev.mp4", 12.0, CROP_JAPAN, 0.5),
]
TEASER = []
_rnd = random.Random(13)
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
        img = S.over(img, S.alpha(S.title_card(k_title, cy=790), 1 - k_gone))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    if t < TITLE:
        img = S.over(img, S.captions(t, y=S.CAP_Y + 40, a=1 - smoother(seg(t, TITLE - 0.25, TITLE))))
    return img


# ────────────────────────────────────────────────── сюжет 1: Япония, налог на электромобили (Токио)
def sc02(t):
    return stinger(stinger_base(t, 1, ("Японию ждёт новый налог", "компенсация за недополученные деньги с бензина", kick(1, "Токио"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_NALOG, "click", -20)


def sc03(t):
    t0 = CONTENT_AT[1]
    nm = "japan_ev.mp4"
    fr = V(nm, 0.0, JAPAN_BOX[2:], CROP_JAPAN, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Налог на электромобили"),
             S.map_panel(MAPBOX_T, t - t0, "Japan", 139.69, 35.68, 20.0, point=(139.69, 35.68), label="Токио")]
    chips = S.chips_by_cues(CH_W, [("С какого года", "новый налог — с 2028 года"), ("Причина", "меньше денег от налога на бензин"),
                                    ("Но", "за электричество тоже платят, а не только за бензин")],
                             t, [t0 + 0.6, T1_PRICHINA, T1_ZARYADKA])
    return vbox(t, t0, fr, "Япония · новый налог для владельцев электромобилей", JAPAN_BOX, right=right, chips=chips)


ev(T1_PRICHINA, "tick", -20); ev(T1_ZARYADKA, "tick", -20); ev(T1_VYVOD, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: США, «Вояджер-1» (дальний космос)
def sc04(t):
    return stinger(stinger_base(t, 2, ("«Вояджер-1» снова на связи", "починили архивными документами 1981 года", kick(2))), t, 2)


ev(S2, "swoosh", -16); ev(T2_ZAPUSK, "click", -20)


def sc05(t):
    t0 = CONTENT_AT[2]
    nm = "copy_0F5AD387-B819-4426-8B2F-B5084FF778C8.mp4"
    # 0–17 (сборка аппарата, старт ракеты) → 22–49,5 (Юпитер, кольца, Ио, Сатурн) по кругу; 17–22 — схема с латинскими
    # подписями планет, 50,5+ — кнопки плеера: пропущены
    tl = t - t0
    if tl < 17.0:
        fr = V(nm, 0.0, VOYAGER_BOX[2:], CROP_VOYAGER, speed=1.0).at(tl)
    else:
        fr = V(nm, 22.0, VOYAGER_BOX[2:], CROP_VOYAGER, speed=1.0).at((tl - 17.0) % 27.5)
    right = [S.panel(RP, entry(t, t0, 0.5), title="«Вояджер-1»"),
             deep_space_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_W, [("Запуск", "1977 год — уже 49 лет в пути"), ("Поломка", "14 ноября пропала связь"),
                                    ("Починили", "архивом документов 1981 года")],
                             t, [t0 + 0.6, T2_NEISPRAVNOST, T2_ARHIV])
    return vbox(t, t0, fr, "США, NASA · «Вояджер-1» снова передаёт данные", VOYAGER_BOX, right=right, chips=chips)


ev(T2_NEISPRAVNOST, "tick", -20); ev(T2_ARHIV, "tick", -20); ev(T2_SUTKI, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: Европа, квантовая ёлка
def sc06(t):
    return stinger(stinger_base(t, 3, ("Рождественская ёлка из 56 атомов", "высота 1,3 нанометра", kick(3))), t, 3)


ev(S3, "swoosh", -16); ev(T3_ATOMY, "click", -20)


def sc07(t):
    t0 = CONTENT_AT[3]
    nm = "-5224050784017419352.mp4"
    # отрезки исходника без английских чисел в середине кадра: 0–12 (ёлка, атомы) → 19–43 (микроскоп, STM,
    # электроны) → 50–66 (цвета квантовых состояний); 12–19 («50,000 TREES IN A ROW») и 43–50 (шкала напряжения) пропущены
    tl = t - t0
    if tl < 12.0:
        fr = V(nm, 0.0, QUANTUM_BOX[2:], CROP_QUANTUM, speed=1.0).at(tl)
    elif tl < 36.0:
        fr = V(nm, 19.0, QUANTUM_BOX[2:], CROP_QUANTUM, speed=1.0).at(tl - 12.0)
    else:
        fr = V(nm, 50.0, QUANTUM_BOX[2:], CROP_QUANTUM, speed=1.0).at(min(tl - 36.0, 15.8))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Квантовая ёлка"),
             molecule_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_W, [("Из чего", "39 атомов углерода и 17 водорода"), ("Высота", "всего 1,3 нанометра"),
                                    ("Для сравнения", "50 тысяч ёлочек — толщина волоса")],
                             t, [t0 + 0.6, T3_NANOMETR, T3_VOLOS])
    return vbox(t, t0, fr, "Европа · самая маленькая в мире рождественская ёлка", QUANTUM_BOX, right=right, chips=chips)


ev(T3_NANOMETR, "tick", -20); ev(T3_VOLOS, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: человек против робота (США)
def sc08(t):
    return stinger(stinger_base(t, 4, ("Человек против робота", "блогер устроил забег и прыжки", kick(4))), t, 4)


ev(S4, "swoosh", -16); ev(T4_VYZOV, "click", -20)


def sc09(t):
    t0 = CONTENT_AT[4]
    nm = "6623524595503386362.mp4"
    # с 52-й с: отжимания обоих (на «посмотрите» 236,5) → прыжки робота с ~70-й (на «по прыжкам» 242,4); до 100-й, дальше чужой ведущий
    fr = V(nm, 52.0, ROBOT_BOX[2:], CROP_ROBOT, speed=1.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Человек vs робот"),
             S.map_panel(MAPBOX_T, t - t0, "United States", -98.0, 39.0, 50.0, point=(-98.0, 39.0), label="США")]
    chips = S.chips_by_cues(CH_W, [("Кто устроил", "американский блогер бросил вызов роботу"), ("В забеге", "пока лидирует человек"),
                                    ("В прыжках", "робот уже проворнее")],
                             t, [t0 + 0.6, T4_POSMOTRITE, T4_PRYZHKI])
    return vbox(t, t0, fr, "США · человек против робота: забег и прыжки", ROBOT_BOX, right=right, chips=chips)


ev(T4_POSMOTRITE, "swoosh", -16); ev(T4_PRYZHKI, "tick", -20); ev(T4_OLIMPIADA, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: кот и беспилотное такси (Майами)
def sc10(t):
    return stinger(stinger_base(t, 5, ("Кот остановил беспилотное такси", "две минуты простоя в Майами", kick(5, "Майами"))), t, 5)


ev(S5, "swoosh", -16); ev(T5_MAYAMI, "click", -20)


def sc11(t):
    t0 = CONTENT_AT[5]
    nm = "cat_tesla_miami.mp4"
    fr = V(nm, 5.0, CAT_BOX[2:], CROP_CAT, speed=1.0).at(t - t0)   # первые 5 с — тёмный кадр, плашка телефона, экран без кота (пробы №2)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Беспилотное такси"),
             S.map_panel(MAPBOX_T, t - t0, "United States", -81.3, 26.8, 7.0, point=(-80.19, 25.76), label="Майами")]
    chips = S.chips_by_cues(CH_W, [("Где", "Майами, обычная улица"), ("Почему не объехал", "в машине нет руля и педалей"),
                                    ("Реакция", "Илон Маск пообещал доработать систему")],
                             t, [t0 + 0.6, T5_NET_RULYA, T5_MASK])
    return vbox(t, t0, fr, "США, Майами · кот остановил беспилотное такси Tesla", CAT_BOX, right=right, chips=chips)


ev(T5_NET_RULYA, "tick", -20); ev(T5_MASK, "tick", -20); ev(T5_SCHET, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: рождественский пудинг (Великобритания)
def sc12(t):
    return stinger(stinger_base(t, 6, ("Пудинг 52-летней выдержки", "семья доела десерт 1974 года", kick(6))), t, 6)


ev(S6, "swoosh", -16); ev(T6_1974, "click", -20)


def sc13(t):
    t0 = CONTENT_AT[6]
    nm = "copy_61DA4230-F118-477A-8961-2CCCFC0B8B11.mp4"
    fr = V(nm, PUDDING_SRC, PUDDING_BOX[2:], CROP_PUDDING, speed=1.0).at(lp(t - t0, nm))
    right = [S.panel(RP, entry(t, t0, 0.5), title="Семейный рецепт"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.0, 54.0, 12.0, point=(-2.0, 54.0), label="Великобритания")]
    chips = S.chips_by_cues(CH_W, [("Приготовлен", "в 1974 году, пять поколений назад"), ("Перед подачей", "несколько месяцев пропитывали бренди"),
                                    ("Итог", "один из правнуков попросил добавки")],
                             t, [t0 + 0.6, T6_BRENDI, T6_DOBAVKI])
    return vbox(t, t0, fr, "Великобритания · рождественский пудинг пролежал 52 года", PUDDING_BOX, right=right, chips=chips)


ev(T6_BRENDI, "tick", -20); ev(T6_DOBAVKI, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: Санта-Клаус и камера скорости (Германия)
def sc14(t):
    return stinger(stinger_base(t, 7, ("Санта-Клаус попался на камеру", "превысил скорость в немецком Дельбрюке", kick(7))), t, 7)


ev(S7, "swoosh", -16); ev(T7_DELBRUK, "click", -20)


def sc15(t):
    t0 = CONTENT_AT[7]
    im = C.foto("santa_speed_photo.jpg")
    # одно фото — тремя планами (правило 30.11): общий → лицо за рулём → врезка-увеличение справа
    tl = t - t0
    if tl < 13.0:
        fr = C.kb(im, tl, zoom=0.06, cx=0.5, cy=0.5, size=SANTA_BOX[2:], dur=13.0)
    elif tl < 26.0:
        fr = C.kb(im, tl - 13.0, zoom=0.10, cx=0.30, cy=0.40, size=SANTA_BOX[2:], dur=13.0)
    else:
        fr = C.kb(im, tl - 26.0, zoom=0.08, cx=0.72, cy=0.45, size=SANTA_BOX[2:], dur=WINDOW[7] - 26.0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Радар-снимок полиции"),
             S.map_panel(MAPBOX_T, t - t0, "Germany", 8.57, 51.77, 10.0, point=(8.57, 51.77), label="Дельбрюк")]
    chips = S.chips_by_cues(CH_W, [("Где", "Дельбрюк, Северный Рейн-Вестфалия"), ("Реакция полиции", "отнеслись с юмором"),
                                    ("Шутка", "штраф — на Северный полюс?")],
                             t, [t0 + 0.6, T7_YUMOR, T7_SHTRAF])
    return vbox(t, t0, fr, "Германия · Санта-Клауса поймали на превышении скорости", SANTA_BOX, right=right, chips=chips, live=False)


ev(T7_YUMOR, "tick", -20); ev(T7_SHTRAF, "tick", -20)


# ────────────────────────────────────────────────────────────── финал
def sc16(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     S.kicker_line(k, "Пишите в комментариях своё мнение", x=84, y=230))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO_AT + 1.0, OUTRO_AT + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "А вы доверили бы такси без руля и педалей?", x=84, y=860))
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
    (OUTRO_AT, sc16),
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


# «посмотрите» — видео человек/робот уже играет непрерывно, добавочный родной звук не нужен
# (клип 119 с без пауз — ca() с собственным амбиентом зала добавлен тихо под голос)
ca(CONTENT_AT[4], NEXT_T0[4], "6623524595503386362.mp4", 52.0, -30.0, avail=WINDOW[4])
ca(CONTENT_AT[1], NEXT_T0[1], "japan_ev.mp4", 0.0, -32.0, avail=WINDOW[1])
ca(CONTENT_AT[5], NEXT_T0[5], "cat_tesla_miami.mp4", 5.0, -30.0, avail=WINDOW[5])
ca(CONTENT_AT[6], NEXT_T0[6], "copy_61DA4230-F118-477A-8961-2CCCFC0B8B11.mp4", PUDDING_SRC, -32.0, avail=min(WINDOW[6], 27.5))

if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
