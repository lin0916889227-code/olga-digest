#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 29-11: 7 сюжетов на единой шкале речи Ольги
(сюжет про индюков в Техасе вырезан — оригинала в сети не нашли, его правило 28.11.2026).

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст),
кадры тайлятся по номерам без зазоров.

Исходники (engine/archiv), проверено глазами по кадрам 29.11.2026:
diving.mov (384×848, крупный план сундука на цепях под водой, чисто) — кукла-вуду, Анталия;
sheriff_car.mov (384×848, хвост CapCut с ~23,5 с — не брать) — реальная съёмка ограбления
бутика, Хиллсборо, Флорида; school_kids.mov (384×848, НЕ школьники — промер Haiku ошибся,
это полиция Малайзии с служебными собаками — сюжет 6, см. МИНЫ); penguins.mp4 (640×352,
чисто) — пингвины на льдине, Антарктида; glasses_hd.mp4 (1920×1080, портретная полоса по
центру) — реальная запись CTV News/South Simcoe Police, умные очки сняли лицо вора, Онтарио,
Канада. avia_delta.mp4 (авиарейсы Delta) и cctv_china.mov (китайский чайрон — ДРУГОЕ дело,
11 лет, не смертная казнь) ни к одному сюжету не подошли — не берём. Для сюжета 3 (Китай)
реальное дело найдено веб-поиском (Лань Тяньли, экс-глава Гуанси-Чжуанского автономного
района, смертная казнь с отсрочкой, 587 млн юаней) — видео по нему в сети нет (только чужой
инфографический ролик на стоке), сюжет собран карточкой-досье по фактам.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

TICKER = [
    "Турция: у побережья Анталии дайверы нашли сундук на цепях с куклой-вуду внутри",
    "Флорида: грабители протаранили бутик на угнанном грузовике, унесли сумки на $330 тыс",
    "Китай: экс-главу Гуанси приговорили к смертной казни за взятки на $87,5 млн",
    "Антарктида: стая пингвинов перевернула льдину, на которой собралась отдыхать",
    "Канада: вор подменил умные очки в магазине — они сняли его собственное лицо",
    "Малайзия: полицейские вышли на утреннюю зарядку со служебными собаками",
    "Евросоюз: новые автомобили смогут автоматически блокировать себя за неисправность",
]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

# ВЫРЕЗ (по правилу 28.11.2026 — сюжет без исходника не делаем): два индюка против полиции
# Техаса — реального видео в сети не нашли (докопка 29.11, 30+ запросов, разные штаты/каналы
# перебраны и отбракованы). Границы — ровно на мёртвой паузе стыка дублей (seg[72]→seg[73])
# и на стыке следующего сюжета без зазора (seg[86]→seg[87], см. golos/olga.json).
CUTS = [(315.60, 372.22)]   # 29.11 отсмотр: было 315.16 — хвост «фотографии?» влетал в «Продолжим» без паузы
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

# ── сюжет 1: сундук на цепях с куклой-вуду (Анталия, Турция)
S1 = q("s1", "На морском дне", 5)
T_ANTALYA = q("antalya", "побережья Анталии", S1)
T_BOX = q("box", "Коробку обмотанную цепями", T_ANTALYA)
T_SURPRISE = q("surprise", "обратите внимание", T_BOX)
T_VOODOO = q("voodoo", "оказалось кукла", T_SURPRISE)
T_SULFUR = q("sulfur", "запах серы", T_VOODOO)
T_HEADACHE = q("headache", "Голова в совпадении", T_SULFUR)
T_RETURN = q("return", "после такого открытия", T_HEADACHE)
T_WRITE1 = q("write1", "Напишите мне в комментах", T_HEADACHE)

# ── сюжет 2: ограбление бутика (Хиллсборо, Флорида)
S2 = q("s2", "в Америке другие", T_WRITE1)
T_FLORIDA = q("florida", "Гребители протаранили", S2)
T_FL_STATE = q("fl_state", "американском штате Флорида", T_FLORIDA)
T_FL_COST = q("fl_cost", "Стоимость похищного", T_FL_STATE)
T_FL_SEARCH = q("fl_search", "пятерых подозреваемых", T_FL_COST)

# ── сюжет 3: смертный приговор за взятки (Лань Тяньли, Гуанси, Китай) — без видео, карточка
S3 = q("s3", "в Китае речь", T_FL_SEARCH)
T_CH_SENT = q("ch_sent", "Чиновника приговорили", S3)
T_CH_NAME = q("ch_name", "автономного района Лянь", T_CH_SENT)
T_CH_DEFER = q("ch_defer", "смертный приговор вынесен", T_CH_NAME)
T_CH_SUM = q("ch_sum", "получил взяток на", T_CH_NAME)
T_CH_LIFE = q("ch_life", "впоследствии наказание", T_CH_DEFER)
T_CH_BACK = q("ch_back", "Большую часть полученных", T_CH_LIFE)
T_CH_CONFISC = q("ch_confisc", "конфисковать все личное", T_CH_DEFER)
T_CH_UDO = q("ch_udo", "право на досрочное", T_CH_CONFISC)

# ── сюжет 4: пингвины перевернули льдину (Антарктида)
S4 = q("s4", "теперь отличемся", T_CH_CONFISC)
T_ANTARCTIC = q("antarctic", "В Антарктиде засняли", S4)
T_PENG_MANY = q("peng_many", "желающих оказалось слишком", T_ANTARCTIC)
T_PENG_BREAK = q("peng_break", "Льдина не выдержала", T_ANTARCTIC)      # повтор с замедлением (O29)
T_PENGUIN_FALL = q("penguin_fall", "перевернулась и отправила", T_ANTARCTIC)
T_PENG_REST = q("peng_rest", "никто не остался", T_PENGUIN_FALL)

# ── сюжет 5: вор снял себя на украденные умные очки (Онтарио, Канада)
S5 = q("s5", "в Канаде любитель", T_PENGUIN_FALL)
T_GLASSES = q("glasses", "Вор сам снял", S5)
T_GL_STORE = q("gl_store", "канадских магазинов", T_GLASSES)
T_GL_FACE = q("gl_face", "запечатлила его собственное", T_GL_STORE)
T_GL_PHOTO = q("gl_photo", "понравится", T_GL_FACE)   # ориентировка полиции (фото из папки дня) — закрывает хвост клипа без замирания
# (вырез индюков — CUTS выше; CUT_END = 372.22 = начало сюжета 6, см. ниже)

# ── сюжет 6: полиция на зарядке со служебными собаками (Куала-Лумпур, Малайзия)
S6 = CUT_END
T_MALAYSIA = q("malaysia", "на зарядку со своими", S6)
T_KUALA = q("kuala", "полицейские вышли на утреннюю", T_MALAYSIA)  # «Куала-Лумпуре» — дефисное слово, whisper режет на токены, в якорь не брать
T_WEIGHT = q("weight", "весит около 30", T_KUALA)

# ── сюжет 7: новые правила ЕС для автомобилей — без видео, карточка
S7 = q("s7", "напоследок новость", T_WEIGHT)
T_EU = q("eu", "Евросоюз автомобили", S7)
T_EU_DATE1 = q("eu_date1", "конца ноября 26 года", T_EU)
T_EU_DATE2 = q("eu_date2", "29 ноября 27 года", T_EU_DATE1)
T_EU_2400 = q("eu_2400", "после 2400 километров", T_EU_DATE2)
T_EU_MECH = q("eu_mech", "четырех предусмотренных", T_EU_2400)
# три механизма принуждения — whisper пишет «Первый – заблокировать»: тире отдельным токеном,
# фразу через него не брать, якорим одним словом-числительным
T_EU_M1 = q("eu_m1", "Первый", T_EU_MECH)
T_EU_M2 = q("eu_m2", "Второй", T_EU_M1)
T_EU_M3 = q("eu_m3", "третий", T_EU_M2)
T_EU_NOTE = q("eu_note", "Речь конечно не идет", T_EU_M3)
T_EU_Q1 = q("eu_q1", "если ремонт дорогостоящий", T_EU_NOTE)
T_EU_Q2 = q("eu_q2", "необходимую запчасть", T_EU_Q1)
T_EU_Q3 = q("eu_q3", "разрешение на его дальнейшую", T_EU_Q2)

OUTRO = q("outro", "такой сегодня у нас", T_EU_MECH)
BYE = q("bye", "Ставьте лайк этому", OUTRO)
END = C.master_dur()

# Стыки дублей в записи (мёртвая пауза 0,7–1,8 с + переход приложения), найдены числом —
# python3 proverka.py perehody, 29.11.2026. Где рядом стоит отбивка сюжета (≤3,5 с) — отбивка
# стартует ПРЯМО на стыке и закрывает его шторкой (его слово 28.11 про «затык» на стыках);
# сюжет 6 начинается ровно там, где кончается вырез индюков — стык 372.43–374.2 попадает под
# ту же шторку автоматически. Два стыка не рядом с отбивкой — держим первым чистым кадром
# после стыка (studio.OLGA_HOLD, медленный наезд, не мёртвая статика); стык 314.73–316.5
# почти целиком внутри выреза — оставлен только видимый кусочек до начала выреза.
JOIN = {2: 81.66, 3: 132.16, 4: 220.73, 5: 256.33, 6: 372.22, 7: 436.93}
S.OLGA_HOLD = [(314.73, 315.60, 314.70), (580.53, 582.30)]
S.CAP_BREAKS = CUTS   # строка субтитров не пересекает вырез

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# все портретные 384×848-исходники — вертикальный телефонный кадр, промер Haiku 29.11.2026
# (ffprobe + cropdetect), из середины вырезается горизонтальная полоса.
CROP_DIVE = (0, 0.1226, 1, 0.8774)        # diving.mov: 384×640:0:104
CROP_SHERIFF = (0, 0.1439, 1, 0.8604)     # sheriff_car.mov: 384×608:0:122
CROP_K9 = (0, 0.1439, 1, 0.8604)          # school_kids.mov (на деле — полиция Малайзии с собаками): 384×608:0:122
# оригиналы из сети, найдены 29.11.2026 (Fable), перекодированы в H.264, лежат в релизе sources-29-11:
CROP_TAMPA = (0, 0, 0.80, 1.0)            # florida_hd.mp4 — сырая запись камер бутика от 10 Tampa Bay (1080p, 41 с); знак
                                          # шерифа Хиллсборо в правом нижнем углу (x ≥ 0,83) срезан правым краем
CROP_CCTV = (0.19, 0.0, 0.81, 0.76)       # china_court.mp4 — зал суда из эфира CCTV-13 (720p, 60–152 с оригинала): логотипы
                                          # CCTV-13 (x<0,19) и cctv.com (x>0,81) в верхних 20% срезаны боками, чайрон с 0,77 — низом
CROP_DHA = (0.085, 0.0, 0.78, 0.75)       # antalya_dha.mp4 — кадры DHA (1080p, 0–130 с): знак «S» (x<0,08) и DHA (x>0,79) на 15–22%
                                          # высоты срезаны боками (верхом пришлось бы резать 22%), банер канала с 0,77 — низом
CROP_NEFES = (0.0, 0.11, 0.78, 0.76)      # antalya_nefes.mp4 — Nefes/DHA (1080p, 40–96 с оригинала): NEFES (верхние 11%), DHA
                                          # справа (x>0,79), банер с 0,77 срезаны; кукла на столе и в руках по центру
CROP_GLASSES = (0.3375, 0.28, 0.6615, 1.0)    # glasses_hd.mp4 (1920×1080): портретная полоса 622:1080:648:0; верхние 28% срезаны —
                                              # там эмблема South Simcoe Police (промер 29.11: y 0,115–0,275 полосы; чужой знак срезаем
                                              # кропом, как штамп шерифа 28-11), окно 420×746 добирает высоту за счёт боковых полей

OLGA_R = (1276, 100, 560, 315)
RP = S.RPANEL
CH = S.CHIPS

_ST = [
    (S1, "Сундук на цепях с куклой-вуду внутри", "Анталия, Турция"),
    (S2, "Ограбление бутика на угнанном грузовике", "Хиллсборо, Флорида"),
    (S3, "Экс-глава региона приговорён к казни за взятки", "Гуанси, Китай"),
    (S4, "Пингвины перевернули льдину всей стаей", "Антарктида"),
    (S5, "Вор снял себя на украденные умные очки", "Онтарио, Канада"),
    (S6, "Полиция вышла на зарядку со служебными собаками", "Куала-Лумпур, Малайзия"),
    (S7, "Новые правила ЕС для автомобилей", "Евросоюз"),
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
    if k_out < 1:
        kk = seg(t, 0.2, 0.8)
        layers.append(S.alpha(S.kicker_line(kk, "Сегодня в выпуске", x=84, y=150), 1 - k_out))
        layers.append(S.alpha(line(kk, "Истории, в которые трудно поверить", 84, 230, 54, C.WHITE, "head"), 1 - k_out))
        ww, wh, y = 540, 304, 330
        teasers = [(0.3, "antalya_dha.mp4", 36.0, CROP_DHA, "Анталия · сундук на цепях"),
                   (0.8, "florida_hd.mp4", 1.5, CROP_TAMPA, "Флорида · ограбление бутика"),
                   (1.3, "glasses_hd.mp4", 2.0, CROP_GLASSES, "Канада · очки сняли вора")]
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


# ────────────────────────────────────────────────── сюжет 1: сундук на цепях (Анталия)
def sc02(t):
    img = olga_frame(t, lt=("Сундук на цепях с куклой-вуду", "у побережья Анталии", "Сюжет 1 · Турция"), lt_k=seg(t, S1, S1 + 0.6))
    return stinger(img, t, 1)


ev(T_BOX, "swoosh", -16); ev(T_VOODOO, "click", -20)


def sc03(t):
    t0 = T_ANTALYA
    # diving.mov (запись экрана 384×848 с турецкими подписями автора) заменён оригиналами DHA в 1080p:
    # подъём коробки → на «оказалась кукла-вуду» сама кукла в булавках на столе и в руках (Nefes) →
    # сундук в цепях крупно → на «вернула бы на прежнее место» дайвер на поверхности с коробкой у лодки
    if t < T_VOODOO:
        fr = V("antalya_dha.mp4", 8.0, (1000, 562), CROP_DHA, src_end=30.0).at(t - t0)
    elif t < T_HEADACHE:
        fr = V("antalya_nefes.mp4", 29.0, (1000, 562), CROP_NEFES, src_end=49.0).at(t - T_VOODOO)   # 19,3 с: с 49 с — интервью, не брать
    elif t < T_RETURN:
        fr = V("antalya_dha.mp4", 32.0, (1000, 562), CROP_DHA, src_end=52.0).at(t - T_HEADACHE)
    else:
        fr = V("antalya_dha.mp4", 98.0, (1000, 562), CROP_DHA, src_end=116.0).at(t - T_RETURN)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Анталия · Турция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Turkey", 30.7, 36.9, 10.0, point=(30.71, 36.88), label="Анталия")]
    chips = S.chips_by_cues(CH, [("Нашли", "дайверы на морском дне"), ("Внутри", "кукла-вуду в булавках"), ("После", "у обоих разболелась голова")],
                             t, [T_ANTALYA, T_VOODOO, T_HEADACHE])
    return wide(t, t0, fr, "Анталия · сундук на цепях", right, chips)


ev(T_WRITE1, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: ограбление бутика (Флорида)
def sc04(t):
    img = olga_frame(t, lt=("Ограбили бутик на угнанном грузовике", "сумки на $330 тысяч", "Сюжет 2 · Флорида"), lt_k=seg(t, S2, S2 + 0.6))
    return stinger(img, t, 2)


ev(T_FL_STATE, "swoosh", -16); ev(T_FL_COST, "click", -20)


def sc05(t):
    t0 = T_FLORIDA
    # sheriff_car.mov (запись экрана сюжета CNN с титрами) заменён сырой записью камер от 10 Tampa Bay:
    # таран грузовиком с 1-й секунды, дальше камера внутри бутика; ×0,9 — 41 с клипа на 44 с сцены
    fr = V("florida_hd.mp4", 0.0, (1000, 562), CROP_TAMPA, speed=0.9, src_end=41.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Хиллсборо · Флорида"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -82.3, 27.95, 8.0, point=(-82.30, 27.95), label="Хиллсборо")]
    chips = S.chips_by_cues(CH, [("Угнали", "грузовик для налёта"), ("Унесли", "сумки на $330 тыс"), ("В розыске", "пятеро подозреваемых")],
                             t, [T_FLORIDA, T_FL_COST, T_FL_SEARCH])
    return wide(t, t0, fr, "Хиллсборо · ограбление бутика", right, chips)


ev(T_FL_SEARCH, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: смертный приговор (Китай) — карточка
def sc06(t):
    img = olga_frame(t, lt=("Смертный приговор за взятки", "$87,5 млн, экс-глава региона", "Сюжет 3 · Китай"), lt_k=seg(t, S3, S3 + 0.6))
    return stinger(img, t, 3)


ev(T_CH_NAME, "swoosh", -16); ev(T_CH_DEFER, "click", -20)


def sc07(t):
    # видео по этому делу нашлось 29.11 — эфир CCTV-13 «新闻直播间» с оглашением приговора: подсудимый
    # под конвоем, за трибуной, судьи, крупный план. Первая половина сюжета — зал суда в широком окне,
    # вторая (sc07b) — ведущая в полном кадре с досье и картой
    t0 = T_CH_SENT
    fr = V("china_court.mp4", 8.0, (1000, 562), CROP_CCTV, src_end=44.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Лань Тяньли · экс-глава Гуанси"),
             rows_by_cues((1160, 505, 650, 230), [("Должность", "глава Гуанси-Чжуанского района"), ("На посту", "2008–2025, 17 лет"),
                                                  ("Суд", "первая инстанция, оглашение приговора")],
                          t, [T_CH_SENT + 0.3, T_CH_NAME, T_CH_NAME + 2.0], px=20, label_px=14)]
    chips = S.chips_by_cues(CH, [("Приговор", "смертная казнь"), ("Сумма взяток", "587 млн юаней (~$87,5 млн)")], t, [T_CH_SENT, T_CH_SUM])
    return wide(t, t0, fr, "Гуанси · зал суда", right, chips)


def sc07b(t):
    # вторая половина: ведущая в полном кадре + досье справа (как sc13b на 28-11), а не пустая
    # студия с окошком — долгие рассуждения без картинки так не держатся
    t0 = T_CH_DEFER
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 440), k, title="Что решил суд"),
              rows_by_cues((1306, 180, 500, 360),
                           [("Приговор", "смертная казнь, отсрочка 2 года"),
                            ("Через два года", "возможна замена на пожизненное"),
                            ("Возвращено", "большая часть взяток — государству"),
                            ("Имущество", "конфисковано полностью"),
                            ("Досрочно", "права на освобождение нет")],
                           t, [T_CH_DEFER + 0.3, T_CH_LIFE, T_CH_BACK, T_CH_CONFISC, T_CH_UDO], px=22, label_px=16),
              S.map_panel((1276, 580, 560, 240), t - t0, "China", 108.3, 23.8, 16.0, point=(108.30, 22.80), label="Гуанси")]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_CH_SUM, "click", -20); ev(T_CH_LIFE, "tick", -20); ev(T_CH_BACK, "tick", -20)


ev(T_CH_CONFISC, "tick", -20); ev(T_CH_UDO, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: пингвины (Антарктида)
def sc08(t):
    img = olga_frame(t, lt=("Пингвины перевернули льдину", "вся стая искупалась", "Сюжет 4 · Антарктида"), lt_k=seg(t, S4, S4 + 0.6))
    return stinger(img, t, 4)


ev(T_PENGUIN_FALL, "swoosh", -16)


def sc09(t):
    # penguins.mp4 всего 12,7 с на сцену 27 с — не крутить по кругу (скачок на склейке), а
    # показать событие дважды: первый проход ×0,5 с начала (переворот льдины приходится на
    # «посмотрите, чем всё закончилось»), на «Льдина не выдержала» — повтор с замедлением (O29)
    # с 3-й секунды клипа, переворот второй раз под «перевернулась и отправила… в воду»
    t0 = T_ANTARCTIC
    if t < T_PENG_BREAK:
        fr = V("penguins.mp4", 0.0, (1000, 562), None, speed=0.5, src_end=12.6).at(t - t0)
        label = "Антарктида · пингвины на льдине"
    else:
        fr = V("penguins.mp4", 3.0, (1000, 562), None, speed=0.5, src_end=12.6).at(t - T_PENG_BREAK)
        label = "Антарктида · повтор, замедленно"
    panel_rows = rows_by_cues((1160, 520, 660, 220), [("Где", "Южный океан, Антарктида"), ("Пассажиров", "слишком много для одной льдины")],
                               t, [T_ANTARCTIC, T_PENG_MANY], px=22, label_px=16)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Антарктида"), panel_rows]
    chips = S.chips_by_cues(CH, [("Кто", "целая стая пингвинов"), ("Итог", "льдина перевернулась"), ("Финал", "искупались все")],
                            t, [T_ANTARCTIC, T_PENGUIN_FALL, T_PENG_REST])
    return wide(t, t0, fr, label, right, chips)


ev(T_PENG_BREAK, "swoosh", -18); ev(T_PENG_REST, "tick", -20)


# ────────────────────────────────────────────────── сюжет 5: очки сняли вора (Канада)
def sc10(t):
    img = olga_frame(t, lt=("Очки сами сняли лицо вора", "магазин оптики, Онтарио", "Сюжет 5 · Канада"), lt_k=seg(t, S5, S5 + 0.6))
    return stinger(img, t, 5)


ev(T_GL_STORE, "swoosh", -16)


def sc11(t):
    # до появления кадра с очков — ведущая в полном кадре, справа досье и карта (не пустая студия)
    t0 = T_GLASSES
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Онтарио · Канада"),
              rows_by_cues((1306, 180, 500, 220), [("Схема", "подменил умные очки подделкой"), ("Промах", "не знал про камеру в оправе")],
                           t, [T_GLASSES + 0.3, T_GL_STORE], px=22, label_px=16),
              S.map_panel((1276, 440, 560, 260), t - t0, "Canada", -79.68, 44.21, 6.0, point=(-79.68, 44.21), label="Кукстаун")]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_GL_FACE, "click", -20)


def sc12(t):
    t0 = T_GL_FACE - 1.5
    # клип 15 с на сцену 22 с: ×0,72 (22 к/с, плавно) — удержание последнего кадра всего ~1,5 с вместо 7
    if t < T_GL_PHOTO:
        fr = V("glasses_hd.mp4", 0.0, (420, 746), CROP_GLASSES, speed=0.72, src_end=15.0).at(t - t0)
        k = entry(t, t0)
        pic = S.framed(fr, (730, 100, 420, 746), k, r=10, label="камера самих очков", live=True, slide=(0, 40))
    else:
        # клип кончается за 1,3 с до конца сцены (замирание, его отсмотр 29.11) — дальше фото ориентировки полиции из папки дня
        ph = C.foto("photo_2026-11-29_15-45-57.jpg")
        ph = ph.crop((0, int(ph.height * 0.22), ph.width, ph.height))       # срез шапки с гербом и английским титулом (0,12 герб не брал — проба)
        fr = C.kb(ph, t - T_GL_PHOTO, 0.05, 0.5, 0.5, (1000, 497), 6.0)
        k = entry(t, T_GL_PHOTO)
        pic = S.framed(fr, (S.SAFE_X, 120, 1000, 497), k, r=10, label="ориентировка полиции Онтарио", slide=(0, 40))
    img = S.over(S.blur_fill(fr, size=(W, H)), pic)
    img = S.over(img, S.olga_window(t, k, box=(1276, 760, 400, 225)))
    chips = S.chips_by_cues(CH, [("Кадр", "лицо подозреваемого крупным планом"), ("Дальше", "кадры у полиции, идёт розыск")], t, [T_GL_FACE, T_GL_FACE + 6.0])
    img = S.over(img, chips)
    return chrome(flash_in(img, t, t0), t)


# ────────────────────────────────────────── сюжет 6: полиция с собаками (Малайзия)
def sc13(t):
    img = olga_frame(t, lt=("Полиция вышла на зарядку с собаками", "Куала-Лумпур, Малайзия", "Сюжет 6 · Малайзия"), lt_k=seg(t, S6, S6 + 0.6))
    return stinger(img, t, 6)


ev(T_KUALA, "swoosh", -16); ev(T_WEIGHT, "click", -20)


def sc14(t):
    t0 = T_MALAYSIA
    fr = V("school_kids.mov", 0.0, (1000, 562), CROP_K9, speed=1.0, src_end=66.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Куала-Лумпур · Малайзия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Malaysia", 101.69, 3.14, 6.0, point=(101.69, 3.14), label="Куала-Лумпур")]
    chips = S.chips_by_cues(CH, [("Кто", "полицейские со служебными собаками"), ("Нагрузка", "несут напарников на руках"), ("Вес", "каждый пёс ~30–35 кг")],
                             t, [T_MALAYSIA, T_KUALA, T_WEIGHT])
    return wide(t, t0, fr, "Куала-Лумпур · зарядка с собаками", right, chips)


# ────────────────────────────────────────── сюжет 7: правила ЕС для автомобилей — карточка
def sc15(t):
    img = olga_frame(t, lt=("Новые правила ЕС для автомобилей", "стандарт Евро-7", "Сюжет 7 · Евросоюз"), lt_k=seg(t, S7, S7 + 0.6))
    return stinger(img, t, 7)


ev(T_EU_DATE1, "swoosh", -16); ev(T_EU_2400, "click", -20); ev(T_EU_MECH, "tick", -20)


EU_CLIP = "photo_2026-11-28_06-33-44.jpg"     # газетная вырезка (пресса Нидерландов): «проигнорируешь предупреждение — машина не заведётся»
EU_CLIP_BOX = (S.SAFE_X, 110, 520, 374)
EU_DOC_BOX = (S.SAFE_X, 520, 520, 350)


def eu_clip(t, t0, box=EU_CLIP_BOX, crop_text=False, label="пресса Нидерландов: «машина не заведётся»", dur=14.0):
    ph = C.foto(EU_CLIP)
    if crop_text:
        ph = ph.crop((0, int(ph.height * 0.20), ph.width, ph.height))   # только снимок за рулём, без голландского заголовка
    fr = C.kb(ph, t - t0, 0.06, 0.5, 0.55, (box[2], box[3]), dur)
    return S.framed(fr, box, entry(t, t0, 0.5), r=10, label=label, slide=(0, 40))


def dok_card(box, k, t_stamp=None):
    """документ-«бумага»: реквизиты регламента Евро-7 — номер, кем и когда принят, где опубликован, сроки
    (его слово 29.11.2026: «номер документа, указ… где он опубликован — с левой стороны»)"""
    if k <= 0:
        return None
    x, y, w, h = box
    kk = S.out_expo(k)
    a = int(255 * kk)
    im = C.layer()
    d = ImageDraw.Draw(im)
    SS = C.SS
    X, Y = int((x - 40 * (1 - kk)) * SS), int(y * SS)
    d.rounded_rectangle([X, Y, X + w * SS, Y + h * SS], radius=6 * SS, fill=(246, 243, 234, int(244 * kk)))
    d.rectangle([X, Y, X + w * SS, Y + 9 * SS], fill=(0, 51, 153, a))
    ink, grey, blue = (22, 26, 34, a), (96, 100, 110, a), (0, 51, 153, a)
    px, py = X + 24 * SS, Y + 26 * SS
    f = C.font("sans_b", 14 * SS)
    d.text((px, py), "ОФИЦИАЛЬНЫЙ ЖУРНАЛ ЕВРОСОЮЗА  ·  СЕРИЯ L  ·  8 МАЯ 2024", font=f, fill=blue)
    py += 30 * SS
    d.text((px, py), "РЕГЛАМЕНТ (ЕС) 2024/1257", font=C.font("head", 40 * SS), fill=ink)
    py += 50 * SS
    d.text((px, py), "Европейского парламента и Совета от 24 апреля 2024 года", font=C.font("sans_b", 18 * SS), fill=ink)
    py += 30 * SS
    f = C.font("sans", 17 * SS)
    for ln in C.wrap("о допуске автомобилей и двигателей к эксплуатации по выбросам и долговечности батарей (Евро-7)", "sans", 17, w - 200):   # справа место под штамп
        d.text((px, py), ln, font=f, fill=grey)
        py += 23 * SS
    py += 8 * SS
    d.line([px, py, X + (w - 24) * SS, py], fill=(190, 186, 176, a), width=1 * SS)
    py += 14 * SS
    fl, fv = C.font("sans", 15 * SS), C.font("sans_b", 17 * SS)
    for lab, val in [("Вступил в силу", "28 мая 2024"), ("Новые типы легковых и фургонов", "с 29 ноября 2026"), ("Все новые легковые и фургоны", "с 29 ноября 2027")]:
        d.text((px, py), lab, font=fl, fill=grey)
        d.text((X + (w - 24) * SS, py), val, font=fv, fill=ink, anchor="ra")
        py += 26 * SS
    d.text((px, Y + (h - 22) * SS), "опубликован: EUR-Lex, портал права Евросоюза", font=C.font("sans", 13 * SS), fill=grey, anchor="ls")
    out = C.done(im)
    if t_stamp is not None:
        out = S.over(out, S.stamp(t_stamp, "Евро-7", x + w - 100, y + 160, angle=-14, px=30))
    return out


def sc16(t):
    # 138 с речи без видео — одной карточкой не держится; три части: факты стандарта (sc16),
    # три механизма принуждения нумерованным списком (sc16b), её житейский вопрос панелью (sc16c).
    # Везде ведущая в полном кадре, панель справа.
    t0 = T_EU
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 440), k, title="Стандарт Евро-7"),
              rows_by_cues((1306, 180, 500, 360),
                           [("Старт", "конец ноября 2026 — новые модели"), ("Все авто", "с 29 ноября 2027"),
                            ("Контроль", "бортовая система следит за выхлопом"), ("Срок на ремонт", "2400 км после сигнала"),
                            ("Если не починить", "один из четырёх механизмов")],
                           t, [T_EU + 0.3, T_EU_DATE1, T_EU_DATE2, T_EU_2400, T_EU_MECH], px=22, label_px=16),
              eu_clip(t, t0 + 0.4),
              dok_card(EU_DOC_BOX, entry(t, T_EU_DATE1, 0.5), t_stamp=seg(t, T_EU_DATE2, T_EU_DATE2 + 0.6))]
    return flash_in(olga_frame(t, *layers), t, t0)


def _k_list(t, cues, step=0.9):
    """прогресс для S.num_list по якорям: пункт i раскрывается на cues[i]"""
    k = 0.0
    for i, c in enumerate(cues):
        if t >= c:
            k = i * step + 0.5 * seg(t, c, c + 0.5)
    return k


def sc16b(t):
    t0 = T_EU_M1
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 470), k, title="Принуждение к ремонту"),
              S.num_list((1306, 180, 500, 380),
                         ["Блокировка запуска — не более 20 пусков", "Ограничение оставшегося пробега", "Блокировка запуска после заправки"],
                         _k_list(t, [T_EU_M1 + 0.3, T_EU_M2, T_EU_M3]), px=30),
              dok_card((S.SAFE_X, 110, 520, 350), entry(t, t0, 0.5), t_stamp=1.0),
              eu_clip(t, t0 + 0.3, box=(S.SAFE_X, 470, 520, 300), crop_text=True, label="бортовая система следит за выхлопом", dur=20.0)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc16c(t):
    t0 = T_EU_NOTE
    k_lt = seg(t, t0, t0 + 0.6) * (1 - smoother(seg(t, T_EU_Q1 - 0.4, T_EU_Q1)))
    layers = [eu_clip(t, t0, box=(S.SAFE_X, 110, 520, 340), crop_text=True, label="Евро-7 · с 29 ноября 2026", dur=34.0)]
    kq = entry(t, T_EU_Q1, 0.5)
    if kq > 0:
        layers += [S.panel((1276, 110, 560, 330), kq, title="Житейский вопрос"),
                   rows_by_cues((1306, 180, 500, 250),
                                [("Ремонт дорогой", "денег сейчас нет — машина стоит"), ("Запчасть", "ждать недели — машина стоит"),
                                 ("Итог", "разрешение ездить выдаёт компьютер")],
                                t, [T_EU_Q1 + 0.3, T_EU_Q2, T_EU_Q3], px=22, label_px=16)]
    return olga_frame(t, *layers, lt=("Двигатель на ходу не отключат", "блокировка — только при следующем пуске", "Евро-7"), lt_k=k_lt)


ev(T_EU_M1, "tick", -20); ev(T_EU_M2, "tick", -20); ev(T_EU_M3, "tick", -20); ev(T_EU_NOTE, "swoosh", -18); ev(T_EU_Q1, "click", -20)


# ────────────────────────────────────────────────────────────── финал
def sc17(t):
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
    (S1, sc02), (T_ANTALYA, sc03),
    (JOIN[2], sc04), (T_FLORIDA, sc05),
    (JOIN[3], sc06), (T_CH_SENT, sc07), (T_CH_DEFER, sc07b),
    (JOIN[4], sc08), (T_ANTARCTIC, sc09),
    (JOIN[5], sc10), (T_GLASSES, sc11), (T_GL_FACE - 1.5, sc12),
    (S6, sc13), (T_MALAYSIA, sc14),
    (JOIN[7], sc15), (T_EU, sc16), (T_EU_M1, sc16b), (T_EU_NOTE, sc16c),
    (OUTRO, sc17),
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
    """родной звук вставки под голосом (его слово 29.11.2026, повторно после отсмотра v2: было слишком
    громко, убрать до ~40% от прежнего уровня — то есть ещё на ~8 дБ тише, -22 -> -30 по умолчанию);
    мастер-время m0..m1 → время ролика; avail — сколько секунд звука есть в файле от ss (чтобы не выйти за конец)"""
    if m1 <= m0 or any(a <= m0 < b for a, b in CUTS):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


ca(T_ANTALYA, T_VOODOO, "antalya_dha_audio.m4a", 8.0, avail=22.0)
ca(T_VOODOO, T_HEADACHE, "antalya_nefes_audio.m4a", 29.0, avail=20.0)
ca(T_HEADACHE, T_RETURN, "antalya_dha_audio.m4a", 32.0, avail=20.0)
ca(T_RETURN, JOIN[2], "antalya_dha_audio.m4a", 98.0, avail=18.0)
ca(T_FLORIDA, JOIN[3], "florida_hd_audio.m4a", 0.0, avail=41.0)
ca(T_CH_SENT, T_CH_DEFER, "china_court_audio.m4a", 8.0, avail=36.0)
# пингвины — без родного звука вовсе (его слово 29.11.2026, повторно после отсмотра v2)
ca(T_MALAYSIA, S7, "school_kids.mov", 0.0, -32.0, avail=66.0)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
