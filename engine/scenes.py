#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 30-11: 8 сюжетов на единой шкале речи Ольги
(сюжет про аварию — Португалия, лобовое столкновение в прямом эфире на Twitch — вырезан целиком
вместе с речью, его прямое слово 30.11.2026: «Новость про аварию не берём. Её исключаем».
Сюжет про кражу медных листов с крыши синтоистского святилища в Японии (shrine_copper_theft.mov,
найден в папке дня + 1080p-оригинал) НИ К ОДНОМУ сюжету в её тексте не подошёл — в раскадровку
не включён, оставлен в архиве на будущее).

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст),
кадры тайлятся по номерам без зазоров.

Исходники (engine/archiv), проверено глазами по кадрам 30.11.2026:
olga.mov — мастер-запись ведущей; earthquake_lax.mp4 (1920×1080, оригинал с YouTube, найден
30.11 — прямая трансляция из аэропорта LAX во время землетрясения) — сюжет 1;
museum_robbery_suspect.mov (384×848, подозреваемый, надпись POLIZIA, хвост CapCut ~с 12-13 с —
не брать) — похоже на кадры задержания грабителя пожилой пары, Милан, сюжет 2 (НЕ музей —
переименован ошибочно на этапе архивации, по содержанию это сюжет про телефонных мошенников);
museum_statue_bullet.jpg — фото разбитой витрины музея кафедрального собора Пьяченцы, сюжет 3,
видео по этому делу в сети не нашли; robot_dog_race.mov (384×848, несмотря на имя файла — это
боксирующие человекоподобные роботы Unitree на ринге, баннер «UNITREE宇树», Гуанчжоу) — сюжет 4;
для сюжета 5 (карманник и велосипед полицейского, Милан) и сюжета 7 (мужчина в палатке,
Чёрная пятница, Даллас) оригиналов в сети не нашли (вирусные истории без YouTube-следа) —
карточки-досье по фактам, без видео; robot_dog_fire.mp4 (416×640, полный кадр, китайский текст
«去进行火源定位和人员侦查») — робот-пожарный, Сучжоу, сюжет 6; gingko_trees.mov (384×848) —
золотое дерево гинкго ночью, Япония, сюжет 8.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "США: землетрясение магнитудой 5 сняла камера аэропорта Лос-Анджелеса в прямом эфире",
    "Италия: мошенники обманули пожилую пару по телефону — грабителя задержали на лестнице",
    "Италия: из музея кафедрального собора Пьяченцы похитили 200 золотых украшений",
    "Китай: в Гуанчжоу на ринг вышли боксировать два человекоподобных робота",
    "Италия: полицейский догонял карманника на велосипеде из городского проката",
    "Китай: роботам-пожарным сшили костюм по технологии ракет-носителей на 1000 градусов",
    "США: мужчина спрятался от шопинга жены в палатке посреди магазина в Чёрную пятницу",
    "Япония: тысячелетнее дерево гинкго подсвечивают по ночам 40 прожекторами",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

# ВЫРЕЗ (его прямое слово 30.11.2026 — «новость про аварию не берём, её исключаем»): Португалия,
# девушка на Twitch устроила лобовое столкновение прямо в эфире. Границы — на мёртвых паузах речи
# (golos/olga.json): конец «...я начинаю.» (seg4, t1=12.72) → начало «В Португалии...» (seg5,
# t0=13.04); конец «...угодно сиди в прямом эфире.» (seg28, t1=79.52) → начало «А вот в Америке...»
# (seg29, t0=80.12). Видеостык дублей (proverka.py perehody, 30.11.2026) 79.36–80.50 почти целиком
# попадает под вырез — хвостик 80.0–80.5 закрывает стингер сюжета 1 (как сюжет 6 на 29-11).
CUTS = [(12.85, 80.0)]
CUT_END = CUTS[-1][1]


def OUT(m):
    o = m
    for a, b in CUTS:
        if m < a:
            break
        o -= min(m, b) - a
    return o


def MASTER(o):
    m, acc = o, 0.0
    for a, b in CUTS:
        if m + acc < a:
            break
        acc += b - a
    return o + acc


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками и опечатками),
# а не выверенный текст из olga_text.txt — cue() матчит по сырым словам olga.json.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "Вы скорее подписывайтесь", 3)

# ── сюжет 1: землетрясение в аэропорту Лос-Анджелеса (США)
S1 = q("s1", "в прямой эфир попала совершенно", TITLE)
T_EQ_LAX = q("eq_lax", "камера в аэропорту", S1)
T_EQ_MAG = q("eq_mag", "землетрясение магнитуда", T_EQ_LAX)
T_EQ_LIVE = q("eq_live", "ввелась прямая трансляция", T_EQ_MAG)
T_EQ_SHOW = q("eq_show", "посмотрите на эти кадры", T_EQ_LIVE)
T_EQ_JOKE = q("eq_joke", "откладывается у земли", T_EQ_SHOW)

# ── сюжет 2: телефонные мошенники и задержание (Милан, Италия)
S2 = q("s2", "перенесемся в Италию", T_EQ_JOKE)
T_MI_HUSBAND = q("mi_husband", "выменили мужчину", S2)
T_MI_WIFE = q("mi_wife", "68-летнюю супругу", T_MI_HUSBAND)
T_MI_CARAB = q("mi_carab", "представился карабинером", T_MI_WIFE)
T_MI_ARREST = q("mi_arrest", "встретили самые настоящие", T_MI_CARAB)
T_MI_FOOTAGE = q("mi_footage", "сами кадры задержания", T_MI_ARREST)
T_MI_AGE = q("mi_age", "всего лишь 24", T_MI_FOOTAGE)

# ── сюжет 3: ограбление музея кафедрального собора (Пьяченца, Италия) — без видео, фото
S3 = q("s3", "еще одна новость, связанная", T_MI_AGE)
T_PZ_CITY = q("pz_city", "городе Пьяченца", S3)
T_PZ_200 = q("pz_200", "200 золотых украшений", T_PZ_CITY)
T_PZ_POLICE = q("pz_police", "полиция изучает записи", T_PZ_200)
T_PZ_NOTE = q("pz_note", "украсть невозможно", T_PZ_POLICE)

# ── сюжет 4: бой человекоподобных роботов (Гуанчжоу, Китай)
S4 = q("s4", "Гуанчоу устроили", T_PZ_NOTE)
T_RB_RING = q("rb_ring", "два человека подобных робота", S4)
T_RB_UHO = q("rb_uho", "уха никто", T_RB_RING)

# ── сюжет 5: полицейский на велопрокате против карманника (Милан, Италия) — без видео, карточка
S5 = q("s5", "еще одна история из Италии", T_RB_UHO)
T_MB_60 = q("mb_60", "мужчин обокрали 60", S5)
T_MB_BIKE = q("mb_bike", "голородским велопрокатом", T_MB_60)
T_MB_FRANCE = q("mb_france", "история была во Франции", T_MB_BIKE)
T_MB_NORM = q("mb_norm", "физическая подготовка для сотрудника", T_MB_FRANCE)

# ── сюжет 6: робот-пожарный в костюме из ракетного материала (Сучжоу, Китай)
S6 = q("s6", "в Китае тем временем", T_MB_FRANCE)
T_FR_SUIT = q("fr_suit", "специальные огнестойкие", S6)
T_FR_1000 = q("fr_1000", "1000 градусов", T_FR_SUIT)
T_FR_HELP = q("fr_help", "идея замечательная", T_FR_1000)

# ── сюжет 7: мужчина спрятался в палатке (Даллас, США) — без видео, карточка
S7 = q("s7", "новость из Америки", T_FR_HELP)
T_DF_DALLAS = q("df_dallas", "супружеская пара отправилась", S7)
T_DF_TOILET = q("df_toilet", "в туалет и исчез", T_DF_DALLAS)
T_DF_POLICE = q("df_police", "обратилась за помощью", T_DF_TOILET)
T_DF_TENT = q("df_tent", "выставленную в торговом зале палатку", T_DF_TOILET)
T_DF_FOUND = q("df_found", "обнаружили и вернули", T_DF_TENT)

# ── сюжет 8: тысячелетнее дерево гинкго (Япония)
S8 = q("s8", "закончим сегодняшний выпуск", T_DF_FOUND)
T_JP_TREE = q("jp_tree", "дерево гинга", S8)
T_JP_31M = q("jp_31m", "31 метра", T_JP_TREE)
T_JP_40 = q("jp_40", "40 прожекторов", T_JP_31M)

OUTRO = q("outro", "истории на сегодня закончились", T_JP_40)
BYE = q("bye", "поставьте свой лайк", OUTRO)
END = C.master_dur()

# Стыки дублей в записи (мёртвая пауза + переход приложения), найдены числом —
# python3 proverka.py perehody, 30.11.2026. Сильные совпадают почти впритык с границами сюжетов —
# отбивка каждого сюжета стартует ПРЯМО на стыке (его слово про «затык», 28.11.2026).
JOIN = {1: CUT_END, 2: 124.83, 3: 197.33, 4: 261.13, 5: 323.13, 6: 459.73, 7: 548.23, 8: 623.83}
# остаточный стык перед финалом (не «сюжет» — отбивки/стингера там нет) держим кадром:
S.OLGA_HOLD = [(678.23, 680.0)]
S.CAP_BREAKS = CUTS   # строка субтитров не пересекает вырез

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# вертикальные 384×848-исходники — вертикальный телефонный кадр, промер Haiku 30.11.2026
# (ffprobe + cropdetect), из середины вырезается горизонтальная полоса.
CROP_MUSEUM = (0.18, 0.3774, 1.0, 0.6226)  # museum_robbery_suspect.mov: 384×208:0:320; плашка POLIZIA в левом верхнем
                                           # углу полосы (x<0,17) срезана левым краем → 315×208, окно 820×540 (×2,6)
CROP_BOXING = (0.0, 0.1698, 1.0, 0.8302)   # robot_dog_race.mov: 384×560:0:144 (портрет) → окно vbox 540×788 (×1,4)
CROP_GINGKO = (0.0, 0.3986, 1.0, 0.6250)   # gingko_trees.mov: 384×192:0:338 → окно 1000×500 (×2,6)
# оригиналы из сети / полноформатные, промер по сетке 5% 30.11.2026:
CROP_EQ = (0.0, 0.18, 1.0, 0.79)           # earthquake_lax.mp4 (1920×1080, Firstpost): банер «24 HOUR LIVE CAMERAS» (верхние 5%),
                                           # знак «F.» и бейдж «LOS ANGELES · NOVEMBER 29» (y<0,17, x<0,22), чайрон (y>0,80) и
                                           # строка табло рейсов (y>0,92) срезаны → 1920×659; монтажный ролик: самолёты 72–113,4 с,
                                           # терминал с тряской 114,1–127,5 с, дальше интервью/студия — не брать
CROP_FIRE = (0.0, 0.30, 0.79, 0.80)        # robot_dog_fire.mp4 (416×640): чёрные поля сверху/снизу с китайским текстом (y<0,30 и
                                           # y>0,80), знак «中国青年报» справа (x>0,80) → 329×320, окно vbox 576×560 (×1,75)

OLGA_R = (1276, 100, 560, 315)
RP = S.RPANEL
CH = S.CHIPS

_ST = [
    (S1, "Землетрясение сняла камера аэропорта", "Лос-Анджелес, США"),
    (S2, "Мошенники обманули пожилую пару по телефону", "Милан, Италия"),
    (S3, "Из музея собора похитили 200 золотых украшений", "Пьяченца, Италия"),
    (S4, "Человекоподобные роботы вышли на ринг", "Гуанчжоу, Китай"),
    (S5, "Полицейский догонял карманника на велопрокате", "Милан, Италия"),
    (S6, "Робота-пожарного одели в костюм из ракет", "Сучжоу, Китай"),
    (S7, "Мужчина спрятался в палатке от шопинга", "Даллас, США"),
    (S8, "Тысячелетнее дерево гинкго светится ночью", "Япония"),
]
STORIES = []
for _n, (_s, _title, _place) in enumerate(_ST, 1):
    _t0 = JOIN.get(_n, _s)
    STORIES.append((_t0, _title, _place, 2.4 + (_s - _t0)))
    ev(_t0, "whoosh", -14)


def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                    t_ticker=OUT(t) if t_ticker is None else t_ticker)


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        # y=800: ниже подбородка ведущей в полном кадре, над субтитрами (его замечание 30.11: «закрывает лицо»)
        img = S.over(img, S.lower_third(lt_k, *lt[:2], y=H - S.TICKER_H - 224, kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


def lt_after(t, n):
    """нижняя треть сюжета n выезжает только когда ушла тёмная подложка отбивки (его замечание 30.11:
    «выходить, когда уже полностью светлый кадр идёт»), а не на якоре фразы под шторкой"""
    t0, _, _, dur = STORIES[n - 1]
    return seg(t, t0 + dur, t0 + dur + 0.6)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[n - 1]
    return S.over(img, S.story_open(t - t0, n, title, place, dur=dur))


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
    """вертикальная/портретная вставка в окне box на размытой заливке, Ольга справа сверху"""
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
    # его слово 30.11.2026: первая минута динамичная, без пустых мест — тизеры живут и под титульной
    # карточкой (приглушены до 45%, НЕ исчезают: на пробах 30.11 с 11-й секунды оставался пустой фон, потому
    # что весь блок стоял под `if k_out < 1`), терминал LAX взят на самой тряске (116 с ролика), робот-пожарный —
    # с первой секунды клипа (на 10–14,5 с там крупный план человека)
    teasers = [(0.3, "earthquake_lax.mp4", 116.0, CROP_EQ, "Лос-Анджелес · землетрясение в прямом эфире"),
               (0.8, "robot_dog_race.mov", 1.0, CROP_BOXING, "Гуанчжоу · бой роботов"),
               (1.3, "robot_dog_fire.mp4", 0.0, CROP_FIRE, "Сучжоу · робот-пожарный")]
    dim = 1.0   # плита больше не ложится на окна — тизеры идут в полную силу до конца холодного старта
    for i, (tw, nm, src, cr, lab) in enumerate(teasers):
        k = seg(t, tw, tw + 0.5) * dim
        if k <= 0:
            continue
        fr = V(nm, src, (ww, wh), cr).at(max(0.0, t - tw))
        layers.append(S.framed(fr, (84 + i * 576, y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
    layers.append(S.olga_window(t, seg(t, 0.0, 0.5) * dim, box=(1516, 720, 320, 180)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0:
        img = S.over(img, S.title_card(k_title, cy=790))   # плита НИЖЕ окон-тизеров (y 330–634) — его замечание 30.11
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


def line(k, text, x, y, px=34, color=C.GREY, kind="head_l"):
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * smoother(k))
    C.tracked(d, x * C.SS, y * C.SS, text, C.font(kind, px * C.SS), color + (a,), 0.02)
    return C.done(im)


# ────────────────────────────────────────────────── сюжет 1: землетрясение (Лос-Анджелес)
def sc02(t):
    img = olga_frame(t, lt=("Землетрясение сняла камера аэропорта", "магнитуда 5, прямой эфир", "Сюжет 1 · США"), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(T_EQ_MAG, "swoosh", -16); ev(T_EQ_SHOW, "click", -20)


def sc03(t):
    t0 = T_EQ_LAX
    # монтажный ролик Firstpost: до «посмотрите на эти кадры» — камера аэропорта, самолёты на посадке
    # (72,5–98,8 с ролика); на «посмотрите» — терминал LAX, камеру трясёт (114,1 с, ×0,9: 14,5 с сцены
    # на 13,4 с клипа); магазин с падающими бутылками (8–72 с) — не аэропорт, под текст про камеру аэропорта не берём
    if t < T_EQ_SHOW:
        fr = V("earthquake_lax.mp4", 72.5, (1000, 562), CROP_EQ, src_end=113.4).at(t - t0)
    else:
        fr = V("earthquake_lax.mp4", 114.1, (1000, 562), CROP_EQ, speed=0.9, src_end=127.5).at(t - T_EQ_SHOW)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Лос-Анджелес · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -118.41, 33.94, 8.0,
                         point=(-118.41, 33.94), label="Лос-Анджелес")]
    chips = S.chips_by_cues(CH, [("Магнитуда", "5 баллов"), ("Снято", "прямой эфир из аэропорта"), ("Пострадавших", "нет")],
                             t, [T_EQ_MAG, T_EQ_LIVE, T_EQ_SHOW])
    return wide(t, t0, fr, "Лос-Анджелес · момент землетрясения", right, chips)


ev(T_EQ_JOKE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: телефонные мошенники (Милан)
def sc04(t):
    img = olga_frame(t, lt=("Мошенники обманули пожилую пару", "грабителя задержали на лестнице", "Сюжет 2 · Италия"), lt_k=lt_after(t, 2))
    return stinger(img, t, 2)


ev(T_MI_WIFE, "swoosh", -16); ev(T_MI_CARAB, "click", -20)


def sc05(t):
    """факты до видео: как сработала афера (ведущая в полном кадре, панель справа)"""
    t0 = T_MI_HUSBAND
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Афера по телефону"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Схема", "выманили мужа из дома под предлогом"), ("Жертва", "68-летняя женщина одна дома"),
                            ("Прикрытие", "представились карабинерами")],
                           t, [T_MI_HUSBAND + 0.3, T_MI_WIFE, T_MI_CARAB], px=22, label_px=16),
              S.map_panel((1306, 480, 500, 230), t - t0, "Italy", 9.19, 45.46, 8.0, point=(9.19, 45.46), label="Милан")]
    return flash_in(olga_frame(t, *layers), t, t0)


T_MI_VIDEO_END = T_MI_FOOTAGE + 11.0   # клип 11,5 с — короче остатка сюжета, дальше без видео (мина 30.11)


def sc06(t):
    """кадры задержания — короткая вставка на самой фразе «вот кадры» (клип 11,5 с)"""
    t0 = T_MI_FOOTAGE
    # полоса 315×208 внутри вертикального контейнера — окно под размер (×2,6), не широкое 1000×562
    fr = V("museum_robbery_suspect.mov", 0.0, (820, 540), CROP_MUSEUM, src_end=11.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Задержание · Милан"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Italy", 9.19, 45.46, 8.0, point=(9.19, 45.46), label="Милан")]
    chips = S.chips_by_cues(CH, [("Поймали", "на лестнице дома"), ("Возраст", "24 года")], t, [T_MI_FOOTAGE, T_MI_AGE])
    return wide(t, t0, fr, "Милан · кадры задержания", right, chips, box=(S.SAFE_X, 110, 820, 540))


ev(T_MI_AGE, "tick", -20)


def sc06b(t):
    """клип короче остатка сюжета (11,5 с против ~20 с) — комментарий про возраст грабителя
    закрываем ведущей в полном кадре, не растяжкой клипа (мина 30.11, тот же приём, что и 29.11)"""
    return olga_frame(t)

# ────────────────────────────────────────────────── сюжет 3: музей Пьяченцы (фото, без видео)
def sc07(t):
    img = olga_frame(t, lt=("Из музея собора похитили украшения", "200 предметов за полторы минуты", "Сюжет 3 · Италия"), lt_k=lt_after(t, 3))
    return stinger(img, t, 3)


ev(T_PZ_CITY, "swoosh", -16); ev(T_PZ_200, "click", -20)


_PZ = {}


def pz_photo(plan):
    """планы одного фото витрины (1255×830): общий · след от удара крупно (его замечание 30.11: одно статичное
    фото 52 с поверх лица — брак; фото идёт планами, в окне вне лица, между планами ведущая с панелью)"""
    if plan not in _PZ:
        im = C.foto("museum_statue_bullet.jpg")
        if plan == "bullet":
            im = im.crop((250, 280, 760, 760))
        _PZ[plan] = im
    return _PZ[plan]


PZ_BOX = (S.SAFE_X, 110, 820, 542)
T_PZ_MID = T_PZ_200 + 8.0


def sc08(t):
    t0 = T_PZ_CITY
    if t < T_PZ_MID:            # общий план витрины с медленным наездом, карта, факты
        fr = C.kb(pz_photo("full"), t - t0, zoom=0.08, size=(820, 542), dur=16.0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Пьяченца · Италия"),
                 S.map_panel((1150, 505, 666, 270), t - t0, "Italy", 9.70, 45.05, 8.0, point=(9.70, 45.05), label="Пьяченца")]
        chips = S.chips_by_cues(CH, [("Унесли", "около 200 золотых украшений"), ("За сколько", "за полторы минуты")],
                                 t, [T_PZ_CITY + 0.5, T_PZ_200])
        return wide(t, t0, fr, "Пьяченца · разбитая витрина музея собора", right, chips, box=PZ_BOX)
    if t < T_PZ_NOTE:           # ведущая в полном кадре, панель справа — лицо свободно
        k = entry(t, T_PZ_MID, 0.5)
        layers = [S.panel((1276, 110, 560, 300), k, title="Ограбление собора"),
                  rows_by_cues((1306, 180, 500, 220),
                               [("Дар поколений", "кольца, браслеты, обручальные"), ("Полиция", "изучает записи камер")],
                               t, [T_PZ_MID + 0.3, T_PZ_POLICE], px=20, label_px=15)]
        return flash_in(olga_frame(t, *layers), t, T_PZ_MID)
    fr = C.kb(pz_photo("bullet"), t - T_PZ_NOTE, zoom=0.10, size=(820, 542), dur=12.0)   # след от удара крупно
    right = [S.panel(RP, entry(t, T_PZ_NOTE, 0.5), title="Витрина · след от удара")]
    chips = S.chips_by_cues(CH, [("Надпись у витрины", "«Память украсть невозможно»")], t, [T_PZ_NOTE])
    return wide(t, T_PZ_NOTE, fr, "Пьяченца · разбитая витрина", right, chips, box=PZ_BOX)


ev(T_PZ_NOTE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: бой роботов (Гуанчжоу)
def sc09(t):
    img = olga_frame(t, lt=("Человекоподобные роботы вышли на ринг", "выставка Unitree, Гуанчжоу", "Сюжет 4 · Китай"), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(T_RB_RING, "swoosh", -16); ev(T_RB_UHO, "click", -20)


T_RB_VIDEO_END = T_RB_RING + 5.3   # клип всего 5,8 с — короче остатка сюжета (его шутка про Тайсона), дальше без видео


def sc10(t):
    t0 = T_RB_RING
    # портретная полоса 384×560 — окно vbox ×1,4 на размытой заливке, не широкое (там влезала бы треть кадра)
    fr = V("robot_dog_race.mov", 0.0, (540, 788), CROP_BOXING).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Гуанчжоу · Китай"),
             S.map_panel((1150, 505, 666, 270), t - t0, "China", 113.26, 23.13, 10.0, point=(113.26, 23.13), label="Гуанчжоу")]
    chips = S.chips_by_cues(CH, [("Кто дерётся", "два человекоподобных робота"), ("Где", "выставка Unitree")], t, [S4, T_RB_RING])
    return vbox(t, t0, fr, "Гуанчжоу · бой роботов на ринге", (640, 70, 540, 788), right=right, chips=chips)


def sc10b(t):
    """клип короче остатка сюжета — её шутка про Тайсона и «к механику» без видео, ведущая в кадре"""
    return olga_frame(t)


# ────────────────────────────────────────────────── сюжет 5: велопрокат против карманника (Милан) — без видео
def sc11(t):
    img = olga_frame(t, lt=("Полицейский догонял карманника", "на велосипеде из городского проката", "Сюжет 5 · Италия"), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(T_MB_60, "swoosh", -16); ev(T_MB_BIKE, "click", -20)


def sc12(t):
    t0 = T_MB_60
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 330), k, title="Погоня на велопрокате"),
              rows_by_cues((1306, 180, 500, 250),
                           [("Жертва", "60-летний пассажир трамвая"), ("Первого", "поймали сразу"),
                            ("Второй сбежал", "полицейский погнался на велосипеде из проката")],
                           t, [T_MB_60 + 0.3, T_MB_60 + 1.5, T_MB_BIKE], px=20, label_px=15),
              S.map_panel((1306, 440, 500, 200), t - t0, "Italy", 9.19, 45.46, 8.0, point=(9.19, 45.46), label="Милан")]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc13(t):
    """её сравнение с похожим случаем во Франции (был в выпуске «Новости недели 1») — панель, чтобы
    80 с рассуждения не шли на пустой ведущей"""
    t0 = T_MB_FRANCE
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Похожий случай · Франция"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Полицейский", "забрал велосипед у прохожей"), ("Женщина", "бежала рядом с той же скоростью")],
                           t, [T_MB_FRANCE + 0.3, T_MB_FRANCE + 9.0], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc13b(t):
    """её вопрос про нормативы — последняя панель сюжета"""
    t0 = T_MB_NORM
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её вопрос"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Норматив по бегу", "при поступлении — и регулярно"), ("Или главное", "одеть красивую форму?")],
                           t, [T_MB_NORM + 0.3, T_MB_NORM + 10.0], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_MB_FRANCE, "tick", -20); ev(T_MB_NORM, "click", -20)

# ────────────────────────────────────────────────── сюжет 6: робот-пожарный (Сучжоу)
def sc14(t):
    img = olga_frame(t, lt=("Робота-пожарного одели в костюм из ракет", "выдерживает 1000°, Сучжоу", "Сюжет 6 · Китай"), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(T_FR_SUIT, "swoosh", -16); ev(T_FR_1000, "click", -20)


T_FR_RISK = q("fr_risk", "меняться буквально", T_FR_1000)
T_FR_VIDEO_END = T_FR_SUIT + 27.5   # клип 32,4 с минус отрезок с человеком (10–14,5 с) — дальше без видео


def sc15(t):
    t0 = T_FR_SUIT
    # почти квадратная полоса 329×320 (чёрные поля с китайским текстом и знак газеты срезаны) — окно ×1,75 на заливке;
    # два чистых отрезка клипа: 0–10 с (робот в огне) и 14,5–32,2 с (коридор, тепловизор, робот в пламени),
    # между ними крупный план человека — не берём
    if t - t0 < 10.0:
        fr = V("robot_dog_fire.mp4", 0.0, (576, 560), CROP_FIRE, src_end=10.0).at(t - t0)
    else:
        fr = V("robot_dog_fire.mp4", 14.5, (576, 560), CROP_FIRE, src_end=32.2).at(t - t0 - 10.0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Сучжоу · Китай"),
             S.map_panel((1150, 505, 666, 270), t - t0, "China", 120.62, 31.30, 10.0, point=(120.62, 31.30), label="Сучжоу")]
    chips = S.chips_by_cues(CH, [("Материал костюма", "технология ракет-носителей"), ("Выдерживает", "1000° 10 минут")],
                             t, [T_FR_SUIT, T_FR_1000])
    return vbox(t, t0, fr, "Сучжоу · робот-пожарный на испытаниях", (330, 110, 576, 560), right=right, chips=chips)


def sc15b(t):
    """клип закончился — её рассуждение «за и против» карточкой, ведущая в полном кадре"""
    t0 = T_FR_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 330), k, title="Робот вместо пожарного?"),
              rows_by_cues((1306, 180, 500, 250),
                           [("За", "не рискует жизнью человека"), ("Против", "не примет нестандартное решение"),
                            ("Её вывод", "пока только помощник, не замена")],
                           t, [T_FR_VIDEO_END + 0.3, T_FR_RISK, T_FR_HELP], px=20, label_px=15)]
    return olga_frame(t, *layers)


ev(T_FR_RISK, "swoosh", -16); ev(T_FR_HELP, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: мужчина в палатке (Даллас) — без видео
def sc16(t):
    img = olga_frame(t, lt=("Мужчина спрятался в палатке от шопинга", "Чёрная пятница, Даллас", "Сюжет 7 · США"), lt_k=lt_after(t, 7))
    return stinger(img, t, 7)


ev(T_DF_DALLAS, "swoosh", -16); ev(T_DF_TENT, "click", -20)


def sc17(t):
    t0 = T_DF_DALLAS
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 430), k, title="Побег в палатку"),
              rows_by_cues((1306, 180, 500, 350),
                           [("Возраст", "57 лет"), ("Отпросился", "якобы в туалет"), ("Жена", "обратилась в полицию"),
                            ("Нашли", "в палатке, отдел туристических товаров")],
                           t, [T_DF_DALLAS + 0.3, T_DF_TOILET, T_DF_POLICE, T_DF_TENT], px=20, label_px=15),
              S.map_panel((1306, 560, 500, 200), t - t0, "United States of America", -96.80, 32.78, 8.0,
                         point=(-96.80, 32.78), label="Даллас")]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_DF_FOUND, "tick", -20)

# ────────────────────────────────────────────────── сюжет 8: дерево гинкго (Япония)
def sc18(t):
    img = olga_frame(t, lt=("Тысячелетнее дерево гинкго светится ночью", "высота 31 метр, 40 прожекторов", "Сюжет 8 · Япония"), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(T_JP_TREE, "swoosh", -16); ev(T_JP_31M, "click", -20)


def sc19(t):
    t0 = T_JP_TREE
    # полоса 384×192 — окно 1000×500 (×2,6), не 1000×562 (было бы ×2,93, выше потолка 2,9)
    fr = V("gingko_trees.mov", 0.0, (1000, 500), CROP_GINGKO).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Япония"),
             rows_by_cues((1160, 505, 650, 230),
                          [("Возраст", "более 1000 лет"), ("Высота", "31 метр"), ("Обхват ствола", "22 метра")],
                          t, [T_JP_TREE + 0.3, T_JP_31M, T_JP_31M + 1.2], px=20, label_px=14)]
    chips = S.chips_by_cues(CH, [("Ночью", "включают 40 прожекторов")], t, [T_JP_40])
    return wide(t, t0, fr, "Япония · золотое дерево гинкго", right, chips, box=(S.SAFE_X, 130, 1000, 500))


# ────────────────────────────────────────────────────────────── финал
def sc20(t):
    items = [("Комментарий", C.BLUE), ("Подписка", C.RED)]
    kk = seg(t, BYE, BYE + 0.5) * 0.6
    layers = []
    if kk > 0:
        layers.append(S.pills(kk, items, cy=H - S.TICKER_H - 250, step=0.6))
    img = olga_frame(t, *layers)
    k_end = seg(t, BYE + 0.4, END - 0.1)
    if k_end > 0:
        fin = S.over(C.studio_bg(t, 0.8), S.title_card(1.0, small="До встречи завтра"))
        img = Image.blend(img.convert("RGB"), fin.convert("RGB"), smoother(k_end)).convert("RGBA")
    return img


# ────────────────────────────────────────────────────────────── список сцен
_B0 = [
    (0.0, sc01),
    (JOIN[1], sc02), (T_EQ_LAX, sc03),          # отбивка сюжета 1 — сразу на конце выреза (первая минута без пустых мест)
    (JOIN[2], sc04), (T_MI_HUSBAND, sc05), (T_MI_FOOTAGE, sc06), (T_MI_VIDEO_END, sc06b),
    (JOIN[3], sc07), (T_PZ_CITY, sc08),
    (JOIN[4], sc09), (T_RB_RING, sc10), (T_RB_VIDEO_END, sc10b),
    (JOIN[5], sc11), (T_MB_60, sc12), (T_MB_FRANCE, sc13), (T_MB_NORM, sc13b),
    (JOIN[6], sc14), (T_FR_SUIT, sc15), (T_FR_VIDEO_END, sc15b),
    (JOIN[7], sc16), (T_DF_DALLAS, sc17),
    (JOIN[8], sc18), (T_JP_TREE, sc19),
    (OUTRO, sc20),
]


def _wrap_master(fn):
    # сохранить имя исходной функции (proverka.py dliny ищет сцену по __name__ —
    # без этого обёртка-лямбда теряет имя и проверка на замирания молча не находит
    # ни одной сцены, 29.11.2026)
    w = lambda o, fn=fn: fn(MASTER(o))
    w.__name__ = fn.__name__
    return w


_B = []
for i, (t0, fn) in enumerate(_B0):
    _B.append(("%02d" % (i + 1), OUT(t0), _wrap_master(fn)))
END_OUT = OUT(END)

SCENES = []
for i, (sid, t0, fn) in enumerate(_B):
    t1 = _B[i + 1][1] if i + 1 < len(_B) else END_OUT
    f0, f1 = int(round(t0 * C.FPS)), int(round(t1 * C.FPS))
    SCENES.append({"id": sid, "t0": f0 / C.FPS, "t1": f1 / C.FPS, "f0": f0, "f1": f1, "fn": fn})
BY_ID = {s["id"]: s for s in SCENES}


# ── для sborka.py: всё в ВРЕМЕНИ РОЛИКА (мастер минус вырезы)
EVENTS_OUT = [(OUT(t), snd, db) for (t, snd, db) in EVENTS if not any(a <= t < b for a, b in CUTS)]
VOICE_PIECES = []          # (старт в ролике, старт в мастере, длительность)
_m = 0.0
for _a, _b in CUTS:
    VOICE_PIECES.append((OUT(_m), _m, _a - _m))
    _m = _b
VOICE_PIECES.append((OUT(_m), _m, END - _m))
VOICE_DUCKS_OUT = []
CLIP_AUDIO = []


def ca(m0, m1, nm, ss, db=-30.0, avail=None):
    """родной звук вставки под голосом (его слово 29.11.2026, дефолт −30 дБ ≈ 40% от прежних −22);
    мастер-время m0..m1 → время ролика; avail — сколько секунд звука есть в файле от ss"""
    if m1 <= m0 or any(a <= m0 < b for a, b in CUTS):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


# зал на бою роботов — единственная вставка с «живым» звуком места. Не кладём: earthquake_lax.mp4 (английская
# речь диктора Firstpost — чужая речь под голосом мешает), robot_dog_fire.mp4 (китайский закадровый текст),
# gingko_trees.mov и museum_robbery_suspect.mov (на слух не проверены — соцсетевая музыка/тишина, в облаке
# слушать нечем; добавить после его отсмотра, если попросит)
ca(T_RB_RING, T_RB_VIDEO_END, "robot_dog_race.mov", 0.0, avail=5.8)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
