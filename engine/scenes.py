#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 27-11: 7 сюжетов на единой шкале речи Ольги.

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст),
кадры тайлятся по номерам без зазоров.

Исходники (engine/archiv): robot_pianist.mov (Прато, робот-пианист Теотронико, 384×848,
картинка 308×208 со смещением вправо), taj_mahal.mov + taj_monkeys.mp4 (Тадж-Махал, Агра),
alaska_turkey.mov (Аляска, вид из самолёта, 384×848 картинка 384×280), plane_door.mov
(инцидент в полёте, 384×848 картинка 384×210), china_exam.mp4 (Китай, свой полный кадр,
но внизу чужой заголовок — срезан кропом), mansion.jpg + mansion_security.jpg (Великобритания,
резиденция принца Уильяма). robot_dog.mov в архиве есть, но ни к одному её сюжету не относится
(промо робо-собаки «PUFF») — в раскадровке НЕ используется.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "Италия: робот-пианист Теотронико сыграл против человека",
    "Великобритания: в резиденции принца Уильяма произошла кража",
    "Китай: списывание на экзаменах побороли стеклянным потолком",
    "Индия: Тадж-Махал заняли сотни диких обезьян",
    "Аляска: индеек ко Дню благодарения доставляют по воздуху",
    "Великобритания: турист улетел в Испанию по чужому паспорту",
    "США: пассажир пытался открыть дверь самолёта в полёте",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками и опечатками),
# а не выверенный текст из olga_text.txt — cue() матчит по сырым словам olga.json.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


W_PASSPORT = q("w_pass", "пересекают границу")
W_TURKEY = q("w_turk", "праздничный ужин")
TITLE = q("title", "подписывайтесь на канал", 5)

S1 = q("s1", "как тут можно", 8)
T_ENG = q("eng", "Итальянский инженер", 15)
T_PLAYS = q("plays", "произведение Шапэна", 20)
T_TALK = q("talk", "разговаривать благодаря", 25)
T_RIVAL = q("rival", "постоянным соперником", 30)
T_LISTEN = q("listen", "давайте послушаем", 35)
T_PIANIST = q("pianist", "известный итальянский", 33)
T_SELFCONF = q("selfconf", "собственном превосходстве", 42)
T_HUMAN = q("human", "человеческих чувств", 55)
T_SOUL = q("soul", "тронуть душу", 65)
# ПАУЗА РЕЧИ (его слово 27.11.2026): после «на что способны эти чудо техники» ведущая замирает,
# клип робота доигрывает со своим звуком, речь продолжается после. Вся шкала после — сдвиг на PAUSE_LEN.
M_PAUSE = C.cue_end("чудо техники", 38) + 0.32          # 43,10 — стоп-кадр: взгляд в камеру
# robot_pianist.mov: на 11–23 с живой звук — итальянская речь (интервью), не рояль; отрезок 29–46 с
# (робот играет, светящиеся пальцы) немой. Поэтому картинка — 29–40,6 с, звук рояля — свой, кодом
# (zvuk/piano_nocturne.wav, ноктюрн-мотив), тихо.
PAUSE_SRC = (29.0, 40.6)
PAUSE_LEN = PAUSE_SRC[1] - PAUSE_SRC[0]
PAUSES = [(M_PAUSE, PAUSE_LEN)]
# приглушить голос (кашель и т.п.) — мастер-время, шкала не сдвигается
VOICE_DUCKS = [(205.56, 206.62)]                         # кашель на стыке сюжетов 3→4 (его слово 27.11.2026)


def OUT(m):
    """мастер-время → время ролика (после каждой паузы + её длина)"""
    return m + sum(L for (ma, L) in PAUSES if m >= ma)


def MASTER(o):
    """время ролика → мастер-время (внутри паузы — её начало)"""
    for (ma, L) in PAUSES:
        if o < ma:
            return o
        if o < ma + L:
            return ma
        o -= L
    return o

S2 = q("s2", "принесемся в Великобританию", 74)
T_RES = q("res", "резиденции принца", 88)
T_STOLEN = q("stolen", "6 запанок", 95)
T_ARREST = q("arrest", "горячим следам", 102)
T_ALBANIA = q("albania", "гражданами Албании", 110)
T_SECURITY = q("security", "охрана королевской", 130)

S3 = q("s3", "в Китае к вопросу", 140)
T_VIDEO = q("video", "распространяется видеоролик", 149)
T_GLASS = q("glass", "стеклянный потолок", 159)
T_SCHOOL = q("school", "Помню, в нам в школе", 171)
T_STRESS = q("stress", "стресс, правда", 183)
T_CONTROL = q("control", "контролируют твоё", 187)

S4 = q("s4", "в Индии, похоже", 203)
T_OWNERS = q("owners", "новые хозяева", 209)
T_500 = q("m500", "500 обезьян", 216)
T_FREELY = q("freely", "совершенно свободно", 222)
T_ATTACK = q("attack", "напали на посетителей", 239)
T_HOSP = q("hosp", "пришлось госпитализировать", 243)
T_EVICT = q("evict", "должен выселять", 258)

S5 = q("s5", "немного позитива", 262)
T_FRIENDS = q("friends", "двое друзей придумали", 276)
T_LOAD = q("load", "загружают в самолет", 283)
T_DROP = q("drop", "сбрасывают прямо с воздуха", 294)
T_42 = q("n42", "42 индейки", 302)

S_AVIA = q("avia", "об авиации следующие", 316)

S6 = q("s6", "британец Бен Мур", 329)
T_WRONGDOC = q("wrongdoc", "прихватил документы", 336)
T_PASSED = q("passed", "благополучно прошел", 341)
T_RYAN = q("ryan", "авиакомпании Ренер", 345)
T_FOUNDOUT = q("foundout", "фотография в паспорте", 349)
T_SENTBACK = q("sentback", "отправили обратно", 355)
T_SEC2 = q("sec2", "Бутылочка воды", 373)
T_NOTSMUTIL = q("notsmutil", "вообще никого не смутил", 378)

S7 = q("s7", "заговорили об авиаперелетах", 384)
T_FLIGHT = q("flight", "Сан-Франциско в Чикаго", 395)
T_JESUS = q("jesus", "увидеть Иисуса", 398)
T_DOOR = q("door", "открыть дверь самолета", 406)
T_LANDING = q("landing", "вынужденную посадку", 415)
T_SAFE = q("safe", "никто не пострадал", 422)

T_SUM = q("sum", "подбросила нам сегодня", 435)
T_LIKE = q("like", "Поставьте лайк", 443)
T_SEEYOU = q("seeyou", "увидимся снова", 447)
T_BYE = q("bye", "До скорого", 449)
END = C.master_dur()

STORIES = [
    (S1, "Робот-пианист сыграл против человека", "Прато, Италия"),
    (S2, "Кража в загородной резиденции принца Уильяма", "Норфолк, Англия"),
    (S3, "Слежка через стеклянный потолок против списывания", "Китай"),
    (S4, "Новые хозяева Тадж-Махала — сотни обезьян", "Агра, Индия"),
    (S5, "Индейка ко Дню благодарения — доставка по воздуху", "Аляска, США"),
    (S6, "Турист улетел в Испанию по чужому паспорту", "Манчестер — Аликанте"),
    (S7, "Пассажир пытался открыть дверь самолёта в полёте", "США"),
]

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# robot_pianist.mov: 384×848, картинка y 0.37–0.63. Чистые отрезки: 7–22 с (вверху слева мелкий
# водяной знак агентства — срезан верхним кропом) и 29–46 с (вверху слева «Prato, ITALY», справа
# логотип «NO COMMENT» — срезаны верхним и правым кропом). 0–6 и 23–28 с — титры, не брать.
CROP_PIANIST_A = (0, 0.392, 1, 0.623)
CROP_PIANIST_B = (0, 0.415, 0.77, 0.623)
CROP_TAJ = (0, 0.214, 1, 0.786)           # taj_mahal.mov: 384×830, поля верх/низ
CROP_MONKEYS = None                        # taj_monkeys.mp4: 848×408, полей нет
CROP_ALASKA = (0, 0.335, 1, 0.665)        # alaska_turkey.mov: 384×848, поля верх/низ (0–15 с широкая картинка)
CROP_ALASKA_V = (0.21, 0.335, 0.78, 0.665)  # alaska_turkey.mov 36–42 с: вертикальная вставка на размытой заливке
CROP_PLANE_V = (0.32, 0.377, 0.665, 0.588)  # plane_door.mov: вертикальная картинка; синяя английская плашка снизу срезана
CROP_CHINA = (0, 0.18, 1, 0.77)           # china_exam.mp4: срезаны логотип сверху и чужой заголовок снизу

OLGA_R = (1276, 100, 560, 315)
RP = S.RPANEL
CH = S.CHIPS


# ────────────────────────────────────────────────────────────── общие сборки кадра
def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                    t_ticker=OUT(t) if t_ticker is None else t_ticker)


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


def stinger(img, t, n):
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
        _VC[key] = C.Vid(name, src, size=size, crop=crop, speed=speed, src_end=src_end, cx=cx, cy=cy, sharpen=0.15)
    return _VC[key]


def wide(t, t0, fr, label, right=(), chips=None, box=S.LSTAGE, olga_box=OLGA_R):
    img = S.lstage(fr, box, entry(t, t0), label=label)
    img = S.over(img, S.olga_window(t, entry(t, t0), box=olga_box), *[r for r in right if r is not None])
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


def passport_icon(k, cx, cy, w=240, h=320):
    """свой рисованный элемент для сюжета без видео — обложка паспорта (code, не фото)."""
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * smoother(k))
    x0, y0 = (cx - w / 2) * C.SS, (cy - h / 2) * C.SS
    x1, y1 = (cx + w / 2) * C.SS, (cy + h / 2) * C.SS
    d.rounded_rectangle([x0, y0, x1, y1], radius=10 * C.SS, fill=(16, 28, 54, a), outline=C.BLUE + (a,), width=3 * C.SS)
    d.rounded_rectangle([x0 + 20 * C.SS, y0 + 26 * C.SS, x1 - 20 * C.SS, y0 + 150 * C.SS], radius=6 * C.SS, outline=C.GREY + (a,), width=2 * C.SS)
    C.tracked(d, cx * C.SS, (cy - 60) * C.SS, "PASSPORT", C.font("head", 26 * C.SS), C.WHITE + (a,), 0.18, "ms")
    C.tracked(d, cx * C.SS, (cy + 110) * C.SS, "ЧУЖОЙ", C.font("head", 30 * C.SS), C.RED + (a,), 0.1, "ms")
    return C.done(im)


# ────────────────────────────────────────────────────────────── 01 холодный старт
ev(0.3, "rise", -24)
ev(W_PASSPORT, "swoosh"); ev(W_TURKEY, "swoosh"); ev(TITLE, "impact", -12)


def passport_tile(size):
    """плитка-тизер для сюжета без видео: тёмный фон студии + обложка паспорта в размер окна"""
    ww, wh = size
    base = C.studio_bg(0.0, 0.6).convert("RGBA").crop((460, 377, 460 + ww, 377 + wh))
    icon = passport_icon(1.0, ww / 2, wh / 2, 190, 250).crop((0, 0, ww, wh))
    return Image.alpha_composite(base, icon)


def sc01(t):
    img = C.studio_bg(t, 1.0)
    ww, wh, y = 580, 326, 330
    xs = [350, 990]
    teasers = [
        (W_TURKEY, lambda tt: V("alaska_turkey.mov", 1.0, (ww, wh), CROP_ALASKA).at(tt), "Аляска · индейка с неба", True),
        (W_PASSPORT, lambda tt: passport_tile((ww, wh)), "Британия · чужой паспорт", False),
    ]
    k_title = seg(t, TITLE, TITLE + 1.2)
    k_out = smoother(seg(t, TITLE - 0.3, TITLE + 0.3))
    layers = []
    if k_out < 1:
        kk = seg(t, 0.2, 0.8)
        layers.append(S.alpha(S.kicker_line(kk, "Сегодня в выпуске", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Истории, в которые трудно поверить", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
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
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────────────────── сюжет 1: робот-пианист
def sc02(t):
    img = olga_frame(t, lt=("Робот сыграл против человека", "состязание пианистов", "Сюжет 1 · Италия"), lt_k=seg(t, S1, S1 + 0.6))
    return stinger(img, t, 1)


ev(T_ENG, "swoosh", -16)
for _x in (T_PLAYS, T_TALK):
    ev(_x, "click", -20)


def sc03(t):
    t0 = T_ENG
    fr = V("robot_pianist.mov", 7.0, (1000, 562), CROP_PIANIST_A, src_end=22.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Прато · Италия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Italy", 11.0, 43.8, 10.0, point=(11.1, 43.88), label="Прато")]
    chips = S.chips_by_cues(CH, [("Инженер", "Маттео Суцци"), ("Робот", "Теотронико"), ("Играет", "Шопена, Моцарта, Бетховена"), ("Умеет", "разговаривать (ИИ)")], t, [t0, T_PLAYS, T_PLAYS, T_TALK])
    return wide(t, t0, fr, "Прато · робот-пианист Теотронико", right, chips)


ev(T_RIVAL, "swoosh", -16)


def duel_panel(t, t0):
    return [S.panel((1276, 120, 560, 300), entry(t, t0), title="Дуэль за роялем"),
            rows_by_cues((1306, 190, 500, 200), [("Робот", "Теотронико, 53 пальца"), ("Человек", "Роберто Просседа, пианист")], t, [t0 + 0.3, T_PIANIST], px=24, label_px=16)]


def sc04(t):
    """ведущая объявляет дуэль; панель живёт и после паузы (до цитат)"""
    return olga_frame(t, *duel_panel(t, T_RIVAL))


def sc04p(o):
    """ПАУЗА РЕЧИ: o — время от начала паузы. Ведущая — стоп-кадр M_PAUSE, клип робота идёт со звуком,
    субтитров нет, бегущая строка идёт по времени ролика."""
    fr = V("robot_pianist.mov", PAUSE_SRC[0], (1120, 630), CROP_PIANIST_B, src_end=PAUSE_SRC[1]).at(o)
    k = seg(o, 0, 0.35)
    img = S.lstage(fr, S.LSTAGE_BIG, k, label="Прато · Теотронико играет")
    img = S.over(img, S.olga_window(M_PAUSE, k, box=OLGA_R), *duel_panel(M_PAUSE, T_RIVAL))
    img = chrome(img, M_PAUSE, caps=False, t_ticker=M_PAUSE + o)
    return S.flash(img, seg(o, 0, 0.14), 0.55)


def sc05(t):
    k_off = 1 - smoother(seg(t, T_SOUL + 2.0, T_SOUL + 2.6))
    k1 = seg(t, T_SELFCONF, T_SELFCONF + 1.4) * (1 - smoother(seg(t, T_HUMAN - 0.4, T_HUMAN)))
    k2 = seg(t, T_HUMAN, T_HUMAN + 1.4)
    box = (1236, 110, 600, 360)
    layers = []
    if k1 > 0:
        layers.append(S.alpha(S.quote_card(box, "Теотронико", "робот-пианист", "Убеждён в собственном превосходстве — играет безошибочно.", k1, glyph=False, title="Самомнение"), k1))
    if k2 > 0 and k_off > 0:
        layers.append(S.alpha(S.quote_card(box, "Роберто Просседа", "пианист, соперник", "Никакая техническая безупречность не заменит человеческих чувств.", k2, glyph=False, title="Ответ человека"), k_off))
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 2: кража в резиденции
def sc06(t):
    img = olga_frame(t, lt=("Кража в загородном доме", "принц Уильям и Кейт Миддлтон", "Сюжет 2 · Англия"), lt_k=seg(t, S2, S2 + 0.6))
    return stinger(img, t, 2)


ev(T_RES, "swoosh", -16)
for _x in (T_STOLEN, T_ARREST, T_ALBANIA):
    ev(_x, "click", -20)


def sc07(t):
    t0 = T_RES
    if t < T_ARREST:
        pic = C.kb(C.foto("mansion.jpg"), t - t0, 0.14, 0.42, 0.3, (1000, 562), T_ARREST - t0)
    else:
        pic = C.kb(C.foto("mansion_security.jpg"), t - T_ARREST, 0.16, 0.5, 0.4, (1000, 562), T_SECURITY - T_ARREST)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Норфолк · Англия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United Kingdom", 0.5, 52.8, 8.0, point=(0.55, 52.8), label="Норфолк")]
    chips = S.chips_by_cues(CH, [("Украдено", "6 запонок и наручные часы"), ("Задержаны", "двое, 32 и 34 года"), ("Гражданство", "Албания, нелегально")], t, [T_STOLEN, T_ARREST, T_ALBANIA])
    return wide(t, t0, pic, "Норфолк · резиденция принца Уильяма", right, chips, olga_box=OLGA_R)


ev(T_SECURITY, "ding", -18)


def sc08(t):
    t0 = T_SECURITY
    pic = C.kb(C.foto("mansion.jpg"), t - t0, 0.12, 0.5, 0.35, (900, 700), 4.0)
    box = (84, 90, 900, 700)
    img = S.lstage(pic, box, entry(t, t0), label="Загородная резиденция · Норфолк")
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel((1130, 445, 706, 260), entry(t, t0, 0.5), title="Главный вопрос"),
                 line(seg(t, t0 + 0.3, t0 + 0.9), "как вообще организована охрана", 1160, 540, 32, C.WHITE))
    img = chrome(img, t)
    return flash_in(img, t, t0)


# ────────────────────────────────────────────────────────────── сюжет 3: Китай, экзамен
def sc09(t):
    img = olga_frame(t, lt=("Слежка через стеклянный потолок", "борьба со списыванием", "Сюжет 3 · Китай"), lt_k=seg(t, S3, S3 + 0.6))
    return stinger(img, t, 3)


ev(T_VIDEO, "swoosh", -16); ev(T_GLASS, "ding", -16)


def sc10(t):
    t0 = T_VIDEO
    fr = V("china_exam.mp4", 0.0, (1000, 562), CROP_CHINA, speed=0.65, src_end=12.4).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Китай"),
             S.fact_rows((1150, 515, 666, 220), [("Что", "преподаватели наблюдают сверху"), ("Через что", "стеклянный потолок")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Повод", "борьба со списыванием"), ("Как", "слежка с верхнего этажа")], t, [t0, T_GLASS])
    return wide(t, t0, fr, "Китай · экзамен под присмотром", right, chips)


def sc10b(t):
    return olga_frame(t)


ev(T_STRESS, "tick", -20)


def sc11(t):
    rows = [("Экзамен сам по себе", 0.6, "стресс"), ("+ слежка сверху", 1.0, "ещё сильнее")]
    layers = [S.panel((1276, 120, 560, 330), entry(t, T_STRESS), title="Давление на экзамене"),
              S.bars((1306, 200, 500, 230), rows, t - T_STRESS - 0.2, step=1.0, maxv=1.0)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────────────────── сюжет 4: Тадж-Махал
def sc12(t):
    img = olga_frame(t, lt=("Новые хозяева Тадж-Махала", "сотни диких обезьян", "Сюжет 4 · Индия"), lt_k=seg(t, S4, S4 + 0.6))
    return stinger(img, t, 4)


ev(T_OWNERS, "swoosh", -16)
for _x in (T_500, T_FREELY):
    ev(_x, "click", -20)


def sc13(t):
    t0 = T_OWNERS
    if t - t0 < 18.0:
        fr = V("taj_mahal.mov", 2.0, (1000, 562), CROP_TAJ, speed=0.55, src_end=11.9).at(t - t0)
    else:
        fr = V("taj_monkeys.mp4", 22.5, (1000, 562), CROP_MONKEYS, src_end=30.4).at(t - t0 - 18.0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Агра · Индия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "India", 78.0, 27.2, 10.0, point=(78.04, 27.17), label="Агра"),
             S.big_number(500, "обезьян", seg(t, T_500, T_500 + 1.0) * (1 - smoother(seg(t, t0 + 17.4, t0 + 18.0))), 584, 420, px=140, label="на территории")]
    chips = S.chips_by_cues(CH, [("Кто", "около 500 макак"), ("Ведут себя", "совершенно свободно")], t, [T_500, T_FREELY])
    return wide(t, t0, fr, "Агра · Тадж-Махал", right, chips)


ev(T_ATTACK, "thud", -14); ev(T_HOSP, "ding", -16)


def sc14(t):
    t0 = T_ATTACK
    fr = V("taj_monkeys.mp4", 1.0, (1000, 562), CROP_MONKEYS).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Нападения на туристов"),
             S.fact_rows((1150, 515, 666, 200), [("Пострадали", "с укусами"), ("Помощь", "госпитализированы")], t - t0, start=0.3, step=0.9, px=26)]
    return wide(t, t0, fr, "Тадж-Махал · обезьяны на свободе", right, None)


def sc15(t):
    return olga_frame(t)


# ────────────────────────────────────────────────────────────── сюжет 5: Аляска, индейки
def sc16(t):
    img = olga_frame(t, lt=("Индейка ко Дню благодарения", "доставка по воздуху", "Сюжет 5 · Аляска"), lt_k=seg(t, S5, S5 + 0.6))
    return stinger(img, t, 5)


ev(T_FRIENDS, "swoosh", -16)
for _x in (T_LOAD, T_DROP):
    ev(_x, "click", -20)


def vbox(t, t0, fr, label, box, left=(), right=(), chips=None, olga_box=OLGA_R):
    """вертикальная/портретная вставка в окне box на размытой заливке, Ольга справа сверху"""
    k = entry(t, t0)
    img = S.over(S.blur_fill(fr), S.framed(fr, box, k, r=10, label=label, live=True, slide=(0, 40)))
    img = S.over(img, *[l for l in left if l is not None], S.olga_window(t, k, box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def sc17(t):
    t0 = T_FRIENDS
    # 0–8 с (полёт, экипаж) и 12–15 с (посадка у домов); 8–11 с — тёмные мешки крупно, пропущены
    if t - t0 < 13.3:
        fr = V("alaska_turkey.mov", 0.0, (1000, 562), CROP_ALASKA, speed=0.6, src_end=8.0).at(t - t0)
    else:
        fr = V("alaska_turkey.mov", 12.0, (1000, 562), CROP_ALASKA, speed=0.45, src_end=14.6).at(t - t0 - 13.3)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Аляска · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -150.0, 64.0, 55.0, point=(-149.5, 64.2), label="Аляска")]
    chips = S.chips_by_cues(CH, [("Кто", "двое друзей"), ("Что", "замороженные индейки"), ("Как", "сбрасывают с воздуха")], t, [t0, T_LOAD, T_DROP])
    return wide(t, t0, fr, "Аляска · доставка по воздуху", right, chips)


ev(T_DROP + 0.2, "whoosh", -16)


def sc17b(t):
    t0 = T_DROP
    box = (710, 80, 500, 642)
    # 33,0–36,35 с — самолёт рулит по льду и сбрасывает мешок; 36,4–37,2 с — стойка крыла крупно (пропуск);
    # 37,25–41,4 с — самолёт уходит, человек на льду подбирает; с 41,5 с — широкий кадр другого формата
    if t - t0 < 4.19:
        fr = V("alaska_turkey.mov", 33.0, (500, 642), CROP_ALASKA_V, speed=0.8, src_end=36.35).at(t - t0)
    else:
        fr = V("alaska_turkey.mov", 37.25, (500, 642), CROP_ALASKA_V, speed=0.8, src_end=41.4).at(t - t0 - 4.19)
    left = [S.panel((84, 100, 580, 560), entry(t, t0, 0.5), title="Аляска · США"),
            S.map_panel((104, 160, 540, 470), t - t0, "United States of America", -150.0, 64.0, 55.0, point=(-149.5, 64.2), label="Аляска")]
    right = [S.panel(RP, entry(t, t0, 0.5), title="Сброс с воздуха"),
             S.fact_rows((1150, 515, 666, 220), [("Куда", "прямо во двор получателя"), ("Что", "замороженная индейка")], t - t0, start=0.4, step=0.9, px=26)]
    return vbox(t, t0, fr, "Аляска · угощение падает с неба", box, left, right)


ev(T_42, "rise", -18)


def sc18(t):
    layers = [S.panel((1276, 120, 560, 300), seg(t, T_42 - 0.6, T_42 - 0.1), title="За сезон"),
              S.big_number(42, "индейки", seg(t, T_42, T_42 + 1.2), 1556, 350, px=150, label="доставлено по воздуху")]
    return olga_frame(t, *layers)


# ──────────────────────────────────────────── связка: «об авиации следующие две истории»
def sc19(t):
    return olga_frame(t)


# ────────────────────────────────────────────────────────────── сюжет 6: чужой паспорт
def sc20(t):
    img = olga_frame(t, lt=("Улетел в Испанию по чужому паспорту", "документы жены не заметили", "Сюжет 6 · Великобритания"), lt_k=seg(t, S6, S6 + 0.6))
    return stinger(img, t, 6)


ev(T_WRONGDOC, "swoosh", -16)
for _x in (T_PASSED, T_RYAN, T_FOUNDOUT, T_SENTBACK):
    ev(_x, "click", -20)


def sc21(t):
    t0 = T_WRONGDOC
    x, y, w, h = S.LSTAGE
    fr = C.studio_bg(t, 0.55).convert("RGB").crop((460, 259, 460 + w, 259 + h))
    img = S.lstage(fr, S.LSTAGE, entry(t, t0), label="Манчестер — Аликанте", live=False)
    img = S.over(img,
                 S.map_panel((x + 30, y + 40, 600, 480), t - t0, "Spain", -3.0, 45.9, 30.0, point=(-0.48, 38.35), label="Аликанте"),
                 S.route_plane((x + 30, y + 40, 600, 480), t - t0, -3.0, 45.9, 30.0, (-2.24, 53.48), (-0.48, 38.35), t0=1.5, dur=16.0),
                 passport_icon(seg(t, t0 + 0.3, t0 + 1.0), x + 820, y + 270, 220, 290),
                 S.olga_window(t, entry(t, t0), box=OLGA_R),
                 S.panel(RP, entry(t, t0, 0.5), title="Как это было"),
                 rows_by_cues((1150, 500, 666, 280), [("Документы", "паспорт супруги"), ("Рейс", "Ryanair, Манчестер — Аликанте"), ("Итог", "отправлен обратно в Британию")], t, [t0, T_RYAN, T_SENTBACK], px=24, label_px=16),
                 S.chips_by_cues(CH, [("Проверка", "пройдена без вопросов"), ("Обнаружили", "фото в паспорте — женщина")], t, [T_PASSED, T_FOUNDOUT]))
    img = chrome(img, t)
    return flash_in(img, t, t0)


ev(T_SEC2, "tick", -20); ev(T_NOTSMUTIL, "boing", -18)


def sc22(t):
    rows = [("Бутылочка воды", 1.0, "проверили"), ("Рамка металлоискателя", 1.0, "прошёл"), ("Пол владельца паспорта", 0.1, "не смутил")]
    layers = [S.panel((1276, 120, 560, 360), entry(t, T_SEC2), title="Контроль в аэропорту"),
              S.bars((1306, 200, 500, 260), rows, t - T_SEC2 - 0.2, step=1.0, maxv=1.0)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 7: дверь самолёта в полёте
def sc23(t):
    img = olga_frame(t, lt=("Пытался открыть дверь в полёте", "рейс Сан-Франциско — Чикаго", "Сюжет 7 · США"), lt_k=seg(t, S7, S7 + 0.6))
    return stinger(img, t, 7)


ev(T_FLIGHT, "swoosh", -16); ev(T_JESUS, "glitch", -16); ev(T_DOOR, "thud", -14)


def sc24(t):
    t0 = T_FLIGHT
    box = (740, 80, 440, 586)
    fr = V("plane_door.mov", 0.5, (440, 586), CROP_PLANE_V, speed=0.7, src_end=10.9).at(t - t0)
    left = [S.panel((84, 100, 600, 560), entry(t, t0, 0.5), title="Сан-Франциско — Чикаго"),
            S.map_panel((104, 160, 560, 470), t - t0, "United States of America", -105.0, 38.0, 32.0, point=(-112.07, 33.45), label="Финикс")]
    right = [S.panel(RP, entry(t, t0, 0.5), title="На борту"),
             S.fact_rows((1150, 515, 666, 220), [("Пассажир", "заявил, что хочет увидеть Иисуса"), ("Снято", "попутчиками в салоне")], t - t0, start=0.4, step=0.9, px=26)]
    return vbox(t, t0, fr, "В полёте · снято пассажирами", box, left, right)


def sc25(t):
    t0 = T_DOOR
    k_off = 1 - smoother(seg(t, T_SAFE + 5.0, T_SAFE + 5.6))
    if k_off <= 0:
        return olga_frame(t)
    layers = [S.panel((1276, 120, 560, 330), entry(t, t0), title="Что произошло"),
              rows_by_cues((1306, 190, 500, 260), [("Попытка", "открыть дверь в полёте"), ("Посадка", "вынужденная, в Финиксе"), ("Пострадавшие", "никто")], t, [t0 + 0.3, T_LANDING, T_SAFE], px=24, label_px=16)]
    return olga_frame(t, *[S.alpha(l, k_off) for l in layers if l is not None])


# ────────────────────────────────────────────────────────────── финал
ev(T_LIKE, "ding", -16); ev(T_SEEYOU, "ding", -16); ev(T_BYE + 0.3, "whoosh", -14)


def sc26(t):
    k_out = 1 - smoother(seg(t, T_LIKE - 0.4, T_LIKE))
    layers = []
    if k_out > 0:
        wins = [("robot_pianist.mov", 12.0, CROP_PIANIST_A, "Прато"), ("taj_monkeys.mp4", 1.0, CROP_MONKEYS, "Агра"), ("alaska_turkey.mov", 0.5, CROP_ALASKA, "Аляска")]
        recs = [T_SUM, T_SUM + 0.5, T_SUM + 1.0]
        for i, (nm, src, cr, lab) in enumerate(wins):
            k = seg(t, recs[i], recs[i] + 0.5) * k_out
            if k <= 0:
                continue
            box = (1436, 100 + i * 241, 400, 225)
            fr = V(nm, src, (400, 225), cr).at(t - recs[i])
            layers.append(S.framed(fr, box, k, r=10, label=lab, live=True, slide=(60, 0)))
    items = [("Комментарий", C.BLUE), ("Подписка", C.RED)]
    ks = [seg(t, T_LIKE, T_LIKE + 0.5), seg(t, T_SEEYOU, T_SEEYOU + 0.5)]
    kk = sum(ks) * 0.6
    if kk > 0:
        layers.append(S.pills(kk, items, cy=H - S.TICKER_H - 250, step=0.6))
    img = olga_frame(t, *layers)
    k_end = seg(t, T_BYE + 0.4, END - 0.1)
    if k_end > 0:
        fin = S.over(C.studio_bg(t, 0.8), S.title_card(1.0, small="До встречи завтра"))
        img = Image.blend(img.convert("RGB"), fin.convert("RGB"), smoother(k_end)).convert("RGBA")
    return img


# ────────────────────────────────────────────────────────────── список сцен
_B0 = [
    (0.0, sc01), (S1, sc02), (T_ENG, sc03), (T_RIVAL, sc04), ("pause", M_PAUSE, sc04p), (M_PAUSE, sc04), (T_SELFCONF, sc05),
    (S2, sc06), (T_RES, sc07), (T_SECURITY, sc08),
    (S3, sc09), (T_VIDEO, sc10), (T_SCHOOL, sc10b), (T_STRESS, sc11),
    (S4, sc12), (T_OWNERS, sc13), (T_ATTACK, sc14), (T_EVICT, sc15),
    (S5, sc16), (T_FRIENDS, sc17), (T_DROP, sc17b), (T_42, sc18),
    (S_AVIA, sc19),
    (S6, sc20), (T_WRONGDOC, sc21), (T_NOTSMUTIL, sc22),
    (S7, sc23), (T_FLIGHT, sc24), (T_DOOR, sc25),
    (T_SUM, sc26),
]
END_OUT = OUT(END)


def _wrap_master(fn):
    return lambda o, fn=fn: fn(MASTER(o))


def _wrap_pause(fn, o0):
    return lambda o, fn=fn, o0=o0: fn(o - o0)


_B = []
for i, e in enumerate(_B0):
    if e[0] == "pause":
        _, m_at, fn = e
        o0 = OUT(m_at) - dict(PAUSES)[m_at]        # пауза начинается там, где мастер-время m_at кончается
        _B.append(("%02d" % (i + 1), o0, _wrap_pause(fn, o0)))
    else:
        t0, fn = e
        _B.append(("%02d" % (i + 1), OUT(t0), _wrap_master(fn)))

SCENES = []
for i, (sid, t0, fn) in enumerate(_B):
    t1 = _B[i + 1][1] if i + 1 < len(_B) else END_OUT
    f0, f1 = int(round(t0 * C.FPS)), int(round(t1 * C.FPS))
    SCENES.append({"id": sid, "t0": f0 / C.FPS, "t1": f1 / C.FPS, "f0": f0, "f1": f1, "fn": fn})
BY_ID = {s["id"]: s for s in SCENES}


# ── для sborka.py: всё в ВРЕМЕНИ РОЛИКА
EVENTS_OUT = [(OUT(t), snd, db) for (t, snd, db) in EVENTS]
VOICE_PIECES = []          # (старт в ролике, старт в мастере, длительность)
_m = 0.0
for (ma, L) in PAUSES:
    VOICE_PIECES.append((OUT(_m), _m, ma - _m))
    _m = ma
VOICE_PIECES.append((OUT(_m), _m, END - _m))
VOICE_DUCKS_OUT = [(OUT(a), OUT(b)) for (a, b) in VOICE_DUCKS]
# (старт в ролике, файл, src_start, длительность, дБ) — собственный звук вставки
CLIP_AUDIO = [(OUT(M_PAUSE) - PAUSE_LEN, "zvuk/piano_nocturne.wav", 0.0, PAUSE_LEN, -14.0)]


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "паузы:", PAUSES, "событий звука:", len(EVENTS))
