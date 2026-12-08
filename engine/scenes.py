#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 08-12: 7 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Телескоп NASA имени Нэнси Грейс Роман — снимки вселенной в 100 раз шире Hubble — copy_B9FADC92 (155 с, космос/туманность)
2 Индия: мужчина в оранжевом одеянии взбирается по отвесной скале без страховки — climber_monk.mp4 (10,4 с, портрет 720×1280 — КОРОТКО)
3 ИИ-робот провалил домашние дела (чуть не спалил сковородку) — copy_23ED63C5 + copy_3CDB75C7 + copy_AF06A74E (три части одного "illustrative safety experiment")
4 Стамбул: гигантская надувная чайка 11,5 м на фасаде кофейни Espressolab — copy_09E5F169 (20,5 с, его собственный материал — лучшего качества в сети не нашлось, см. журнал)
5 Архитектор Сигэру Бан: картонные дома и собор в Новой Зеландии — copy_C7CA1965 (50 с, сам Бан на лекции) + 4 фото (картонный собор внутри/снаружи, павильон, бумажный домик)
6 Стокгольм: световой фестиваль к 125-летию Нобелевской премии — copy_30539D78 (50 с, лого NO COMMENT в хвосте)
7 ИИ превратил сны режиссёра Дэйва Уокера в фильм «The Everholes» — copy_7AA9011E (74 с, CGI, розовое свечение)

Порядок — как в записи, без перестановок.
НЕ ИСПОЛЬЗУЮТСЯ (его решение 08.12): copy_C0987661 (аукцион вещей Майкла Джексона — своя тема ЗАВТРА) и фото перчатки;
copy_D0EDFAF2 (концерт панджабского певца) — удалён из архива и релиза навсегда, в её речи о нём ни слова.

ВАЖНО О ТОЧНОСТИ: кропы — числом из облака (bands, прогон 48139181058/48141125253), это первое приближение по
границам полос; содержимое кадров — по одиночным кадрам и контактным листам, не по каждому кадру подряд.
Обязательны пробы Fable перед полным прогоном, особенно сюжет 2 (растянутые 10,4 с на ~45 с экрана —
смотреть на артефакты растяжки) и сюжет 4 (чайка — собственный материал невысокого качества, смотреть читаемость).

СТЫКИ ДУБЛЕЙ — numpy-скан proverka.py perehody В ОБЛАКЕ (08.12.2026, прогон 48139579131): граница ПО ЗВУКУ
(самая длинная RMS-пауза < −50 дБ внутри окна стыка), как и во все предыдущие дни. Два слабых срабатывания
(389.23–389.80 и 390.53–391.60, макс. разница 7 — порог брака 20) — жест рукой, не брать (это внутри прощания).

ВСТУПЛЕНИЕ — ALPHA 0.1, ПЛОТНЕЕ ПРЕЖНЕГО (его слово 08.12: «первая минута... даже лучше, чем раньше»):
10 вспышек на ~11 с (было 5-6 на прошлых днях) — под каждым словом вступления своя врезка, захватывает
материал ВСЕХ семи сюжетов дня (телескоп → монах → робот → архитектор → чайка → Стокгольм → ИИ-фильм).
"""
from PIL import Image, ImageDraw
import math
import random

import core as C
import studio as S
from core import W, H, seg, smoother

_TICKER = {
    1: "NASA показала вселенную телескопом имени Нэнси Грейс Роман",
    2: "Индия: мужчина без страховки взбирается по отвесной скале",
    3: "ИИ-робот провалил тест на домашние дела",
    4: "Стамбул: гигантскую надувную чайку на кофейне распорядились убрать",
    5: "Архитектор Сигэру Бан: дома и собор из картонных труб",
    6: "Стокгольм превратили в огромную световую галерею",
    7: "ИИ превратил сны режиссёра в фантастический фильм",
}
ORDER = [1, 2, 3, 4, 5, 6, 7]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []


def ev(t, snd, db=-16.0):
    EVENTS.append((t, snd, db))


END = 398.5  # хвост: последнее слово «до скорого!» кончается 398,22; смотреть глазами на пробах — явной заставки в хвосте не похоже (0,45 с запас)

# ── стыки дублей — границы ПО ЗВУКУ (styki.json, прогон 48139579131), не по словам whisper
HOLD = [(14.83, 16.5), (68.13, 69.9), (127.53, 129.3), (169.93, 171.7), (213.43, 215.2), (267.93, 269.6), (329.63, 331.4), (385.06, 386.9)]
ENDP = {1: 15.07, 2: 68.29, 3: 127.88, 4: 170.08, 5: 213.64, 6: 267.96, 7: 330.23, 8: 385.1}   # конец отрезка ПЕРЕД стыком
START = {1: 16.08, 2: 69.27, 3: 128.90, 4: 170.88, 5: 214.85, 6: 269.33, 7: 330.44, 8: 385.46}  # старт отрезка ПОСЛЕ стыка (8 — прощание)
# счёт дубля (его отсмотр v1: «произносит слово „два“ — вырезать»; скан речи/тишины по 10 мс, прогон 48154227849): в голове записи всплеск 0,30–0,37
# и тишина 0,45–0,58 перед «Ну что» → старт мастера 0,50; перед сюжетом 3 всплеск 128,31–128,69 («три»), тишина до 129,02 → START[3] = 128,90
START0 = 0.50
SEGMENTS = []
WIPE_IN = 0.55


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


SEG = {0: (START0, ENDP[1])}
for _n in range(1, 8):                       # сюжеты 1..7: от старта после стыка до конца перед следующим стыком
    SEG[_n] = (START[_n], ENDP[_n + 1])
SEG[8] = (START[8], END)                     # прощание
SEGMENTS[:] = [SEG[i] for i in range(9)]
assert all(a < b for a, b in SEGMENTS) and all(SEGMENTS[i][1] < SEGMENTS[i + 1][0] for i in range(len(SEGMENTS) - 1)), SEGMENTS
CUTS = [(ENDP[n], START[n]) for n in ENDP]
JOIN = {n: START[n] for n in range(1, 8)}
OUTRO_AT = START[8]

S.OLGA_HOLD = list(HOLD)
S.CAP_BREAKS = list(CUTS)

OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
MAPBOX_T = (1150, 495, 666, 285)
CH = (84, 700, 1000, 60)
CH_W = (84, 760, 1000, 60)

SRC_W, SRC_H = 384, 848


def box_for(crop, top, x=84, max_w=1000, max_h=600):
    """окно под полосу: вписывается и по ширине, и по высоте, не растягивает больше 2,9×"""
    pw = (crop[2] - crop[0]) * SRC_W
    ph = (crop[3] - crop[1]) * SRC_H
    scale = min(max_w / pw, max_h / ph, 2.9)
    return (x, top, int(round(pw * scale)), int(round(ph * scale)))


# ── кропы (доли кадра 384×848): полоса КАРТИНКИ по секундам (contact-sheet bands, прогон 48145278663), не весь контейнер;
# внутри картинки у экранных записей срезаны чужие надписи: «paused»/«N× speed» сверху слева и английский субтитр снизу
# (робот A/C), плашка места + лого NO COMMENT в верхних 12 % (Стокгольм); хвосты с заставкой CapCut — src_end ниже
CROP_TELESCOPE = (0.0, 0.370, 0.86, 0.630)  # copy_B9FADC92: картинка 0.37–0.63 на 0–152 с; 153+ заставка; 0–6 с титр «GALACTIC CENTER»; лого USA TODAY в правом верхнем углу — срез правых 14 %
CROP_ROBOT_A = (0.0, 0.390, 1.0, 0.610)     # copy_23ED63C5: картинка 0.34–0.66 на 0–23 с (24+ заставка); «paused» сверху и субтитр снизу — срез (проба 134,5: при 0.375 «paused» ещё торчал)
CROP_ROBOT_B = (0.0, 0.385, 1.0, 0.650)     # copy_3CDB75C7: картинка 0.35–0.65, срез «1.5–2.5× speed» сверху
CROP_ROBOT_C = (0.0, 0.390, 1.0, 0.600)     # copy_AF06A74E: картинка 0.34–0.66; срез «paused» и субтитра «…in Leo's reach» (проба 159,5)
CROP_SEAGULL = (0.0, 0.193, 1.0, 0.808)     # copy_09E5F169: картинка 0.19–0.81 целиком
CROP_BAN = (0.0, 0.350, 1.0, 0.630)         # copy_C7CA1965: картинка 0.34–0.64 на 0–47 с (48+ заставка); 0–3 с — кнопки плеера
CROP_STOCKHOLM = (0.0, 0.410, 1.0, 0.590)   # copy_30539D78: картинка 0.37–0.63 на 0–46 с (47+ заставка); верх 0.37–0.41 — плашка места и NO COMMENT
CROP_AIFILM = (0.0, 0.150, 1.0, 0.850)      # copy_7AA9011E: картинка 0.15–0.85 на всём клипе

TELESCOPE_BOX = box_for(CROP_TELESCOPE, top=170)            # 1000×574
ROBOT_A_BOX = box_for(CROP_ROBOT_A, top=190)                # 1000×530
ROBOT_B_BOX = box_for(CROP_ROBOT_B, top=170)                # 1000×585
ROBOT_C_BOX = box_for(CROP_ROBOT_C, top=190)                # 1000×530
SEAGULL_BOX = box_for(CROP_SEAGULL, top=140, max_h=760)     # 559×760, портрет у левого края
BAN_BOX = box_for(CROP_BAN, top=160)                        # ~970×600
STOCKHOLM_BOX = box_for(CROP_STOCKHOLM, top=240)            # 1000×397 — широкая узкая полоса
AIFILM_BOX = box_for(CROP_AIFILM, top=140, max_h=760)       # 491×760, портрет у левого края
TELESCOPE_SRC, TELESCOPE_END = 24.0, 150.0
ROBOT_A_END, BAN_SRC, BAN_END, STOCKHOLM_END = 23.0, 24.0, 46.0, 46.0   # Бан: на 14-й и 20–23-й с клипа чужая ведущая (листы 4 с) — берём с 24-й: зал, экран со схемами, трибуна
SPACE_BOX = (84, 150, 1000, 562)  # NASA 16:9 (1080p/4K) — широкое окно
MONK_BOX = (84, 140, 428, 760)    # climber_monk.mp4 — портрет 720×1280 без полос; у ЛЕВОГО края (его правило 07.12: пустого левого поля не оставлять)
CH_MONK = (540, 700, 590, 60)     # чипы справа от портретного окна, между ним и панелью
PHOTO_BOX = (84, 150, 1000, 600)  # фото Бана — ландшафтные, широкое окно

PHOTO_CATHEDRAL_IN = "photo_2026-12-08_10-39-48.jpg"
PHOTO_PAVILION = "photo_2026-12-08_10-39-49.jpg"
PHOTO_CATHEDRAL_OUT = "photo_2026-12-08_10-39-49.2.jpg"   # имя ассета в релизе (GitHub убрал пробел и скобки)
PHOTO_LOGHOUSE = "photo_2026-12-08_10-39-50.jpg"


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


def vbox(t, t0, fr, label, box, left=(), right=(), chips=None, olga_box=OLGA_R):
    k = entry(t, t0)
    img = S.over(S.blur_fill(fr), S.framed(fr, box, k, r=10, label=label, live=True, slide=(0, 40)))
    img = S.over(img, *[l for l in left if l is not None], S.olga_window(t, k, box=olga_box), *[r for r in right if r is not None])
    if chips is not None:
        img = S.over(img, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


def stars_panel(box, tt, seed=5):
    """панель без карты, где место не главное (07.12: «предметная графика кодом вместо карты»): звёзды мерцают,
    для сюжетов про космос/ИИ-сны — космос и сон одного визуального поля"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    rnd = random.Random(seed)
    for i in range(90):
        sx, sy = x + rnd.random() * w, y + 10 + rnd.random() * (h - 20)
        a = int(110 + 130 * (0.5 + 0.5 * math.sin(tt * 1.6 + i)))
        r = (1.1 if i % 3 else 2.0) * ss
        d.ellipse([sx * ss - r, sy * ss - r, sx * ss + r, sy * ss + r], fill=C.WHITE + (a,))
    cx, cy, R = x + w * 0.62, y + h * 0.46, min(h * 0.3, 90)
    d.ellipse([(cx - R * 1.4) * ss, (cy - R * 1.4) * ss, (cx + R * 1.4) * ss, (cy + R * 1.4) * ss], fill=(120, 170, 255, 26))
    d.ellipse([(cx - R) * ss, (cy - R) * ss, (cx + R) * ss, (cy + R) * ss], outline=C.BLUE + (220,), width=int(2.4 * ss))
    d.ellipse([(cx - R * 0.55) * ss, (cy - R * 0.55) * ss, (cx + R * 0.55) * ss, (cy + R * 0.55) * ss], outline=C.BLUE + (160,), width=int(1.4 * ss))
    return C.done(im)


def telescope_panel(box, tt):
    """его отсмотр v1 (телескоп): «вот это поле — что оно делает? рисунок телескопа, что-то движется» — звёздное небо плывёт,
    силуэт телескопа кодом покачивается, из него — поле зрения: маленькая рамка ХАББЛ раскрывается в широкую РОМАН ×100 (цикл 7 с)"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    rnd = random.Random(3)
    for i in range(110):   # звёзды плывут влево — движение всегда
        sx = x + ((rnd.random() * w - tt * (6 + 10 * (i % 3))) % w)
        sy = y + 8 + rnd.random() * (h - 16)
        a = int(100 + 120 * (0.5 + 0.5 * math.sin(tt * 1.3 + i)))
        r = (1.0 if i % 4 else 1.9) * ss
        d.ellipse([sx * ss - r, sy * ss - r, sx * ss + r, sy * ss + r], fill=C.WHITE + (a,))
    # телескоп: труба + бленда + две панели, слегка покачивается
    cx, cy = x + 120, y + h * 0.52
    ang = math.radians(-18 + 4 * math.sin(tt * 0.7))
    def P(dx, dy):
        return ((cx + dx * math.cos(ang) - dy * math.sin(ang)) * ss, (cy + dx * math.sin(ang) + dy * math.cos(ang)) * ss)
    d.polygon([P(-60, -22), P(70, -22), P(70, 22), P(-60, 22)], fill=(205, 208, 220, 255))          # труба
    d.polygon([P(70, -30), P(96, -30), P(96, 30), P(70, 30)], fill=(150, 154, 170, 255))            # бленда
    d.polygon([P(-30, -70), P(10, -70), P(10, -24), P(-30, -24)], fill=(40, 90, 200, 255))           # панель верх
    d.polygon([P(-30, 24), P(10, 24), P(10, 70), P(-30, 70)], fill=(40, 90, 200, 255))               # панель низ
    d.line([P(-60, 0), P(-78, 0)], fill=C.WHITE + (200,), width=int(2 * ss))
    # поле зрения: луч от бленды к рамке; рамка ХАББЛ → РОМАН ×100 по циклу
    ph = (tt % 7.0) / 7.0
    grow = smoother(seg(ph, 0.25, 0.75))
    fx = x + w * 0.62
    fw, fh = 26 + (w * 0.33 - 26) * grow, 26 + (h * 0.62 - 26) * grow
    fy = cy
    tip = P(96, 0)
    d.polygon([tip, ((fx - fw / 2) * ss, (fy - fh / 2) * ss), ((fx - fw / 2) * ss, (fy + fh / 2) * ss)], fill=(120, 170, 255, 34))
    d.rectangle([(fx - fw / 2) * ss, (fy - fh / 2) * ss, (fx + fw / 2) * ss, (fy + fh / 2) * ss], outline=C.BLUE + (235,), width=int(2.2 * ss))
    if grow < 0.5:
        d.rectangle([(fx - 13) * ss, (fy - 13) * ss, (fx + 13) * ss, (fy + 13) * ss], outline=C.WHITE + (200,), width=int(1.4 * ss))
    lab = "ХАББЛ" if grow < 0.5 else "РОМАН  ×100"
    C.tracked(d, (fx - fw / 2) * ss, (fy - fh / 2 - 26) * ss, lab, C.font("head", 20 * ss), (C.WHITE if grow < 0.5 else C.BLUE) + (240,), 0.08)
    return C.done(im)


def film_panel(box, tt, views=20_000_000):
    """его отсмотр v1 (6:12): «плашка „фильм из снов“ и этот круг — что он демонстрирует?» — по теме: кинолента бежит влево,
    в кадрах ленты — ночь, луна и звёзды (сон), справа счётчик просмотров набирает 20 миллионов и дальше мерцает"""
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    fy, fh = y + 26, h * 0.48           # полоса ленты
    d.rectangle([x * ss, fy * ss, (x + w) * ss, (fy + fh) * ss], fill=(18, 20, 30, 255))
    fw, gap = 96, 10
    off = (tt * 70) % (fw + gap)
    rnd = random.Random(21)
    k = 0
    xx = x - off - (fw + gap)
    while xx < x + w:
        k += 1
        x0, x1 = max(x, xx), min(x + w, xx + fw)
        if x1 > x0:
            d.rectangle([x0 * ss, (fy + 14) * ss, x1 * ss, (fy + fh - 14) * ss], fill=(28, 36, 72, 255))
            r = random.Random(k + int((tt * 70) // (fw + gap)))   # содержимое кадра привязано к кадру ленты, а не к экрану
            for i in range(9):   # звёзды в кадре
                sx, sy = xx + 10 + r.random() * (fw - 20), fy + 20 + r.random() * (fh - 40)
                if x0 <= sx <= x1:
                    rr = 1.3 * ss
                    d.ellipse([sx * ss - rr, sy * ss - rr, sx * ss + rr, sy * ss + rr], fill=C.WHITE + (200,))
            mx, my, mr = xx + fw * 0.62, fy + fh * 0.5, 13   # луна
            if x0 <= mx - mr and mx + mr <= x1:
                d.ellipse([(mx - mr) * ss, (my - mr) * ss, (mx + mr) * ss, (my + mr) * ss], fill=(236, 230, 200, 255))
                d.ellipse([(mx - mr + 7) * ss, (my - mr - 4) * ss, (mx + mr + 7) * ss, (my + mr - 4) * ss], fill=(28, 36, 72, 255))
        xx += fw + gap
    for hx in range(int(x) - int(off) - 20, int(x + w) + 20, 20):   # перфорация
        if x <= hx <= x + w - 8:
            for hy in (fy + 4, fy + fh - 10):
                d.rectangle([hx * ss, hy * ss, (hx + 8) * ss, (hy + 6) * ss], fill=(70, 74, 90, 255))
    # счётчик просмотров: набирает за 3,5 с, дальше чуть мерцает
    kk = smoother(seg(tt, 0.4, 3.9))
    n = int(views * kk)
    txt = "{:,}".format(n).replace(",", " ")
    a = 255 if kk >= 1 else 230
    C.tracked(d, x * ss, (fy + fh + 22) * ss, "ПРОСМОТРОВ В СЕТИ", C.font("head_r", 16 * ss), C.GREY + (220,), 0.2)
    C.tracked(d, x * ss, (fy + fh + 42) * ss, txt, C.font("head", 44 * ss), (C.BLUE if kk < 1 else C.WHITE) + (a,), 0.01)
    return C.done(im)


# ────────────────────────────────────────────────────────────── якоря (мастер-время, из выверенного olga.json)
T_GLUBINY = 0.18
T_VOZMOZHNOSTYAM = 3.82
T_ISKINT = 6.78
T_INTERESNO = 8.66
T_ZABAVNO = 9.54
T_NEVEROYATNO = 10.56
TITLE = 12.38

S1 = JOIN[1] + 0.4
T1_NASA = 15.82
T1_TELESCOPE = 27.06
T1_HUBBLE = 37.24
T1_POSMOTRITE = 51.46   # призыв — нужна картинка

S2 = JOIN[2] + 0.4
T2_INDIA = 80.2
T2_NIKAKIH = 87.14
T2_POSMOTRITE = 104.98   # призыв — нужна картинка
T2_GOLOVA = 112.28

S3 = JOIN[3] + 0.4
T3_AMERICAN = 136.7
T3_SKOVORODKA = 150.08   # призыв — "вы только полюбуйтесь"
T3_STOYAT = 158.44

S4 = JOIN[4] + 0.4
T4_STAMBUL = 178.32
T4_NADUVNAYA = 187.9
T4_UBRAT = 202.0

S5 = JOIN[5] + 0.4
T5_BAN = 219.28
T5_KARTON = 231.3
T5_NOVAYA_ZELANDIYA = 244.58
T5_FRANCIYA = 258.78

S6 = JOIN[6] + 0.4
T6_NOBEL = 276.22
T6_RATUSHA = 288.54
T6_OPERA = 295.92
T6_POLYUBUYTES = 323.2   # призыв — нужна картинка

S7 = JOIN[7] + 0.4
T7_DAVE = 342.42
T7_EVERHOLES = 350.42
T7_20MLN = 360.2
T7_POSMOTRITE = 365.2   # призыв — нужна картинка

FIRST = {1: T1_NASA, 2: T2_INDIA, 3: T3_AMERICAN, 4: T4_STAMBUL, 5: T5_BAN, 6: T6_NOBEL, 7: T7_DAVE}

_ST = {
    1: ("Телескоп в 100 раз шире Hubble", "NASA, США"),
    2: ("Взобрался на отвесную скалу без страховки", "Индия"),
    3: ("ИИ-робот провалил домашние дела", "США"),
    4: ("Гигантскую чайку велели убрать", "Стамбул, Турция"),
    5: ("Картонные дома и собор архитектора Бана", "Япония / Новая Зеландия"),
    6: ("Город превратили в световую галерею", "Стокгольм, Швеция"),
    7: ("Сны режиссёра стали фильмом", "США"),
}
STORIES = []
for _n in ORDER:
    _title, _place = _ST[_n]
    _t0 = JOIN[_n]
    STORIES.append((_t0, _title, _place, 2.8))   # dur = 2.4 + (S_n-JOIN_n)=0.4 → 2.8, одинаково для всех (первое приближение)
    ev(_t0, "whoosh", -14)

NUM = {n: i for i, n in enumerate(ORDER, 1)}


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}
NEXT_T0 = {n: (JOIN[ORDER[NUM[n]]] if NUM[n] < len(ORDER) else OUTRO_AT) for n in ORDER}
WINDOW = {n: NEXT_T0[n] - CONTENT_AT[n] for n in ORDER}

# ────────────────────────────────────────────────────────────── холодный старт: визуальные байты ALPHA 0.1, плотнее прежнего
BYTES = [
    (T_GLUBINY, "copy_B9FADC92-211B-461F-BB8D-61CF9C4348DD.mp4", 30.0, CROP_TELESCOPE),      # не с 0: там титр «GALACTIC CENTER»
    (T_GLUBINY + 0.75, "copy_B9FADC92-211B-461F-BB8D-61CF9C4348DD.mp4", 80.0, CROP_TELESCOPE),
    (T_VOZMOZHNOSTYAM, "climber_monk.mp4", 5.5, None),         # с 5-й с скалолаз в середине кадра (проба 105,5); с 1-й — у нижнего края, «cover» его режет
    (T_VOZMOZHNOSTYAM + 0.75, "climber_monk.mp4", 7.0, None),
    (T_ISKINT, "copy_23ED63C5-A213-4E57-9F78-151A250141DC.mp4", 5.0, CROP_ROBOT_A),
    (T_INTERESNO, "copy_C7CA1965-0A2A-4753-B1A5-368825465BE8.mp4", 25.0, CROP_BAN),            # Бан у трибуны
    (T_ZABAVNO, "copy_09E5F169-A5E8-40CA-AD8E-3F70FE87C47C.mp4", 2.0, CROP_SEAGULL),
    (T_NEVEROYATNO, "copy_30539D78-6853-4432-8264-DE64E14ECE1F.mp4", 12.0, CROP_STOCKHOLM),
    (T_NEVEROYATNO + 0.65, "copy_7AA9011E-78C1-41E0-A1CA-7C3C6374A1A4.mp4", 10.0, CROP_AIFILM),
]


# ЕГО ОТСМОТР v1 08.12 («начало не нравится вообще, сратое качество»): полноэкранные вспышки экранных записей 384 px — брак.
# Возврат к ТРЁМ КОНТЕЙНЕРАМ (как в 28-11…05-12), но внутри них сюжеты меняются хаотично: один в первом, второй во втором,
# третий снова в первом… ни один не доигрывает до конца. Его слово: «записывай».
TEASER_BOXES = [(84, 150, 584, 329), (668, 150, 584, 329), (1252, 150, 584, 329)]   # ряд из трёх окон 16:9 до правого края безопасной зоны
TEASER_CLIPS = [   # (файл, старт, кроп, cy) — по одному на сюжет; качество: 384 px → 540 px (×1,4), не во весь экран
    ("roman_udf.mp4", 126.0, None, 0.5),                                                 # NASA SVS 1080p — крупные галактики (лист fetch)
    ("climber_monk.mp4", 5.5, None, 0.5),
    ("copy_23ED63C5-A213-4E57-9F78-151A250141DC.mp4", 5.0, CROP_ROBOT_A, 0.5),
    ("copy_09E5F169-A5E8-40CA-AD8E-3F70FE87C47C.mp4", 2.0, CROP_SEAGULL, 0.35),
    ("copy_C7CA1965-0A2A-4753-B1A5-368825465BE8.mp4", 25.0, CROP_BAN, 0.5),
    ("copy_30539D78-6853-4432-8264-DE64E14ECE1F.mp4", 12.0, CROP_STOCKHOLM, 0.5),
    ("copy_7AA9011E-78C1-41E0-A1CA-7C3C6374A1A4.mp4", 10.0, CROP_AIFILM, 0.4),
]
TEASER = []   # (время смены, контейнер, сюжет, номер захода этого сюжета)
_rnd = random.Random(8)
_t, _ci, _seen = START0 + 0.05, 0, {}   # первое окно — сразу с первого кадра ролика (мастер стартует с 0,50 после вырезанного «два»)
_boxes_order = [0, 1, 2]
while _t < HOLD[0][0] - 0.6:
    _b = _boxes_order[len(TEASER) % 3] if len(TEASER) < 3 else _rnd.choice([b for b in range(3) if b != TEASER[-1][1]])
    _n = _seen.get(_ci % 7, 0)
    TEASER.append((round(_t, 2), _b, _ci % 7, _n))
    _seen[_ci % 7] = _n + 1
    _ci += 1
    _t += 0.5 if len(TEASER) < 3 else _rnd.choice([0.8, 0.9, 1.0, 1.1, 1.3])


def teaser_windows(t, dim):
    """три окна-тизера: в каждом — последний назначенный ему сюжет, с кадра смены; при смене — короткий засвет окна"""
    layers = []
    for b, box in enumerate(TEASER_BOXES):
        ev_ = [e for e in TEASER if e[1] == b and e[0] <= t]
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
    k_gone = smoother(seg(t, HOLD[0][0] - 0.45, HOLD[0][0] - 0.1))
    dim = 1 - 0.55 * k_title   # под титульной плитой тизеры и окно ведущей не исчезают (30.11), приглушены
    img = S.over(img, *teaser_windows(t, dim))
    for e in TEASER:   # засвет на каждой смене
        if e[0] <= t < e[0] + 0.14:
            img = S.flash(img, seg(t, e[0], e[0] + 0.14), 0.35)
    layers = [S.olga_window(t, seg(t, 0.0, 0.5) * (1 - seg(t, HOLD[0][0] - 0.3, HOLD[0][0])) * dim, box=(1516, 720, 320, 180))]
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0 and k_gone < 1:
        img = S.over(img, S.alpha(S.title_card(k_title, cy=790), 1 - k_gone))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    if t < TITLE:
        img = S.over(img, S.captions(t, y=S.CAP_Y + 40, a=1 - smoother(seg(t, TITLE - 0.25, TITLE))))
    return img


# ────────────────────────────────────────────────── сюжет 1: телескоп NASA
def sc02(t):
    return stinger(stinger_base(t, 1, ("Телескоп в 100 раз шире Hubble", "имени Нэнси Грейс Роман", kick(1, "США"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_TELESCOPE, "click", -20)


def sc03(t):
    t0 = CONTENT_AT[1]
    # его отсмотр v1: экранная запись 384 px — «всратое качество, найди красивое» → NASA SVS 1080p/4K (релиз, fetch 48154914308):
    # roman_udf.mp4 — симуляция сверхглубокого поля (4–30, 44–62, 110–176 с — галактики; 72–88 — схема с надписью Hubble, 182+ — лого NASA: не брать),
    # roman_bp.mp4 — пролёт у телескопа без текста. Три плана по смыслу речи: снимок → сам телескоп → «посмотрите на красоты»
    if t < T1_TELESCOPE + 6.0:
        fr = V("roman_udf.mp4", 124.0, SPACE_BOX[2:], None, speed=1.0, src_end=124.0 + (T1_TELESCOPE + 6.0 - t0) + 0.5).at(t - t0)
    elif t < T1_POSMOTRITE:
        fr = V("roman_bp.mp4", 8.0, SPACE_BOX[2:], None, speed=1.0, src_end=8.0 + (T1_POSMOTRITE - T1_TELESCOPE - 6.0) + 0.5).at(t - T1_TELESCOPE - 6.0)
    else:
        fr = V("roman_udf.mp4", 140.0, SPACE_BOX[2:], None, speed=1.0, src_end=140.0 + (NEXT_T0[1] - T1_POSMOTRITE) + 0.5).at(t - T1_POSMOTRITE)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Новый космический глаз"),
             telescope_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_W, [("Телескоп", "имени Нэнси Грейс Роман"), ("Поле зрения", "в 100 раз шире Hubble"), ("Задача", "разгадать тайны вселенной")],
                             t, [t0 + 0.6, T1_HUBBLE, t0 + WINDOW[1] * 0.6])
    label = "NASA · симуляция снимка телескопа" if (t < T1_TELESCOPE + 6.0 or t >= T1_POSMOTRITE) else "NASA · телескоп имени Нэнси Грейс Роман"
    return vbox(t, t0, fr, label, SPACE_BOX, right=right, chips=chips)


ev(T1_HUBBLE, "tick", -20); ev(T1_POSMOTRITE, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: монах на отвесной скале (Индия)
def sc04(t):
    return stinger(stinger_base(t, 2, ("На отвесной скале — без страховки", "монах взбирается голыми руками", kick(2, "Индия"))), t, 2)


ev(S2, "swoosh", -16); ev(T2_INDIA, "click", -20)


def sc05(t):
    # клип короче сцены (10,4 с) — первый заход, покрывает окно замедлением (не растяжка на весь сюжет, а честное ×0,55)
    t0 = CONTENT_AT[2]
    fr = V("climber_monk.mp4", 0.0, MONK_BOX[2:], None, speed=0.54, src_end=10.4).at(t - t0)   # 10,4/0,54 = 19,3 с ≥ SC05_DUR — без замирания
    right = [S.panel(RP, entry(t, t0, 0.5), title="Скалолаз без страховки"),
             S.map_panel(MAPBOX_T, t - t0, "India", 78.9, 22.6, 22.0, point=(78.9, 22.6), label="Индия")]
    chips = S.chips_by_cues(CH_MONK, [("Снаряжение", "никакого — только руки и ноги"), ("В сети", "набирает популярность")], t, [T2_NIKAKIH, t0 + 0.6])
    return vbox(t, t0, fr, "Индия · подъём по отвесной скале", MONK_BOX, right=right, chips=chips)


SC05_DUR = 19.0


def sc06(t):
    # второй заход (O29): другой старт, ещё медленнее — под призыв «вот только посмотрите» (104,98)
    t0 = CONTENT_AT[2] + SC05_DUR
    fr = V("climber_monk.mp4", 1.5, MONK_BOX[2:], None, speed=0.35, src_end=10.4).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Повтор, замедленно"),
             S.map_panel(MAPBOX_T, t - t0, "India", 78.9, 22.6, 22.0, point=(78.9, 22.6), label="Индия")]
    chips = S.chips_by_cues(CH_MONK, [("Вопрос", "многолетняя практика или ракурс съёмки?")], t, [t0 + 0.6])
    return vbox(t, t0, fr, "Индия · повтор, замедленно", MONK_BOX, right=right, chips=chips)


SC06_DUR = 23.0
ev(T2_POSMOTRITE, "tick", -20)


def sc06b(t):
    # клип исчерпан — реакция ведущей с панелью на оставшуюся часть монолога (без растяжки видео)
    # его отсмотр v1 (2:00): «карта, плашки, вывод — зачем это держать на экране, где ведущая?» — только ведущая, без панелей и чипов
    t0 = CONTENT_AT[2] + SC05_DUR + SC06_DUR
    return flash_in(olga_frame(t), t, t0)


ev(T2_GOLOVA, "tick", -20)

# ────────────────────────────────────────────────── сюжет 3: ИИ-робот и домашние дела (США)
def sc07(t):
    return stinger(stinger_base(t, 3, ("ИИ-робот провалил тест на домашние дела", "чуть не спалил сковородку", kick(3, "США"))), t, 3)


ev(S3, "swoosh", -16); ev(T3_AMERICAN, "click", -20)
# окно сюжета (WINDOW[3]) короче суммы длин трёх клипов (27+30+21=78 с) — делим окно на три равные части,
# каждый клип ПОКАЗЫВАЕТСЯ ЧАСТИЧНО (src_end=ROBOT_SEG короче самого клипа — обрезка, не растяжка и не фриз)
ROBOT_SEG = WINDOW[3] / 3.0


def sc08(t):
    t0 = CONTENT_AT[3]
    fr = V("copy_23ED63C5-A213-4E57-9F78-151A250141DC.mp4", 0.0, ROBOT_A_BOX[2:], CROP_ROBOT_A, speed=1.0, src_end=ROBOT_SEG).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Испытание ИИ-робота"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 50.0, point=(-98.0, 40.0), label="США")]
    chips = S.chips_by_cues(CH_W, [("Задача", "доверили домашние дела"), ("Среда", "виртуальная обстановка")], t, [t0 + 0.6, T3_AMERICAN])
    return vbox(t, t0, fr, "США · ИИ-робот дома", ROBOT_A_BOX, right=right, chips=chips)


def sc09(t):
    t0 = CONTENT_AT[3] + ROBOT_SEG
    fr = V("copy_3CDB75C7-62CC-4A5A-8A85-00B72B9F7AB0.mp4", 0.0, ROBOT_B_BOX[2:], CROP_ROBOT_B, speed=1.0, src_end=ROBOT_SEG).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Почти возгорание"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 50.0, point=(-98.0, 40.0), label="США")]
    chips = S.chips_by_cues(CH_W, [("Итог эксперимента", "сковородка чуть не загорелась")], t, [T3_SKOVORODKA])
    return vbox(t, t0, fr, "США · лабораторный тест", ROBOT_B_BOX, right=right, chips=chips)


ev(T3_SKOVORODKA, "tick", -20)


def sc10(t):
    t0 = CONTENT_AT[3] + 2 * ROBOT_SEG
    fr = V("copy_AF06A74E-61A6-4BBB-9358-7BCEF9AF7C82.mp4", 1.0, ROBOT_C_BOX[2:], CROP_ROBOT_C, speed=1.0, src_end=1.0 + ROBOT_SEG).at(t - t0)   # 0–1 с клипа тёмные (лист 4 с)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Выводы"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 50.0, point=(-98.0, 40.0), label="США")]
    chips = S.chips_by_cues(CH_W, [("Без человека", "у плиты всё равно никак")], t, [T3_STOYAT])
    return vbox(t, t0, fr, "США · кухня под присмотром ИИ", ROBOT_C_BOX, right=right, chips=chips)


ev(T3_STOYAT, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: гигантская чайка (Стамбул)
def sc11(t):
    return stinger(stinger_base(t, 4, ("Гигантскую чайку велели убрать", "надувная чайка 11,5 метров на кофейне", kick(4, "Турция"))), t, 4)


ev(S4, "swoosh", -16); ev(T4_STAMBUL, "click", -20)


def sc12(t):
    t0 = CONTENT_AT[4]
    fr = V("copy_09E5F169-A5E8-40CA-AD8E-3F70FE87C47C.mp4", 0.0, SEAGULL_BOX[2:], CROP_SEAGULL, speed=min(1.0, round(20.5 / max(1.0, WINDOW[4]) - 0.01, 2)) or 1.0,
           src_end=20.5, loop=True).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Дело о пропавшей букве"),
             S.map_panel(MAPBOX_T, t - t0, "Turkey", 35.0, 39.0, 20.0, point=(28.98, 41.01), label="Стамбул")]
    chips = S.chips_by_cues(CH_MONK, [("Размер", "11,5 метра"), ("Шутка", "будто стащила букву с вывески"), ("Итог", "власти велели убрать")],
                             t, [t0 + 0.6, T4_NADUVNAYA, T4_UBRAT])
    return vbox(t, t0, fr, "Стамбул · кофейня Espressolab", SEAGULL_BOX, right=right, chips=chips)


ev(T4_NADUVNAYA, "tick", -20); ev(T4_UBRAT, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: архитектор Сигэру Бан
def sc13(t):
    return stinger(stinger_base(t, 5, ("Картонные дома и собор", "архитектор Сигэру Бан", kick(5, "Япония"))), t, 5)


ev(S5, "swoosh", -16); ev(T5_BAN, "click", -20)
BAN_VIDEO_LEN = 22.0


def sc14(t):
    t0 = CONTENT_AT[5]
    fr = V("copy_C7CA1965-0A2A-4753-B1A5-368825465BE8.mp4", BAN_SRC, BAN_BOX[2:], CROP_BAN, speed=1.0, src_end=min(BAN_END, BAN_SRC + BAN_VIDEO_LEN)).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Архитектор Сигэру Бан"),
             S.map_panel(MAPBOX_T, t - t0, "Japan", 138.0, 37.0, 22.0, point=(139.7, 35.7), label="Япония")]
    chips = S.chips_by_cues(CH_W, [("Материал", "прочные картонные трубы"), ("Назначение", "жильё после стихийных бедствий")],
                             t, [T5_KARTON, t0 + 3.0])
    return vbox(t, t0, fr, "Япония · архитектор на лекции", BAN_BOX, right=right, chips=chips)


BAN_PHOTOS = [PHOTO_LOGHOUSE, PHOTO_CATHEDRAL_IN, PHOTO_CATHEDRAL_OUT, PHOTO_PAVILION]
BAN_PHOTO_LABELS = ["Временный дом из картонных труб", "Картонный собор в Крайстчёрче · внутри", "Картонный собор в Крайстчёрче · снаружи", "Павильон Японии, Ганновер"]


def sc15(t):
    t0 = CONTENT_AT[5] + BAN_VIDEO_LEN
    dur = max(7.5, (NEXT_T0[5] - t0) / len(BAN_PHOTOS))
    i = min(len(BAN_PHOTOS) - 1, int((t - t0) // dur))
    fr = C.kb(C.foto(BAN_PHOTOS[i]), (t - t0 - i * dur), size=PHOTO_BOX[2:], dur=dur)
    # центр карты смещён к югу, иначе Крайстчёрч (−43,5) выпадает за нижний край окна (проба 243,5)
    right = [S.panel(RP, entry(t, t0, 0.5), title="От дома до собора"),
             S.map_panel(MAPBOX_T, t - t0, "New Zealand", 171.5, -42.5, 20.0, point=(172.6, -43.5), label="Крайстчёрч")]
    chips = S.chips_by_cues(CH_W, [("Новая Зеландия", "построил собор из такого же картона"), ("5 декабря", "выставка работ открылась во Франции")],
                             t, [T5_NOVAYA_ZELANDIYA, T5_FRANCIYA])
    img = S.over(S.blur_fill(fr), S.framed(fr, PHOTO_BOX, entry(t, t0), r=10, label=BAN_PHOTO_LABELS[i], live=False, slide=(0, 40)))
    img = S.over(img, S.olga_window(t, entry(t, t0), box=OLGA_R), *right, chips)
    img = chrome(img, t)
    return flash_in(img, t, t0)


# ────────────────────────────────────────────────── сюжет 6: Стокгольм, световой фестиваль
def sc16(t):
    return stinger(stinger_base(t, 6, ("Город превратили в световую галерею", "фестиваль к юбилею Нобелевской премии", kick(6, "Швеция"))), t, 6)


ev(S6, "swoosh", -16); ev(T6_NOBEL, "click", -20)


def sc17(t):
    t0 = CONTENT_AT[6]
    fr = V("copy_30539D78-6853-4432-8264-DE64E14ECE1F.mp4", 0.0, STOCKHOLM_BOX[2:], CROP_STOCKHOLM,
           speed=min(1.0, round(STOCKHOLM_END / max(1.0, WINDOW[6]) - 0.01, 2)) or 1.0, src_end=STOCKHOLM_END).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="125 лет Нобелевской премии"),
             S.map_panel(MAPBOX_T, t - t0, "Sweden", 18.0, 59.6, 14.0, point=(18.07, 59.33), label="Стокгольм")]   # центр на городе: при центре 62° точка выпадала за низ окна (проба 276)
    chips = S.chips_by_cues(CH_W, [("Инсталляций", "19 световых объектов"), ("Ратуша", "история борьбы с онкологией"), ("Бесплатно", "до 13 декабря")],
                             t, [t0 + 0.6, T6_RATUSHA, T6_POLYUBUYTES])
    return vbox(t, t0, fr, "Стокгольм · световая галерея", STOCKHOLM_BOX, right=right, chips=chips)


ev(T6_RATUSHA, "tick", -20); ev(T6_OPERA, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: ИИ-фильм из снов
def sc18(t):
    return stinger(stinger_base(t, 7, ("Сны режиссёра стали фильмом", "двухминутный фантастический ролик нейросетью", kick(7, "США"))), t, 7)


ev(S7, "swoosh", -16); ev(T7_DAVE, "click", -20)


def sc19(t):
    t0 = CONTENT_AT[7]
    fr = V("copy_7AA9011E-78C1-41E0-A1CA-7C3C6374A1A4.mp4", 0.0, AIFILM_BOX[2:], CROP_AIFILM, speed=1.0, src_end=min(74.0, WINDOW[7])).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Фильм из снов"),   # надписи только по-русски; название фильма — в её речи и субтитре
             film_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_MONK, [("Режиссёр", "Дэйв Уокер"), ("Без актёров и декораций", "фильм целиком сделан ИИ"), ("Просмотров", "уже более 20 миллионов")],
                             t, [T7_DAVE, T7_EVERHOLES, T7_20MLN])
    return vbox(t, t0, fr, "США · кадр из фильма снов", AIFILM_BOX, right=right, chips=chips)


ev(T7_EVERHOLES, "tick", -20); ev(T7_20MLN, "tick", -20); ev(T7_POSMOTRITE, "tick", -20)


# ────────────────────────────────────────────────────────────── финал
def sc20(t):
    if S.olga_hold(t) is not None:
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     S.kicker_line(k, "Делитесь впечатлениями в комментариях", x=84, y=230))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO_AT + 1.0, OUTRO_AT + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
    return flash_in(img, t, HOLD[-1][1])


_B0 = [
    (START0, sc01),   # первая сцена начинается с начала ПЕРВОГО отрезка (0,0 вне отрезков → OUT вернул бы конец ролика)
    (JOIN[1], sc02), (CONTENT_AT[1], sc03),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05), (CONTENT_AT[2] + SC05_DUR, sc06), (CONTENT_AT[2] + SC05_DUR + SC06_DUR, sc06b),
    (JOIN[3], sc07), (CONTENT_AT[3], sc08), (CONTENT_AT[3] + ROBOT_SEG, sc09), (CONTENT_AT[3] + 2 * ROBOT_SEG, sc10),
    (JOIN[4], sc11), (CONTENT_AT[4], sc12),
    (JOIN[5], sc13), (CONTENT_AT[5], sc14), (CONTENT_AT[5] + BAN_VIDEO_LEN, sc15),
    (JOIN[6], sc16), (CONTENT_AT[6], sc17),
    (JOIN[7], sc18), (CONTENT_AT[7], sc19),
    (OUTRO_AT, sc20),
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


ca(0.0, 10.0, "zvuk/intro_upbeat.wav", 0.0, -26.0)

if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
