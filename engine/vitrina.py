#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Витрина элементов студии: по одному кадру на каждый приём → папка PNG + лист.

    python3 vitrina.py <папка>
"""
import os
import sys

from PIL import Image, ImageDraw

import core as C
import studio as S
from core import W, H

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vitrina")
os.makedirs(OUT, exist_ok=True)
T = 136.0
TICK = ["Британец закопал Боинг 737 в собственном саду", "Стамбул: загадочный зверь переполошил мегаполис", "Китай: автомобиль без крыльев поднялся в воздух"]
ITEMS = []


def put(code, name, img, note=""):
    p = os.path.join(OUT, "%s.jpg" % code)
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=88)
    ITEMS.append((code, name, note))
    print(code, name)


bg = C.studio_bg(T, 0.4)
olga = S.olga_full(T)
ist = S.vid("istanbul.mov", 12.0, size=(1000, 562), crop=(0, 0.435, 1, 0.630)).at(2.0)
car = C.Vid("car.mp4", 10.0, size=(856, H), crop=(0, 0.11, 1, 0.70), sharpen=0.3).at(1.0)

put("O01", "Фон студии", bg, "ночной градиент с дыханием света и тонкой сеткой — C.studio_bg(t, tone)")
put("O02", "Ольга в полном кадре", S.over(olga, S.bug(T)), "контраст, цвет, виньетка — S.olga_full(t)")
put("O03", "Знак выпуска", S.over(bg, S.bug(T)), "красный квадрат с пульсирующей точкой — S.bug(t, k)")
put("O04", "Бегущая строка", S.over(olga, S.ticker(T, TICK)), "вкладка «СЕГОДНЯ», заголовки через ромбы — S.ticker(t, items, k)")
put("O05", "Субтитры по слову", S.over(olga, S.captions(T)), "строка целиком, текущее слово голубым с чертой — S.captions(t)")
put("O06", "Нижняя треть", S.over(olga, S.lower_third(1.0, "Львица на вечерней прогулке?", "Стамбул, Турция", kicker="Сюжет 2 · Турция")), "въезжает слева, кикер над плашкой — S.lower_third(k, title, sub, kicker)")
put("O07", "Отбивка сюжета", S.over(olga, S.story_open(1.3, 2, "Стамбул поднят по тревоге: в лесу видели львицу", "Стамбул, Турция")), "красная шторка, номер, заголовок, место — S.story_open(tt, n, title, place)")
put("O08", "Заставка выпуска", S.over(bg, S.title_card(1.0)), "красная плита выезжает, имя крупно — S.title_card(k)")
put("O09", "Кикер", S.over(bg, S.kicker_line(1.0, "Сегодня в выпуске", y=150)), "маленькая красная плашка-заголовок — S.kicker_line(k, text)")
put("O10", "Окно Ольги", S.over(bg, S.olga_window(T, 1.0)), "скруглённое окно с тенью — S.olga_window(t, k, box)")
put("O11", "Широкая сцена", S.over(S.lstage(ist, label="Стамбул · ночные поиски"), S.olga_window(T, 1.0, box=(1276, 100, 560, 315))), "широкое видео в окне + Ольга справа — S.lstage(fr, box, k, label)")
put("O12", "Вертикальная сцена", S.vertical_stage(car, 1.0, x=(W - 856) // 2, w=856, label="Чанша · в воздухе"), "вертикальный кадр на размытой заливке — S.vertical_stage(fr, k, x, w, label)")
put("O13", "Панель с заголовком", S.over(bg, S.panel((1130, 445, 706, 345), 1.0, title="Операция")), "тёмная панель, красная плашка — S.panel(box, k, title)")
put("O14", "Строки фактов", S.over(bg, S.panel((1276, 120, 560, 560), 1.0, title="План Дейва"), S.fact_rows((1296, 190, 520, 480), [("Под землёй", "бар"), ("Там же", "комната для вечеринок"), ("На случай войны", "бункер"), ("Вход", "красная телефонная будка")], 9.0)), "подпись серым, значение белым, по одной — S.fact_rows(box, rows, k)")
put("O15", "Чипы фактов", S.over(bg, S.chips_by_cues((84, 700, 1000, 60), [("Цена", "4 000 фунтов"), ("Замысел", "закопать в саду"), ("Котлован", "глубже 4 метров")], 10.0, [0, 1, 2])), "ряд чипов «подпись: значение» по якорям — S.chips_by_cues(box, items, t, cues)")
put("O16", "Крупное число", S.over(bg, S.big_number(54, "км²", 0.7, W / 2, H / 2, px=190, label="леса закрыто")), "счётчик добегает, кольца расходятся — S.big_number(value, unit, k, cx, cy)")
put("O17", "Выноска HUD", S.over(S.vertical_stage(car, 1.0, x=(W - 856) // 2, w=856), S.callout(1.0, 1180, 560, "150 км/ч", "в воздухе", side="right")), "точка, линия, плашка — S.callout(k, x, y, text, sub, side)")
put("O18", "Хронология", S.over(bg, S.panel((1130, 445, 706, 345), 1.0, title="Как это было"), S.timeline((1170, 590, 626, 180), [("Вечер", "очевидцы снимают «львицу»"), ("Ночь", "жандармы, дроны, лес закрыт"), ("Сутки спустя", "губернатор: не кошачьи")], 1.0)), "точки, линия растёт, подписи — S.timeline(box, steps, k)")
put("O19", "Чек-лист", S.over(bg, S.panel((1276, 120, 560, 400), 1.0, title="Требования к политику"), S.checklist((1310, 220, 500, 300), [("честность", True), ("порядочность", True), ("хвост", False), ("принадлежность к людям", None)], 9.0)), "галочка / крест с зачёркиванием / вопрос — S.checklist(box, items, k)")
put("O20", "Карточка цитаты", S.over(olga, S.quote_card((1200, 150, 636, 400), "Папа Франциск", "личные записи", "Обращался к образу врат ада, осмысливая масштабы насилия со стороны духовенства.", 1.0, title="Из дневника")), "кавычка, курсив, кто сказал — S.quote_card(box, who, role, text, k)")
put("O21", "Карта с кольцом", S.over(bg, S.panel((1130, 445, 706, 345), 1.0, title="Белградский лес"), S.map_panel((1150, 505, 666, 270), 3.0, "Turkey", 28.95, 41.17, 1.3, point=(28.92, 41.2), label="Белградский лес", zone_r=70, zone_label="лес закрыт")), "страна подсвечена, кольцо-пульс, зона — S.map_panel(box, k, country, lon, lat, span, point, label)")
put("O22", "Штамп", S.over(S.lstage(ist, label="Стамбул · тепловизор"), S.stamp(1.0, "не кошачьи", 584, 380, angle=-10, px=84)), "рамка со словом, падает с поворотом — S.stamp(k, text, cx, cy, angle)")
put("O23", "Полосы сравнения", S.over(bg, S.panel((1130, 445, 706, 345), 1.0, title="Масштаб"), S.bars((1160, 510, 646, 240), [("Экран", 1.0, "30 м"), ("Сосуд", 0.004, "12 см")], 3.0, maxv=1.0)), "горизонтальные полосы растут по очереди — S.bars(box, rows, k)")
put("O24", "Нумерованные тезисы", S.over(bg, S.kicker_line(1.0, "В записях понтифика", y=150), S.num_list((84, 200, 760, 400), ["случай первый", "случай второй", "случай третий"], 5.0)), "01 02 03 красным, текст белым — S.num_list(box, items, k)")
put("O25", "Пилюли-призывы", S.over(olga, S.pills(3.0, [("Лайк", C.RED), ("Комментарий", C.BLUE), ("Подписка", C.RED)])), "лайк · комментарий · подписка с перелётом — S.pills(k, items)")
put("O26", "Засвет на склейке", S.flash(olga, 0.3), "белая вспышка 0,14 с на входе сцены — S.flash(img, k)")
put("O27", "Диагональный вайп", S.wipe(olga, bg, 0.45), "вайп с красной кромкой — S.wipe(a, b, k)")
put("O28", "Окно с подписью и живым значком", S.over(bg, S.framed(ist, (84, 100, 1000, 562), 1.0, label="Стамбул · кадры очевидцев", live=True)), "скругление, тень, рамка, значок ВИДЕО — S.framed(img, box, k, label, live)")
put("O29", "Повтор с замедлением", S.over(S.lstage(C.Vid("nyc.mov", 11.0, size=(900, 700), crop=(0.08, 0.215, 0.92, 0.5)).at(0.5), (84, 90, 900, 700), label="Повтор · замедлено в 3 раза"), S.stamp(1.0, "рептилоид?", 534, 440, angle=-14, px=96)), "окно с кропом на лицо, скорость 0,3, бейдж ПОВТОР — Vid(speed=0.3) + framed + stamp")
put("O30", "Счётчик лет", S.over(bg, S.big_number(5000, "лет назад", 0.6, W * 0.42, H * 0.5, px=220, color=C.WHITE, label="перенесёмся", fmt="{:,.0f}"), S.olga_window(T, 1.0, box=(1276, 100, 560, 315))), "белый счётчик без колец для перемотки времени — big_number(color=WHITE)")

# лист
cols = 5
rows = (len(ITEMS) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 384, rows * (216 + 28)), (12, 14, 20))
d = ImageDraw.Draw(sheet)
f = C.font("head_r", 16)
for i, (code, name, _) in enumerate(ITEMS):
    im = Image.open(os.path.join(OUT, code + ".jpg")).resize((384, 216), Image.LANCZOS)
    x, y = (i % cols) * 384, (i // cols) * 244
    sheet.paste(im, (x, y))
    d.text((x + 8, y + 220), "%s  %s" % (code, name), font=f, fill=(230, 230, 235))
sheet.save(os.path.join(OUT, "ЛИСТ.jpg"), quality=88)
with open(os.path.join(OUT, "СПИСОК.tsv"), "w", encoding="utf-8") as fh:
    for code, name, note in ITEMS:
        fh.write("%s\t%s\t%s\n" % (code, name, note))
print("витрина:", OUT, len(ITEMS), "элементов")
