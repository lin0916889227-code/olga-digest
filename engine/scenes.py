#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 02-12: 8 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 заключённый спокойно вышел из тюрьмы в Индии через главный вход — india_prison_walkout.mp4
  (CCTV, 21,6 с, человек уходит по улице от ворот учреждения)
2 две индийские бабушки подарили внуку Lamborghini Aventador в Дубае — lambo_grandmothers.mov
  (видео из соцсетей, 78,7 с: переписка о цвете, бабушки в салоне, церемония открытия с конфетти)
3 ресторан на горнолыжном курорте Мерибель оштрафовали за отказ подавать бесплатную воду — meribel_water_fine.mov
  (французский телерепортаж, 40,2 с, с инфографикой по кадру)
4 бразильцы находят забытые деньги после обновления приложения банка Кайша — caixa_metropoles_report.mp4
  (телерепортаж канала Metrópoles, 112,9 с — заменил слабую запись экрана с блогером в кадре, найден 02.12.2026)
5 пилота лишили самолёта за провоз пива на Аляску, дело дошло до Верховного суда США — alaska_pilot_scotus.mov
  (репортаж ABC News, 27,3 с)
6 бойцы нацгвардии на Гавайях помогают выловить расплодившихся лягушек-коки — hawaii_coqui_frogs.mov
  (официальная съёмка ведомств, 47,3 с, ночная операция по отлову)
7 голосовой ИИ отказывается произносить имя «Иисус» — ai_jesus_refusal.mp4
  (демо-ролик Nuance Labs, 49,5 с — длительность почти точно покрывает весь сюжет, свой звук не глушим)
8 учёные вырастили ещё двух волчат с ДНК вымерших волков-ужасов (Colossal Biosciences) — dire_wolves_colossal.mov
  (новостная нарезка, 66,9 с)

Каждая сцена — (id, t0, fn); fn(t) получает МАСТЕР-время и рисует кадр 1920×1080.
Границы сцен — по фразам (core.cue, цитаты — ТОЧНО как услышал whisper, не выверенный текст).

ПОРЯДОК СЮЖЕТОВ — порядок её записи, 1→8, БЕЗ ИЗМЕНЕНИЙ (его слово 01.12.2026 вечером и повторено 02.12.2026:
«расположишь новости именно в том порядке, в котором идёт озвучка ведущего, ничего своего не меняй»).
У всех 8 сюжетов есть видео (его слово 01.12: «посмотрите» на экране должно совпадать с тем, что она комментирует).

Запись ведущей на этот раз — ОДИН непрерывный дубль со стыками ВНУТРИ (не между раздельно записанными
сюжетами): перед сюжетом 1 монтажного стыка нет вовсе (интро и сюжет 1 — одна фраза без паузы), поэтому
JOIN[1] — не физический стык, а просто точка, где начинается её шторка-отбивка (выбрана через ~0,5 с после
конца титульной фразы). Остальные 7 стыков — numpy-скан olga.mov (python3 proverka.py perehody):
57,53–59,30 / 90,93–92,00 / 140,63–142,30 / 193,33–195,10 / 267,93–269,60 / 315,43–317,10 / 359,73–361,50 —
по одному перед каждым из сюжетов 2–8. Восьмой найденный стык, 427,13–428,80, — ВНУТРИ сюжета 8, перед
её прощанием (как в прошлые дни) — в S.OLGA_HOLD, не JOIN.

Порядок = запись → реордер не нужен, OUT()/MASTER() тождественны (SEGMENTS = [(0, END)]), CUTS = [] (вырезов речи нет).
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Индия: заключённый, приговорённый к пожизненному, спокойно вышел из тюрьмы через главный вход",
    2: "ОАЭ: две индийские бабушки подарили внуку в Дубае Lamborghini Aventador цвета традиционного сари",
    3: "Франция: ресторан на курорте Мерибель оштрафовали на 10 тысяч евро за отказ подавать бесплатную воду",
    4: "Бразилия: после обновления приложения банка Кайша клиенты находят на счетах забытые деньги",
    5: "США: пилота лишили самолёта за провоз пива на Аляску — дело дошло до Верховного суда",
    6: "США: бойцы нацгвардии на Гавайях помогли выловить тысячи расплодившихся лягушек-коки",
    7: "Голосовой ИИ-ассистент упорно отказывается произносить имя «Иисус»",
    8: "США: учёные вырастили ещё двух волчат с ДНК вымерших волков-ужасов",
}
ORDER = [1, 2, 3, 4, 5, 6, 7, 8]   # порядок = порядок её записи, без изменений (его слово 01.12 и 02.12.2026)
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

END = C.master_dur()
CUTS = []             # сегодня вырезов речи нет
SEGMENTS = [(0.0, END)]   # порядок записи = порядок ролика, реордер не нужен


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
# все проверены скриптом check_cues.py — ни одна не упала на запасное время.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


TITLE = q("title", "подписывайтесь а я начинаю", 3)
JOIN1 = TITLE + 0.5   # не стык — просто точка начала отбивки сюжета 1 (стыка перед ним в записи нет)

# ── сюжет 1: заключённый вышел из тюрьмы (Индия)
S1 = q("s1", "ведь сколько усилий пришлось", TITLE)   # первые слова сюжета, не суть — отбивка короче
T_IN_INDIA = q("in_india", "а в индии оказывается все", S1)
T_IN_TIRED = q("in_tired", "я устал я выхожу", T_IN_INDIA)
T_IN_SENTENCE = q("in_sentence", "мужчина приговоренный к пожизненному", T_IN_TIRED)
T_IN_EXIT = q("in_exit", "через главный вход который", T_IN_SENTENCE)
T_IN_WAVE = q("in_wave", "помахал охраннику на прощание", T_IN_EXIT)
T_IN_SEARCH = q("in_search", "теперь беглезар разыскивает полиция", T_IN_WAVE)
T_IN_STAFF = q("in_staff", "сотрудников исправительного учреждения", T_IN_SEARCH)
T_IN_NOTICE = q("in_notice", "тюремщики за заключенными", T_IN_STAFF)
T_IN_SCARY = q("in_scary", "если бы не было так страшно", T_IN_NOTICE)

# ── сюжет 2: бабушки и Lamborghini (Дубай)
S2 = q("s2", "ну вот скажите мне", T_IN_SCARY)   # первые слова после стыка 57,53
T_LB_GIFT = q("lb_gift", "балуют ламборджени две индийские", S2)
T_LB_DUBAI = q("lb_dubai", "внуку в дубае роскошный", T_LB_GIFT)
T_LB_MODEL = q("lb_model", "причем даже цвет автомобиля", T_LB_DUBAI)
T_LB_COLOR = q("lb_color", "вдохновлен традиционными индейскими", T_LB_MODEL)
T_LB_CUTE = q("lb_cute", "вот это я понимаю бабушки", T_LB_COLOR)
T_LB_POCKET = q("lb_pocket", "по карманным расходам у них", T_LB_CUTE)
T_LB_RATES = q("lb_rates", "такие щедрые расценки", T_LB_POCKET)

# ── сюжет 3: ресторан в Мерибеле и штраф за воду (Франция)
S3 = q("s3", "даром за амбаром", T_LB_RATES)   # первые слова после стыка 90,93
T_ME_RESORT = q("me_resort", "горнолыжном курорте морибель", S3)
T_ME_REFUSE = q("me_refuse", "отказались бесплатно подавать", T_ME_RESORT)
T_ME_GREED = q("me_greed", "но жадность вылезла им боком", T_ME_REFUSE)
T_ME_BRAVE = q("me_brave", "неробкого десятка и потребовали", T_ME_GREED)
T_ME_FINE = q("me_fine", "прилетел штраф в размере", T_ME_BRAVE)
T_ME_LAW = q("me_law", "рестораны обязаны по просьбе", T_ME_FINE)
T_ME_PRICE = q("me_price", "бутылка воды стоит на", T_ME_LAW)
T_ME_BOTTLES = q("me_bottles", "тысячу бутылок надо продать", T_ME_PRICE)
T_ME_PRICEY = q("me_pricey", "дороговато я хочу вам сказать", T_ME_BOTTLES)

# ── сюжет 4: банк Кайша и забытые деньги (Бразилия)
S4 = q("s4", "помните то приятное ощущение", T_ME_PRICEY)
T_BR_JACKET = q("br_jacket", "старую куртку а в кармане", S4)
T_BR_EMOTION = q("br_emotion", "такие сейчас эмоции испытывают бразильцы", T_BR_JACKET)
T_BR_APP = q("br_app", "после обновления приложения одного", T_BR_EMOTION)
T_BR_BANK = q("br_bank", "банков страны кайха люди", T_BR_APP)
T_BR_FORGOT = q("br_forgot", "один мужчина неожиданно нашел", T_BR_BANK)
T_BR_SUM = q("br_sum", "более 7000 реалов оставшихся", T_BR_FORGOT)
T_BR_EURO = q("br_euro", "на минуточку 1200 евро", T_BR_SUM)
T_BR_LUCKY = q("br_lucky", "правда не всем так повезло", T_BR_EURO)
T_BR_COINS = q("br_coins", "счетах всего несколько копеек", T_BR_LUCKY)
T_BR_NICE = q("br_nice", "гораздо приятнее узнать о забытых", T_BR_COINS)
T_BR_DEBT = q("br_debt", "чем о забытых долгах", T_BR_NICE)
T_BR_CHECK = q("br_check", "проверить все старые банковские счета", T_BR_DEBT)

# ── сюжет 5: пилот на Аляске и Верховный суд (США)
S5 = q("s5", "друзья вы представляете можно", T_BR_CHECK)   # первые слова после стыка 193,33
T_AK_PILOT = q("ak_pilot", "пилот кеннеджупи собирался доставить", S5)
T_AK_BEER = q("ak_beer", "запрещено ввозить алкоголь однако", T_AK_PILOT)
T_AK_SIX = q("ak_six", "обнаружили в пакете с продуктами", T_AK_BEER)
T_AK_SEVENTY = q("ak_seventy", "нашли в общей сложности 72", T_AK_SIX)
T_AK_FATE = q("ak_fate", "чем обернулась эта для самого пилота", T_AK_SEVENTY)
T_AK_CONFISCATE = q("ak_confiscate", "конфисковали самолет с стоимостью", T_AK_FATE)
T_AK_FINE = q("ak_fine", "максимальный предусмотренный штраф", T_AK_CONFISCATE)
T_AK_YEAR = q("ak_year", "это в 2012 году", T_AK_FINE)
T_AK_COURT = q("ak_court", "дошло до верховного суда сша", T_AK_YEAR)
T_AK_AGE = q("ak_age", "83 года на данный момент", T_AK_COURT)
T_AK_IRONY = q("ak_irony", "пассажирка собралась со своим пивом", T_AK_AGE)
T_AK_STUCK = q("ak_stuck", "пилот остался без средств передвижения", T_AK_IRONY)

# ── сюжет 6: лягушки-коки и нацгвардия (Гавайи)
S6 = q("s6", "вот на гавайях лягушки похожи доквакались", T_AK_STUCK)
T_HW_GUARD = q("hw_guard", "помощь местным жителям пришли бойцы", S6)
T_HW_SIZE = q("hw_size", "размером всего лишь спалец", T_HW_GUARD)
T_HW_NOISE = q("hw_noise", "ночными концертами не дают людям", T_HW_SIZE)
T_HW_OP = q("hw_op", "совместная операция военных и местных", T_HW_NOISE)
T_HW_CAUGHT = q("hw_caught", "только вечер поймали", T_HW_OP)
T_HW_PAIR = q("hw_pair", "лягушки просто хотели найти себе пару", T_HW_CAUGHT)
T_HW_ADVENTURE = q("hw_adventure", "то есть нашли себе", T_HW_PAIR)

# ── сюжет 7: ИИ не произносит имя «Иисус»
S7 = q("s7", "еще одно весьма любопытное видео", T_HW_ADVENTURE)
T_AI2_ASK = q("ai2_ask", "мужчина просит не рассеть", S7)
T_AI2_NAME = q("ai2_name", "назвать имя и иисус", T_AI2_ASK)
T_AI2_REFUSE = q("ai2_refuse", "упорно отказывается это делать", T_AI2_NAME)
T_AI2_LISTEN = q("ai2_listen", "вы только послушайте", T_AI2_REFUSE)
T_AI2_NONSENSE = q("ai2_nonsense", "но это бессовщина", T_AI2_LISTEN)
T_AI2_WHY = q("ai2_why", "почему это имя вызвало", T_AI2_NONSENSE)
T_AI2_GLITCH = q("ai2_glitch", "программный сбой или ее", T_AI2_WHY)
T_AI2_PROGRAMMED = q("ai2_programmed", "запрограммировали а если намерено", T_AI2_GLITCH)
T_AI2_THOUGHTS = q("ai2_thoughts", "какие мысли по этому поводу", T_AI2_PROGRAMMED)

# ── сюжет 8: волки-ужасы (Colossal Biosciences, США)
S8 = q("s8", "так животные которые исчезли", T_AI2_THOUGHTS)
T_DW_RETURN = q("dw_return", "похоже постепенно возвращаются помните", S8)
T_DW_PUPS = q("dw_pups", "предоставили миру трех необычных волчат", T_DW_RETURN)
T_DW_DIRE = q("dw_dire", "признаками вымерших люта волков", T_DW_PUPS)
T_DW_FIVE = q("dw_five", "теперь уже пятеро еще двух", T_DW_DIRE)
T_DW_NAMES = q("dw_names", "бэра и гоуста создали", T_DW_FIVE)
T_DW_DNA = q("dw_dna", "изменив днк обычного серого волка", T_DW_NAMES)
T_DW_SURROGATE = q("dw_surrogate", "выносили и родили их домашние собаки", T_DW_DNA)
T_DW_IDENTICAL = q("dw_identical", "волчата генетически абсолютно одинаковые", T_DW_SURROGATE)
T_DW_MORE = q("dw_more", "самые интересные ученые на этом", T_DW_IDENTICAL)
T_DW_PACK = q("dw_pack", "создать целую стаю которая", T_DW_MORE)
T_DW_WILD = q("dw_wild", "без вмешательства человека вот интересно", T_DW_PACK)
T_DW_NEXT = q("dw_next", "кого следующим они решат вернуть", T_DW_WILD)
T_DW_MAMMOTH = q("dw_mammoth", "мамонтов соблизив бых тигров", T_DW_NEXT)
T_DW_DINO = q("dw_dino", "чтобы до динозавров не добрались", T_DW_MAMMOTH)
T_DW_MOVIE = q("dw_movie", "уже в кино наблюдали", T_DW_DINO)

OUTRO = q("outro", "чему радоваться посмеяться и чему", T_DW_MOVIE)
BYE = q("bye", "поставить лайк и назначаю", OUTRO)

# стыки записи (JOIN[n] — перед сюжетом n; внутренний стык сюжета 8 — в OLGA_HOLD)
JOIN = {1: JOIN1, 2: 57.53, 3: 90.93, 4: 140.63, 5: 193.33, 6: 267.93, 7: 315.43, 8: 359.73}
S.OLGA_HOLD = [(427.13, 428.80)]
S.CAP_BREAKS = []   # вырезов речи нет — разрывы субтитров не нужны

# ────────────────────────────────────────────── кроп внутри контейнеров (доли кадра)
# вертикальные 384×848-контейнеры с горизонтальным содержимым внутри (свой cropdetect 02.12.2026,
# по несколько кадров/полный проход на составных роликах):
# cropdetect режет только чёрное; чужие плашки внутри картинки промерены по кадру с линейкой долей (Fable 02.12):
CROP_IN = (0.0238, 0.10, 0.9762, 1.0)    # india_prison_walkout.mp4 (420×720): боковые поля + знак канала в правом верхнем углу (y<0.09)
CROP_LB = (0.0, 0.115, 1.0, 0.79)        # lambo_grandmothers.mov: «Reels» сверху (y<0.10) и англ. подписи снизу (y>0.80)
CROP_ME = (0.0, 0.1792, 1.0, 0.8208)     # meribel_water_fine.mov: crop=384:544:0:152; франц. субтитры внутри картинки — не срезать
CROP_CX = (0.0, 0.13, 1.0, 1.0)          # caixa_metropoles_report.mp4 (1920×1080): знак METRÓPOLES в правом верхнем углу; чайрон репортёра — 1–6,5 с, берём с 7-й
CROP_AK = (0.065, 0.472, 0.94, 0.635)    # alaska_pilot_scotus.mov: это запись сайта ABC — шапка/меню (y 0.31–0.41) и чайрон (y>0.64) отрезаны, остаётся само видео
CROP_HW = (0.0, 0.50, 1.0, 0.7099)       # hawaii_coqui_frogs.mov: полоса 410–602 px, верхние 7% полосы с бейджем «COURTESY…» срезаны
CROP_DW = (0.0, 0.3868, 1.0, 0.6132)     # dire_wolves_colossal.mov: crop=384:192:0:328 (составной ролик)
# ai_jesus_refusal.mp4 — 848×768, без чёрных полей, кроп не нужен

OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
CH = (84, 700, 1000, 60)

_ST = {
    1: (S1, "Заключённый спокойно вышел из тюрьмы", "Индия"),
    2: (S2, "Бабушки подарили внуку Lamborghini", "Дубай, ОАЭ"),
    3: (S3, "Ресторан оштрафовали за отказ подать воду", "Мерибель, Франция"),
    4: (S4, "После обновления приложения банка находят забытые деньги", "Бразилия"),
    5: (S5, "Пилота лишили самолёта за провоз пива", "Аляска, США"),
    6: (S6, "Нацгвардия помогает выловить лягушек-коки", "Гавайи, США"),
    7: (S7, "ИИ не произносит имя «Иисус»", None),
    8: (S8, "Учёные вырастили ещё двух волков-ужасов", "США"),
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


# точка, когда отбивка сюжета (стинг) полностью доигрывает (t0+dur) — отсюда планируем сцену С КОНТЕНТОМ
# в _B0 (мина 01.12.2026: граница короче dur обрывает шторку). Сама сцена-контент внутри по-прежнему
# считает от S{n} (видео уже на несколько секунд вперёд к этому моменту — непрерывность, не перезапуск).
LT_HOLD = 2.5   # после шторки ведущая в полном кадре с нижней третью (O6) — иначе треть не успевает показаться вовсе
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
    return seg(t, t0 + dur, t0 + dur + 0.6)


def stinger(img, t, n):
    t0, title, place, dur = STORIES[NUM[n] - 1]
    return S.over(img, S.story_open(t - t0, NUM[n], title, place or "", dur=dur))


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
    teasers = [(0.3, "lambo_grandmothers.mov", 42.0, CROP_LB, "ОАЭ · Lamborghini в подарок"),
               (0.8, "dire_wolves_colossal.mov", 20.6, CROP_DW, "США · волки-ужасы"),
               (1.3, "alaska_pilot_scotus.mov", 5.6, CROP_AK, "США · пилот и Верховный суд")]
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


# ────────────────────────────────────────────────── сюжет 1: тюрьма в Индии
def sc02(t):
    img = olga_frame(t, lt=("Заключённый спокойно вышел из тюрьмы", "через главный вход, Индия", kick(1, "Индия")), lt_k=lt_after(t, 1))
    return stinger(img, t, 1)


ev(S1, "swoosh", -16); ev(T_IN_INDIA, "click", -20)

IN_BOX = (740, 130, 440, 713)
T_IN_VIDEO_END = CONTENT_AT[1] + 21.0   # клип 21,56 с целиком


def sc03(t):
    t0 = CONTENT_AT[1]   # стинг sc02 + нижняя треть держат экран от JOIN[1] до сюда; клип идёт с первого кадра
    fr = V("india_prison_walkout.mp4", 0.0, (440, 713), CROP_IN, src_end=21.56).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Индия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "India", 77.2090, 28.6139, 10.0, point=(77.2090, 28.6139), label="Индия")]
    chips = S.chips_by_cues(CH, [("Приговор", "пожизненное заключение, убийство"), ("Ушёл", "через главный вход, помахав охраннику")],
                             t, [T_IN_SENTENCE, T_IN_WAVE])
    return vbox(t, t0, fr, "Индия · побег через главный вход", IN_BOX, right=right, chips=chips)


def sc03b(t):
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

# ────────────────────────────────────────────────── сюжет 2: бабушки и Lamborghini (Дубай)
def sc04(t):
    img = olga_frame(t, lt=("Бабушки подарили внуку Lamborghini", "цвет вдохновлён традиционным сари, Дубай", kick(2, "Дубай")), lt_k=lt_after(t, 2))
    return stinger(img, t, 2)


ev(JOIN[2], "swoosh", -16); ev(T_LB_GIFT, "click", -20)

LB_BOX = (734, 130, 452, 673)


def sc05(t):
    """церемония открытия: конфетти, машина под тканью, бабушки в салоне (42–70 с исходника) — до конца сюжета"""
    t0 = CONTENT_AT[2]   # стинг sc04 + нижняя треть держат экран от JOIN[2] до сюда
    fr = V("lambo_grandmothers.mov", 42.0, (452, 673), CROP_LB, src_end=71.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Дубай · ОАЭ"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United Arab Emirates", 55.2708, 25.2048, 6.0, point=(55.2708, 25.2048), label="Дубай")]
    chips = S.chips_by_cues(CH, [("Подарок", "Lamborghini Aventador SV"), ("Цвет", "вдохновлён узором сари бабушек"),
                                  ("Её вопрос", "карманные расходы такие же щедрые?")],
                             t, [t0 + 0.3, T_LB_COLOR, T_LB_POCKET])
    return vbox(t, t0, fr, "Дубай · подарок для внука", LB_BOX, right=right, chips=chips)


ev(T_LB_COLOR, "tick", -20); ev(T_LB_POCKET, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: Мерибель, штраф за воду
def sc06(t):
    img = olga_frame(t, lt=("Ресторан оштрафовали на 10 тысяч евро", "за отказ подать бесплатную воду", kick(3, "Франция")), lt_k=lt_after(t, 3))
    return stinger(img, t, 3)


ev(JOIN[3], "swoosh", -16); ev(T_ME_RESORT, "click", -20)

ME_BOX = (S.SAFE_X, 110, 578, 820)   # аспект кропа 384:544 — 1000 по высоте уходило за нижний край кадра (мина)
T_ME_VIDEO_END = CONTENT_AT[3] + 36.0   # репортаж 40,2 с: 0,5 с заморозки в начале и ~2 с чёрного с логотипом в конце не берём


def sc07(t):
    t0 = CONTENT_AT[3]   # стинг sc06 + нижняя треть держат экран от JOIN[3] до сюда
    fr = V("meribel_water_fine.mov", 0.5, (578, 820), CROP_ME, src_end=36.5).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Мерибель · Франция"),
             S.map_panel((1150, 505, 666, 270), t - t0, "France", 6.5658, 45.3966, 5.0, point=(6.5658, 45.3966), label="Мерибель")]
    chips = S.chips_by_cues(CH, [("Отказались", "наливать бесплатную воду из-под крана"), ("Штраф", "10 тысяч евро")],
                             t, [T_ME_REFUSE, T_ME_FINE])
    return vbox(t, t0, fr, "Мерибель · штраф на горнолыжном курорте", ME_BOX, right=right, chips=chips)


def sc07b(t):
    """её подсчёт — сколько бутылок надо продать, чтобы отбить штраф"""
    t0 = T_ME_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Её подсчёт"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Бутылка воды", "стоит в ресторане 10 евро"), ("Чтобы отбить штраф", "продать тысячу бутылок")],
                           t, [T_ME_PRICE, T_ME_BOTTLES], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_ME_FINE, "tick", -20); ev(T_ME_BOTTLES, "click", -20)

# ────────────────────────────────────────────────── сюжет 4: банк Кайша (Бразилия)
def sc08(t):
    img = olga_frame(t, lt=("После обновления приложения", "клиенты находят забытые деньги, Бразилия", kick(4, "Бразилия")), lt_k=lt_after(t, 4))
    return stinger(img, t, 4)


ev(JOIN[4], "swoosh", -16); ev(T_BR_EMOTION, "click", -20)

BR_BOX = (S.SAFE_X, 110, 1000, 490)
T_BR_VIDEO_END = T_BR_FORGOT   # «один мужчина неожиданно нашёл…» → дальше числа карточкой


def sc09(t):
    t0 = CONTENT_AT[4]   # стинг sc08 + нижняя треть держат экран от JOIN[4] до сюда; репортаж Metrópoles с 7-й с (чайрон репортёра на 1–6,5 с не берём)
    fr = V("caixa_metropoles_report.mp4", 7.0, (1000, 490), CROP_CX, src_end=33.0).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Банк Кайша · Бразилия"),
             S.map_panel((1150, 505, 666, 270), t - t0, "Brazil", -47.9292, -15.7801, 30.0, point=(-47.9292, -15.7801), label="Бразилия")]
    chips = S.chips_by_cues(CH, [("После обновления", "приложения одного из крупнейших банков"), ("Находят", "деньги, о которых давно забыли")],
                             t, [T_BR_APP, T_BR_BANK])
    return wide(t, t0, fr, "Бразилия · находки в приложении банка", right, chips, box=BR_BOX)


def sc09b(t):
    """крупная находка — 7000 реалов, затем те же деньги в евро, крупными числами (O16)"""
    t0 = T_BR_VIDEO_END
    if t < T_BR_EURO:
        k = seg(t, t0, t0 + 1.6)
        return flash_in(olga_frame(t, S.big_number(7000, "реалов", k, 1555, 400, px=150, label="нашёл мужчина на забытом счёте")), t, t0)
    if t < T_BR_LUCKY:
        k = seg(t, T_BR_EURO, T_BR_EURO + 1.2)
        return flash_in(olga_frame(t, S.big_number(1200, "€", k, 1555, 400, px=150, label="«а это на минуточку»")), t, T_BR_EURO)
    k = entry(t, T_BR_LUCKY, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Повезло не всем"),
              rows_by_cues((1306, 180, 500, 220),
                           [("У кого-то", "на счету всего пара копеек"), ("Но всё же", "приятнее забытых денег, чем забытых долгов")],
                           t, [T_BR_LUCKY + 0.3, T_BR_DEBT], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, T_BR_LUCKY)


ev(T_BR_BANK, "tick", -20); ev(T_BR_EURO, "click", -20); ev(T_BR_DEBT, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: пилот на Аляске и Верховный суд
def sc10(t):
    img = olga_frame(t, lt=("Пилота лишили самолёта за провоз пива", "дело дошло до Верховного суда, Аляска", kick(5, "Аляска")), lt_k=lt_after(t, 5))
    return stinger(img, t, 5)


ev(JOIN[5], "swoosh", -16); ev(T_AK_PILOT, "click", -20)

AK_BOX = (S.SAFE_X, 150, 880, 400)   # x=84 — иначе окно налезает на S.olga_window справа (с x=1276); полоса 336×153 → ×2,6
T_AK_VIDEO_END = CONTENT_AT[5] + 20.0   # ×0,55 → 11 с исходника: пилот с банками, кокпит; сплит с репортёром у суда (с 16,8 с) не берём


def sc11(t):
    t0 = CONTENT_AT[5]   # стинг sc10 + нижняя треть держат экран от JOIN[5] до сюда
    fr = V("alaska_pilot_scotus.mov", 0.0, (880, 400), CROP_AK, speed=0.55, src_end=25.3).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Аляска · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -149.9003, 61.2181, 20.0, point=(-149.9003, 61.2181), label="Аляска")]
    chips = S.chips_by_cues(CH, [("Запрет", "ввозить алкоголь в сухую деревню"), ("Нашли", "6 банок пива, затем ещё 72")],
                             t, [T_AK_BEER, T_AK_SIX])
    return wide(t, t0, fr, "Аляска · досмотр перед вылетом", right, chips, box=AK_BOX)


def sc11b(t):
    """итог — самолёт конфискован, штраф был бы в разы меньше (числа карточкой)"""
    t0 = T_AK_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Чем это обернулось"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Конфисковали", "самолёт стоимостью 95 тысяч долларов"), ("Максимальный штраф", "составлял всего 10 тысяч"),
                            ("Произошло", "больше десяти лет назад")],
                           t, [t0 + 0.3, T_AK_FINE, T_AK_YEAR], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


def sc11c(t):
    """дело дошло до Верховного суда — спустя годы пилот всё ещё пытается вернуть самолёт"""
    t0 = T_AK_COURT
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 300), k, title="Верховный суд США"),
              rows_by_cues((1306, 180, 500, 220),
                           [("Спустя годы", "пилоту уже за восемьдесят"), ("Он всё ещё", "пытается вернуть свою собственность")],
                           t, [t0 + 0.3, T_AK_AGE], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_AK_FINE, "click", -20); ev(T_AK_COURT, "tick", -20); ev(T_AK_STUCK, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: лягушки-коки и нацгвардия (Гавайи)
def sc12(t):
    img = olga_frame(t, lt=("Нацгвардия помогает выловить лягушек", "крошечных, но очень громких, Гавайи", kick(6, "Гавайи")), lt_k=lt_after(t, 6))
    return stinger(img, t, 6)


ev(JOIN[6], "swoosh", -16); ev(T_HW_GUARD, "click", -20)

HW_BOX = (S.SAFE_X, 130, 1000, 464)


def sc13(t):
    t0 = CONTENT_AT[6]   # стинг sc12 + нижняя треть держат экран от JOIN[6] до сюда — клип покрывает весь сюжет (42,6 с из 45,7 годных)
    fr = V("hawaii_coqui_frogs.mov", 1.5, (1000, 464), CROP_HW, src_end=47.2).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Гавайи · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -157.8583, 21.3099, 8.0, point=(-157.8583, 21.3099), label="Гавайи")]
    chips = S.chips_by_cues(CH, [("Лягушки-коки", "размером всего с палец"), ("Поймали за вечер", "больше тысячи штук")],
                             t, [T_HW_SIZE, T_HW_CAUGHT])
    return wide(t, t0, fr, "Гавайи · ночная операция по отлову", right, chips, box=HW_BOX)


ev(T_HW_NOISE, "tick", -20); ev(T_HW_OP, "swoosh", -16); ev(T_HW_ADVENTURE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: ИИ не произносит имя «Иисус»
def sc14(t):
    img = olga_frame(t, lt=("ИИ-ассистент не произносит имя", "упорно отказывается, раз за разом", kick(7)), lt_k=lt_after(t, 7))
    return stinger(img, t, 7)


ev(JOIN[7], "swoosh", -16); ev(T_AI2_ASK, "click", -20)

AI2_BOX = (S.SAFE_X, 150, 700, 634)
AI2_SRC = 22.4            # первые 22 с ролика — вводная другой девушки; сам отказ («Okay. J… Why you can't say it?») с 22,9 с
T_AI2_VIDEO_END = CONTENT_AT[7] + 27.0   # до конца ролика (49,5 с); на «вы только послушайте» (326,5) и её паузу до 337 — как раз запинки ИИ


def sc15(t):
    """демо-ролик с 22,4 с до конца — свой звук не глушим, это суть сюжета («вы только послушайте», пауза ~9 с)"""
    t0 = CONTENT_AT[7]   # стинг sc14 + нижняя треть держат экран от JOIN[7] до сюда
    fr = V("ai_jesus_refusal.mp4", AI2_SRC, (700, 634), src_end=49.53).at(t - t0)
    chips = S.chips_by_cues(CH, [("Просит", "назвать вслух имя «Иисус»"), ("Послушайте", "раз за разом — не выговаривает")],
                             t, [t0 + 0.3, T_AI2_LISTEN])
    return wide(t, t0, fr, "Демо-ролик · голосовой ИИ-ассистент", chips=chips, box=AI2_BOX)


def sc15b(t):
    t0 = T_AI2_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Её вопросы"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Сбой или умысел", "программный сбой — или так запрограммировали?"), ("Если намеренно", "то с какой целью?"),
                            ("Ваши мысли", "в комментариях — обсудим вместе")],
                           t, [t0 + 0.3, T_AI2_PROGRAMMED, T_AI2_THOUGHTS], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_AI2_LISTEN, "swoosh", -16); ev(T_AI2_GLITCH, "tick", -20); ev(T_AI2_THOUGHTS, "tick", -20)

# ────────────────────────────────────────────────────────────── сюжет 8: волки-ужасы (последний)
def sc16(t):
    img = olga_frame(t, lt=("Учёные вырастили ещё двух волчат", "с ДНК вымерших волков-ужасов", kick(8, "США")), lt_k=lt_after(t, 8))
    return stinger(img, t, 8)


ev(JOIN[8], "swoosh", -16); ev(T_DW_PUPS, "click", -20)

DW_BOX = (S.SAFE_X, 130, 1000, 500)
T_DW_VIDEO_END = T_DW_NEXT   # «кого следующим они решат вернуть» → её шутка панелью; клип 1→48 с из 64,9 годных


def sc17(t):
    t0 = CONTENT_AT[8]   # стинг sc16 + нижняя треть держат экран от JOIN[8] до сюда
    fr = V("dire_wolves_colossal.mov", 1.0, (1000, 500), CROP_DW, src_end=65.9).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Colossal Biosciences · США"),
             S.map_panel((1150, 505, 666, 270), t - t0, "United States of America", -96.7970, 32.7767, 25.0, point=(-96.7970, 32.7767), label="США")]
    chips = S.chips_by_cues(CH, [("Было трое", "теперь уже пятеро волчат"), ("Имена", "Бэра и Гоуст")],
                             t, [T_DW_FIVE, T_DW_NAMES])
    return wide(t, t0, fr, "Волчата с ДНК вымерших волков-ужасов", right, chips, box=DW_BOX)


def sc17b(t):
    """её шутка про мамонтов и динозавров, панель справа"""
    t0 = T_DW_VIDEO_END
    k = entry(t, t0, 0.5)
    layers = [S.panel((1276, 110, 560, 360), k, title="Кто следующий"),
              rows_by_cues((1306, 180, 500, 280),
                           [("Кого вернут", "мамонтов, саблезубых тигров"), ("Главное", "чтобы не добрались до динозавров"),
                            ("Чем это кончается", "мы уже видели в кино")],
                           t, [t0 + 0.3, T_DW_DINO, T_DW_MOVIE], px=20, label_px=15)]
    return flash_in(olga_frame(t, *layers), t, t0)


ev(T_DW_NAMES, "tick", -20); ev(T_DW_DINO, "tick", -20); ev(T_DW_MOVIE, "tick", -20)

# ────────────────────────────────────────────────────────────── финал
def sc18(t):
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
    (JOIN[1], sc02), (CONTENT_AT[1], sc03), (T_IN_VIDEO_END, sc03b),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07), (T_ME_VIDEO_END, sc07b),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09), (T_BR_VIDEO_END, sc09b),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11), (T_AK_VIDEO_END, sc11b), (T_AK_COURT, sc11c),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15), (T_AI2_VIDEO_END, sc15b),
    (JOIN[8], sc16), (CONTENT_AT[8], sc17), (T_DW_VIDEO_END, sc17b),
    (OUTRO, sc18),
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


# «вы только послушайте» (сюжет 7) — единственный явный призыв слушать: звук демо-ролика идёт громче обычного,
# это сам предмет сюжета (ИИ отказывается произносить слово), не фон. Остальные вставки — без родного звука
# (репортажи на чужом языке, соцсети без внятного звука, официальная видеосъёмка без интершума) — его отсмотр
# покажет, если что-то стоит включить; уровни правятся сведением без пересчёта видео.
ca(CONTENT_AT[7], T_AI2_VIDEO_END, "ai_jesus_refusal.mp4", AI2_SRC, -18.0, avail=49.53 - AI2_SRC)


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "вырезы:", CUTS, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
