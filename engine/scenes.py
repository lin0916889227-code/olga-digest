#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Раскадровка выпуска «ОЛЬГА Дайджест» 05-12: 9 сюжетов на единой шкале речи Ольги.

Сюжеты (хронологический номер в мастер-записи → о чём, какой материал):
1 Экс-подрядчик NASA украл и выставил на продажу колесо от лунохода — clip-03.mp4 (новостной экран, 36,0 с)
2 Китай: футбольное поле устроили на наклонной площадке в горах — clip-09.mp4 (вирусный ролик, 10,1 с)
3 Сингапур: сотрудник сделал нейросетью фейк-фото крокодила в водохранилище — clip-05.mp4 (10 News, 39,0 с)
4 Нью-Йорк: робот за 89 тысяч долларов гуляет по Пятой авеню — clip-08.mp4 (вертикальное видео, 52,4 с)
5 Бали: китайская компания показала полёт летающего автомобиля — clip-07.mp4 (новостной экран, 51,1 с)
6 Великобритания: бабушка на электросамокате отключает чужую рождественскую иллюминацию — clip-04.mp4 (The Guardian, 23,3 с)
7 Новая Зеландия: нелетающих попугаев какапо спасают от вымирания (51 → 325 особей) — clip-01.mp4 (12,1 с) + 3 фото
8 Австралия: учитель создал фотоаппарат меньше 2,5 см — clip-02.mp4 (новостные скриншоты, 25,9 с)
9 Индия: мужчина прошёл 8 км, перебрасывая мячик между клюшками для гольфа — clip-06.mp4 (25,3 с)

Порядок — как в записи, без перестановок (команды на смену порядка не было).

ВАЖНО О ТОЧНОСТИ: кропы исходников (crop=None везде) и размеры окон — ПЕРВОЕ ПРИБЛИЖЕНИЕ,
не промерены числом по кадрам by brightness (как для прошлых дней). Обязательно «лист исходника
по секунде» на пробах Fable перед полным прогоном — может понадобиться точечный crop под реальные
чёрные поля/плашки каждого клипа. Стыков дублей в записи не найдено по доступным данным (один
непрерывный дубль по словам Андрея) — тем не менее `python3 proverka.py perehody` перед пробами
ОБЯЗАТЕЛЕН по алгоритму, вдруг ошибаюсь.

ВСТУПЛЕНИЕ ПО-НОВОМУ (его слово 07.12.2026, эксперимент ALPHA 0.1 «визуальные байты»): раньше три
сюжета показывались целиком в окнах — это раскрывало зрителю суть заранее. Теперь — короткие
полноэкранные вспышки (без рамок, без подписей) под конкретные слова анонса, 3 сюжета по 2 вспышки
каждый, не показывающие сюжет целиком. Подробности — Google Docs «ОЛЬГА — РЕДАКЦИЯ: Система
удержания ALPHA 0.1».
"""
from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H, seg, smoother, cue

_TICKER = {
    1: "Экс-подрядчик NASA признал: украл и выставил на продажу колесо от лунохода",
    2: "Китай: футбольное поле устроили на наклонной площадке в горах",
    3: "Сингапур: нейросеть-фейк с крокодилом в водохранилище обернулся судом",
    4: "Нью-Йорк: робот за 89 тысяч долларов гуляет по Пятой авеню",
    5: "Бали: китайская компания показала полёт летающего автомобиля",
    6: "Великобритания: бабушка на электросамокате гасит чужие гирлянды",
    7: "Новая Зеландия: нелетающих попугаев какапо спасают от вымирания",
    8: "Австралия: учитель создал работающий фотоаппарат меньше 2,5 см",
    9: "Индия: мужчина прошёл 8 км, перебрасывая мячик между клюшками для гольфа",
}
ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9]
TICKER = [_TICKER[n] for n in ORDER]

EVENTS = []          # (мастер-время, звук, дБ) — читает sborka.py

END = 392.05  # хвост записи: «до скорого» кончается 391,66, улыбка до 392,0; с 392,0–392,5 — заставка CapCut (пробы хвоста по 0,1 с, 07.12)

# Стыки дублей в записи — numpy-скан proverka.py perehody В ОБЛАКЕ (07.12.2026, прогон 47842409748): по одному перед
# каждым сюжетом и перед прощанием. Границы отрезков — ПО ЗВУКУ (правило его отсмотра v2 04.12: «обрубаешь слова»):
# самая длинная пауза RMS 10 мс < −50 дБ внутри стыка (styki.json того же прогона); конец отрезка = начало паузы + 0,12,
# старт следующего = конец паузы − 0,08, но не позже чем за 0,25 с до её первого слова по whisper. Стык 1 (интро → сюжет 1,
# 8,63–10,23): паузы в звуке НЕТ (0,07 с), речь «я начинаю» идёт через видеопереход — не режем, замершие кадры закрывает
# красная шторка + отбивка на студийном фоне (stinger_base). Неподвижные кадры остальных стыков ВЫБРОШЕНЫ из шкалы (CUTS).
HOLD = [(8.63, 10.23), (60.13, 61.90), (91.23, 93.00), (133.03, 134.80), (169.83, 171.60), (205.53, 207.20),
        (242.33, 243.03), (308.36, 309.13), (344.33, 346.10), (375.83, 377.60)]
ENDP = {2: 60.19, 3: 90.95, 4: 133.06, 5: 169.55, 6: 205.36, 7: 242.05, 8: 308.52, 9: 344.05, 10: 376.29}   # конец отрезка ПЕРЕД стыком n
# ENDP[4]: его отсмотр v1 («в переходе звучит слово „четыре“») — счёт дубля после «пятую точку» (132,96), whisper его не поймал, RMS-пауза нашлась
# уже после него (133,81) → конец отрезка сразу после последнего слова, не по паузе. Проверять стыки и по словам, не только по паузе.
START = {2: 60.47, 3: 91.77, 4: 133.96, 5: 170.61, 6: 205.77, 7: 242.41, 8: 308.61, 9: 344.13, 10: 376.59}  # старт отрезка ПОСЛЕ стыка n (10 — прощание)
SEGMENTS = []   # заполняется после якорей (граница интро/сюжет 1 — по её первому слову S1)
WIPE_IN = 0.55  # красная шторка входит за столько до конца отрезка (и не позже начала визуального стыка)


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
# ВАЖНО: фразы ниже — ТОЧНО то, что услышал whisper (с его ошибками: «долу находы», «на боли»,
# «подохранилище», «ходдогами», «КАКО»), не выверенный текст golos/olga_text.txt.
Q = {}


def q(name, phrase, after=0.0):
    Q[name] = cue(phrase, after)
    return Q[name]


# ── вступление и 3 тизера (ALPHA 0.1)
T_BIZNES = q("t_biznes", "сегодня у нас с вами бизнес", 0)
T_FUTBOL = q("t_futbol", "масштаба футбол в небесах", T_BIZNES)
T_BABUSHKA = q("t_babushka", "и бабушка которая объявила", T_FUTBOL)
TITLE = q("title", "подписывайтесь скорее я начинаю", T_BABUSHKA)

# ── сюжет 1: колесо лунохода (NASA)
S1 = q("s1", "нет но я понимаю когда воруют колеса", TITLE)
T1_LUNOHOD = q("t1_lunohod", "но чтобы даже и долу находы добрались", S1)
T1_40K = q("t1_40k", "стоимостью более 40 тысяч долларов", T1_LUNOHOD)
T1_FB = q("t1_fb", "продажу через facebook", T1_40K)
T1_POPALOS = q("t1_popalos", "объявление попалось на глаза сотруднику", T1_FB)
T1_VINU = q("t1_vinu", "признал свою вину", T1_POPALOS)

# ── сюжет 2: футбольное поле в горах (Китай)
S2 = q("s2", "китай", T1_VINU)
T2_FIELD = q("t2_field", "футбольное поле устроили прямо в небесах", S2)
T2_HEIGHT = q("t2_height", "на какой высоте предлагают", T2_FIELD)
T2_SPUSK = q("t2_spusk", "за мячиком потом полдня", T2_HEIGHT)

# ── сюжет 3: нейросеть-крокодил (Сингапур)
S3 = q("s3", "ну что друзья мои очередная шуточка", T2_SPUSK)
T3_CROC = q("t3_croc", "вас создал фотографию крокодила", S3)
T3_SUSPEND = q("t3_suspend", "приостановили всю деятельность", T3_CROC)
T3_OBVIN = q("t3_obvin", "теперь ему объявили обвинения", T3_SUSPEND)

# ── сюжет 4: робот за 89 тысяч (Нью-Йорк)
S4 = q("s4", "робот за 89 тысяч долларов вышел на прогулку", T3_OBVIN)
T4_AVENUE = q("t4_avenue", "пятой авеню жестикулируя", S4)
T4_HOTDOG = q("t4_hotdog", "даже киоску с ходдогами", T4_AVENUE)
T4_89K = q("t4_89k", "а вообще за 89 тысяч долларов", T4_HOTDOG)

# ── сюжет 5: летающий автомобиль (Бали)
S5 = q("s5", "на боли продемонстрировали летающий автомобиль", T4_89K)
T5_COMPANY = q("t5_company", "китайская компания продемонстрировала на боли", S5)
T5_QUESTION = q("t5_question", "меня только вот в данном случае один вопрос", T5_COMPANY)

# ── сюжет 6: бабушка-гринч (Великобритания)
S6 = q("s6", "а в великобритании бабушка объявила войну", T5_QUESTION)
T6_SCOOTER = q("t6_scooter", "подъехала на своем электросамокате", S6)
T6_OTKL = q("t6_otkl", "приспокойно отключила рождественскую", T6_SCOOTER)
T6_GRINCH = q("t6_grinch", "ее уже назвали бабушкой гринчем", T6_OTKL)

# ── сюжет 7: попугай какапо (Новая Зеландия)
S7 = q("s7", "а вы знаете много птиц которые не летают", T6_GRINCH)
T7_KAKAPO = q("t7_kakapo", "в новой зеландии не летающих попугая", S7)
T7_1995 = q("t7_1995", "к 1995 году на всей планете", T7_KAKAPO)
T7_325 = q("t7_325", "день их уже 325", T7_1995)

# ── сюжет 8: крошечный фотоаппарат (Австралия)
S8 = q("s8", "помните раньше в шпионские фильмах", T7_325)
T8_25SM = q("t8_25sm", "меньше чем", S8)
T8_YEAR = q("t8_year", "у изобретателя ушел почти год", T8_25SM)

# ── сюжет 9: мячик между клюшками (Индия)
S9 = q("s9", "нет ну чем только себя люди в последнее время", T8_YEAR)
T9_8KM = q("t9_8km", "преодолел почти 8 километров", S9)

OUTRO = q("outro", "ну что друзья мои на сегодня моя копилочка", T9_8KM)
BYE = q("bye", "подписывайтесь на канал ставьте лайк", OUTRO)

FIRST = {1: S1, 2: S2, 3: S3, 4: S4, 5: S5, 6: S6, 7: S7, 8: S8, 9: S9}   # её первое слово сюжета
SEG = {0: (0.0, S1), 1: (S1, ENDP[2])}
for _n in range(2, 10):
    SEG[_n] = (START[_n], ENDP[_n + 1])
SEG[10] = (START[10], END)
SEGMENTS[:] = [SEG[i] for i in range(11)]
CUTS = [(ENDP[n], START[n]) for n in ENDP]   # выброшенные паузы стыков (тишина, речи нет)
JOIN = {1: S1}
JOIN.update({n: START[n] for n in range(2, 10)})   # отрезок сюжета стартует сразу после вырезанной паузы
OUTRO_AT = START[10]
for _n in ORDER:
    assert JOIN[_n] <= FIRST[_n] < (ENDP[_n + 1] if _n < 9 else ENDP[10]), ("якорь вне отрезка", _n, JOIN[_n], FIRST[_n])

S.OLGA_HOLD = list(HOLD)
S.CAP_BREAKS = list(CUTS)

OLGA_R = (1276, 100, 560, 315)
RP = (1150, 505, 666, 270)
MAPBOX_T = (1150, 495, 666, 285)
CH = (84, 700, 1000, 60)
WIDE_BOX = (84, 140, 1000, 580)       # ландшафтные источники (какапо 848×464, футбол 720×1280 — середина кадра)
CH_W = (84, 760, 1000, 60)

# ── кропы (доли кадра 384×848), полосы промерены ЧИСЛОМ в облаке (макс яркость строк, порог 14; прогон 47842409748) +
# листы-сетки по секунде: внутри полос вырезаны чужие титры/логотипы (правило 29.11: чужие подписи на экране — брак)
CROP_NASA = (0.0, 0.335, 1.0, 0.600)   # clip-03: полоса 0.222–0.779; сверху титр «US Attorney's Office…» до 0.335, снизу белая плашка «Ex NASA…» с 0.60
CROP_GUARD = (0.0, 0.515, 1.0, 0.717)  # clip-04: шапка The Guardian 0.284–0.49, подпись Facebook/… до 0.515, видео CCTV до 0.717
CROP_SING = (0.0, 0.220, 1.0, 0.680)   # clip-05: 10 NEWS 0.18–0.21 сверху, английские субтитры 0.69–0.73 снизу
CROP_IND = (0.0, 0.173, 1.0, 0.829)    # clip-06: чистые чёрные полосы, титров нет
CROP_BALI = (0.0, 0.415, 1.0, 0.545)   # clip-07: полоса 0.377–0.624; логотипы (красный + «Sumber Video XINHUA») до 0.41, индонезийские титры с 0.55 (пробы 07.12)
CROP_ROBOT = (0.0, 0.425, 1.0, 0.633)  # clip-08: полоса 0.369–0.633; «New York City, USA», дата и COMMENT до 0.42 (пробы 07.12)
SRC_W, SRC_H = 384, 848


def strip_box(crop, x=84, top=160, scale=2.6, srcw=SRC_W, srch=SRC_H, maxw=1000):
    """окно под полосу внутри контейнера: ширина ≤2,6× исходной полосы, пропорции полосы"""
    pw, ph = (crop[2] - crop[0]) * srcw, (crop[3] - crop[1]) * srch
    w = int(min(maxw, round(pw * scale)))
    h = int(round(w * ph / pw))
    return (x, top, w, h)


NASA_BOX = strip_box(CROP_NASA, top=140)    # 998×~585
GUARD_BOX = strip_box(CROP_GUARD, top=200)  # 998×~445
BALI_BOX = strip_box(CROP_BALI, top=260)    # 998×~287 (полоса всего 110 px — крупнее нельзя)
ROBOT_BOX = strip_box(CROP_ROBOT, top=190)  # 998×~460
SING_BOX = (84, 150, 512, 520)              # почти квадрат 384×390 → ×1,33; у ЛЕВОГО края (его отсмотр v1: «толпится в центре, слева пусто»), над чипами
IND_BOX = (690, 130, 492, 713)              # портрет 384×556 → ×1,28

_ST = {
    1: (S1, "Украденное колесо лунохода продавали в Facebook", "NASA, США"),
    2: (S2, "Футбольное поле устроили прямо в небесах", "Китай"),
    3: (S3, "Нейросеть-крокодил обернулась судом", "Сингапур"),
    4: (S4, "Робот за 89 тысяч долларов на Пятой авеню", "Нью-Йорк, США"),
    5: (S5, "Показан полёт летающего автомобиля", "Бали, Индонезия"),
    6: (S6, "Бабушка-гринч против чужих гирлянд", "Великобритания"),
    7: (S7, "Нелетающих попугаев какапо спасают от вымирания", "Новая Зеландия"),
    8: (S8, "Фотоаппарат меньше 2,5 сантиметра", "Австралия"),
    9: (S9, "8 километров с мячиком между клюшками", "Индия"),
}
STORIES = []
for _n in ORDER:
    _s, _title, _place = _ST[_n]
    _t0 = JOIN[_n]
    STORIES.append((_t0, _title, _place, 2.4 + max(0.0, _s - _t0)))   # отбивка тянется до 2,4 с после её первого слова
    ev(_t0, "whoosh", -14)

NUM = {n: i for i, n in enumerate(ORDER, 1)}


def kick(n, place=None):
    return "Сюжет %d" % NUM[n] + (" · " + place if place else "")


LT_HOLD = 2.5
CONTENT_AT = {n: JOIN[n] + STORIES[NUM[n] - 1][3] + LT_HOLD for n in ORDER}
NEXT_T0 = {n: (JOIN[ORDER[NUM[n]]] if NUM[n] < len(ORDER) else OUTRO_AT) for n in ORDER}
WINDOW = {n: NEXT_T0[n] - CONTENT_AT[n] for n in ORDER}


def fit(n, length):
    """скорость клипа, чтобы он покрыл окно сцены без замирания на последнем кадре (не быстрее 1×)"""
    return min(1.0, round(length / WINDOW[n] - 0.01, 2))


# длины клипов (ffprobe при промере папки) и подобранная скорость — клип короче окна замедляется
LEN = {1: 36.0, 2: 10.1, 3: 39.0, 4: 52.4, 5: 51.1, 6: 23.3, 7: 12.1, 8: 25.9, 9: 25.3}
SP = {n: fit(n, LEN[n]) for n in (1, 3, 4, 5, 6, 8, 9)}   # 2 и 7 — короткие ролики, идут ×0,6/×0,5 по кругу (loop)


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
    return seg(t, t0 + dur + SHUT, t0 + dur + SHUT + 0.6)   # плита уходит до dur+SHUT (шторка вошла заранее, red_wipe)


def stinger_base(t, n, lt):
    """кадр под отбивкой: пока тянется хвост перехода дублей (OLGA_HOLD) — студийный фон без ведущей (его слово 04.12:
    «на стыках ведущая не должна замирать… вообще»); дальше — ведущая живьём с нижней третью после ухода шторки"""
    if S.olga_hold(t) is not None:
        return chrome(C.studio_bg(t, 1.0), t)
    return olga_frame(t, lt=lt, lt_k=lt_after(t, n))


def red_wipe(img, k):
    """красная шторка story_open (та же геометрия, k 0..1 — вход слева направо) поверх кадра: закрывает хвост отрезка перед склейкой"""
    if k <= 0:
        return img
    im = C.layer()
    d = ImageDraw.Draw(im)
    x_in = C.lerp(-W * 0.6, W * 1.3, C.out_cubic(min(1.0, k))) * C.SS
    x_out = -W * 0.6 * C.SS
    d.polygon([(x_out - 380 * C.SS, 0), (x_in, 0), (x_in - 380 * C.SS, H * C.SS), (x_out - 760 * C.SS, H * C.SS)], fill=C.RED + (255,))
    return S.over(img, C.done(im))


def wipe_k(m):
    """доля входа шторки для мастер-времени m: в конце каждого отрезка, кроме последнего"""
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


def moon_panel(box, tt):
    """его отсмотр v2 (0:55): «туда луноход, луну какую-то… космическая хрень» — вместо карты США: звёзды, луна с кратерами
    и катящееся по лунной поверхности спицевое колесо (то самое, из сюжета); всё кодом, плоский стиль студии"""
    import math, random
    x, y, w, h = box
    im = C.layer()
    d = ImageDraw.Draw(im)
    ss = C.SS
    rnd = random.Random(5)
    for i in range(70):   # звёзды мерцают
        sx, sy = x + rnd.random() * w, y + 10 + rnd.random() * (h - 40)
        a = int(120 + 120 * (0.5 + 0.5 * math.sin(tt * 1.7 + i)))
        r = (1.2 if i % 3 else 2.0) * ss
        d.ellipse([sx * ss - r, sy * ss - r, sx * ss + r, sy * ss + r], fill=C.WHITE + (a,))
    cx, cy, R = x + w * 0.72, y + h * 0.42, min(h * 0.36, 110)   # луна
    d.ellipse([(cx - R * 1.35) * ss, (cy - R * 1.35) * ss, (cx + R * 1.35) * ss, (cy + R * 1.35) * ss], fill=(120, 170, 255, 28))
    d.ellipse([(cx - R) * ss, (cy - R) * ss, (cx + R) * ss, (cy + R) * ss], fill=(214, 216, 224, 255))
    for (ox, oy, cr) in [(-0.35, -0.25, 0.18), (0.25, -0.45, 0.12), (0.4, 0.2, 0.22), (-0.15, 0.45, 0.14), (-0.55, 0.3, 0.1), (0.05, 0.05, 0.08)]:
        ex, ey, er = cx + ox * R, cy + oy * R, cr * R
        d.ellipse([(ex - er) * ss, (ey - er) * ss, (ex + er) * ss, (ey + er) * ss], fill=(178, 182, 194, 255))
        d.arc([(ex - er) * ss, (ey - er) * ss, (ex + er) * ss, (ey + er) * ss], 200, 340, fill=(150, 154, 168, 255), width=max(1, int(1.5 * ss)))
    gy = y + h - 34   # лунная поверхность и колесо, катится по кругу за 9 с
    d.line([(x + 12) * ss, gy * ss, (x + w - 12) * ss, gy * ss], fill=(120, 124, 140, 255), width=int(2 * ss))
    r = 20
    wx = x + 40 + ((tt * 48) % (w - 80))
    ang = wx / r
    d.ellipse([(wx - r) * ss, (gy - 2 * r) * ss, (wx + r) * ss, gy * ss], outline=C.WHITE + (255,), width=int(2.2 * ss))
    for k in range(6):
        a = ang + k * math.pi / 3
        d.line([wx * ss, (gy - r) * ss, (wx + r * 0.85 * math.cos(a)) * ss, (gy - r + r * 0.85 * math.sin(a)) * ss], fill=C.WHITE + (210,), width=int(1.6 * ss))
    d.ellipse([(wx - 3) * ss, (gy - r - 3) * ss, (wx + 3) * ss, (gy - r + 3) * ss], fill=C.RED + (255,))
    return C.done(im)


# ────────────────────────────────────────────────────────────── холодный старт: визуальные байты ALPHA 0.1
# Три вспышки по 2 кадра каждая, во весь экран, без рамок/подписей — зритель замечает, но не разбирается.
# Привязаны к словам анонса: бизнес-космического (NASA) · футбол в небесах (Китай) · бабушка (Британия).
BYTES = [
    (0.4, "clip-03.mp4", 6.0, CROP_NASA),              # первая вспышка — сразу, не ждать слова «бизнес»; 5–11 с — луноход (синий рендер)
    (T_BIZNES + 0.75, "clip-03.mp4", 14.0, CROP_NASA), # 12–18 с — колесо крупно
    (T_FUTBOL, "clip-09.mp4", 1.0, None),
    (T_FUTBOL + 0.8, "clip-09.mp4", 6.0, None),
    (T_BABUSHKA, "clip-04.mp4", 13.0, CROP_GUARD),     # с 11-й с — другой ракурс CCTV, человек во дворе
]


def sc01(t):
    img = C.studio_bg(t, 1.0)
    cur = None
    for b in BYTES:
        if t >= b[0]:
            cur = b
    if cur is not None:
        t0, nm, src, cr = cur
        img = V(nm, src, (W, H), cr, speed=1.0).at(t - t0)   # сам кадр клипа во весь экран, без рамки
        img = flash_in(img, t, t0)
    # его отсмотр v1 («9-я секунда — накладываются слова, буквы, с трёх фрагментов»): заставка входит на «подписывайтесь» и УХОДИТ до прихода
    # красной шторки (стык 8,63), субтитр на время заставки гаснет — в кадре не больше одного текста, шторка приходит на чистый кадр
    k_title = seg(t, TITLE, TITLE + 0.4)
    k_gone = smoother(seg(t, HOLD[0][0] - 0.45, HOLD[0][0] - 0.1))   # заставка растворяется (не сжимается) до прихода шторки
    # без текстового перечня сюжетов поверх вспышек: анонс — её слова и сами кадры (ALPHA 0.1, не «перечислять»)
    # окно ведущей гаснет к началу стыка 8,63 (переход дублей в маленьком окне — тоже замирание)
    layers = [S.olga_window(t, seg(t, 0.0, 0.5) * (1 - seg(t, HOLD[0][0] - 0.3, HOLD[0][0])), box=(1516, 720, 320, 180))]
    img = S.over(img, *[l for l in layers if l is not None])
    if k_title > 0 and k_gone < 1:
        img = S.over(img, S.alpha(S.title_card(k_title, cy=790), 1 - k_gone))
        img = S.flash(img, seg(t, TITLE, TITLE + 0.16), 0.6)
    img = S.over(img, S.bug(t, seg(t, 0.0, 0.6)))
    if t < TITLE:   # субтитр гаснет с приходом заставки и до шторки не возвращается — в кадре один текст
        img = S.over(img, S.captions(t, y=S.CAP_Y + 40, a=1 - smoother(seg(t, TITLE - 0.25, TITLE))))
    return img


# ────────────────────────────────────────────────── сюжет 1: колесо лунохода (NASA)
def sc02(t):
    return stinger(stinger_base(t, 1, ("Колесо лунохода продавали в Facebook", "бывший подрядчик NASA признал вину", kick(1, "США"))), t, 1)


ev(S1, "swoosh", -16); ev(T1_FB, "click", -20)


def sc03(t):
    t0 = CONTENT_AT[1]
    fr = V("clip-03.mp4", 0.0, NASA_BOX[2:], CROP_NASA, speed=SP[1], src_end=LEN[1]).at(t - t0)
    # его отсмотр v1: панель не стоит пустой — карта места с первой секунды, факты — чипами по якорям (все сюжеты)
    # его отсмотр v2 (0:55): «карта Америки, и ничего не происходит, огонька нет» — на КАЖДОЙ карте пульсирующая точка; город неизвестен → центр страны
    right = [S.panel(RP, entry(t, t0, 0.5), title="Дело о колесе"),
             moon_panel(MAPBOX_T, t - t0)]
    chips = S.chips_by_cues(CH_W, [("Стоимость колеса", "более 40 тысяч долларов"), ("Продавал за", "2 тысячи в Facebook"), ("Итог", "признал вину")],
                             t, [T1_40K, T1_FB, T1_VINU])
    return vbox(t, t0, fr, "США · деталь лунохода NASA", NASA_BOX, right=right, chips=chips)


ev(T1_POPALOS, "tick", -20); ev(T1_VINU, "tick", -20)

# ────────────────────────────────────────────────── сюжет 2: футбольное поле в горах (Китай)
def sc04(t):
    return stinger(stinger_base(t, 2, ("Футбольное поле устроили прямо в небесах", "наклонная площадка в горах", kick(2, "Китай"))), t, 2)


ev(S2, "swoosh", -16); ev(T2_FIELD, "click", -20)


def sc05(t):
    t0 = CONTENT_AT[2]
    fr = V("clip-09.mp4", 0.0, WIDE_BOX[2:], None, speed=0.6, src_end=min(10.1, WINDOW[2] * 0.6), loop=True).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Поле на склоне"),
             S.map_panel(MAPBOX_T, t - t0, "China", 104.0, 35.0, 45.0, point=(104.0, 34.0), label="Китай")]
    chips = S.chips_by_cues(CH_W, [("Особенность", "поле устроено на наклонной площадке"), ("Минус", "за мячом бежать вниз по склону")],
                             t, [T2_HEIGHT, T2_SPUSK])
    return vbox(t, t0, fr, "Китай · футбол на склоне (замедленно)", WIDE_BOX, right=right, chips=chips)


ev(T2_HEIGHT, "tick", -20); ev(T2_SPUSK, "impact", -16)

# ────────────────────────────────────────────────── сюжет 3: нейросеть-крокодил (Сингапур)
def sc06(t):
    return stinger(stinger_base(t, 3, ("Фейковый крокодил устроил переполох", "фото нейросетью — а дело дошло до суда", kick(3, "Сингапур"))), t, 3)


ev(S3, "swoosh", -16); ev(T3_CROC, "click", -20)


def sc07(t):
    t0 = CONTENT_AT[3]
    fr = V("clip-05.mp4", 0.0, SING_BOX[2:], CROP_SING, speed=SP[3], src_end=37.5).at(t - t0)   # хвост с 38 с — заставка 10 News
    right = [S.panel(RP, entry(t, t0, 0.5), title="Фейковый крокодил"),
             S.map_panel(MAPBOX_T, t - t0, "Malaysia", 103.0, 2.5, 12.0, point=(103.82, 1.35), label="Сингапур")]
    chips = S.chips_by_cues(CH, [("Фото", "нейросетью, «крокодил» в водохранилище"), ("Из-за фейка", "приостановили работу, искали рептилию"),
                                 ("Итог", "автору объявили обвинения")], t, [T3_CROC, T3_SUSPEND, T3_OBVIN])
    return vbox(t, t0, fr, "Сингапур · поиски виртуального крокодила", SING_BOX, right=right, chips=chips)


ev(T3_SUSPEND, "tick", -20); ev(T3_OBVIN, "tick", -20)

# ────────────────────────────────────────────────── сюжет 4: робот за 89 тысяч (Нью-Йорк)
def sc08(t):
    return stinger(stinger_base(t, 4, ("Робот за 89 тысяч долларов на прогулке", "Пятая авеню, Нью-Йорк", kick(4, "США"))), t, 4)


ev(S4, "swoosh", -16); ev(T4_AVENUE, "click", -20)


def sc09(t):
    t0 = CONTENT_AT[4]
    fr = V("clip-08.mp4", 0.0, ROBOT_BOX[2:], CROP_ROBOT, speed=SP[4], src_end=LEN[4]).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Прогулка по Манхэттену"),
             S.map_panel(MAPBOX_T, t - t0, "United States of America", -98.0, 40.0, 70.0, point=(-73.98, 40.76), label="Нью-Йорк")]
    chips = S.chips_by_cues(CH_W, [("Где", "Пятая авеню"), ("По пути", "заглянул к киоску с хот-догами"), ("Цена", "89 тысяч долларов")],
                             t, [t0 + 0.6, T4_HOTDOG, T4_89K])
    return vbox(t, t0, fr, "Нью-Йорк · робот на Пятой авеню", ROBOT_BOX, right=right, chips=chips)


ev(T4_HOTDOG, "tick", -20); ev(T4_89K, "tick", -20)

# ────────────────────────────────────────────────── сюжет 5: летающий автомобиль (Бали)
def sc10(t):
    return stinger(stinger_base(t, 5, ("Показан полёт летающего автомобиля", "демонстрация на Бали", kick(5, "Индонезия"))), t, 5)


ev(S5, "swoosh", -16); ev(T5_COMPANY, "click", -20)


def sc11(t):
    t0 = CONTENT_AT[5]
    fr = V("clip-07.mp4", 0.0, BALI_BOX[2:], CROP_BALI, speed=SP[5], src_end=LEN[5]).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Полёт над Бали"),
             S.map_panel(MAPBOX_T, t - t0, "Indonesia", 118.0, -2.5, 45.0, point=(115.2, -8.4), label="Бали")]
    chips = S.chips_by_cues(CH_W, [("Показала", "китайская компания"), ("Плюс", "ни ям, ни лежачих полицейских"), ("Вопрос", "а если кончится топливо?")],
                             t, [T5_COMPANY, t0 + 0.6, T5_QUESTION])
    return vbox(t, t0, fr, "Бали · лётные испытания", BALI_BOX, right=right, chips=chips)


ev(T5_QUESTION, "tick", -20)

# ────────────────────────────────────────────────── сюжет 6: бабушка-гринч (Великобритания)
def sc12(t):
    return stinger(stinger_base(t, 6, ("Бабушка-гринч против чужих гирлянд", "отключила иллюминацию соседям", kick(6, "Великобритания"))), t, 6)


ev(S6, "swoosh", -16); ev(T6_SCOOTER, "click", -20)


def sc13(t):
    t0 = CONTENT_AT[6]
    fr = V("clip-04.mp4", 0.0, GUARD_BOX[2:], CROP_GUARD, speed=SP[6], src_end=LEN[6]).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Операция «Гринч»"),
             S.map_panel(MAPBOX_T, t - t0, "United Kingdom", -2.5, 54.0, 14.0, point=(-1.5, 52.5), label="Великобритания")]
    chips = S.chips_by_cues(CH_W, [("Транспорт", "электросамокат"), ("Сделала", "отключила чужую иллюминацию"), ("В сети", "прозвали бабушкой-гринчем")],
                             t, [T6_SCOOTER, T6_OTKL, T6_GRINCH])
    return vbox(t, t0, fr, "Великобритания · камера у дома", GUARD_BOX, right=right, chips=chips)


ev(T6_OTKL, "tick", -20); ev(T6_GRINCH, "tick", -20)

# ────────────────────────────────────────────────── сюжет 7: попугай какапо (Новая Зеландия) — видео + 3 фото
KAKAPO_VIDEO_DUR = 12.1


def sc14(t):
    return stinger(stinger_base(t, 7, ("Нелетающих попугаев какапо спасают от вымирания", "от 51 до 325 особей", kick(7, "Новая Зеландия"))), t, 7)


ev(S7, "swoosh", -16); ev(T7_KAKAPO, "click", -20)


def sc15(t):
    t0 = CONTENT_AT[7]
    fr = V("clip-01.mp4", 0.0, WIDE_BOX[2:], None, speed=0.5, src_end=KAKAPO_VIDEO_DUR, loop=True).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Редкая птица"),
             S.map_panel(MAPBOX_T, t - t0, "New Zealand", 172.5, -41.0, 16.0, point=(167.6, -46.8), label="Новая Зеландия")]
    chips = S.chips_by_cues(CH_W, [("Особенность", "не летает, в случае опасности замирает"), ("Угроза", "кошки, крысы и другие хищники")],
                             t, [t0 + 0.6, T7_KAKAPO])
    return vbox(t, t0, fr, "Новая Зеландия · какапо (замедленно)", WIDE_BOX, right=right, chips=chips)


KAKAPO_PHOTO_AT = CONTENT_AT[7] + 22.0


def sc16(t):
    t0 = KAKAPO_PHOTO_AT
    photos = ["photo-01.jpg", "photo-02.jpg", "photo-03.jpg"]
    dur = max(8.0, (NEXT_T0[7] - t0) / len(photos))
    i = min(len(photos) - 1, int((t - t0) // dur))
    fr = C.kb(C.foto(photos[i]), (t - t0 - i * dur), size=WIDE_BOX[2:], dur=dur)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Спасённые от вымирания"),   # его отсмотр v1 (4:37): «плашка пустая — карту, где это находится»
             S.map_panel(MAPBOX_T, t - t0, "New Zealand", 172.5, -41.0, 16.0, point=(167.6, -46.8), label="Новая Зеландия")]
    chips = S.chips_by_cues(CH_W, [("1995 год", "осталось 51 особь"), ("Сегодня", "уже 325 особей"), ("Характеры", "добряки, ворчуны, обжоры")],
                             t, [T7_1995, T7_325, T7_325 + 3.0])
    return vbox(t, t0, fr, "Новая Зеландия · какапо крупным планом", WIDE_BOX, right=right, chips=chips)


# ────────────────────────────────────────────────── сюжет 8: крошечный фотоаппарат (Австралия)
def sc17(t):
    return stinger(stinger_base(t, 8, ("Фотоаппарат меньше 2,5 сантиметра", "рекорд австралийского учителя", kick(8, "Австралия"))), t, 8)


ev(S8, "swoosh", -16); ev(T8_25SM, "click", -20)


def sc18(t):
    t0 = CONTENT_AT[8]
    fr = V("clip-02.mp4", 0.0, (400, 713), None, speed=SP[8], src_end=LEN[8]).at(t - t0)   # 464×848 без полос; монтаж чужих новостных экранов — на его отсмотр
    right = [S.panel(RP, entry(t, t0, 0.5), title="Рекорд Гиннесса"),
             S.map_panel(MAPBOX_T, t - t0, "Australia", 134.0, -32.0, 48.0, point=(144.96, -37.81), label="Мельбурн")]   # центр южнее — подпись не режется краем
    chips = S.chips_by_cues(CH, [("Размер", "меньше 2,5 сантиметра"), ("На создание ушло", "почти год"), ("Важно", "не игрушка — делает снимки")],
                             t, [T8_25SM, T8_YEAR, t0 + 0.6])
    return vbox(t, t0, fr, "Австралия · самый маленький фотоаппарат", (720, 130, 400, 713), right=right, chips=chips)


ev(T8_YEAR, "tick", -20)

# ────────────────────────────────────────────────── сюжет 9: мячик между клюшками (Индия)
def sc19(t):
    return stinger(stinger_base(t, 9, ("8 километров с мячиком между клюшками", "необычная прогулка", kick(9, "Индия"))), t, 9)


ev(S9, "swoosh", -16); ev(T9_8KM, "click", -20)


def sc20(t):
    t0 = CONTENT_AT[9]
    fr = V("clip-06.mp4", 0.0, IND_BOX[2:], CROP_IND, speed=SP[9], src_end=LEN[9]).at(t - t0)
    right = [S.panel(RP, entry(t, t0, 0.5), title="Необычный маршрут"),
             S.map_panel(MAPBOX_T, t - t0, "India", 78.9, 22.6, 22.0, point=(78.9, 22.6), label="Индия")]
    chips = S.chips_by_cues(CH, [("Задача", "не уронить мячик между клюшками"), ("Прошёл", "почти 8 километров")], t, [t0 + 0.6, T9_8KM])
    return vbox(t, t0, fr, "Индия · мячик между клюшками", IND_BOX, right=right, chips=chips)


# ────────────────────────────────────────────────────────────── финал
def sc21(t):
    if S.olga_hold(t) is not None:   # хвост перехода дублей перед прощанием — студийный фон без ведущей
        k = seg(t, OUTRO_AT, OUTRO_AT + 0.5)
        img = S.over(C.studio_bg(t, 1.0), S.kicker_line(k, "Ваша очередь", x=84, y=150),
                     line(k, "Что удивило, рассмешило, возмутило — в комментарии", 84, 230, 54, C.WHITE, "head"))
        return flash_in(chrome(img, t), t, OUTRO_AT)
    k = seg(t, OUTRO + 1.0, OUTRO + 2.0)
    img = olga_frame(t)
    if k > 0:
        img = S.over(img, S.kicker_line(k, "Делитесь в комментариях своим мнением", x=84, y=860))
    return flash_in(img, t, HOLD[-1][1])


_B0 = [
    (0.0, sc01),
    (JOIN[1], sc02), (CONTENT_AT[1], sc03),
    (JOIN[2], sc04), (CONTENT_AT[2], sc05),
    (JOIN[3], sc06), (CONTENT_AT[3], sc07),
    (JOIN[4], sc08), (CONTENT_AT[4], sc09),
    (JOIN[5], sc10), (CONTENT_AT[5], sc11),
    (JOIN[6], sc12), (CONTENT_AT[6], sc13),
    (JOIN[7], sc14), (CONTENT_AT[7], sc15), (KAKAPO_PHOTO_AT, sc16),
    (JOIN[8], sc17), (CONTENT_AT[8], sc18),
    (JOIN[9], sc19), (CONTENT_AT[9], sc20),
    (OUTRO_AT, sc21),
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


# ── для sborka.py: всё в ВРЕМЕНИ РОЛИКА (паузы стыков вырезаны — см. CUTS)
EVENTS_OUT = [(OUT(t), snd, db) for (t, snd, db) in EVENTS if IN(t)]
VOICE_PIECES = [(OUT(a), a, b - a) for a, b in SEGMENTS]
VOICE_DUCKS_OUT = []
CLIP_AUDIO = []


def ca(m0, m1, nm, ss, db=-30.0, avail=None):
    """родной звук вставки под голосом (дефолт −30 дБ); мастер-время → время ролика"""
    if m1 <= m0 or not IN(m0):
        return
    d = m1 - m0
    if avail is not None:
        d = min(d, avail)
    if d > 1.0:
        CLIP_AUDIO.append((OUT(m0), nm, ss, d, db))


# музыка под вступление (его слово 07.12: «буквально чуть-чуть, динамичная»; трека у него нет — «подбери сам»): наша музыка кодом
# (~/.claude/audio-gen, upbeat 104 bpm, без чужих прав), 12 с с затуханием, −20 дБ под голосом, до прихода шторки первого сюжета
ca(0.0, 10.0, "zvuk/intro_upbeat.wav", 0.0, -26.0)   # его отсмотр v2: «слишком громко, сделай 50 %» → −6 дБ


if __name__ == "__main__":
    for s in SCENES:
        print("%s  %7.2f → %7.2f  (%5.1f с, %4d кадров)" % (s["id"], s["t0"], s["t1"], s["t1"] - s["t0"], s["f1"] - s["f0"]))
    print("итого кадров:", SCENES[-1]["f1"], "конец мастера", END, "конец ролика %.2f" % END_OUT, "событий звука:", len(EVENTS_OUT))
    print("голос кусками:", [(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in VOICE_PIECES])
