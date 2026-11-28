#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 28-11: 11 сюжетов на единой шкале речи Ольги.

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст),
кадры тайлятся по номерам без зазоров.

Исходники (engine/archiv), кропы — по промеру Haiku (ffprobe + cropdetect, 28.11.2026):
zipline.mp4 (640×352, чисто) — Китай, зиплайн над «небесной воронкой»; ar_wall.mp4 (480×726,
чисто, вертикальный) — рельеф Великой стены из штукатурки; flying_sword.mov (384×848, поля
сверху/снизу ~40%, CapCut-хвост с ~106 с — не брать) — летающий меч; robot2.mov (384×848, поля
~37%, англ. субтитры в кадре) — робот-осязание; robots_charging.mov (384×848, поля сверху 23%,
TikTok-интерфейс справа ~15% — срезан по x) — роботы на зарядке в Дубае; drug_dealer.mov (384×848,
поля ~38%, чужие логотипы по бокам — срезаны) — футболка «Наркодилер на пенсии»; xmas_tree1.mov
(384×848, поля ~37%) — ёлка-ловушка в Шотландии; lottery.mov (384×848, поля ~40%, чужие логотипы
по бокам — срезаны) — лотерея Бельгии; wedding.mp4 (720×1280, чисто, вертикальный) — свадьба в
Индии; fata_morgana.mov (384×848, поля ~37%) — корабль-мираж у Аджмана. Сюжет 11 (загадочная
фигура, Бразилия) — готового кадра в папке нет, элемент рисуется кодом (как passport_icon у 27-11).
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "Китай: зиплайн проложили прямо над карстовой «небесной воронкой»",
    "Рельеф Великой китайской стены вылепили штукатуркой на обычной стене",
    "Китай: изобретатель заставил меч летать силой мысли",
    "Китай: робота оснастили полутора тысячами датчиков осязания",
    "США: женщину в футболке «Наркодилер на пенсии» задержали с наркотиками",
    "Шотландия: рождественскую ёлку-ловушку для крабов назвали «деревом смерти»",
    "ОАЭ: роботы вышли на утреннюю зарядку с людьми на пляже Дубая",
    "Бельгия: лотерея по ошибке объявила победителями 357 тысяч человек",
    "Индия: депутат сыграл свадьбу дочери на 400 тысяч гостей",
    "ОАЭ: у побережья Аджмана заметили «летающий» корабль-мираж",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

# ВЫРЕЗ (его слово 28.11.2026: сюжет 11 без исходника «не делаем»): мастер-отрезки, которых в ролике нет.
# Границы — на мёртвых паузах стыков дублей: после «…научного обоснования наяву» и перед «Ну что, друзья мои».
CUTS = [(671.05, 741.05)]
CUT_END = CUTS[-1][1]


def OUT(m):
    """мастер-время → время ролика (минус вырезы)"""
    o = m
    for a, b in CUTS:
        if m >= b:
            o -= (b - a)
        elif m > a:
            o -= (m - a)
    return o


def MASTER(o):
    """время ролика → мастер-время"""
    m = o
    for a, b in CUTS:
        if m >= a:
            m += (b - a)
    return m

# Переходы между дублями, вшитые в запись ведущей (сдвиг кадра, размытие, белая «полароидная» рамка
# из приложения, по 0,7–2 с перед каждым новым сюжетом) — найдены сканом разницы кадров 28.11.2026.
# В этих окнах studio.olga() держит первый чистый кадр после окна: монтажная склейка на паузе речи.
S.OLGA_HOLD = [(60.03, 61.2), (128.43, 130.0), (175.73, 177.1), (238.23, 239.6), (289.86, 291.1),
               (357.33, 359.2), (410.56, 412.6), (485.33, 487.33), (614.03, 616.1), (670.66, 672.7),
               (740.16, 742.3)]


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


# ────────────────────────────────────────────────────────────── якоря
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками и опечатками),
# а не выверенный текст из olga_text.txt — cue() матчит по сырым словам olga.json.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "Подписывайтесь скорее", 3)

# ── сюжет 1: зиплайн над «небесной воронкой» (Китай, Гуйчжоу)
S1 = q("s1", "любителям острых ощущений", 6)
T_PROVINCE = q("province", "провинции Гончоу", 15)
T_SKYHOLE = q("skyhole", "небесной воронкой", 24)
T_SCARY = q("scary", "просто страшно", 40)
T_HEART = q("heart", "сердце в пятки", 46)
T_WRITE = q("write", "напишите мне", 52)

# ── сюжет 2: рельеф Великой стены из штукатурки (место не названо)
S2 = q("s2", "полюбоваться горным пейзажем", 58)
T_WALLHOUSE = q("wallhouse", "создали прямо в доме", 64)
T_GASSTATION = q("gasstation", "бензоколонки", 78)
T_VOLUME = q("volume", "объемное изображение", 90)
T_GOLDHANDS = q("goldhands", "Золотые руки", 118)

# ── сюжет 3: летающий меч силой мысли (Китай)
S3 = q("s3", "другого китайского умельца", 126)
T_DEMO = q("demo", "продемонстрировал необычно летающие", 148)
T_BIOSIGNAL = q("bio", "биологические сигналы", 157)
T_NOMAGIC = q("nomagic", "просто электроника", 162)

# ── сюжет 4: робот-осязание (Китай)
S4 = q("s4", "Робота научили чувствовать прикосновение", 182)
T_SENSORS = q("sensors", "оснастили полутора", 194)
T_HANDSHAKE = q("handshake", "Пожимает руки посетителя", 204)
T_WHOFIRST = q("whofirst", "кто первым будет обижаться", 226)

# ── сюжет 5: футболка «Наркодилер на пенсии» (Ситрус-Каунти, Флорида, США)
S5 = q("s5", "задержали женщину за наркотики", 241)
T_FLORIDA = q("florida", "Флорида 54-летняя", 252)
T_FOUND = q("found", "обнаружили наркотики", 270)
T_INTERESTING = q("interesting", "Интересно, а какую надпись", 280)
T_COURT2 = q("court2", "для похода в суд", 286)

# ── сюжет 6: ёлка-ловушка «дерево смерти» (Шотландия)
S6 = q("s6", "елка, хотя не совсем", 294)
T_10YEARS = q("y10", "10 лет существует", 305)
T_GARLANDS = q("garlands", "Украшают ее гирляндами", 315)
T_NOCRAB = q("nocrab", "ни одного живого краба", 342)

# ── сюжет 7: роботы на зарядке (пляж Дубая, ОАЭ)
S7 = q("s7", "солнечный пляж Дубая", 355)
T_GYM = q("gym", "утренняя гевнастика", 369)
T_FITNESS = q("fitness", "массовая фитнес-тренировка", 378)
T_PROGRESS = q("progress", "Вот до чего дошел прогресс", 390)
T_DAILY = q("daily", "Причем и людям", 398)
T_PHYS = q("phys", "правда одним физическая", 405)
T_ELECTRIC = q("electric", "другим электрическая", 408)

# ── сюжет 8: лотерея по ошибке (Бельгия)
S8 = q("s8", "жителям Бельгии", 408)
T_MISTAKE = q("mistake", "почти 357 тысяч человек победителями", 416)
T_46M = q("46m", "целых 46 миллионов евро", 435)
T_DIVIDE = q("divide", "если 46 миллионов разделить", 462)

# ── сюжет 9: свадьба на 400 тысяч гостей (Индия)
S9 = q("s9", "накормить несколько сотен тысяч", 483)
T_WED400 = q("wed400", "Депутат устроил дочери свадьбу", 492)
T_COOKS = q("cooks", "около 500 поваров", 510)
T_GROOM = q("groom", "Один только жених прибыл", 522)
T_TRAFFIC = q("traffic", "8-километровые пробки", 529)
T_PYLONS = q("pylons", "столбы электропередач", 534)
T_FUN = q("fun", "Для развлечения публики", 540)
T_RACE = q("race", "скачки с участием", 543)
T_PRIZE = q("prize", "полагался новенький внедорожник", 547)
T_SCALE = q("scale", "посмотрите на масштаб", 550) - 0.5
T_POOR = q("poor", "самых беднейших штатов", 556)
T_SURPRISE = q("surprise", "особенно удивляет", 560) - 0.7
T_SPAN = q("span", "невероятный размах свадебного", 562)
T_COST = q("cost", "сколько же обошлась", 571)
T_DETAIL = q("detail", "одна любопытная деталь", 578)
T_CASES = q("cases", "по 28 уголовным делам", 584)
T_COURT = q("court", "Верховный суд Индии", 594)

# ── сюжет 10: корабль-мираж (Аджман, ОАЭ)
S10 = q("s10", "Но напоследок я приготовила", 612)
T_SHIP = q("ship", "заметили летающий корабль", 621)
T_REFRACTION = q("refr", "преломлении света", 643)
T_VSEDELO = q("vsedelo", "дело в преломлении", 640) - 0.1
T_ILLUSION = q("illusion", "Возникает оптическая иллюзия", 650)
T_SAILORS = q("sailors", "каково было морякам", 662)
T_EFFECTS = q("effects", "спецэффекты природа", 654)

# ── сюжет 11: загадочная фигура на камере (Понта-Гроса, Бразилия) — без своего кадра
S11 = q("s11", "запечатлела нечто загадочное", 677)
T_CITY = q("city", "Понтагроса", 690)
T_FLASH = q("flash", "сравнивают ее с флэшем", 699)
T_ALIEN = q("alien", "внеземного происхождения", 707)
T_INSECT = q("insect", "какой-то насекомо", 718)
T_GUESS = q("guess", "на кофейный гуще", 728)

T_TOMORROW = q("tomorrow", "На завтра у меня уже готовы", 740)
T_LIKE = q("like", "Ставьте лайк", 748)
T_BYE = q("bye", "до скорого", 757)
END = C.master_dur()

# Стыки дублей в записи (мёртвая пауза 0,7–1,7 с + переход приложения) перед сюжетами 2, 3, 7, 8, 9, 10:
# отбивка стартует прямо на стыке и закрывает его шторкой, титул держится до её первых слов (его слово
# 28.11.2026 про «затык» на стыках). Для сюжетов 4, 5, 6 стык далеко от начала — там удержание кадра с наездом.
JOIN = {2: 60.03, 3: 128.43, 7: 357.33, 8: 410.56, 9: 485.33, 10: 614.03}
_ST = [
    (S1, "Зиплайн проложили прямо над пропастью", "Гуйчжоу, Китай"),
    (S2, "Великую стену вылепили на обычной стене", "штукатурка, вручную"),
    (S3, "Меч, который летает силой мысли", "Китай"),
    (S4, "Робота научили чувствовать прикосновение", "Китай"),
    (S5, "Футболка «Наркодилер на пенсии»", "Ситрус-Каунти, Флорида"),
    (S6, "Рождественскую ёлку назвали «деревом смерти»", "Шотландия"),
    (S7, "Роботы вышли на зарядку с людьми", "Дубай, ОАЭ"),
    (S8, "Лотерея по ошибке объявила 357 тысяч победителей", "Бельгия"),
    (S9, "Свадьба дочери депутата на 400 тысяч гостей", "Индия"),
    (S10, "Корабль-мираж у побережья", "Аджман, ОАЭ"),
]
STORIES = []
for _n, (_s, _title, _place) in enumerate(_ST, 1):
    _t0 = JOIN.get(_n, _s)
    STORIES.append((_t0, _title, _place, 2.4 + (_s - _t0)))
    ev(_t0, "whoosh", -14)

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# все 384×848-исходники — та же техника, что у 27-11: вертикальный телефонный кадр,
# из середины вырезается горизонтальная полоса ~20-26% высоты.
CROP_SWORD = (0, 0.398, 1, 0.578)          # flying_sword.mov; низ срезан — там китайские субтитры (28.11, Fable); хвост CapCut с ~106 с — не брать
CROP_ROBOT2 = (0, 0.372, 1, 0.585)         # robot2.mov; низ полосы урезан — там чужие англ. субтитры
CROP_CHARGE = (0, 0.233, 0.85, 0.66)       # robots_charging.mov; TikTok-интерфейс справа и англ. подпись «Kite Beach» снизу срезаны
CROP_DRUG = (0.1, 0.377, 0.76, 0.56)       # drug_dealer.mov (запись экрана, больше не используется)
CROP_DRUG_HD = (0, 0.08, 1, 0.88)          # drug_hd.mp4 (Inside Edition 1920×1080): штамп шерифа сверху справа и знак канала снизу слева срезаны
CROP_XMAS = (0, 0.375, 1, 0.625)           # xmas_tree1.mov
CROP_LOTTERY = (0.1, 0.45, 0.9, 0.599)    # lottery.mov; чужие логотипы по бокам срезаны
CROP_FATA = (0.15, 0.45, 0.85, 0.55)        # fata_morgana.mov (запись экрана, больше не используется)
CROP_FATA_HD = (0.25, 0.21, 0.75, 0.49)     # fata_hd.mp4 (1920×1080, Аджман): полоса горизонта с «висящей» лодкой, 960×302
CROP_WED = (0, 0.16, 1, 0.48)               # wedding.mp4; полоса между лого Al Jazeera и чайроном; окно 500 px показывает середину (28–72 % ширины), боковые подписи авторов не входят

OLGA_R = (1276, 100, 560, 315)
RP = S.RPANEL
CH = S.CHIPS


# ────────────────────────────────────────────────────────────── общие сборки кадра
def chrome(img, t, ticker=True, caps=True, cap_y=S.CAP_Y, t_ticker=None):
    return S.chrome(img, t, k_ticker=1.0 if ticker else 0.0, ticker_items=TICKER, caps=caps, cap_y=cap_y,
                    t_ticker=OUT(t) if t_ticker is None else t_ticker)   # бегущая строка — по времени ролика, без скачка на вырезе


def olga_frame(t, *layers, lt=None, lt_k=1.0):
    img = S.olga_full(t)
    img = S.over(img, *[l for l in layers if l is not None])
    if lt:
        img = S.over(img, S.lower_third(lt_k, *lt[:2], kicker=lt[2] if len(lt) > 2 else None))
    return chrome(img, t)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[n - 1]
    return S.over(img, S.story_open(t - t0, n, title, place, dur=dur))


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


def sbox(cw, ch, kmax=2.6, maxw=1000, maxh=562, x=84, y=100):
    """окно под мелкий исходник: полоса cw×ch растягивается не больше kmax (его слово 28.11: «отвратительное качество»)"""
    k = min(kmax, maxw / cw, maxh / ch)
    w, h = int(cw * k) // 2 * 2, int(ch * k) // 2 * 2
    return (x, y + (maxh - h) // 2, w, h)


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


def line(k, text, x, y, px=34, color=C.GREY, kind="head_l"):
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * smoother(k))
    C.tracked(d, x * C.SS, y * C.SS, text, C.font(kind, px * C.SS), color + (a,), 0.02)
    return C.done(im)


def mystery_icon(k, cx, cy, w=320, h=200):
    """свой рисованный элемент для сюжета без видео (сюжет 11): кадр камеры наблюдения с
    размытой светящейся полосой вместо «фигуры» — по образцу passport_icon у 27-11."""
    if k <= 0:
        return None
    im = C.layer()
    d = ImageDraw.Draw(im)
    a = int(255 * smoother(k))
    x0, y0 = (cx - w / 2) * C.SS, (cy - h / 2) * C.SS
    x1, y1 = (cx + w / 2) * C.SS, (cy + h / 2) * C.SS
    d.rounded_rectangle([x0, y0, x1, y1], radius=10 * C.SS, fill=(10, 14, 20, a), outline=C.GREY + (a,), width=2 * C.SS)
    # полоса-«смаз» по диагонали — условный образ движущегося объекта, не фото
    d.line([x0 + 30 * C.SS, y1 - 30 * C.SS, x1 - 30 * C.SS, y0 + 40 * C.SS], fill=(140, 220, 255, int(a * 0.8)), width=14 * C.SS)
    d.ellipse([x1 - 90 * C.SS, y0 + 20 * C.SS, x1 - 40 * C.SS, y0 + 70 * C.SS], fill=(200, 240, 255, a))
    d.ellipse([(cx - 48) * C.SS, (cy - h / 2 + 16) * C.SS, (cx - 36) * C.SS, (cy - h / 2 + 28) * C.SS], fill=(255, 70, 70, a))
    C.tracked(d, (cx - 24) * C.SS, (cy - h / 2 + 12) * C.SS, "REC", C.font("head_r", 20 * C.SS), (255, 70, 70, a), 0.18)
    return C.done(im)


# ────────────────────────────────────────────────────────────── 01 холодный старт
ev(0.3, "rise", -24)
ev(TITLE, "impact", -12)


def sc01(t):
    img = C.studio_bg(t, 1.0)
    k_title = seg(t, TITLE, TITLE + 1.2)
    k_out = smoother(seg(t, TITLE - 0.3, TITLE + 0.3))
    layers = []
    if k_out < 1:
        kk = seg(t, 0.2, 0.8)
        layers.append(S.alpha(S.kicker_line(kk, "Сегодня в выпуске", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Истории, в которые трудно поверить", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
        ww, wh, y = 540, 304, 330
        teasers = [(0.3, "zipline_hd.mp4", 2.0, None, "Гуйчжоу · зиплайн над пропастью"),
                   (0.8, "wedding.mp4", 0.0, CROP_WED, "Индия · свадьба на 400 тысяч гостей"),
                   (1.3, "xmas_tree1.mov", 34.0, CROP_XMAS, "Шотландия · ёлка-ловушка")]
        for i, (tw, nm, src, cr, lab) in enumerate(teasers):
            k = seg(t, tw, tw + 0.5) * (1 - k_out)
            if k <= 0:
                continue
            fr = V(nm, src, (ww, wh), cr).at(max(0.0, t - tw))
            layers.append(S.framed(fr, (84 + i * 576, y, ww, wh), k, r=12, label=lab, live=True, slide=(0, 50)))
        layers.append(S.olga_window(t, seg(t, 0.0, 0.5) * (1 - k_out), box=(1516, 720, 320, 180)))
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0:
        img = S.over(img, S.title_card(k_title))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    img = S.over(img, S.captions(t, y=S.CAP_Y + 40))
    return img


# ────────────────────────────────────────────────── сюжет 1: зиплайн над пропастью
def sc02(t):
    img = olga_frame(t, lt=("Зиплайн над пропастью", "«небесная воронка», Гуйчжоу", "Сюжет 1 · Китай"), lt_k=seg(t, S1, S1 + 0.6))
    return stinger(img, t, 1)


ev(T_PROVINCE, "swoosh", -16)
for _x in (T_SKYHOLE,):
    ev(_x, "click", -20)


def sc03(t):
    t0 = S1
    fr = V("zipline_hd.mp4", 0.0, (1000, 562), None, speed=0.65, src_end=18.9).at(t - t0)  # оригинал 1920×1080 (Duke Lin), 18,9 с / 0,65 = 29 с ≥ 28,4
    right = [S.panel(RP, entry(t, t0, 0.5), title="Гуйчжоу · Китай"),
             S.map_panel((1150, 505, 666, 270), t - t0, "China", 106.6, 26.6, 10.0, point=(106.63, 26.65), label="Гуйчжоу")]
    chips = S.chips_by_cues(CH, [("Что", "трос над карстовым провалом"), ("Называют", "«небесной воронкой»")], t, [T_PROVINCE, T_SKYHOLE])
    return wide(t, t0, fr, "Гуйчжоу · зиплайн над пропастью", right, chips)


ev(T_HEART, "tick", -20)


def sc04(t):
    rows = [("Страх", 0.9, "сердце в пятки"), ("Азарт", 0.7, "дух захватывает")]
    layers = [S.panel((1276, 120, 560, 300), entry(t, T_SCARY), title="Ваши эмоции?"),
              S.bars((1306, 200, 500, 230), rows, t - T_SCARY - 0.2, step=1.0, maxv=1.0)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 2: рельеф Великой стены
def sc05(t):
    img = olga_frame(t, lt=("Великую стену вылепили на стене", "штукатурка вручную, без ИИ", "Сюжет 2"), lt_k=seg(t, S2, S2 + 0.6))
    return stinger(img, t, 2)


ev(T_WALLHOUSE, "swoosh", -16); ev(T_VOLUME, "click", -20)


def sc06(t):
    t0 = T_WALLHOUSE
    fr = V("ar_wall.mp4", 0.0, (500, 642), None, speed=0.58, src_end=37.0).at(t - t0)  # 37 с / 0.58 = 64 с ≥ сцена 62 с
    box = (740, 80, 500, 642)
    left = [S.panel((84, 100, 580, 560), entry(t, t0, 0.5), title="Мастерство без ИИ"),
            S.fact_rows((104, 160, 540, 300), [("Материал", "обычная декоративная штукатурка"), ("Вручную", "горы, лестницы, кладка")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Техника", "рельеф + подсветка"), ("Эффект", "окно с видом на горы")], t, [T_VOLUME, T_GOLDHANDS])
    return vbox(t, t0, fr, "Объёмный рельеф на стене комнаты", box, left, [], chips)


# ────────────────────────────────────────────────── сюжет 3: летающий меч
def sc07(t):
    img = olga_frame(t, lt=("Меч, летающий силой мысли", "биологические сигналы и электроника", "Сюжет 3 · Китай"), lt_k=seg(t, S3, S3 + 0.6))
    return stinger(img, t, 3)


ev(T_DEMO, "swoosh", -16); ev(T_BIOSIGNAL, "glitch", -22)


def sc08(t):
    t0 = T_DEMO
    box = sbox(384, 848 * (CROP_SWORD[3] - CROP_SWORD[1]))          # 998×396, растяжка ×2,6 вместо ×3,7
    fr = V("flying_sword.mov", 0.0, box[2:], CROP_SWORD, speed=0.8, src_end=45.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Китай"),
             S.fact_rows((1150, 515, 666, 220), [("Секрет", "преобразование сигналов тела в команду"), ("Никакой магии", "просто электроника")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Управление", "силой мысли/движением")], t, [T_BIOSIGNAL])
    return vbox(t, t0, fr, "Изобретатель · летающий меч", box, [], right, chips)


# ────────────────────────────────────────────────── сюжет 4: робот-осязание
def sc09(t):
    img = olga_frame(t, lt=("Робот научился чувствовать", "полторы тысячи датчиков", "Сюжет 4 · Китай"), lt_k=seg(t, S4, S4 + 0.6))
    return stinger(img, t, 4)


ev(T_SENSORS, "swoosh", -16)
for _x in (T_HANDSHAKE,):
    ev(_x, "click", -20)


def sc10(t):
    t0 = T_SENSORS
    box = sbox(384, 848 * (CROP_ROBOT2[3] - CROP_ROBOT2[1]))         # 998×469 вместо ×3,1
    fr = V("robot2.mov", 0.0, box[2:], CROP_ROBOT2, speed=0.8, src_end=50.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Человекоподобный робот"),
             S.fact_rows((1150, 515, 666, 220), [("Датчиков осязания", "около 1500"), ("Умеет", "пожать руку, дать пять, кулак")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Приветствует", "кулаком")], t, [T_HANDSHAKE])
    return vbox(t, t0, fr, "Китай · робот с чувством осязания", box, [], right, chips)


def sc11(t):
    layers = [S.panel((1276, 120, 560, 230), entry(t, T_WHOFIRST), title="Вопрос на будущее"),
              line(seg(t, T_WHOFIRST + 0.3, T_WHOFIRST + 0.9), "кто первым обидится на рукопожатие?", 1306, 230, 26, C.WHITE)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 5: футболка наркодилера
def sc12(t):
    img = olga_frame(t, lt=("«Наркодилер на пенсии»", "надпись на футболке подвела", "Сюжет 5 · США"), lt_k=seg(t, S5, S5 + 0.6))
    return stinger(img, t, 5)


ev(T_FLORIDA, "swoosh", -16); ev(T_FOUND, "thud", -14)


def sc13(t):
    t0 = T_FLORIDA
    # женщина в футболке (0–8 с) → надпись крупно и фоторобот (52–61 с) → мигалки (68–73,5 с); всё 1080p
    if t - t0 < 11.4:
        fr = V("drug_hd.mp4", 0.0, (1000, 562), CROP_DRUG_HD, speed=0.7, src_end=8.0).at(t - t0)
    elif t - t0 < 24.3:
        fr = V("drug_hd.mp4", 52.0, (1000, 562), CROP_DRUG_HD, speed=0.7, src_end=61.0).at(t - t0 - 11.4)
    else:
        fr = V("drug_hd.mp4", 68.0, (1000, 562), CROP_DRUG_HD, speed=0.6, src_end=73.5).at(t - t0 - 24.3)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Ситрус-Каунти · Флорида"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -82.5, 28.9, 20.0, point=(-82.47, 28.87), label="Ситрус-Каунти")]
    chips = S.chips_by_cues(CH, [("Кто", "женщина, 54 года"), ("Надпись", "«Наркодилер на пенсии»"), ("Найдено", "наркотики")], t, [t0, T_FLORIDA, T_FOUND])
    return wide(t, t0, fr, "Флорида · неудачный выбор футболки", right, chips)


ev(T_INTERESTING, "click", -20)


def sc13b(t):
    rows = [("На пенсию", "вышла только на словах"), ("Вопрос дня", "какая футболка — для суда?")]
    layers = [S.panel((1276, 120, 560, 280), entry(t, T_INTERESTING), title="Гардероб для прогулки"),
              rows_by_cues((1306, 200, 500, 200), rows, t, [T_INTERESTING + 0.3, T_COURT2], px=22, label_px=16)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 6: ёлка «дерево смерти»
def sc14(t):
    img = olga_frame(t, lt=("Ёлку назвали «деревом смерти»", "ловушки для краба и омара", "Сюжет 6 · Шотландия"), lt_k=seg(t, S6, S6 + 0.6))
    return stinger(img, t, 6)


ev(T_10YEARS, "swoosh", -16); ev(T_GARLANDS, "click", -20)


def sc15(t):
    t0 = T_10YEARS
    fr = V("xmas_tree1.mov", 0.0, (1000, 562), CROP_XMAS, speed=0.85, src_end=55.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Рыбацкая деревня · Шотландия"),
             S.fact_rows((1150, 515, 666, 220), [("Традиция", "10 лет подряд"), ("Украшения", "ловушки для краба и омара")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Протест", "защитники против"), ("Факт", "ни одного живого краба")], t, [T_GARLANDS, T_NOCRAB])
    return wide(t, t0, fr, "Шотландия · необычная ёлка", right, chips)


# ────────────────────────────────────────────────── сюжет 7: роботы на зарядке
def sc16(t):
    img = olga_frame(t, lt=("Роботы вышли на зарядку", "фитнес-тренировка на пляже", "Сюжет 7 · Дубай"), lt_k=seg(t, S7, S7 + 0.6))
    return stinger(img, t, 7)


ev(T_GYM, "swoosh", -16); ev(T_FITNESS, "click", -20)


def sc17(t):
    t0 = T_GYM
    box = (84, 124, 462, 514)                                        # портретная полоса 326×362 → ×1,42 вместо ×3,1
    fr = V("robots_charging.mov", 0.0, box[2:], CROP_CHARGE, speed=0.52, src_end=13.8).at(t - t0)  # 13.8 / 0.52 = 26.5 с ≥ до T_PROGRESS (25.8 с)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Пляж · Дубай, ОАЭ"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United Arab Emirates", 55.27, 25.2, 6.0, point=(55.27, 25.2), label="Дубай")]
    chips = S.chips_by_cues(CH, [("Кто", "люди и человекоподобные роботы"), ("Что", "массовая зарядка")], t, [t0, T_FITNESS])
    return vbox(t, t0, fr, "Дубай · зарядка с роботами", box, [], right, chips)


ev(T_PROGRESS, "click", -20)


def sc17b(t):
    rows = [("Зарядка нужна всем", "и людям, и роботам"), ("Одним", "физическая"), ("Другим", "электрическая")]
    layers = [S.panel((1276, 120, 560, 340), entry(t, T_PROGRESS), title="Вот до чего дошёл прогресс"),
              rows_by_cues((1306, 200, 500, 260), rows, t, [T_DAILY, T_PHYS, T_ELECTRIC], px=22, label_px=16)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 8: лотерея Бельгии
def sc18(t):
    img = olga_frame(t, lt=("Лотерея обманула 357 тысяч", "техническая ошибка в рассылке", "Сюжет 8 · Бельгия"), lt_k=seg(t, S8, S8 + 0.6))
    return stinger(img, t, 8)


ev(T_MISTAKE, "swoosh", -16); ev(T_46M, "ding", -16)


def sc19(t):
    t0 = T_MISTAKE
    box = sbox(384 * (CROP_LOTTERY[2] - CROP_LOTTERY[0]), 848 * (CROP_LOTTERY[3] - CROP_LOTTERY[1]))   # 798×328 вместо ×4,4
    fr = V("lottery.mov", 0.0, box[2:], CROP_LOTTERY, speed=0.9, src_end=65.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Бельгия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Belgium", 4.47, 50.5, 4.0, point=(4.35, 50.85), label="Брюссель")]
    chips = S.chips_by_cues(CH, [("Ошибочно объявлены", "357 000 победителей"), ("Приз", "46 млн евро"), ("На деле", "никому не достался")], t, [t0, T_46M, T_46M + 2.0])
    return vbox(t, t0, fr, "Бельгия · ошибка лотереи", box, [], right, chips)


def sc20(t):
    layers = [S.panel((1276, 120, 560, 280), entry(t, T_DIVIDE), title="Если поделить поровну"),
              S.fact_rows((1306, 200, 500, 200), [("46 млн € ÷ 357 000", "≈ 130 € на человека")], t - T_DIVIDE, start=0.4, step=0.9, px=28)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 9: свадьба на 400 тысяч гостей
def sc21(t):
    img = olga_frame(t, lt=("Свадьба на 400 тысяч гостей", "дочь депутата, один из беднейших штатов", "Сюжет 9 · Индия"), lt_k=seg(t, S9, S9 + 0.6))
    return stinger(img, t, 9)


ev(T_WED400, "swoosh", -16)
for _x in (T_COOKS, T_GROOM, T_TRAFFIC):
    ev(_x, "click", -20)


def sc22(t):
    t0 = T_WED400
    box = (84, 80, 500, 642)                                        # к левому краю (его слово 28.11: «всё в куче, слева пусто»)
    # это эфирный материал Al Jazeera — лого сверху слева и подпись-чайрон снизу держатся
    # всю дорожку, не только в хвосте; берём узкую чистую полосу между ними
    # отрезки клипа по словам: толпа с высоты → жених машет из машины → пробки с высоты → люди на опорах ЛЭП
    if t < T_GROOM:
        fr = V("wedding.mp4", 0.0, (500, 642), CROP_WED, speed=0.5, src_end=15.2).at(t - t0)
    elif t < T_TRAFFIC:
        fr = V("wedding.mp4", 31.0, (500, 642), CROP_WED, speed=0.8, src_end=39.5).at(t - T_GROOM)
    elif t < T_PYLONS:
        fr = V("wedding.mp4", 16.0, (500, 642), CROP_WED, speed=1.0, src_end=24.5).at(t - T_TRAFFIC)
    else:
        fr = V("wedding.mp4", 25.0, (500, 642), CROP_WED, speed=0.6, src_end=30.5).at(t - T_PYLONS)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Индия"),
             S.fact_rows((1150, 515, 666, 300), [("Гостей", "около 400 000"), ("Поваров", "около 500"), ("Вертолётных площадок", "5"), ("Машин жениха", "более 150")], t - t0, start=0.3, step=0.8, px=24)]
    chips = S.chips_by_cues(CH, [("Пробки", "8 км"), ("Цветы", "доставлены из Китая")], t, [T_TRAFFIC, T_TRAFFIC + 2.0])
    return vbox(t, t0, fr, "Свадьба дочери депутата", box, [], right, chips)


ev(T_FUN, "click", -20); ev(T_SCALE, "swoosh", -16); ev(T_SURPRISE, "click", -20)


def sc22b(t):
    rows = [("Скачки", "200 всадников"), ("Приз победителю", "новенький внедорожник")]
    layers = [S.panel((1276, 120, 560, 280), entry(t, T_FUN), title="Развлечения для гостей"),
              rows_by_cues((1306, 200, 500, 200), rows, t, [T_RACE, T_PRIZE], px=22, label_px=16)]
    return olga_frame(t, *layers)


def sc22c(t):
    t0 = T_SCALE
    fr = V("wedding.mp4", 2.0, (500, 642), CROP_WED, speed=0.6, src_end=8.5).at(t - t0)  # 6.5 / 0.6 = 10.8 с ≥ до T_SURPRISE (10.2 с)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Индия"),
             S.fact_rows((1150, 515, 666, 220), [("Гостей", "около 400 000"), ("Штат", "один из беднейших в стране")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("Масштаб", "сотни тысяч гостей"), ("На фоне", "бедности местного населения")], t, [t0 + 0.5, T_POOR])
    return vbox(t, t0, fr, "Масштаб мероприятия", (84, 80, 500, 642), [], right, chips)


def sc22d(t):
    rows = [("Размах", "свадьба избранника на фоне бедности"), ("Вопрос", "во сколько обошлась и из каких средств"), ("Ещё деталь", "об отце невесты")]
    layers = [S.panel((1276, 120, 560, 340), entry(t, T_SURPRISE), title="Что особенно удивляет"),
              rows_by_cues((1306, 200, 500, 260), rows, t, [T_SPAN, T_COST, T_DETAIL], px=22, label_px=16)]
    return olga_frame(t, *layers)


ev(T_CASES, "thud", -14)


def sc23(t):
    rows = [("Отец невесты", "28 уголовных дел"), ("В том числе", "убийство, похищение, вымогательство"), ("Верховный суд", "отсрочка до 1 декабря")]
    layers = [S.panel((1276, 120, 560, 340), entry(t, T_CASES), title="Другая сторона истории"),
              rows_by_cues((1306, 200, 500, 260), rows, t, [T_CASES + 0.3, T_CASES + 0.6, T_COURT], px=22, label_px=16)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 10: корабль-мираж
def sc24(t):
    img = olga_frame(t, lt=("Корабль-мираж у побережья", "оптическая иллюзия, не мистика", "Сюжет 10 · ОАЭ"), lt_k=seg(t, S10, S10 + 0.6))
    return stinger(img, t, 10)


ev(T_SHIP, "swoosh", -16); ev(T_REFRACTION, "glitch", -22)


def sc25(t):
    t0 = T_SHIP
    box = (84, 223, 1000, 314)                                       # 960×302 → ×1,04
    fr = V("fata_hd.mp4", 5.0, box[2:], CROP_FATA_HD, speed=1.0, src_end=42.0).at(t - t0)  # 37 с ≥ 20,4
    right = [S.panel(RP, entry(t, t0, 0.5), title="Аджман · ОАЭ"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United Arab Emirates", 55.44, 25.41, 6.0, point=(55.44, 25.41), label="Аджман")]
    chips = S.chips_by_cues(CH, [("Причина", "преломление света в разных слоях воздуха"), ("Явление", "фата-моргана")], t, [T_REFRACTION, T_EFFECTS])
    return vbox(t, t0, fr, "Аджман · судно «парит» над водой", box, [], right, chips)


ev(T_VSEDELO, "click", -20)


def sc25b(t):
    rows = [("Причина", "преломление света в слоях воздуха"), ("Иллюзия", "судно будто парит над водой"),
            ("Спецэффекты", "природа создаёт без компьютера"), ("Моряки прошлого", "видели то же без объяснения")]
    layers = [S.panel((1276, 120, 560, 400), entry(t, T_VSEDELO), title="Фата-моргана — как это работает"),
              rows_by_cues((1306, 200, 500, 320), rows, t, [T_VSEDELO + 0.3, T_ILLUSION, T_EFFECTS, T_SAILORS], px=22, label_px=16)]
    return olga_frame(t, *layers)


# ────────────────────────────────────────────────── сюжет 11: загадочная фигура (без кадра)
def sc26(t):
    img = olga_frame(t, lt=("Загадочная фигура на камере", "насекомое или нечто большее?", "Сюжет 11 · Бразилия"), lt_k=seg(t, S11, S11 + 0.6))
    return stinger(img, t, 11)


ev(T_CITY, "swoosh", -16); ev(T_FLASH, "glitch", -22); ev(T_ALIEN, "boing", -18)


def sc27(t):
    t0 = T_CITY
    icon = mystery_icon(entry(t, t0, 0.5), 84 + 450, 90 + 270, 860, 500)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Понта-Гроса · Бразилия"),
             S.fact_rows((1150, 515, 666, 220), [("Снято", "уличной камерой наблюдения"), ("Скорость", "невероятная")], t - t0, start=0.4, step=0.9, px=26)]
    chips = S.chips_by_cues(CH, [("В сети сравнили с", "Флэшем"), ("Версия", "насекомое у объектива")], t, [T_FLASH, T_FLASH + 2.0])
    img = S.over(C.studio_bg(t, 0.6), icon, S.olga_window(t, entry(t, t0), box=OLGA_R), *[r for r in right if r is not None], chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def sc28(t):
    k_off = 1 - smoother(seg(t, T_GUESS + 1.0, T_GUESS + 1.6))
    if k_off <= 0:
        return olga_frame(t)
    layers = [S.panel((1276, 120, 560, 230), entry(t, T_ALIEN), title="Версии из сети"),
              line(seg(t, T_ALIEN + 0.3, T_ALIEN + 0.9), "от насекомого до инопланетянина", 1306, 230, 28, C.WHITE)]
    return olga_frame(t, *[S.alpha(l, k_off) for l in layers if l is not None])


# ────────────────────────────────────────────────────────────── финал
ev(T_LIKE, "ding", -16); ev(T_BYE + 0.3, "whoosh", -14)


def sc29(t):
    # превью появляются начиная с T_TOMORROW и гаснут перед T_LIKE (не наоборот — была перепутана
    # привязка: k_out гасил их ровно в момент, когда recs говорит им появляться)
    k_out = 1 - smoother(seg(t, T_LIKE - 0.4, T_LIKE))
    layers = []
    if k_out > 0:
        wins = [("zipline_hd.mp4", 2.0, None, "Гуйчжоу"), ("wedding.mp4", 5.0, CROP_WED, "Индия"), ("fata_hd.mp4", 10.0, CROP_FATA_HD, "Аджман")]
        recs = [T_TOMORROW, T_TOMORROW + 0.5, T_TOMORROW + 1.0]
        for i, (nm, src, cr, lab) in enumerate(wins):
            k = seg(t, recs[i], recs[i] + 0.5) * k_out
            if k <= 0:
                continue
            box = (1436, 100 + i * 241, 400, 225)
            fr = V(nm, src, (400, 225), cr).at(t - recs[i])
            layers.append(S.framed(fr, box, k, r=10, label=lab, live=True, slide=(60, 0)))
    items = [("Комментарий", C.BLUE), ("Подписка", C.RED)]
    kk = seg(t, T_LIKE, T_LIKE + 0.5) * 0.6
    if kk > 0:
        layers.append(S.pills(kk, items, cy=H - S.TICKER_H - 250, step=0.6))
    img = olga_frame(t, *layers)
    img = S.flash(img, seg(t, CUT_END, CUT_END + 0.14), 0.55)      # засвет на склейке выреза
    k_end = seg(t, T_BYE + 0.4, END - 0.1)
    if k_end > 0:
        fin = S.over(C.studio_bg(t, 0.8), S.title_card(1.0, small="До встречи завтра"))
        img = Image.blend(img.convert("RGB"), fin.convert("RGB"), smoother(k_end)).convert("RGBA")
    return img


# ────────────────────────────────────────────────────────────── список сцен
_B0 = [
    (0.0, sc01),
    (S1, sc02), (T_PROVINCE, sc03), (T_HEART, sc04),
    (JOIN[2], sc05), (T_WALLHOUSE, sc06),
    (JOIN[3], sc07), (T_DEMO, sc08),
    (S4, sc09), (T_SENSORS, sc10), (T_WHOFIRST, sc11),
    (S5, sc12), (T_FLORIDA, sc13), (T_INTERESTING, sc13b),
    (S6, sc14), (T_10YEARS, sc15),
    (JOIN[7], sc16), (T_GYM, sc17), (T_PROGRESS, sc17b),
    (JOIN[8], sc18), (T_MISTAKE, sc19), (T_DIVIDE, sc20),
    (JOIN[9], sc21), (T_WED400, sc22), (T_FUN, sc22b), (T_SCALE, sc22c), (T_SURPRISE, sc22d), (T_CASES, sc23),
    (JOIN[10], sc24), (T_SHIP, sc25), (T_VSEDELO, sc25b),
    (CUT_END, sc29),              # сюжет 11 (sc26–sc28) вырезан его словом 28.11.2026
]


def _wrap_master(fn):
    return lambda o, fn=fn: fn(MASTER(o))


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


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
