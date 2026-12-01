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

ПОРЯДОК СЮЖЕТОВ — порядок её записи, 1→9 (его слово 01.12.2026 вечером). Моя перестановка «видео вперёд» (правило 30.11
было про ТОТ выпуск, где половина сюжетов шла без видео) — ошибка, снята: «почему не взял за основу озвучку».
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
ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9]   # порядок = порядок её записи (его слово 01.12.2026 вечером: «почему не взял за основу озвучку»)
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
T_BL_ARG = q("bl_arg", "аргументы как видеть", T_BL_VAN)
T_BL_WEIGHT = q("bl_weight", "когда у тебя вес", T_BL_ARG)
T_BL_LOOK = q("bl_look", "какой настойчивый посмотрите", T_BL_WEIGHT)   # «посмотрите» — видео обязано идти (его слово 01.12)
T_BL_VOTE = q("bl_vote", "я проголосовал следующий", T_BL_LOOK)

# ── сюжет 2: чемоданы на багажной тележке (аэропорт, Франция)
S2 = q("s2", "а во франции чемоданам устроили", T_BL_VOTE)
T_FR_AIRPORT = q("fr_airport", "в одном из французских аэропортов", S2)
T_FR_BAGGAGE = q("fr_baggage", "разгрузку в огожа", T_FR_AIRPORT)
T_FR_SALTO = q("fr_salto", "крутое сальто", T_FR_BAGGAGE)
T_FR_PRINCIPLE = q("fr_principle", "главным принцип", T_FR_SALTO)
T_FR_TICKET = q("fr_ticket", "в стоимость авиабилета", T_FR_PRINCIPLE)
T_FR_GLAD = q("fr_glad", "в пору радоваться", T_FR_TICKET)

# ── сюжет 3: макаки воруют вещи за бананы (Таиланд)
S3 = q("s3", "обещала что обезьяны освоили", T_FR_TICKET)
T_TH_STEAL = q("th_steal", "макаки воруют айфоны", S3)
T_TH_BACKPACK = q("th_backpack", "рюкзаки туристов", T_TH_STEAL)
T_TH_TRADE = q("th_trade", "обменивают свою добычу", T_TH_BACKPACK)
T_TH_PRICE = q("th_price", "свои расценки имеются", T_TH_TRADE)
T_TH_BONUS = q("th_bonus", "премия полагается", T_TH_PRICE)
T_TH_CLIENT = q("th_client", "клиент имеется приступаем", T_TH_BONUS)   # она комментирует кадры — второй заход клипа
T_TH_LOOK = q("th_look", "посмотрите какие целеустремленные", T_TH_CLIENT)
T_TH_ISLAND = q("th_island", "туристы сталкиваются на островах", T_TH_LOOK)
T_TH_QUESTION = q("th_question", "предприниматели уже поделили", T_TH_ISLAND)

# ── сюжет 4: робот Tesla — молоток и шпаклёвка
S4 = q("s4", "роботы никогда не заменят", T_TH_ISLAND)
T_TS_VIDEO = q("ts_video", "появилось видео на котором", S4)
T_TS_NAIL = q("ts_nail", "забивает гвозди", T_TS_VIDEO)
T_TS_MASK = q("ts_mask", "илона пмаск", T_TS_NAIL)
T_TS_LATE = q("ts_late", "на три часа", T_TS_MASK)
T_TS_WATCH = q("ts_watch", "наблюдаем за еще одной", T_TS_LATE)   # «наблюдаем» — шпаклёвка стартует здесь, не на «шпатель»
T_TS_PLASTER = q("ts_plaster", "а тут уже и за шпатль", T_TS_WATCH)
T_TS_CEIL = q("ts_ceil", "деловито шпаклюет потолок", T_TS_PLASTER)
T_TS_LIGHT = q("ts_light", "обыграем светом", T_TS_CEIL)

# ── сюжет 5: кот-«гвардеец»
S5 = q("s5", "у каждого в доме свои", T_TS_CEIL)
T_CT_GUY = q("ct_guy", "этот очаровательный товарищ", S5)
T_CT_MARCH = q("ct_march", "правый фланг проверил", T_CT_GUY)
T_CT_OWNER = q("ct_owner", "по словам хозяйки", T_CT_MARCH)
T_CT_PATROL = q("ct_patrol", "патрулирует дом", T_CT_OWNER)
T_CT_SERVICE = q("ct_service", "не мешайте несению", T_CT_PATROL)   # «гражданочка, не мешайте» — хозяйка в кадре, второй заход
T_CT_CUTE = q("ct_cute", "какая же прелесть", T_CT_SERVICE)
T_CT_PAYOK = q("ct_payok", "хозяйка выдает", T_CT_CUTE)

# ── сюжет 6: карпы кои за миллионы (Китай) — без видео, фото
S6 = q("s6", "а вы готовы заплатить за рыбку", T_CT_SERVICE)
T_KO_FT = q("ko_ft", "как сообщает financial times", S6)
T_KO_CHEN = q("ko_chen", "предприниматель панжи чен", T_KO_FT)
T_KO_15M = q("ko_15m", "15 миллионов долларов", T_KO_CHEN)
T_KO_LOOK = q("ko_look", "вы только посмотрите какие", T_KO_15M)
T_KO_POND = q("ko_pond", "плавающими в пруду", T_KO_15M)

# ── сюжет 7: колокола Ла-Гарнаш (Франция) — без видео, фото колокольни
S7 = q("s7", "под вашими окнами раздается", T_KO_POND)
T_GN_TOWN = q("gn_town", "для гарнаж похоже заснуть", S7)
T_GN_1942 = q("gn_1942", "с 1942 года", T_GN_TOWN)
T_GN_MAN = q("gn_man", "однако одному из местных", T_GN_1942)
T_GN_AUTH = q("gn_auth", "местные власти решили", T_GN_MAN)
T_GN_VOTE = q("gn_vote", "проголосовавших высказали за сохранение", T_GN_AUTH)

# ── сюжет 8: Чили — геоглиф «Гигант Атакамы»
S8 = q("s8", "в чили задержали 14", T_GN_VOTE)
T_AT_HILL = q("at_hill", "забрались на холд", S8)   # raw whisper «холд»; видео стартует здесь (люди с флагом на холме)
T_AT_GIANT = q("at_giant", "гигант атакамы", T_AT_HILL)
T_AT_86M = q("at_86m", "86 метров", T_AT_GIANT)
T_AT_DELETE = q("at_delete", "видео поспешили удалить", T_AT_86M)
T_AT_ARREST = q("at_arrest", "задержали по подозрению", T_AT_DELETE)
T_AT_RESPECT = q("at_respect", "приезжая в чужую страну", T_AT_ARREST)
T_AT_PHOTO = q("at_photo", "в погоне за эффектными", T_AT_RESPECT)

# ── сюжет 9: ИИ по имени Эмма
S9 = q("s9", "искусственный интеллект готовится захватить", T_AT_ARREST)
T_AI_NAME = q("ai_name", "по имени эмма", S9)
T_AI_TASK = q("ai_task", "повторить букву а 100 раз", T_AI_NAME)
T_AI_LISTEN = q("ai_listen", "вы только послушайте", T_AI_TASK)   # зовёт слушать — у вставки свой звук, не тишина
T_AI_GLITCH = q("ai_glitch", "винтик сломался", T_AI_LISTEN)
T_AI_EARLY = q("ai_early", "рановато нам переживать", T_AI_GLITCH)
T_AI_ALPHA = q("ai_alpha", "им с алфавитом", T_AI_EARLY)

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
    9: (S9, "ИИ не осилил 100 раз повторить букву «А»", "нейросеть Эмма"),
}
STORIES = []
for _old in ORDER:
    _s, _title, _place = _ST[_old]
    _t0 = JOIN[_old]
    STORIES.append((_t0, _title, _place, 2.4 + (_s - _t0)))
    ev(_t0, "whoosh", -14)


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
    img = olga_frame(t, lt=("Туристов задержали на геоглифе", "«Гигант Атакамы», пустыня Атакама", kick(8, "Чили")), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(T_AT_GIANT, "swoosh", -16); ev(T_AT_86M, "click", -20)


def sc03(t):
    """клип 48 с: люди с флагом на холме → сплит с аэросъёмкой; идёт с «забрались на холм» до «видео удалили» (29 с)"""
    t0 = T_AT_HILL   # стинг sc02 держит экран от JOIN[8] до сюда (5,9 с ≥ dur+0,6)
    fr = V("chile_atacama_news.mov", 0.0, (1000, 542), CROP_CHILE, src_end=36.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Чили · теленовость"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Chile", -69.95, -19.60, 9.0, point=(-69.95, -19.60), label="Атакама")]
    chips = S.chips_by_cues(CH, [("Задержаны", "14 французских туристов"), ("Гигант Атакамы", "рисунок высотой 86 метров"),
                                  ("Сняли на видео", "спонсоры выложили в сеть")],
                             t, [t0 + 0.3, T_AT_86M, T_AT_86M + 7.0])
    return wide(t, t0, fr, "Чили · задержание на геоглифе", right, chips, box=(S.SAFE_X, 110, 1000, 542))


ev(T_AT_DELETE, "tick", -20)


_AT = {}


def at_photo(n):
    if n not in _AT:
        _AT[n] = C.foto("atacama_giant_%d.jpg" % n)
    return _AT[n]


def sc03b(t):
    """развязка — его аэрофото геоглифа двумя планами (6 + 9 с), затем её мораль панелью (ни один план не дольше 15 с)"""
    t0 = T_AT_DELETE
    if t < T_AT_ARREST:
        fr = C.kb(at_photo(1), t - t0, zoom=0.08, size=(1000, 560), dur=8.0)
        right = [S.panel(S.RPANEL, entry(t, t0, 0.5), title="Аэросъёмка геоглифа"),   # без карты — панель выше (заголовок 445), строки с 505
                 rows_by_cues((1160, 505, 650, 230), [("Ролик", "привлёк внимание властей"), ("Удалили", "но было поздно")],
                              t, [t0 + 0.3, t0 + 3.0], px=20, label_px=14)]
        chips = S.chips_by_cues(CH, [("Видео", "удалили, но было поздно")], t, [t0 + 0.5])
        return wide(t, t0, fr, "Пустыня Атакама · вид сверху", right, chips, box=(S.SAFE_X, 110, 1000, 560))
    if t < T_AT_RESPECT:
        fr = C.kb(at_photo(2), t - T_AT_ARREST, zoom=0.10, size=(1000, 560), dur=11.0)
        right = [S.panel(S.RPANEL, entry(t, T_AT_ARREST, 0.5), title="Задержаны все 14"),
                 rows_by_cues((1160, 505, 650, 230), [("Подозрение", "повреждение памятника"), ("Незнание закона", "не освобождает")],
                              t, [T_AT_ARREST + 0.3, T_AT_ARREST + 5.0], px=20, label_px=14)]
        chips = S.chips_by_cues(CH, [("Подозрение", "повреждение памятника")], t, [T_AT_ARREST + 0.5])
        return wide(t, T_AT_ARREST, fr, "Пустыня Атакама · другой ракурс", right, chips, box=(S.SAFE_X, 110, 1000, 560))
    k = entry(t, T_AT_RESPECT, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её вывод"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Незнание закона", "не освобождает от ответственности"), ("В погоне за кадрами", "можно получить судимость")],
                           t, [T_AT_RESPECT + 0.3, T_AT_PHOTO], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_AT_RESPECT)


ev(T_AT_ARREST, "click", -20); ev(T_AT_RESPECT, "tick", -20); ev(T_AT_PHOTO, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: робот Tesla
def sc04(t):
    img = olga_frame(t, lt=("Робот Tesla забивает гвозди и шпаклюет", "обучают строительным работам", kick(4, "США")), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(T_TS_VIDEO, "swoosh", -16); ev(T_TS_NAIL, "click", -20)

TS_BOX = (690, 90, 460, 840)


# клипы Tesla КОРОТКИЕ: 14,7 и 14,1 с (в таблице промера 24.00 — это fps, не секунды; поймано ручной сверкой 01.12).
# Её «посмотрите, как приноровился» (231–236) и «посмотрите, как шпаклюет… на коленочке» (264–276) — позже конца
# клипов на обычной скорости → замедление ×0,7 (≥0,5 — рывка нет), 14,7/0,7 = 21 с и 14,1/0,7 = 20,1 с
T_TS_HAMMER_END = T_TS_VIDEO + 20.8
T_TS_PLASTER_END = T_TS_WATCH + 20.0


def sc05(t):
    """молоток (клип 24 с) → панель «чему ещё научить» → шпаклёвка (клип 23,5 с с «наблюдаем») → панель «обыграем светом»"""
    if t < T_TS_HAMMER_END:
        t0 = T_TS_VIDEO
        fr = V("tesla_hammer.mp4", 0.0, (460, 840), speed=0.7, src_end=14.7).at(t - t0)
        chips = S.chips_by_cues(CH, [("Инструмент", "обычный молоток"), ("Посмотрите", "по пальцам не попадает"),
                                      ("Илон Маск", "осталось научить большему")], t, [T_TS_NAIL, T_TS_NAIL + 2.5, T_TS_MASK])
        return vbox(t, t0, fr, "США · робот Tesla забивает гвозди", TS_BOX, chips=chips)
    if t < T_TS_WATCH:
        k = entry(t, T_TS_HAMMER_END, 0.5)
        layers = [S.panel((1276, 110, 560, 300), k, title="Чему ещё научить"),
                  rows_by_cues((1306, 180, 500, 220),
                               [("Обои, плитка, сантехника", "для полной достоверности"), ("Опаздывать на три часа", "и говорить «хозяюшка…»")],
                               t, [T_TS_HAMMER_END + 0.3, T_TS_LATE], px=20, label_px=15)]
        return flash_in(olga_frame(t, *layers), t, T_TS_HAMMER_END)
    if t < T_TS_PLASTER_END:
        t0 = T_TS_WATCH
        fr = V("tesla_plaster.mp4", 0.0, (460, 840), speed=0.7, src_end=14.1).at(t - t0)
        chips = S.chips_by_cues(CH, [("Дальше", "взялся за шпатель"), ("Посмотрите", "деловито шпаклюет потолок")],
                                 t, [T_TS_PLASTER, T_TS_CEIL])
        return vbox(t, t0, fr, "США · робот Tesla шпаклюет стену", TS_BOX, chips=chips)
    k = entry(t, T_TS_PLASTER_END, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Шанс для мастеров"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Роботы не умеют", "«кривизну стен обыграем светом»"), ("Значит", "у наших мастеров есть шансы")],
                           t, [T_TS_PLASTER_END + 0.3, T_TS_LIGHT + 2.0], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_TS_PLASTER_END)


ev(T_TS_MASK, "tick", -20); ev(T_TS_WATCH, "swoosh", -16); ev(T_TS_CEIL, "click", -20); ev(T_TS_LIGHT, "tick", -20)

# ────────────────────────────────────────────────── сюжет 1: бык против фургона (Севилья)
def sc06(t):
    img = olga_frame(t, lt=("Бык протаранил фургон партии", "в день выборов, Севилья", kick(1, "Испания")), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(T_BL_CITY, "swoosh", -16); ev(T_BL_VAN, "click", -20)

T_BL_VIDEO_END = T_BL_CITY + 24.0   # клип 24,6 с — короче сюжета; на «посмотрите» (T_BL_LOOK) второй заход с 8-й секунды


def sc07(t):
    t0 = T_BL_CITY   # стинг sc06 держит экран от JOIN[1] до сюда — хватает времени на шторку+нижнюю треть
    fr = V("bull_psoe_van.mp4", 0.0, (1000, 562), src_end=24.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Севилья · Испания"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Spain", -5.9845, 37.3886, 7.0, point=(-5.9845, 37.3886), label="Севилья")]
    chips = S.chips_by_cues(CH, [("День", "выборы, у избирательного участка"), ("Пострадал", "фургон партии ПСОЕ")],
                             t, [T_BL_CITY, T_BL_VAN])
    return wide(t, t0, fr, "Севилья · бык против фургона", right, chips, box=(S.SAFE_X, 110, 1000, 562))


def sc07b(t):
    """между заходами клипа — её шутка про вес и рога, панель справа"""
    t0 = T_BL_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её комментарий"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Аргументы", "весьма весомы"), ("Вес и рога", "красноречие не требуется")],
                           t, [T_BL_ARG, T_BL_WEIGHT], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc07c(t):
    """«посмотрите, до последнего отстаивает» → второй заход: последние удары и уход быка под «я проголосовал, следующий»"""
    t0 = T_BL_LOOK
    fr = V("bull_psoe_van.mp4", 8.0, (1000, 562), src_end=24.6).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Севилья · повтор"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Spain", -5.9845, 37.3886, 7.0, point=(-5.9845, 37.3886), label="Севилья")]
    chips = S.chips_by_cues(CH, [("Настойчивый", "до последнего отстаивает позицию"), ("Голос подан", "«следующий!»")],
                             t, [t0 + 0.3, T_BL_VOTE])
    return wide(t, t0, fr, "Севилья · контрольный аргумент", right, chips, box=(S.SAFE_X, 110, 1000, 562))


ev(T_BL_ARG, "tick", -20); ev(T_BL_LOOK, "swoosh", -16); ev(T_BL_VOTE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: чемоданы в аэропорту (Франция)
def sc08(t):
    img = olga_frame(t, lt=("Чемоданы кувыркаются на тележке", "аэропорт, Франция", kick(2, "Франция")), lt_k=lt_after(t, 2))
    return stinger(img, t, 2)


ev(T_FR_AIRPORT, "swoosh", -16); ev(T_FR_BAGGAGE, "click", -20)

T_FR_VIDEO_END = T_FR_AIRPORT + 23.0


def sc09(t):
    t0 = T_FR_AIRPORT   # стинг sc08 держит экран от JOIN[2] до сюда
    fr = V("airport_luggage.mp4", 0.0, (444, 788), src_end=23.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Франция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "France", 2.5479, 49.0097, 7.0, point=(2.5479, 49.0097), label="Франция")]
    chips = S.chips_by_cues(CH, [("Снято", "в одном из аэропортов"), ("Колёсики", "в самостоятельное путешествие"),
                                  ("Принцип", "«не моё — не жалко»")], t, [T_FR_AIRPORT, T_FR_SALTO, T_FR_PRINCIPLE])
    return vbox(t, t0, fr, "Франция · разгрузка багажа", (684, 125, 444, 788), right=right, chips=chips)


def sc09b(t):
    """клип закончился — её рассуждение про авиабилет и аттракцион, панель справа"""
    t0 = T_FR_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Аттракцион в цене билета"),
              rows_by_cues((1306, 180, 500, 220),
                           [("В стоимость билета", "входит аттракцион для чемодана"), ("Радоваться", "что чемодан вообще прилетел")],
                           t, [T_FR_TICKET, T_FR_GLAD], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_FR_TICKET, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: макаки воруют вещи (Таиланд)
def sc10(t):
    img = olga_frame(t, lt=("Макаки воруют у туристов вещи", "меняют добычу на бананы, Таиланд", kick(3, "Таиланд")), lt_k=lt_after(t, 3))
    return stinger(img, t, 3)


ev(T_TH_STEAL, "swoosh", -16); ev(T_TH_BACKPACK, "click", -20)

T_TH_VIDEO_END = T_TH_STEAL + 9.0       # первый заход: макака на рюкзаке мужчины (0–9 с клипа)
T_TH_VIDEO2_END = T_TH_CLIENT + 14.5    # второй заход на «клиент имеется… гражданочка»: макака и женщина с сумкой (7–21,9 с)
TH_BOX = (S.SAFE_X, 150, 608, 532)


def sc11(t):
    t0 = T_TH_STEAL   # стинг sc10 держит экран от JOIN[3] до сюда
    fr = V("macaque_backpack.mp4", 0.0, (608, 532), src_end=9.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Таиланд"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Thailand", 98.7784, 7.7407, 8.0, point=(98.7784, 7.7407), label="Пхи-Пхи")]
    chips = S.chips_by_cues(CH, [("Воруют", "очки, деньги, телефоны")], t, [T_TH_BACKPACK])
    return wide(t, t0, fr, "Таиланд · макаки-карманники", right, chips, box=TH_BOX)


def sc11b(t):
    """факты про расценки — ведущая в кадре, панель справа"""
    t0 = T_TH_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Расценки макак"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Добычу меняют", "на бананы у местных"), ("Тариф", "за каждый трофей — банан"),
                            ("Ценная добыча", "ещё и премия")],
                           t, [t0 + 0.3, T_TH_PRICE, T_TH_BONUS], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc11c(t):
    """она комментирует кадры («клиент имеется… гражданочка… посмотрите») — второй заход клипа с 7-й секунды"""
    t0 = T_TH_CLIENT
    fr = V("macaque_backpack.mp4", 7.0, (608, 532), src_end=21.9).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Таиланд · «клиент имеется»"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Thailand", 98.7784, 7.7407, 8.0, point=(98.7784, 7.7407), label="Пхи-Пхи")]
    chips = S.chips_by_cues(CH, [("Гражданочка", "мы с вами ещё не закончили"), ("Сотрудники", "ни минуты без дела")],
                             t, [t0 + 5.0, T_TH_LOOK])
    return wide(t, t0, fr, "Таиланд · за работой", right, chips, box=TH_BOX)


def sc11d(t):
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
def sc12(t):
    img = olga_frame(t, lt=("Кот «патрулирует» дом как гвардеец", "ежедневный обход комнат", kick(5)), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(T_CT_GUY, "swoosh", -16); ev(T_CT_MARCH, "click", -20)

T_CT_VIDEO_END = T_CT_GUY + 11.5        # первый заход: марш по комнате (0–11,5 с)
T_CT_VIDEO2_END = T_CT_SERVICE + 6.0    # второй заход на «гражданочка, не мешайте»: кот и хозяйка (11,5–17,5 с; «ByeBye!» с ~18 с не берём)
CT_BOX = (S.SAFE_X, 110, 1000, 562)


def sc13(t):
    t0 = T_CT_GUY   # стинг sc12 держит экран от JOIN[5] до сюда
    fr = V("cat_patrol.mp4", 0.0, (1000, 562), src_end=11.5).at(t - t0)
    chips = S.chips_by_cues(CH, [("Раз-два", "правый фланг, левый фланг"), ("Походочка", "настоящий гвардеец")],
                             t, [T_CT_MARCH, T_CT_MARCH + 5.0])
    return wide(t, t0, fr, "Видео · кот на «патрулировании»", chips=chips, box=CT_BOX)


def sc13b(t):
    t0 = T_CT_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Несение службы"),
              rows_by_cues((1306, 180, 500, 220),
                           [("По словам хозяйки", "патрулирует дом ежедневно"), ("Не отвлекают", "ни мячик, ни еда")],
                           t, [t0 + 0.4, T_CT_PATROL + 3.5], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc13c(t):
    """«гражданочка, не мешайте несению службы» — хозяйка в кадре, второй заход клипа"""
    t0 = T_CT_SERVICE
    fr = V("cat_patrol.mp4", 11.5, (1000, 562), src_end=17.5).at(t - t0)
    chips = S.chips_by_cues(CH, [("Гражданочка", "не мешайте несению службы")], t, [t0 + 0.3])
    return wide(t, t0, fr, "Видео · «продолжаем патрулирование»", chips=chips, box=CT_BOX)


def sc13d(t):
    t0 = T_CT_VIDEO2_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Какая прелесть"),
              rows_by_cues((1306, 180, 500, 140), [("Надеемся", "хозяйка выдаёт паёк за службу")], t, [t0 + 0.4], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_CT_OWNER, "tick", -20); ev(T_CT_SERVICE, "swoosh", -16); ev(T_CT_PAYOK, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: карпы кои (Китай) — без видео, фото
def sc14(t):
    img = olga_frame(t, lt=("Коллекционеры скупают карпов за миллионы", "декоративные кои, Китай", kick(6, "Китай")), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(T_KO_FT, "swoosh", -16); ev(T_KO_15M, "click", -20)

_KOI = {}


def koi_photo(plan="full"):
    """его фото 868×868: общий план → крупно (ни один план не дольше 15 с)"""
    if plan not in _KOI:
        im = C.foto("koi_fish.jpg")
        _KOI[plan] = im if plan == "full" else im.crop((120, 160, 760, 700))
    return _KOI[plan]


T_KO_MID = T_KO_15M + 7.0
KO_BOX = (330, 110, 560, 560)


# «Карпов нельзя было живых найти?» (его слово 01.12.2026 вечером) — найдено: аукцион Sakai Fish Farm 2018 (Япония, та
# самая рыба-рекорд), 1080p, вырезка 30–170 с оригинала без перекодирования (koi_auction.mp4, таймкоды = оригинал − 30).
# Знак «KOI PARTNER» в правом верхнем углу и текст первых секунд срезаны кропом; «Movie by Ying N Wei» (25–34 с ориг.) не берём.
# Отрезки: 106–125 — толпа коллекционеров снимает рыбу в тазу на телефоны; 28–60 — рыба крупно в синем тазу, руки.
CROP_KOI = (0.0, 0.13, 0.84, 1.0)   # 1613×940 → окно 1000×583
KO_BOX = (S.SAFE_X, 110, 1000, 583)


def sc15(t):
    t0 = T_KO_FT   # стинг sc14 держит экран от JOIN[6] до сюда
    if t < T_KO_CHEN:            # коллекционеры с телефонами вокруг таза (11,7 с)
        fr = V("koi_auction.mp4", 106.0, (1000, 583), CROP_KOI, src_end=125.0).at(t - t0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Аукцион кои · Япония"),
                 S.map_panel((1150, 505, 666, 270), t - t0, "China", 116.4074, 39.9042, 10.0, point=(116.4074, 39.9042), label="Китай")]
        chips = S.chips_by_cues(CH, [("Пишет", "Financial Times"), ("Скупают", "японских карпов кои")], t, [T_KO_FT, T_KO_FT + 5.0])
        return wide(t, t0, fr, "Аукцион · коллекционеры у таза с кои", right, chips, box=KO_BOX)
    if t < T_KO_POND:            # рыба крупно в тазу (18,3 с) — «посмотрите, какие красавцы», «миллионы в пруду»
        fr = V("koi_auction.mp4", 28.0, (1000, 583), CROP_KOI, src_end=60.0).at(t - T_KO_CHEN)
        right = [S.panel(S.RPANEL, entry(t, T_KO_CHEN, 0.5), title="Панжи Чен · заводчик"),
                 rows_by_cues((1160, 505, 650, 230), [("Один из крупнейших", "заводчиков кои в Китае"), ("Вложил", "не менее 15 миллионов долларов")],
                              t, [T_KO_CHEN + 0.3, T_KO_15M], px=20, label_px=14)]
        chips = S.chips_by_cues(CH, [("Посмотрите", "какие красавцы"), ("Миллионы", "плавают в пруду")], t, [T_KO_LOOK, T_KO_POND - 3.0])
        return wide(t, T_KO_CHEN, fr, "Аукцион · рыба-рекорд крупно", right, chips, box=KO_BOX)
    k = entry(t, T_KO_POND, 0.5)
    layers = [S.panel((1276, 110, 560, 220), k, title="Её наблюдение"),
              rows_by_cues((1306, 180, 500, 220), [("Спать спокойно", "с миллионами в пруду — не смогла бы"), ("Вдруг", "соседский кот придёт на рыбалку")],
                           t, [T_KO_POND + 0.3, T_KO_POND + 5.5], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_KO_POND)


ev(T_KO_POND, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: колокола Ла-Гарнаш (Франция) — без видео, фото
def sc16(t):
    img = olga_frame(t, lt=("Жители сохранили ночной звон колоколов", "726 ударов за ночь, Ла-Гарнаш", kick(7, "Франция")), lt_k=lt_after(t, 7))
    return stinger(img, t, 7)


ev(T_GN_TOWN, "swoosh", -16); ev(T_GN_1942, "click", -20)

_GN = {}


def garnache_photo(plan="full"):
    """фото церкви 1600×1066 (Wikimedia CC BY-SA): общий план → колокольня крупно"""
    if plan not in _GN:
        im = C.foto("garnache_eglise.jpg")
        _GN[plan] = im if plan == "full" else im.crop((760, 0, 1460, 560))
    return _GN[plan]


T_GN_MID = T_GN_VOTE + 6.0
CROP_BELLS = (0.0, 0.15, 0.80, 0.86)   # bells_report.mp4 (France 3, 1920×1080): знак france·tv справа сверху, чайрон и «13H» снизу → 1536×767
GN_BOX = (S.SAFE_X, 110, 1000, 500)


def sc17(t):
    t0 = T_GN_TOWN   # стинг sc16 держит экран от JOIN[7] до сюда
    # Видео вместо фото (его слово 01.12 вечером: «ещё у какой-то нету» — найден репортаж France 3 «13H», 1080p,
    # bells_report.mp4 = оригинал 75–130 с без перекодирования, таймкоды = оригинал − 75). Берём только натуру:
    # ночной городок 44–51,5, колокола и механизм в башне 36–43,5, мэрия + лист итогов «558 / 74,8 %» 5,5–14,5.
    # Ведущий в студии, интервью жителей — не берём. Знак france·tv (правый верх), чайрон и «13H» (низ) — кропом.
    if t < T_GN_1942:            # ночной Ла-Гарнаш ×0,65 (7,5 с → 11,5 с): «726 ударов за ночь, каждые 15 минут, круглосуточно»
        fr = V("bells_report.mp4", 44.0, (1000, 500), CROP_BELLS, speed=0.65, src_end=51.5).at(t - t0)
        right = [S.panel(RP, entry(t, t0, 0.5), title="Ла-Гарнаш · Франция"),
                 S.map_panel((1150, 505, 666, 270), t - t0, "France", -1.7857, 46.8872, 6.0, point=(-1.7857, 46.8872), label="Ла-Гарнаш")]
        chips = S.chips_by_cues(CH, [("Ударов за ночь", "726"), ("Звонят", "каждые 15 минут, круглосуточно")],
                                 t, [T_GN_TOWN, T_GN_TOWN + 5.5])
        return wide(t, t0, fr, "Ла-Гарнаш · ночью", right, chips, box=GN_BOX)
    if t < T_GN_AUTH:            # колокола в башне ×0,58 (7,5 с → 12,9 с): «традиция с 1942… один житель против»
        fr = V("bells_report.mp4", 36.0, (1000, 500), CROP_BELLS, speed=0.57, src_end=43.5).at(t - T_GN_1942)
        right = [S.panel(S.RPANEL, entry(t, T_GN_1942, 0.5), title="Спор о звоне"),
                 rows_by_cues((1160, 505, 650, 230), [("Традиция", "с 1942 года, шесть колоколов"), ("Один житель", "против ночного звона")],
                              t, [T_GN_1942 + 0.3, T_GN_MAN], px=20, label_px=14)]
        chips = S.chips_by_cues(CH, [("Выступил", "за прекращение ночного звона")], t, [T_GN_MAN + 1.5])
        return wide(t, T_GN_1942, fr, "Ла-Гарнаш · шесть колоколов", right, chips, box=GN_BOX)
    if t < T_GN_VOTE:            # мэрия и лист итогов ×0,9 (6,5 с → 7,2 с): «власти вынесли на голосование»
        fr = V("bells_report.mp4", 8.0, (1000, 500), CROP_BELLS, speed=0.9, src_end=14.5).at(t - T_GN_AUTH)
        right = [S.panel(S.RPANEL, entry(t, T_GN_AUTH, 0.5), title="Решение властей"),
                 rows_by_cues((1160, 505, 650, 230), [("Вынесли", "на общее городское голосование"), ("Итог на листе", "558 голосов — 74,8 %")],
                              t, [T_GN_AUTH + 0.3, T_GN_AUTH + 3.5], px=20, label_px=14)]
        return wide(t, T_GN_AUTH, fr, "Ла-Гарнаш · итоги голосования", right, None, box=GN_BOX)
    if t < T_GN_MID:             # итог — крупное число 75 % со счётчиком (O16), справа от лица
        k = seg(t, T_GN_VOTE, T_GN_VOTE + 1.6)
        return flash_in(olga_frame(t, S.big_number(75, "%", k, 1555, 400, px=170, label="за сохранение ночного звона")), t, T_GN_VOTE)
    k = entry(t, T_GN_MID, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её вопрос"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Большинство", "75% услышали"), ("А остальные 25%", "просто подстраивайтесь?")],
                           t, [T_GN_MID + 0.3, T_GN_MID + 8.0], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_GN_MID)


ev(T_GN_MAN, "tick", -20); ev(T_GN_AUTH, "click", -20); ev(T_GN_VOTE, "impact", -16)

# ────────────────────────────────────────────────────────────── сюжет 9: ИИ по имени Эмма (последний)
def sc18(t):
    img = olga_frame(t, lt=("ИИ не осилил букву «А» сто раз", "нейросеть по имени Эмма", kick(9)), lt_k=lt_after(t, 9))
    return stinger(img, t, 9)


ev(T_AI_NAME, "swoosh", -16); ev(T_AI_TASK, "click", -20)

T_AI_VIDEO = T_AI_TASK + 3.0        # клип 13,3 с: со сдвигом на 3 с накрывает и «вы только послушайте» (562), и «винтик сломался» (568)
T_AI_VIDEO_END = T_AI_VIDEO + 13.0


def sc19(t):
    t0 = T_AI_VIDEO   # стинг sc18 держит экран от JOIN[9] до сюда (19 с: «пока ИИ готовится захватить мир… Эмма… букву А»)
    fr = V("ai_emma_breaks.mov", 0.0, (498, 788), CROP_AI, src_end=13.3).at(t - t0)
    chips = S.chips_by_cues(CH, [("Задание", "повторить букву «А» 100 раз"), ("Послушайте", "«винтик сломался»")],
                             t, [t0 + 0.3, T_AI_LISTEN])
    return vbox(t, t0, fr, "Нейросеть по имени Эмма не справилась", (711, 125, 498, 788), chips=chips)


def sc19b(t):
    t0 = T_AI_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её вывод"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Рановато", "переживать, что ИИ заменит человека"), ("Совет нейросетям", "сначала разобраться с алфавитом")],
                           t, [t0 + 0.5, T_AI_ALPHA], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_AI_LISTEN, "click", -20); ev(T_AI_EARLY, "tick", -20); ev(T_AI_ALPHA, "tick", -20)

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
    (JOIN[8], sc02), (T_AT_HILL, sc03), (T_AT_DELETE, sc03b),
    (JOIN[4], sc04), (T_TS_VIDEO, sc05),
    (JOIN[1], sc06), (T_BL_CITY, sc07), (T_BL_VIDEO_END, sc07b), (T_BL_LOOK, sc07c),
    (JOIN[2], sc08), (T_FR_AIRPORT, sc09), (T_FR_VIDEO_END, sc09b),
    (JOIN[3], sc10), (T_TH_STEAL, sc11), (T_TH_VIDEO_END, sc11b), (T_TH_CLIENT, sc11c), (T_TH_VIDEO2_END, sc11d),
    (JOIN[5], sc12), (T_CT_GUY, sc13), (T_CT_VIDEO_END, sc13b), (T_CT_SERVICE, sc13c), (T_CT_VIDEO2_END, sc13d),
    (JOIN[6], sc14), (T_KO_FT, sc15),
    (JOIN[7], sc16), (T_GN_TOWN, sc17),
    (JOIN[9], sc18), (T_AI_VIDEO, sc19), (T_AI_VIDEO_END, sc19b),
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
CLIP_AUDIO = []


def ca(m0, m1, nm, ss, db=-30.0, avail=None):
    """родной звук вставки под голосом (его слово 29.11.2026, дефолт −30 дБ); мастер-время → время ролика"""
    if m1 <= m0 or not IN(m0):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


# Родной звук — только у вставок с «живым» звуком места: улица/толпа у быка, улица у макак. Эмма — её прямое «вы только послушайте»: звук ролика громче обычного (−22). Не кладём: airport_luggage
# (мем с подписями — вероятна музыка), cat_patrol (домашняя тишина/музыка), chile_atacama_news (испанская речь репортёра).
# На слух в облаке не проверено — его отсмотр покажет, уровни правятся сведением без пересчёта видео.
ca(T_BL_CITY, T_BL_VIDEO_END, "bull_psoe_van.mp4", 0.0, avail=24.0)
ca(T_BL_LOOK, JOIN[2], "bull_psoe_van.mp4", 8.0, avail=16.6)
# tesla_hammer/tesla_plaster идут ×0,7 — родной звук разъехался бы с картинкой (нужен atempo в zvuk/ через раннер), не кладём
ca(T_TH_STEAL, T_TH_VIDEO_END, "macaque_backpack.mp4", 0.0, avail=9.0)
ca(T_TH_CLIENT, T_TH_VIDEO2_END, "macaque_backpack.mp4", 7.0, avail=14.9)
ca(T_AI_VIDEO, T_AI_VIDEO_END, "ai_emma_breaks.mov", 0.0, -22.0, avail=13.3)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
