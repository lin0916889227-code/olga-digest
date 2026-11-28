# -*- coding: utf-8 -*-
import subprocess, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
from rembg import remove
import os; A = os.environ.get("OLGA_ARCHIV", os.path.join(os.path.dirname(os.path.abspath(__file__)), "archiv")) + "/"
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ArialBlack.ttf")
W, H = 1280, 720
RED = (223, 3, 2); DARK = (10, 16, 30)

def frame(path, t, crop=None):
    raw = subprocess.run(["ffmpeg","-loglevel","error","-ss",str(t),"-i",path,"-frames:v","1","-f","image2pipe","-vcodec","png","-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if crop:
        w, h = im.size; x0, y0, x1, y1 = crop
        im = im.crop((int(w*x0), int(h*y0), int(w*x1), int(h*y1)))
    return im

def still(path, crop=None):
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size; x0, y0, x1, y1 = crop
        im = im.crop((int(w*x0), int(h*y0), int(w*x1), int(h*y1)))
    return im

def cover(im, size, cx=0.5, cy=0.5):
    w, h = size; s = max(w/im.size[0], h/im.size[1])
    im = im.resize((int(im.size[0]*s)+1, int(im.size[1]*s)+1), Image.LANCZOS)
    ox, oy = int((im.size[0]-w)*cx), int((im.size[1]-h)*cy)
    return im.crop((ox, oy, ox+w, oy+h))

def olga_cut(t):
    im = frame(A+"olga.mov", t)
    im = im.resize((im.size[0]*2, im.size[1]*2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 3))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    cut = remove(im)  # RGBA
    bbox = cut.getbbox(); cut = cut.crop(bbox)
    return cut

def text_plate(d, im, xy, text, size, fill, bg, pad=(26, 14), anchor_right=False):
    f = ImageFont.truetype(FONT, size)
    tw = d.textlength(text, font=f); th = size
    x, y = xy
    if anchor_right: x = x - tw - 2*pad[0]
    d.rectangle([x, y, x+tw+2*pad[0], y+th+2*pad[1]], fill=bg)
    d.text((x+pad[0], y+pad[1]-size*0.12), text, font=f, fill=fill)
    return (x, y, x+tw+2*pad[0], y+th+2*pad[1])

def compose(bg_im, olga, lines, kicker, out, pops=(), split_x=640):
    canvas = Image.new("RGB", (W, H), DARK)
    bg = cover(bg_im, (W, H))
    bg = ImageEnhance.Brightness(bg).enhance(1.18); bg = ImageEnhance.Contrast(bg).enhance(1.15); bg = bg.filter(ImageFilter.UnsharpMask(3, 80, 3))
    # виньетка и затемнение правой части под Ольгу
    canvas.paste(bg, (0, 0))
    grad = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grad)
    for x in range(W):
        a = int(255*min(1, max(0, (x-split_x+120)/300)))
        gd.line([(x,0),(x,H)], fill=a)
    dark = Image.new("RGB", (W, H), DARK)
    canvas = Image.composite(dark, canvas, grad)
    # красный диагональный разрез
    cut_layer = Image.new("RGBA", (W, H), (0,0,0,0)); cd = ImageDraw.Draw(cut_layer)
    cd.polygon([(split_x+40, 0), (split_x+70, 0), (split_x-50, H), (split_x-80, H)], fill=RED+(255,))
    canvas.paste(cut_layer, (0,0), cut_layer)
    # Ольга справа, прижата к низу
    oh = int(H*0.86); s = oh/olga.size[1]; ow = int(olga.size[0]*s)
    o = olga.resize((ow, oh), Image.LANCZOS)
    sh = Image.new("RGBA", o.size, (0,0,0,0)); sh.paste((0,0,0,150), (0,0), o.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(18))
    ox = W - ow - 40
    canvas.paste(sh, (ox-10, H-oh+16), sh)
    canvas.paste(o, (ox, H-oh), o)
    d = ImageDraw.Draw(canvas)
    # кикер сверху слева
    text_plate(d, canvas, (40, 36), kicker, 40, (255,255,255), RED)
    # две строки снизу у кромки
    y = H - 40
    sizes = [86, 54]
    boxes = []
    for i, ln in enumerate(reversed(lines)):
        sz = sizes[len(lines)-1-i] if len(lines) == 2 else 80
        f = ImageFont.truetype(FONT, sz); th = sz
        y = y - th - 28
        b = text_plate(d, canvas, (40, y), ln, sz, (255,255,255) if i else (255,255,255), DARK if i else RED)
        boxes.append(b); y = b[1] - 8
    # круги-врезки (pop-out) вдоль разреза, сверху вниз — на 2 сюжета один круг (118),
    # на 4 — три круга поменьше (53), центр каждого лежит на самой диагонали разреза
    # (та же прямая, что и красный cut_layer выше), чтобы смотрелось как единая линия
    n = len(pops)
    if n == 1:
        band_top, band_bot, radii = 132, 368, [118]
    elif n:
        band_top, band_bot = 105, 465
        step = (band_bot - band_top) / n
        radii = [78] * n  # его слово 28.11: ещё крупнее, ~130% от 60
    for i, pim_src in enumerate(pops):
        r = radii[i]
        cy = int(band_top + step*(i + 0.5)) if n > 1 else 250
        cx = int((split_x+55) + ((split_x-65) - (split_x+55)) * (cy / H))
        pim = cover(pim_src, (2*r, 2*r)).convert("RGBA")
        mask = Image.new("L", (2*r, 2*r), 0); ImageDraw.Draw(mask).ellipse([0,0,2*r-1,2*r-1], fill=255)
        ring = Image.new("RGBA", (2*r+28, 2*r+28), (0,0,0,0)); rd = ImageDraw.Draw(ring)
        rd.ellipse([0,0,2*r+27,2*r+27], fill=(255,255,255,255)); rd.ellipse([8,8,2*r+19,2*r+19], fill=RED+(255,))
        shd = Image.new("RGBA", (2*r+60, 2*r+60), (0,0,0,0)); ImageDraw.Draw(shd).ellipse([16,22,2*r+44,2*r+50], fill=(0,0,0,140)); shd = shd.filter(ImageFilter.GaussianBlur(14))
        canvas.paste(shd, (cx-r-30, cy-r-30), shd)
        canvas.paste(ring, (cx-r-14, cy-r-14), ring)
        canvas.paste(pim, (cx-r, cy-r), mask)
    # знак канала справа сверху
    f = ImageFont.truetype(FONT, 26)
    t = "ОЛЬГА ДАЙДЖЕСТ"; tw = d.textlength(t, font=f)
    d.rounded_rectangle([W-40-tw-40, 36, W-40, 36+50], radius=8, fill=(6,10,18))
    d.ellipse([W-40-tw-28, 52, W-40-tw-10, 70], fill=RED)
    d.text((W-40-tw-2, 44), t, font=f, fill=(255,255,255))
    canvas.save(out, quality=94)
    # квадрат 1:1 без обрезки: достроить размытой растянутой копией
    sq = Image.new("RGB", (W, W), DARK)
    blur = canvas.resize((W, W), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    sq.paste(blur, (0,0)); sq.paste(canvas, (0, (W-H)//2))
    sq.save(out.replace(".jpg", " КВАДРАТ.jpg"), quality=94)

if __name__ == "__main__":
    import sys
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    olga = olga_cut(160)
    # выпуск 27-11: 4 самых ярких сюжета из 7 (его слово 28.11 "самые яркие и кликбейтные, пофиг
    # какие") — фон: обезьяны Тадж-Махала (широкий знаковый план), три круга: робот-пианист,
    # кража в резиденции принца Уильяма, дверь самолёта в полёте.
    # taj_mahal.mov t=2.0 — чёткое, но без Тадж-Махала в кадре и слишком тёмное/ч-б; его слово
    # 28.11: вернуть второе видео (taj_monkeys.mp4, зелёный газон), t=1.0 — тот же чистый кадр,
    # что уже используется в scenes.py как установочный план сюжета (entry-кадр, не смазан).
    taj = frame(A+"taj_monkeys.mp4", 1.0)
    # исходник 848×408, слегка в дымке — его слово 28.11 "не фонтан": подняли цвет/контраст
    # ДО общей обработки фона в compose(), чтобы обезьяны отделились от травы отчётливее
    taj = ImageEnhance.Color(taj).enhance(1.22)
    taj = ImageEnhance.Contrast(taj).enhance(1.18)
    robot = frame(A+"robot_pianist.mov", 12.0, (0, 0.392, 1, 0.623))
    mansion = still(A+"mansion.jpg")
    door = frame(A+"plane_door.mov", 0.5, (0.32, 0.377, 0.665, 0.588))
    L = ["СОВСЕМ ОБНАГЛЕЛИ", "НЕ ДАЙ НАМ БОГ ТАКОЕ"]
    # кикер слева — "ВОТ ЭТО ЗАМАШКИ" (его слово 28.11; не путать с бейджем канала справа
    # сверху — тот "ОЛЬГА ДАЙДЖЕСТ" и его не трогаем, его слово отдельно)
    compose(taj, olga, L, "ВОТ ЭТО ЗАМАШКИ", out+"/olga-27-11-prevyu.jpg", pops=[robot, mansion, door])
    print("done")
