#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 01-12: 9 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 бык против фургона ПСОЕ на выборах, Севилья, Испания — bull_psoe_van.mp4 (видео, 24.6 с)
2 чемоданы кувыркаются на багажной тележке, аэропорт Франции — airport_luggage.mp4 (видео, 23.5 с, франц. подписи «pov:…»)
3 макаки воруют у туристов вещи за бананы, Таиланд — macaque_backpack.mp4 (видео, 21.9 с, похоже на Гибралтар по виду, но
  действие точно совпадает с текстом — макака хватает рюкзак; содержание сценария не наше дело)
4 робот Tesla забивает гвозди и шпаклюет стену — tesla_hammer.mp4 (24,6 с) + tesla_plaster.mp4 (24,1 с), два клипа одного сюжета
5 кот «патрулирует» дом как гвардеец — cat_patrol.mp4 (видео, 21,7 с, «ByeBye!» в конце)
6 китайские коллекционеры скупают карпов кои за миллионы — видео не нашли, фото koi_fish.jpg (его фото дня, 19:34)
7 жители Ла-Гарнаш (Вандея, Франция, расслышано как «для гарнаж») проголосовали сохранить ночной звон колоколов —
  видео не нашли, реальное фото колокольни найдено в сети (infomatin.fr, Wikimedia CC BY-SA) — garnache_eglise.jpg
8 Чили задержало 14 французских туристов на геоглифе «Гигант Атакамы» — chile_atacama_news.mov (чилийская теленовость
  с чайроном «FRANCESES DETENIDOS…», точное совпадение с фактами) + его фото дня (аэросъёмка геоглифа) ×2
9 ИИ-модель по имени Эмма не смогла 100 раз повторить букву «А» — ai_emma_breaks.mov (видео, 13,3 с, англ. подпись
  «AI breaks down…» — название ролика, не наше; хронологически последний сюжет перед её прощанием, оставлен последним
  в ролике, чтобы не отрывать OUTRO/BYE от своего места в мастер-записи)

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст из olga_text.txt),
кадры тайлятся по номерам без зазоров.

ПОРЯДОК СЮЖЕТОВ (координатор, правило «видео вперёд, самое зрелищное первым, без видео — в конец», его слово
30.11.2026, «на все выпуски»): 8 Чили → 4 Tesla → 1 бык → 2 чемоданы → 3 макаки → 5 кот → 6 карпы → 7 колокола → 9 ИИ.
Сюжет 9 — хронологически последний в её речи (сразу перед «на сегодня все») — оставлен последним и в ролике, чтобы
не выдирать OUTRO/BYE из мастер-записи в середину ролика (как сделал он сам на 30-11, сохранив сюжет 8 последним).

Стыки дублей (JOIN) — numpy-скан olga.mov (python3 proverka.py perehody, 23,5 с, однопроходный лёгкий замер):
11,43–13,10 / 77,53–79,20 / 128,83–130,60 / 205,23–207,00 / 288,23–290,00 / 337,83–339,60 / 392,03–393,80 /
472,73–474,50 / 535,43–537,20 — по одному перед каждым из 9 сюжетов. Два ещё: 252,13–253,90 (внутри сюжета 4,
между молотком и шпаклёвкой — не стык сюжетов) и 583,73–585,40 (внутри сюжета 9, перед её прощанием) — в S.OLGA_HOLD.
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Испания: бык протаранил рогами фургон партии ПСОЕ у избирательного участка в Севилье",
    2: "Франция: в аэропорту сняли, как чемоданы на багажной тележке переворачиваются и теряют колёса",
    3: "Таиланд: макаки воруют у туристов телефоны и очки, меняя добычу на бананы",
    4: "США: человекоподобный робот Tesla забивает гвозди молотком и шпаклюет стену на стройке",
    5: "Видео: кот ежедневно «патрулирует» дом хозяйки, маршируя по комнатам как гвардеец",
    6: "Китай: коллекционеры скупают декоративных карпов кои за миллионы долларов",
    7: "Франция: жители городка Ла-Гарнаш проголосовали сохранить колокольный звон по ночам",
    8: "Чили: 14 французских туристов задержали за проникновение на геоглиф «Гигант Атакамы»",
    9: "ИИ-модель по имени Эмма не справилась с просьбой повторить букву «А» 100 раз",
}
ORDER = [8, 4, 1, 2, 3, 5, 6, 7, 9]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

END = C.master_dur()
JOIN = {1: 11.43, 2: 77.53, 3: 128.83, 4: 205.23, 5: 288.23, 6: 337.83, 7: 392.03, 8: 472.73, 9: 535.43}
ST_BOUNDS = {n: (JOIN[n], JOIN.get(n + 1, END)) for n in range(1, 10)}
NUM = {old: i for i, old in enumerate(ORDER, 1)}
SEGMENTS = [(0.0, JOIN[1])] + [ST_BOUNDS[n] for n in ORDER]
CUTS = []   # сегодня вырезов речи нет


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
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками и опечатками), не выверенный текст;
# все проверены заранее (python3 /tmp/check_cues.py) — ни одна не упала на запасное время.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "подписывайтесь а я начинаю", 3)

# ── сюжет 1: бык против фургона ПСОЕ (Севилья, Испания)
S1 = q("s1", "быки высказывали свою", TITLE)
T_BL_CITY = q("bl_city", "испанской провинции севилья", S1)
T_BL_VAN = q("bl_van", "фургон испанской социалистической рабочей", T_BL_CITY)
T_BL_VOTE = q("bl_vote", "я проголосовал следующий", T_BL_VAN)

# ── сюжет 2: чемоданы на багажной тележке (аэропорт, Франция)
S2 = q("s2", "а во франции чемоданам устроили", T_BL_VOTE)
T_FR_AIRPORT = q("fr_airport", "в одном из французских аэропортов", S2)
T_FR_BAGGAGE = q("fr_baggage", "разгрузку в огожа", T_FR_AIRPORT)
T_FR_SALTO = q("fr_salto", "крутое сальто", T_FR_BAGGAGE)
T_FR_TICKET = q("fr_ticket", "в стоимость авиабилета", T_FR_SALTO)

# ── сюжет 3: макаки воруют вещи за бананы (Таиланд)
S3 = q("s3", "обещала что обезьяны освоили", T_FR_TICKET)
T_TH_STEAL = q("th_steal", "макаки воруют айфоны", S3)
T_TH_BACKPACK = q("th_backpack", "рюкзаки туристов", T_TH_STEAL)
T_TH_TRADE = q("th_trade", "обменивают свою добычу", T_TH_BACKPACK)
T_TH_ISLAND = q("th_island", "туристы сталкиваются на островах", T_TH_TRADE)

# ── сюжет 4: робот Tesla — молоток и шпаклёвка
S4 = q("s4", "роботы никогда не заменят", T_TH_ISLAND)
T_TS_VIDEO = q("ts_video", "появилось видео на котором", S4)
T_TS_NAIL = q("ts_nail", "забивает гвозди", T_TS_VIDEO)
T_TS_MASK = q("ts_mask", "илона пмаск", T_TS_NAIL)
T_TS_PLASTER = q("ts_plaster", "а тут уже и за шпатль", T_TS_MASK)
T_TS_CEIL = q("ts_ceil", "деловито шпаклюет потолок", T_TS_PLASTER)

# ── сюжет 5: кот-«гвардеец»
S5 = q("s5", "у каждого в доме свои", T_TS_CEIL)
T_CT_GUY = q("ct_guy", "этот очаровательный товарищ", S5)
T_CT_MARCH = q("ct_march", "правый фланг проверил", T_CT_GUY)
T_CT_PATROL = q("ct_patrol", "патрулирует дом", T_CT_MARCH)
T_CT_SERVICE = q("ct_service", "не мешайте несению", T_CT_PATROL)

# ── сюжет 6: карпы кои за миллионы (Китай) — без видео, фото
S6 = q("s6", "а вы готовы заплатить за рыбку", T_CT_SERVICE)
T_KO_FT = q("ko_ft", "как сообщает financial times", S6)
T_KO_15M = q("ko_15m", "15 миллионов долларов", T_KO_FT)
T_KO_POND = q("ko_pond", "плавающими в пруду", T_KO_15M)

# ── сюжет 7: колокола Ла-Гарнаш (Франция) — без видео, фото колокольни
S7 = q("s7", "под вашими окнами раздается", T_KO_POND)
T_GN_TOWN = q("gn_town", "для гарнаж похоже заснуть", S7)
T_GN_1942 = q("gn_1942", "с 1942 года", T_GN_TOWN)
T_GN_VOTE = q("gn_vote", "проголосовавших высказали за сохранение", T_GN_1942)

# ── сюжет 8: Чили — геоглиф «Гигант Атакамы»
S8 = q("s8", "в чили задержали 14", T_GN_VOTE)
T_AT_GIANT = q("at_giant", "гигант атакамы", S8)
T_AT_86M = q("at_86m", "86 метров", T_AT_GIANT)
T_AT_DELETE = q("at_delete", "видео поспешили удалить", T_AT_86M)
T_AT_ARREST = q("at_arrest", "задержали по подозрению", T_AT_DELETE)

# ── сюжет 9: ИИ по имени Эмма
S9 = q("s9", "искусственный интеллект готовится захватить", T_AT_ARREST)
T_AI_NAME = q("ai_name", "по имени эмма", S9)
T_AI_TASK = q("ai_task", "повторить букву а 100 раз", T_AI_NAME)
T_AI_GLITCH = q("ai_glitch", "винтик сломался", T_AI_TASK)

OUTRO = q("outro", "на сегодня все", T_AI_GLITCH)
BYE = q("bye", "поставить лайк этому видео", OUTRO)

S.OLGA_HOLD = [(252.13, 253.90), (583.73, 585.40)]
S.CAP_BREAKS = sorted({(a, a) for a, b in SEGMENTS} | {(b, b) for a, b in SEGMENTS})

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# вертикальные 384×848-контейнеры с горизонтальным/портретным содержимым внутри (промер Haiku 01.12.2026,
# ffprobe + cropdetect со всех сторон):
CROP_CHILE = (0.0, 0.3774, 1.0, 0.6226)   # chile_atacama_news.mov: crop=384:208:0:320 — теленовость letterbox
CROP_AI = (0.0, 0.1439, 1.0, 0.8604)      # ai_emma_breaks.mov: crop=384:608:0:122 — портретное видео с чёрными полями

OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
CH = (84, 700, 1000, 60)

_ST = {
    1: (S1, "Бык протаранил фургон партии на выборах", "Севилья, Испания"),
    2: (S2, "Чемоданы кувыркаются на багажной тележке", "аэропорт, Франция"),
    3: (S3, "Макаки воруют у туристов вещи за бананы", "Таиланд"),
    4: (S4, "Робот Tesla забивает гвозди и шпаклюет стену", "США"),
    5: (S5, "Кот «патрулирует» дом как гвардеец", "видео"),
    6: (S6, "Коллекционеры скупают карпов кои за миллионы", "Китай"),
    7: (S7, "Жители городка сохранили ночной звон колоколов", "Ла-Гарнаш, Франция"),
    8: (S8, "Туристов задержали на геоглифе «Гигант Атакамы»", "пустыня Атакама, Чили"),
    9: (S9, "ИИ не осилил 100 раз повторить букву «А»", "Сюжет 9"),
}
STORIES = []
for _old in ORDER:
    _s, _title, _place = _ST[_old]
    _t0 = JOIN[_old]
    STORIES.append((_t0, _title, _place, 2.4 + (_s - _t0)))
    ev(_t0, "whoosh", -14)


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
    return S.over(img, S.story_open(t - t0, NUM[n], title, place, dur=dur))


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
    teasers = [(0.3, "chile_atacama_news.mov", 2.0, CROP_CHILE, "Чили · гигант Атакамы"),
               (0.8, "tesla_hammer.mp4", 4.0, None, "США · робот Tesla строит"),
               (1.3, "bull_psoe_van.mp4", 3.0, None, "Испания · бык против фургона")]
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


# ────────────────────────────────────────────────── сюжет 8 (первый в ролике): Чили, Гигант Атакамы
def sc02(t):
    img = olga_frame(t, lt=("Туристов задержали на геоглифе", "«Гигант Атакамы», пустыня Атакама", "Сюжет 1 · Чили"), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(T_AT_GIANT, "swoosh", -16); ev(T_AT_86M, "click", -20)


def sc03(t):
    t0 = T_AT_GIANT   # стинг sc02 держит экран от JOIN[8] до сюда — хватает времени на шторку+нижнюю треть
    fr = V("chile_atacama_news.mov", 0.0, (1000, 542), CROP_CHILE).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Чили · теленовость"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Chile", -69.95, -19.60, 9.0, point=(-69.95, -19.60), label="Атакама")]
    chips = S.chips_by_cues(CH, [("Задержаны", "14 французских туристов"), ("Высота рисунка", "86 метров")],
                             t, [T_AT_GIANT + 0.5, T_AT_86M])
    return wide(t, t0, fr, "Чили · задержание на геоглифе", right, chips, box=(S.SAFE_X, 110, 1000, 542))


ev(T_AT_DELETE, "tick", -20)


_AT = {}


def at_photo(n):
    if n not in _AT:
        _AT[n] = C.foto("atacama_giant_%d.jpg" % n)
    return _AT[n]


def sc03b(t):
    """видео (24,6 с) короче остатка сюжета — аэрофото геоглифа планами, пока она рассказывает развязку"""
    t0 = T_AT_DELETE
    if t < T_AT_ARREST:
        fr = C.kb(at_photo(1), t - t0, zoom=0.08, size=(1000, 627), dur=10.0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Аэросъёмка геоглифа")]
        chips = S.chips_by_cues(CH, [("Видео", "удалили, но было поздно")], t, [t0 + 0.5])
        return wide(t, t0, fr, "Пустыня Атакама · вид сверху", right, chips, box=(S.SAFE_X, 130, 1000, 627))
    fr = C.kb(at_photo(2), t - T_AT_ARREST, zoom=0.08, size=(1000, 572), dur=14.0)
    right = [S.panel(RP, entry(t, T_AT_ARREST, 0.5), title="Задержаны все 14")]
    chips = S.chips_by_cues(CH, [("Подозрение", "повреждение памятника")], t, [T_AT_ARREST + 0.5])
    return wide(t, T_AT_ARREST, fr, "Пустыня Атакама · другой ракурс", right, chips, box=(S.SAFE_X, 150, 1000, 572))


ev(T_AT_ARREST, "click", -20)

# ────────────────────────────────────────────────── сюжет 4: робот Tesla
def sc04(t):
    img = olga_frame(t, lt=("Робот Tesla забивает гвозди и шпаклюет", "обучают строительным работам", "Сюжет 2 · США"), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(T_TS_VIDEO, "swoosh", -16); ev(T_TS_NAIL, "click", -20)

TS_BOX = (690, 90, 460, 840)


T_TS_HAMMER_END = T_TS_VIDEO + 24.0   # клип 24,6 с; её речь про молоток/Маска идёт дольше клипа — держим на реакции
T_TS_PLASTER_END = T_TS_PLASTER + 23.5   # клип 24,1 с


def sc05(t):
    """молоток (клип 24 с) → реакция (шутка про Маска, без видео) → шпаклёвка (клип 23,5 с) → реакция"""
    chips = S.chips_by_cues(CH, [("Инструмент", "обычный молоток"), ("Илон Маск", "обещал научить большему"),
                                  ("Дальше", "взялся за шпатель")], t, [T_TS_NAIL, T_TS_MASK, T_TS_PLASTER])
    if t < T_TS_HAMMER_END:
        t0 = T_TS_VIDEO
        fr = V("tesla_hammer.mp4", 0.0, (460, 840), src_end=24.0).at(t - t0)
        return vbox(t, t0, fr, "США · робот Tesla забивает гвозди", TS_BOX, chips=chips)
    if t < T_TS_PLASTER:
        return olga_frame(t)   # клип кончился раньше шутки про Маска — ведущая в кадре
    if t < T_TS_PLASTER_END:
        t0 = T_TS_PLASTER
        fr = V("tesla_plaster.mp4", 0.0, (460, 840), src_end=23.5).at(t - t0)
        return vbox(t, t0, fr, "США · робот Tesla шпаклюет стену", TS_BOX, chips=chips)
    return olga_frame(t)   # короткий хвост сюжета после шпаклёвки


ev(T_TS_MASK, "tick", -20); ev(T_TS_CEIL, "click", -20)

# ────────────────────────────────────────────────── сюжет 1: бык против фургона (Севилья)
def sc06(t):
    img = olga_frame(t, lt=("Бык протаранил фургон партии", "в день выборов, Севилья", "Сюжет 3 · Испания"), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(T_BL_CITY, "swoosh", -16); ev(T_BL_VAN, "click", -20)

T_BL_VIDEO_END = T_BL_CITY + 24.0   # клип 24,6 с — короче остатка сюжета, дальше её шутки без видео


def sc07(t):
    t0 = T_BL_CITY   # стинг sc06 держит экран от JOIN[1] до сюда — хватает времени на шторку+нижнюю треть
    fr = V("bull_psoe_van.mp4", 0.0, (1000, 562), src_end=24.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Севилья · Испания"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Spain", -5.9845, 37.3886, 7.0, point=(-5.9845, 37.3886), label="Севилья")]
    chips = S.chips_by_cues(CH, [("День", "выборы, у избирательного участка"), ("Пострадал", "фургон партии ПСОЕ")],
                             t, [T_BL_CITY, T_BL_VAN])
    return wide(t, t0, fr, "Севилья · бык против фургона", right, chips, box=(S.SAFE_X, 110, 1000, 562))


def sc07b(t):
    """клип закончился — её шутки про голос быка, ведущая в полном кадре"""
    return olga_frame(t)


ev(T_BL_VOTE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: чемоданы в аэропорту (Франция)
def sc08(t):
    img = olga_frame(t, lt=("Чемоданы кувыркаются на тележке", "аэропорт, Франция", "Сюжет 4 · Франция"), lt_k=lt_after(t, 2))
    return stinger(img, t, 2)


ev(T_FR_AIRPORT, "swoosh", -16); ev(T_FR_BAGGAGE, "click", -20)

T_FR_VIDEO_END = T_FR_AIRPORT + 23.0


def sc09(t):
    t0 = T_FR_AIRPORT   # стинг sc08 держит экран от JOIN[2] до сюда
    fr = V("airport_luggage.mp4", 0.0, (444, 788), src_end=23.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Франция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "France", 2.5479, 49.0097, 7.0, point=(2.5479, 49.0097), label="Франция")]
    chips = S.chips_by_cues(CH, [("Снято", "в одном из аэропортов"), ("Итог", "чемоданы без колёсиков")],
                             t, [T_FR_AIRPORT, T_FR_SALTO])
    return vbox(t, t0, fr, "Франция · разгрузка багажа", (684, 125, 444, 788), right=right, chips=chips)


def sc09b(t):
    """клип закончился — её рассуждение про авиабилет и аттракцион, ведущая в кадре"""
    return olga_frame(t)


ev(T_FR_TICKET, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: макаки воруют вещи (Таиланд)
def sc10(t):
    img = olga_frame(t, lt=("Макаки воруют у туристов вещи", "меняют добычу на бананы, Таиланд", "Сюжет 5 · Таиланд"), lt_k=lt_after(t, 3))
    return stinger(img, t, 3)


ev(T_TH_STEAL, "swoosh", -16); ev(T_TH_BACKPACK, "click", -20)

T_TH_VIDEO_END = T_TH_STEAL + 21.4


def sc11(t):
    t0 = T_TH_STEAL   # стинг sc10 держит экран от JOIN[3] до сюда
    fr = V("macaque_backpack.mp4", 0.0, (608, 532), src_end=21.9).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Таиланд"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Thailand", 98.7784, 7.7407, 8.0, point=(98.7784, 7.7407), label="Пхи-Пхи")]
    chips = S.chips_by_cues(CH, [("Воруют", "очки, деньги, телефоны"), ("Меняют на", "бананы у местных")],
                             t, [T_TH_STEAL, T_TH_TRADE])
    return wide(t, t0, fr, "Таиланд · макаки-карманники", right, chips, box=(S.SAFE_X, 180, 608, 532))


def sc11b(t):
    """клип закончился — её шутка про «свободную конкуренцию» среди обезьян"""
    return olga_frame(t)


ev(T_TH_ISLAND, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: кот-«гвардеец»
def sc12(t):
    img = olga_frame(t, lt=("Кот «патрулирует» дом как гвардеец", "ежедневный обход комнат", "Сюжет 6"), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(T_CT_GUY, "swoosh", -16); ev(T_CT_MARCH, "click", -20)

T_CT_VIDEO_END = T_CT_GUY + 21.2


def sc13(t):
    t0 = T_CT_GUY   # стинг sc12 держит экран от JOIN[5] до сюда
    fr = V("cat_patrol.mp4", 0.0, (1000, 562), src_end=21.7).at(t - t0)
    chips = S.chips_by_cues(CH, [("По словам хозяйки", "патрулирует дом ежедневно"), ("От службы", "не отвлекают ни еда, ни мячик")],
                             t, [T_CT_PATROL, T_CT_SERVICE])
    return wide(t, t0, fr, "Видео · кот на «патрулировании»", chips=chips, box=(S.SAFE_X, 110, 1000, 562))


def sc13b(t):
    return olga_frame(t)


ev(T_CT_SERVICE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: карпы кои (Китай) — без видео, фото
def sc14(t):
    img = olga_frame(t, lt=("Коллекционеры скупают карпов за миллионы", "декоративные кои, Китай", "Сюжет 7 · Китай"), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(T_KO_FT, "swoosh", -16); ev(T_KO_15M, "click", -20)

_KOI = {}


def koi_photo():
    if "full" not in _KOI:
        _KOI["full"] = C.foto("koi_fish.jpg")
    return _KOI["full"]


T_KO_MID = T_KO_15M + 7.0


def sc15(t):
    t0 = T_KO_FT   # стинг sc14 держит экран от JOIN[6] до сюда
    if t < T_KO_MID:
        fr = C.kb(koi_photo(), t - t0, zoom=0.08, size=(560, 560), dur=16.0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Китай"),
                 S.map_panel((1150, 505, 666, 270), t - t0, "China", 116.4074, 39.9042, 10.0, point=(116.4074, 39.9042), label="Китай")]
        chips = S.chips_by_cues(CH, [("Пишет", "Financial Times"), ("Потрачено", "от 15 миллионов долларов")],
                                 t, [T_KO_FT, T_KO_15M])
        return wide(t, t0, fr, "Китай · коллекционные карпы кои", right, chips, box=(330, 110, 560, 560))
    k = entry(t, T_KO_MID, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Её наблюдение"),
              rows_by_cues((1306, 180, 500, 140), [("Другие", "коллекционируют яхты и картины")], t, [T_KO_MID + 0.3], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_KO_MID)


ev(T_KO_POND, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: колокола Ла-Гарнаш (Франция) — без видео, фото
def sc16(t):
    img = olga_frame(t, lt=("Жители сохранили ночной звон колоколов", "726 ударов за ночь, Ла-Гарнаш", "Сюжет 8 · Франция"), lt_k=lt_after(t, 7))
    return stinger(img, t, 7)


ev(T_GN_TOWN, "swoosh", -16); ev(T_GN_1942, "click", -20)

_GN = {}


def garnache_photo():
    if "full" not in _GN:
        _GN["full"] = C.foto("garnache_eglise.jpg")
    return _GN["full"]


T_GN_MID = T_GN_VOTE + 6.0


def sc17(t):
    t0 = T_GN_TOWN   # стинг sc16 держит экран от JOIN[7] до сюда
    if t < T_GN_MID:
        fr = C.kb(garnache_photo(), t - t0, zoom=0.08, size=(900, 550), dur=18.0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Ла-Гарнаш · Франция"),
                 S.map_panel((1150, 505, 666, 270), t - t0, "France", -1.7857, 46.8872, 6.0, point=(-1.7857, 46.8872), label="Ла-Гарнаш")]
        chips = S.chips_by_cues(CH, [("Ударов за ночь", "726"), ("Традиция", "с 1942 года"), ("На референдуме", "75% — сохранить")],
                                 t, [T_GN_TOWN, T_GN_1942, T_GN_VOTE])
        return wide(t, t0, fr, "Ла-Гарнаш · колокольня церкви", right, chips, box=(S.SAFE_X, 110, 900, 550))
    k = entry(t, T_GN_MID, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её вопрос"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Большинство", "75% услышали"), ("А остальные 25%", "просто подстраивайтесь?")],
                           t, [T_GN_MID + 0.3, T_GN_MID + 8.0], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_GN_MID)


ev(T_GN_VOTE, "tick", -20)

# ────────────────────────────────────────────────────────────── сюжет 9: ИИ по имени Эмма (последний)
def sc18(t):
    img = olga_frame(t, lt=("ИИ не осилил букву «А» сто раз", "нейросеть по имени Эмма", "Сюжет 9"), lt_k=lt_after(t, 9))
    return stinger(img, t, 9)


ev(T_AI_NAME, "swoosh", -16); ev(T_AI_TASK, "click", -20)

T_AI_VIDEO_END = T_AI_NAME + 13.0


def sc19(t):
    t0 = T_AI_NAME   # стинг sc18 держит экран от JOIN[9] до сюда
    fr = V("ai_emma_breaks.mov", 0.0, (498, 788), CROP_AI, src_end=13.3).at(t - t0)
    chips = S.chips_by_cues(CH, [("Задание", "повторить букву «А» 100 раз"), ("Итог", "нейросеть «сломалась»")],
                             t, [T_AI_TASK, T_AI_GLITCH])
    return vbox(t, t0, fr, "Нейросеть по имени Эмма не справилась", (711, 125, 498, 788), chips=chips)


def sc19b(t):
    return olga_frame(t)


ev(T_AI_GLITCH, "tick", -20)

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
    (JOIN[8], sc02), (T_AT_GIANT, sc03), (T_AT_DELETE, sc03b),
    (JOIN[4], sc04), (T_TS_VIDEO, sc05),
    (JOIN[1], sc06), (T_BL_CITY, sc07), (T_BL_VIDEO_END, sc07b),
    (JOIN[2], sc08), (T_FR_AIRPORT, sc09), (T_FR_VIDEO_END, sc09b),
    (JOIN[3], sc10), (T_TH_STEAL, sc11), (T_TH_VIDEO_END, sc11b),
    (JOIN[5], sc12), (T_CT_GUY, sc13), (T_CT_VIDEO_END, sc13b),
    (JOIN[6], sc14), (T_KO_FT, sc15),
    (JOIN[7], sc16), (T_GN_TOWN, sc17),
    (JOIN[9], sc18), (T_AI_NAME, sc19), (T_AI_VIDEO_END, sc19b),
    (OUTRO, sc20),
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
CLIP_AUDIO = []   # родной звук вставок — проверка на слух/расшифровкой отложена на финальную полировку (Fable)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
