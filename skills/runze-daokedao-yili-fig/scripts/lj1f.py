# -*- coding: utf-8 -*-
"""lj1f —— 礼记图一第 32 批（课 418–429），沿用 lj1d 精描层（SS3＋refine）。

本批十二课全是「图示型」：位次图、田数对照、阶梯错位、九宫格、王畿、
层累、三环、层级递减。画具因此转向「方框—圆点—短线」的图谱语汇。

新画具：qbox（方框可赭可粗）、grid9（九宫格）、conc（同心方框）、ringticks（环带竖线）、
stairs（侧视三级台阶）、dotcol（竖点列）、dotgrid（点阵）、dashv/dashh（竖/横虚线）、
arc_（短弧）、pen_（小笔形）、cloth_min（极小衣形）、elbow（位次折线）、
xcross（小叉）、ticks_in（框内密竖线）。
用法：python3 scripts/frames/lj1f.py [--sheet]
"""
import os, sys, math, random
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lj1 as L
from lj1 import (ln, pl, pg, ring, dot, txt, gnd, arrow, fig_front, fig_side,
                 fig_back, kneel_side, bendfig, small_fig, bowl, case_, cart, meat,
                 INK, LG, OCH, PAPER, C)
import lj1d as D
from lj1d import (shadow, box, dashbox, xmark, arrow2, hatch, refine, TONE)

W, H = L.W, L.H
SS = L.SS


# ---------------- 本批画具 ----------------

def qbox(d, x0, y0, x1, y1, w=1.4, col=INK):
    """方框（简洁版，可指定线与色）。"""
    ln(d, x0, y0, x1, y0, w, col)
    ln(d, x1, y0, x1, y1, w, col)
    ln(d, x1, y1, x0, y1, w, col)
    ln(d, x0, y1, x0, y0, w, col)


def dashv(d, x, y0, y1, step=13, w=1.2, col=LG):
    y = y0
    while y < y1:
        ln(d, x, y, x, min(y1, y + step * 0.55), w, col)
        y += step


def dashh(d, y, x0, x1, step=13, w=1.2, col=LG):
    x = x0
    while x < x1:
        ln(d, x, y, min(x1, x + step * 0.55), y, w, col)
        x += step


def dotcol(d, x, y, n, gap=8.0, r=2.0, col=INK):
    """竖排一列点。"""
    for i in range(n):
        dot(d, x, y + i * gap, r, col)


def dotgrid(d, cx, cy, cols, rows, dx, dy, r=2.0, col=INK):
    x0 = cx - dx * (cols - 1) / 2.0
    y0 = cy - dy * (rows - 1) / 2.0
    for j in range(rows):
        for i in range(cols):
            dot(d, x0 + i * dx, y0 + j * dy, r, col)


def grid9(d, x0, y0, x1, y1, w=1.4):
    qbox(d, x0, y0, x1, y1, w)
    for k in (1, 2):
        x = x0 + (x1 - x0) * k / 3.0
        y = y0 + (y1 - y0) * k / 3.0
        ln(d, x, y0, x, y1, w * 0.85)
        ln(d, x0, y, x1, y, w * 0.85)


def conc(d, cx, cy, hw, hh, w=1.5):
    """同心方框：hw/hh 为半宽/半高列表（由内到外）。"""
    for a, b in zip(hw, hh):
        qbox(d, cx - a, cy - b, cx + a, cy + b, w)


def ringticks(d, ix0, iy0, ix1, iy1, ox0, oy0, ox1, oy1, gap=14, w=0.75, col=LG,
              sides=True):
    """环带四面填短纹：上下带竖线，左右带横线（sides=False 则左右留空）。"""
    x = ox0 + gap * 0.8
    while x < ox1 - gap * 0.3:
        if x < ix0 or x > ix1:
            ln(d, x, oy0 + 1.5, x, iy0 - 1.5, w, col)
            ln(d, x, iy1 + 1.5, x, oy1 - 1.5, w, col)
        x += gap
    if sides:
        y = oy0 + gap * 0.9
        while y < oy1 - gap * 0.4:
            if y < iy0 or y > iy1:
                ln(d, ox0 + 1.5, y, ix0 - 1.5, y, w, col)
                ln(d, ix1 + 1.5, y, ox1 - 1.5, y, w, col)
            y += gap


def ringdots(d, ix0, iy0, ix1, iy1, ox0, oy0, ox1, oy1, gap=13, r=1.9, col=INK,
             sides=True):
    """环带四面填小圆点（示所取之物）。"""
    x = ox0 + gap * 0.7
    while x < ox1 - gap * 0.3:
        if x < ix0 or x > ix1:
            dot(d, x, (oy0 + iy0) / 2.0, r, col)
            dot(d, x, (iy1 + oy1) / 2.0, r, col)
        x += gap
    if sides:
        y = oy0 + gap * 0.8
        while y < oy1 - gap * 0.4:
            if y < iy0 or y > iy1:
                dot(d, (ox0 + ix0) / 2.0, y, r, col)
                dot(d, (ix1 + ox1) / 2.0, y, r, col)
            y += gap


def stairs(d, x0, ybase, w, n=3, h=60, dx=None, lw=1.5):
    """侧视三级台阶（左高右低）：返回各级台面中心与台面 y。"""
    dx = dx or w
    pts = []
    ys = []
    # 轮廓：自左下竖上第一级，再逐级右下折
    px = x0
    py = ybase
    for k in range(n):
        top = ybase - h * (n - k)
        ln(d, px, py, px, top, lw)
        ln(d, px, top, px + dx, top, lw)
        pts.append((px + dx / 2.0, top))
        ys.append(top)
        px += dx
        py = top
    ln(d, px, ys[-1], px, ybase, lw)
    ln(d, x0, ybase, px, ybase, 0.9, LG)
    return pts, ys


def arc_(d, cx, cy, rx, ry, a0, a1, w=1.1, col=INK):
    d.arc([C(cx - rx, cy - ry), C(cx + rx, cy + ry)], a0, a1, fill=col, width=max(1, int(w * SS)))


def pen_(d, x, y, s=1.0, och=True):
    """小笔形：一竖一短横。"""
    ln(d, x, y - 12 * s, x, y + 12 * s, 1.5, OCH if och else INK)
    ln(d, x - 9 * s, y + 10 * s, x + 9 * s, y + 10 * s, 1.5, OCH if och else INK)


def cloth_min(d, x, y, s=1.0, och=True):
    """极小衣形：上窄下阔一小片，两袖外撇。"""
    col = OCH if och else INK
    pg(d, [(x - 6 * s, y - 9 * s), (x + 6 * s, y - 9 * s), (x + 3 * s, y - 3 * s),
           (x + 8 * s, y + 9 * s), (x - 8 * s, y + 9 * s), (x - 3 * s, y - 3 * s)],
       w=1.3, col=col)


def elbow(d, x0, y0, x1, y1, stub=12, w=1.3, col=INK):
    """位次折线：横—竖—横，示「位当」。"""
    xm = (x0 + x1) / 2.0
    ln(d, x0, y0, xm, y0, w, col)
    ln(d, xm, y0, xm, y1, w * 0.8, col)
    ln(d, xm, y1, x1, y1, w, col)


def xcross(d, cx, cy, r=6, w=1.5, col=OCH):
    ln(d, cx - r, cy - r, cx + r, cy + r, w, col)
    ln(d, cx + r, cy - r, cx - r, cy + r, w, col)


def ticks_in(d, x0, y0, x1, y1, gap=9, w=0.7, col=LG, top=0.35):
    """框内均匀短竖线（示禾/示数）。"""
    x = x0 + gap * 1.2
    while x < x1 - gap * 0.6:
        ln(d, x, y0 + (y1 - y0) * top, x, y1 - (y1 - y0) * 0.18, w, col)
        x += gap


# ---------------- 十二课 ----------------

def s418(d):
    """王者之制禄爵：左五等框（宽疏）、右五等框（窄密），两列顶横线同长。"""
    ln(d, 380, 74, 380, 350, 0.9, LG)
    # 左列
    for i in range(5):
        y0 = 84 + i * 52
        qbox(d, 118, y0, 252, y0 + 40, 1.5)
        dot(d, 185, y0 + 20, 3.4)
    ln(d, 118, 76, 252, 76, 1.5)
    # 右列
    for i in range(5):
        y0 = 84 + i * 44
        qbox(d, 470, y0, 560, y0 + 34, 1.4)
        dot(d, 515, y0 + 17, 3.0)
    ln(d, 470, 76, 604, 76, 1.5)
    # 赭：最上左框边线
    qbox(d, 118, 84, 252, 124, 1.7, OCH)
    gnd(d, 352)


def s419(d):
    """天子之田方千里：四正方形递降，底边落于地线。"""
    ln(d, 50, 300, 700, 300, 1.1)
    specs = [(60, 150, 1), (240, 78, 2), (348, 46, 3), (424, 26, 1)]
    for x0, s, n in specs:
        qbox(d, x0, 300 - s, x0 + s, 300, 1.4)
        cx, cy = x0 + s / 2.0, 300 - s / 2.0
        if n == 1:
            dot(d, cx, cy, 3.0)
        elif n == 2:
            dot(d, cx - 7, cy + 2, 2.2)
            dot(d, cx + 7, cy - 6, 2.2)
        else:
            dotcol(d, cx, cy - 7, 3, gap=7.0, r=1.8)
    # 最小框之上半圆小弧
    arc_(d, 437, 274, 14, 11, 180, 360, 1.2, LG)
    # 右下：短横线接更小方框
    ln(d, 450, 288, 520, 288, 1.2, LG)
    qbox(d, 520, 272, 562, 300, 1.2)
    qbox(d, 424, 274, 450, 300, 1.6, OCH)


def s420(d):
    """制农田百亩：左田块十字分四格，右五条递减横线各挂一点列。"""
    qbox(d, 70, 110, 210, 250, 1.5)
    ln(d, 140, 110, 140, 250, 1.2)
    ln(d, 70, 180, 210, 180, 1.2)
    for gx, gy in ((70, 110), (140, 110), (70, 180), (140, 180)):
        ticks_in(d, gx + 2, gy + 2, gx + 68, gy + 68, gap=12, top=0.42)
    lens = [200, 170, 140, 110, 80]
    for i, l in enumerate(lens):
        y = 110 + i * 32
        ln(d, 300, y, 300 + l, y, 1.5)
        # 点皆排成一列（沿横线下方一行，间距等）
        n = 9 - i
        for k in range(n):
            dot(d, 300 + 14 + k * 15, y + 13, 1.9)
        if i == 4:
            dot(d, 300 + l, y, 3.4, OCH)
    gnd(d, 340)


def s421(d):
    """次国之上卿：四栏位次，逐栏下移，以折线示位当。"""
    for x in (200, 380, 560):
        dashv(d, x, 76, 340, step=14, w=1.1, col=LG)
    col1 = [(84 + i * 42, 30) for i in range(6)]
    col2 = [(150, 30), (192, 30), (234, 30)]
    col3 = [(168, 30), (210, 30), (252, 30)]
    col4 = [(216, 28), (252, 28), (288, 28)]
    for y0, h in col1:
        qbox(d, 62, y0, 162, y0 + h, 2.0)
    for y0, h in col2:
        qbox(d, 238, y0, 338, y0 + h, 1.4)
        dot(d, 288, y0 + h / 2.0, 2.8)
    for y0, h in col3:
        qbox(d, 418, y0, 518, y0 + h, 1.4)
        dot(d, 468, y0 + h / 2.0, 2.8)
    for y0, h in col4:
        qbox(d, 560, y0, 648, y0 + h, 1.3)
        dot(d, 604, y0 + h / 2.0, 2.8)
    # 位当：斜短细线（四栏递降后无一水平交集，折线易糊成一团，故用斜引）
    groups = [(col1, col2), (col2, col3), (col3, col4)]
    xg = [(162, 238), (338, 418), (518, 560)]
    for gi, ((a, b), (x0, x1)) in enumerate(zip(groups, xg)):
        for k in range(3):
            ya = a[k + (3 if gi == 0 else 0)][0] + 15
            yb = b[k][0] + 15
            col = OCH if (gi == 0 and k == 0) else INK
            ln(d, x0 + 3, ya, x1 - 3, yb, 1.0 if col is INK else 1.3, col)
    gnd(d, 348)


def s422(d):
    """其有中士下士：三级台阶，各缀三行三点，逐级右错。"""
    pts, ys = stairs(d, 60, 306, 150, n=3, h=62, lw=1.5)
    for i, (cx, cy) in enumerate(pts):
        dotgrid(d, cx + i * 17, cy - 13, 3, 3, 18, 14, 2.8)
    # 细虚线示错位
    for i in range(3):
        x0 = pts[0][0] - 17 + i * 18
        y0 = pts[0][1] - 13 - 14
        dashh(d, y0, x0, x0 + 21, step=9, w=0.9, col=LG)
        dashh(d, y0 + 14, x0, x0 + 17, step=9, w=0.9, col=LG)
    # 赭：最高一级最右列三点
    for j in range(3):
        dot(d, pts[0][0] + 17, pts[0][1] - 13 - 14 + j * 14, 3.2, OCH)
    gnd(d, 306)


def s423(d):
    """凡四海之内九州：九宫格，八格有点与国数小框，左下留空。"""
    grid9(d, 200, 70, 560, 300, 1.6)
    # 外细虚线圈
    dashbox(d, 168, 40, 592, 330, w=1.0, step=15, col=LG)
    cells = [(260, 108), (380, 108), (500, 108),
             (260, 185), (380, 185), (500, 185),
             (260, 262), (380, 262), (500, 262)]
    for cx, cy in cells:
        if cx == 260 and cy == 262:
            ln(d, 240, 262, 282, 262, 1.6, OCH)
            continue
        dot(d, cx, cy, 3.2)
        for k in range(3):
            qbox(d, cx + 34, cy - 30 + k * 11, cx + 46, cy - 24 + k * 11, 0.9)


def s424(d):
    """天子之县内：王畿三排（9/7/9），右上留白山泽，右列三个备用小框。"""
    qbox(d, 74, 54, 640, 316, 0.9, LG)          # 畿界（细实线）
    qbox(d, 90, 70, 560, 300, 1.6)              # 王畿
    # 上排九框（右上留白）
    for i in range(9):
        x0 = 102 + i * 48
        qbox(d, x0, 84, x0 + 34, 118, 1.1)
    # 右上留白：山与泽（在大框外、畿界内的右上角）
    arc_(d, 588, 86, 22, 11, 200, 340, 1.1, LG)
    arc_(d, 604, 100, 16, 8, 200, 340, 1.0, LG)
    arc_(d, 578, 104, 12, 6, 195, 345, 0.9, LG)
    ln(d, 566, 112, 636, 112, 0.8, LG)
    # 中排七框
    for i in range(7):
        x0 = 128 + i * 60
        qbox(d, x0, 152, x0 + 34, 186, 1.1)
    # 下排九框
    for i in range(9):
        x0 = 102 + i * 48
        qbox(d, x0, 220, x0 + 34, 254, 1.1)
    # 右侧三个更小方框（备用之地）
    for i in range(3):
        qbox(d, 580, 120 + i * 48, 636, 156 + i * 48, 1.2, OCH)


def s425(d):
    """凡九州千七百七十三国：左大框密点示总数，右两小框示不入数，末端小叉。"""
    qbox(d, 70, 96, 330, 300, 1.6)
    # 密疏不一：上密下疏，点阵规整（随机偏移会读作噪点）
    for j in range(14):
        y = 108 + j * 13.4
        gap = 13 if j < 8 else 18
        x = 84
        while x < 318:
            dot(d, x, y, 2.4)
            x += gap
    ln(d, 380, 128, 380, 252, 1.5)
    qbox(d, 410, 120, 500, 158, 1.3)
    for k in range(3):
        dot(d, 432 + k * 20, 139, 2.4)
    qbox(d, 410, 196, 500, 234, 1.3)
    dot(d, 440, 215, 2.4)
    dot(d, 466, 215, 2.4)
    # 两小框之下横向短虚线接左大框，末端小叉（赭）
    ln(d, 410, 234, 410, 252, 0.9, LG)
    dashh(d, 252, 340, 410, step=11, w=1.1, col=INK)
    xcross(d, 336, 252, 6, 1.6, OCH)
    ln(d, 500, 158, 512, 158, 0.9, LG)
    gnd(d, 336)


def s426(d):
    """天子百里之内以共官：三同心框，两带各填竖线（近疏远密），小笔形与衣形。"""
    conc(d, 380, 200, [80, 130, 180], [70, 105, 140], 1.5)
    ringticks(d, 300, 130, 460, 270, 250, 95, 510, 305, gap=17, w=0.7, sides=False)
    ringticks(d, 250, 95, 510, 305, 200, 60, 560, 340, gap=11, w=0.65, sides=True)
    pen_(d, 476, 200, 1.2, och=False)
    cloth_min(d, 516, 88, 1.1, och=True)
    gnd(d, 352)


def s427(d):
    """千里之外设方伯：四级层累，下密上疏，中以竖线相连。"""
    # 最下：三组五框
    for g in range(3):
        gx = 164 + g * 154
        for i in range(5):
            qbox(d, gx + i * 26, 300, gx + i * 26 + 20, 316, 1.0)
            if i < 4:
                ln(d, gx + i * 26 + 20, 308, gx + (i + 1) * 26, 308, 0.8, LG)
    # 第二排：两组十框
    for g in range(2):
        gx = 115 + g * 285
        for i in range(10):
            qbox(d, gx + i * 25, 232, gx + i * 25 + 20, 248, 1.0)
            if i < 9:
                ln(d, gx + i * 25 + 20, 240, gx + (i + 1) * 25, 240, 0.8, LG)
    # 第三排：两个大框，内密竖线示三十
    for gx in (210, 410):
        qbox(d, gx, 160, gx + 140, 194, 1.4)
        ticks_in(d, gx + 6, 164, gx + 134, 190, gap=15, w=0.7, top=0.30)
    # 最上：大框，竖中线分左右
    qbox(d, 250, 76, 510, 130, 1.6)
    ln(d, 380, 76, 380, 130, 1.9, OCH)
    dot(d, 315, 103, 3.2)
    dot(d, 445, 103, 3.2)
    # 竖细线相连
    ln(d, 380, 130, 380, 160, 0.9, LG)
    ln(d, 280, 160, 280, 232, 0.8, LG)
    ln(d, 480, 160, 480, 232, 0.8, LG)
    ln(d, 240, 248, 240, 300, 0.8, LG)
    ln(d, 380, 248, 380, 300, 0.8, LG)
    ln(d, 520, 248, 520, 300, 0.8, LG)
    gnd(d, 340)


def s428(d):
    """千里之内曰甸：三环，内环田中环物，环外疏落短弧示流移。"""
    conc(d, 380, 200, [60, 105, 165], [45, 82, 125], 1.5)
    ringticks(d, 320, 155, 440, 245, 275, 118, 485, 282, gap=13, w=0.8)
    ringdots(d, 275, 118, 485, 282, 215, 75, 545, 325, gap=14, r=1.9, sides=True)
    # 环外疏落短弧
    for ang in (18, 62, 118, 158, 205, 250, 292, 335):
        a = math.radians(ang)
        cx = 380 + math.cos(a) * 178
        cy = 200 + math.sin(a) * 138
        arc_(d, cx, cy, 13, 7, ang - 55, ang + 55, 1.0, LG)
    qbox(d, 320, 155, 440, 245, 1.7, OCH)
    gnd(d, 352)


def s429(d):
    """天子三公九卿：四排 3/9/27/81 框，宽度递增，竖中线贯底。"""
    ln(d, 380, 52, 380, 336, 1.1, LG)
    # 排1：3 框 76×36
    for i in range(3):
        x0 = 246 + i * 96
        qbox(d, x0, 62, x0 + 76, 98, 1.8, OCH)
    # 排2：9 框 42×26
    for i in range(9):
        x0 = 139 + i * 55
        qbox(d, x0, 128, x0 + 42, 154, 1.2)
    # 排3：27 框 3 行 9 列 44×13
    for j in range(3):
        for i in range(9):
            x0 = 152 + i * 55
            y0 = 190 + j * 26
            qbox(d, x0, y0, x0 + 44, y0 + 13, 1.0)
    # 排4：81 框 3 行 27 列 16×9
    for j in range(3):
        for i in range(27):
            x0 = 127 + i * 19
            y0 = 272 + j * 15
            qbox(d, x0, y0, x0 + 16, y0 + 9, 0.6)
    gnd(d, 340)


SCENES = {418: s418, 419: s419, 420: s420, 421: s421, 422: s422, 423: s423,
          424: s424, 425: s425, 426: s426, 427: s427, 428: s428, 429: s429}

WASH = {
    418: [(110, 74, 270, 336, 168, 150, 112, 10), (462, 74, 612, 302, 140, 140, 126, 9)],
    419: [(52, 146, 512, 306, 150, 140, 116, 9), (516, 268, 570, 306, 176, 138, 88, 9)],
    420: [(62, 104, 218, 256, 132, 148, 116, 11), (292, 100, 520, 244, 176, 146, 96, 8)],
    421: [(56, 76, 708, 348, 140, 140, 124, 8), (418, 160, 526, 292, 150, 140, 112, 8)],
    422: [(52, 112, 520, 314, 150, 142, 118, 10), (56, 70, 230, 190, 176, 140, 92, 8)],
    423: [(192, 34, 600, 336, 140, 142, 126, 8), (196, 64, 566, 300, 150, 146, 118, 8)],
    424: [(68, 48, 730, 322, 142, 144, 124, 8), (630, 156, 716, 286, 176, 138, 88, 9)],
    425: [(64, 90, 336, 306, 138, 142, 122, 9), (404, 112, 506, 240, 176, 138, 88, 8)],
    426: [(196, 56, 564, 344, 140, 148, 116, 9), (296, 126, 464, 274, 176, 146, 96, 8)],
    427: [(108, 70, 656, 320, 140, 142, 124, 8), (206, 156, 552, 198, 176, 140, 92, 9)],
    428: [(210, 70, 550, 330, 140, 146, 118, 8), (316, 150, 444, 250, 176, 146, 96, 8)],
    429: [(120, 56, 640, 340, 140, 142, 124, 8), (240, 56, 520, 106, 176, 138, 88, 9)],
}

def build(n):
    img = L.paper(n, WASH[n])
    d = ImageDraw.Draw(img, "RGBA")
    SCENES[n](d)
    img = L.finish(img)
    img = refine(img)
    img = img.convert("RGB").resize((1328, 699), Image.LANCZOS)
    p = os.path.join(L.OUT, "lj%03da-tu1.jpg" % n)
    img.save(p, "JPEG", quality=92, optimize=True)
    return p


def main():
    args = sys.argv[1:]
    sheet = "--sheet" in args
    ns = [int(a) for a in args if not a.startswith("--")] or sorted(SCENES)
    made = []
    for n in ns:
        p = build(n)
        made.append(Image.open(p))
        print("%d %s %dKB" % (n, os.path.basename(p), os.path.getsize(p) // 1024))
    if sheet and made:
        cw, ch, cols = 444, 234, 4
        rows = (len(made) + cols - 1) // cols
        sh = Image.new("RGB", (cw * cols, ch * rows), (238, 238, 234))
        for i, im in enumerate(made):
            sh.paste(im.resize((cw - 6, ch - 6)), ((i % cols) * cw + 3, (i // cols) * ch + 3))
        sh.save("/tmp/lj1f.png")
        print("/tmp/lj1f.png")


if __name__ == "__main__":
    main()
