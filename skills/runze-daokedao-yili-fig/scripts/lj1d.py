# -*- coding: utf-8 -*-
"""lj1d —— 礼记图一第 30 批（课 394–405），Pillow 分层作画·精描版。

在 lj1c 的基础上加「精描层」：
  ① 超采样 SS=3（线更细更净）；
  ② refine()：墨线渗化（宣纸洇）、整体右下淡影、四角再压；
  ③ 每图加物影 shadow、器物内部淡填、淡排线地纹。
画具沿用 lj1 / lj1b / lj1c（人物、棺、车、树、马、席、坟、坑……）。
用法：python3 scripts/frames/lj1d.py [--sheet]
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lj1 as L
from lj1 import (ln, pl, pg, ring, dot, txt, gnd, arrow, fig_front, fig_side,
                 fig_back, kneel_side, bendfig, small_fig, bowl, case_, cart, meat,
                 INK, LG, OCH, PAPER, C)
from lj1b import tree, lying, sheaf, bell, mat, scroll, jade
from lj1c import horse, cap, dou, sit_front, mound, pit, dashed

# ① 提到 3 倍超采样
L.SS = 3
L.PXW, L.PXH = L.W * 3, L.H * 3
W, H = L.W, L.H
SS = L.SS

TONE = (150, 138, 116)


# ---------------- 精描画具 ----------------

def shadow(d, x, y, w=56, h=9, a=16):
    """物影：脚下、器物下的一团淡影。"""
    d.ellipse([C(x - w / 2, y - h / 2), C(x + w / 2, y + h / 2)], fill=TONE + (a,))


def fillbox(d, x0, y0, x1, y1, a=9, col=TONE):
    """不填面：纸本上大面积淡填会发脏，层次靠线与影，不靠色块。"""
    return


def box(d, x0, y0, x1, y1, w=1.4, col=INK):
    ln(d, x0, y0, x1, y0, w, col)
    ln(d, x1, y0, x1, y1, w, col)
    ln(d, x1, y1, x0, y1, w, col)
    ln(d, x0, y1, x0, y0, w, col)


def dashbox(d, x0, y0, x1, y1, w=1.3, step=13, col=INK):
    dashed(d, x0, y0, x1, y0, step, w, col)
    dashed(d, x1, y0, x1, y1, step, w, col)
    dashed(d, x1, y1, x0, y1, step, w, col)
    dashed(d, x0, y1, x0, y0, step, w, col)


def xmark(d, cx, cy, r=7, w=1.6, col=OCH):
    ln(d, cx - r, cy - r, cx + r, cy + r, w, col)
    ln(d, cx - r, cy + r, cx + r, cy - r, w, col)


def arrow2(d, x0, y0, x1, y1, w=1.2, col=INK, head=9):
    ln(d, x0, y0, x1, y1, w, col)
    a = math.atan2(y1 - y0, x1 - x0)
    for k in (1, -1):
        b = a + k * 0.42
        ln(d, x1, y1, x1 - head * math.cos(b), y1 - head * math.sin(b), w, col)


def hatch(d, x0, y0, x1, y1, gap=7, w=0.6, col=LG, diag=1):
    """淡排线：地面或墙面细纹。"""
    x = x0
    while x < x1:
        ln(d, x, y1, x + diag * 4, y0, w, col)
        x += gap


def cover_face(d, x, y, s=1.0, dirx=1):
    """掩面：一臂上举至面，掌贴额。"""
    ln(d, x + 4 * s * dirx, y - 42 * s, x + 10 * s * dirx, y - 58 * s, 1.3)
    ln(d, x + 10 * s * dirx, y - 58 * s, x + 15 * s * dirx, y - 66 * s, 1.1)


def lowhead(d, x, y, s=1.0, dirx=1):
    """低首：颈前一短斜线压住头。"""
    ln(d, x + 10 * s * dirx, y - 62 * s, x + 16 * s * dirx, y - 52 * s, 1.1)


def wordframe(d, x0, y0, x1, y1, w=1.3, och_x=False):
    """宗庙：两柱、一檐、一门限。"""
    ln(d, x0, y1, x0, y0 + 26, w)
    ln(d, x1, y1, x1, y0 + 26, w)
    pl(d, [(x0 - 12, y0 + 28), (x0 + 6, y0), (x1 - 6, y0), (x1 + 12, y0 + 28)], w)
    ln(d, x0 - 8, y0 + 34, x1 + 8, y0 + 34, w * 0.7, LG)
    ln(d, x0, y1 - 22, x1, y1 - 22, w)


def axe(d, x, y, s=1.0, och=False):
    ln(d, x, y, x, y - 46 * s, 1.6)
    pl(d, [(x, y - 46 * s), (x + 22 * s, y - 38 * s), (x + 20 * s, y - 12 * s),
           (x, y - 18 * s)], 1.5)
    ln(d, x + 1, y - 44 * s, x + 21 * s, y - 37 * s, 1.6, OCH if och else INK)
    ln(d, x + 20 * s, y - 12 * s, x + 22 * s, y - 38 * s, 1.0, LG)


def tiger(d, x, y, s=1.0, dirx=1):
    """虎：只取轮廓，长身、四短足、尾；背脊一线为赭。"""
    pl(d, [(x - 46 * s * dirx, y - 30 * s), (x - 20 * s * dirx, y - 44 * s),
           (x + 18 * s * dirx, y - 42 * s), (x + 42 * s * dirx, y - 34 * s),
           (x + 46 * s * dirx, y - 22 * s), (x - 42 * s * dirx, y - 20 * s)], 1.5)
    pg(d, [(x + 40 * s * dirx, y - 34 * s), (x + 60 * s * dirx, y - 40 * s),
           (x + 64 * s * dirx, y - 26 * s), (x + 44 * s * dirx, y - 22 * s)], 1.3, fill=PAPER)
    ln(d, x + 56 * s * dirx, y - 40 * s, x + 58 * s * dirx, y - 46 * s, 1.0)
    for lx in (-32, -10, 16, 36):
        ln(d, x + lx * s * dirx, y - 22 * s, x + lx * s * dirx, y, 1.3)
    pl(d, [(x - 45 * s * dirx, y - 30 * s), (x - 58 * s * dirx, y - 38 * s),
           (x - 64 * s * dirx, y - 30 * s)], 1.2)
    pl(d, [(x - 40 * s, y - 42 * s), (x + 36 * s, y - 40 * s)], 1.4, OCH)


# ---------------- 十二课 ----------------

def s394(d):
    """二名不偏讳：左框实线加粗，右框虚线，下斜箭头中段短叉"""
    fillbox(d, 168, 148, 332, 312, 8)
    box(d, 168, 148, 332, 312, 2.8)
    dashbox(d, 398, 148, 562, 312, 1.3)
    ln(d, 332, 230, 398, 230, 1.4)
    ln(d, 172, 156, 328, 156, 0.7, LG)
    arrow2(d, 486, 356, 292, 336, 1.3)
    xmark(d, 384, 344, 6)
    shadow(d, 330, 366, 300, 9, 9)
    fig_side(d, 682, 352, 0.42, stride=8, dirx=-1, arm=(672, 332))
    lowhead(d, 682, 352, 0.42, -1)


def s395(d):
    """军有忧：城门空立，门外三人素衣低首，弓甲横地不载"""
    gnd(d, 344, 40, 720, 1.0)
    ln(d, 566, 344, 566, 242, 2.0)
    ln(d, 700, 344, 700, 242, 2.0)
    ln(d, 548, 240, 718, 240, 2.2)
    ln(d, 560, 330, 706, 330, 1.4)
    fillbox(d, 568, 244, 698, 330, 6)
    for x in (150, 218, 286):
        shadow(d, x, 348, 46, 8, 14)
        fig_side(d, x, 344, 0.94, stride=8, dirx=1)
        lowhead(d, x, 344, 0.94, 1)
    pl(d, [(330, 352), (356, 340), (382, 334), (404, 342), (416, 356)], 1.3)
    ln(d, 330, 352, 416, 356, 1.4, OCH)
    ln(d, 386, 352, 412, 352, 1.0)
    for k in range(6):
        pg(d, [(424 + k * 11, 348), (436 + k * 11, 346), (434 + k * 11, 334), (422 + k * 11, 336)], 1.0)
    ln(d, 464, 344, 486, 344, 1.2)
    shadow(d, 448, 358, 96, 10, 12)


def s396(d):
    """焚先人之室：小庙右檐三缕火，三人跪坐掩面，三竖示三日"""
    gnd(d, 344, 40, 720, 1.0)
    hatch(d, 60, 344, 280, 300, 11, 0.5, LG, -1)
    wordframe(d, 300, 226, 496, 344)
    fillbox(d, 306, 232, 490, 322, 7)
    for k in range(3):
        pl(d, [(496 + k * 12, 226), (508 + k * 12, 196), (498 + k * 12, 168),
               (510 + k * 12, 142)], 1.6, OCH)
    for x in (330, 386, 442):
        sit_front(d, x, 340, 0.92)
        cover_face(d, x, 340, 0.92, 1)
    for k in range(3):
        ln(d, 548 + k * 22, 300, 548 + k * 22, 342, 1.3)
        ln(d, 540 + k * 22, 344, 558 + k * 22, 344, 0.8, LG)
    box(d, 66, 84, 124, 128, 1.1)
    ln(d, 74, 106, 116, 106, 1.0)
    dashed(d, 130, 132, 288, 214, 14, 0.9)


def s397(d):
    """孔子过泰山侧：泰山三折，新坟扁拱，妇人掩面，远处虎，车上一人扶轼"""
    for k, pts in enumerate([
            [(40, 168), (110, 96), (176, 150), (232, 88), (300, 168)],
            [(64, 168), (150, 118), (230, 168)],
            [(110, 168), (176, 132), (240, 168)]]):
        pl(d, pts, 1.2 if k == 0 else 0.8, INK if k == 0 else LG)
    for y in (96, 60):
        ln(d, 60, y + 60, 300, y + 66, 0.5, LG)
    gnd(d, 344, 30, 730, 1.0)
    mound(d, 176, 290, 344, 52)
    ln(d, 176, 344, 290, 344, 1.2)
    shadow(d, 306, 348, 44, 8, 14)
    fig_side(d, 306, 344, 0.94, stride=8, dirx=-1, arm=(300, 300))
    cover_face(d, 306, 344, 0.94, -1)
    tiger(d, 452, 344, 1.0, 1)
    shadow(d, 420, 348, 120, 10, 12)
    cart(d, 100, 344, 50, 26)
    bendfig(d, 108, 330, 0.92, dirx=1)
    ln(d, 84, 306, 110, 302, 1.2)
    shadow(d, 100, 350, 70, 8, 12)


def s398(d):
    """鲁人有周丰：左废墟三低头，右宗庙三拱手，中绳正中断"""
    gnd(d, 344, 30, 730, 1.0)
    pl(d, [(46, 344), (46, 286), (74, 272), (74, 232)], 1.5)
    ln(d, 74, 254, 110, 254, 1.0, LG)
    ln(d, 46, 300, 96, 296, 0.6, LG)
    for x0, x1 in ((92, 168), (172, 244)):
        mound(d, x0, x1, 344, 34, 1.2)
    for x in (104, 152, 200):
        fig_side(d, x, 344, 0.82, stride=7, dirx=1)
        lowhead(d, x, 344, 0.82, 1)
    wordframe(d, 560, 214, 716, 344)
    fillbox(d, 566, 220, 710, 322, 7)
    for x in (590, 640, 690):
        sit_front(d, x, 344, 0.8, hands=True)
    ln(d, 300, 236, 540, 236, 4.0)
    ln(d, 300, 236, 292, 224, 0.9)
    ln(d, 300, 236, 306, 250, 0.9)
    ln(d, 540, 236, 548, 224, 0.9)
    ln(d, 540, 236, 534, 250, 0.9)
    ln(d, 402, 232, 428, 226, 1.0, OCH)
    ln(d, 440, 240, 456, 246, 1.0, OCH)
    ln(d, 412, 240, 428, 246, 0.9, OCH)


def s399(d):
    """丧不虑居：左宅脊上一叉，右人越界一线，下各小标记"""
    gnd(d, 344, 30, 730, 1.0)
    ln(d, 110, 344, 110, 268, 1.6)
    ln(d, 260, 344, 260, 268, 1.6)
    pl(d, [(94, 270), (110, 240), (260, 240), (276, 270)], 1.6)
    ln(d, 110, 320, 260, 320, 1.3)
    fillbox(d, 114, 246, 256, 318, 7)
    xmark(d, 185, 224, 7, 1.7)
    ln(d, 430, 266, 430, 344, 1.7)
    fig_side(d, 462, 344, 1.0, stride=9, dirx=1)
    shadow(d, 462, 348, 44, 8, 14)
    dashed(d, 540, 240, 540, 350, 9, 1.1)
    ln(d, 548, 300, 578, 300, 2.0, OCH)
    box(d, 118, 360, 150, 386, 0.9)
    fig_side(d, 600, 384, 0.30, stride=6, dirx=1)


def s400(d):
    """延陵季子适齐：坎底弧线与地泉虚线，扁坟一人裸臂，三道弧围坟"""
    ln(d, 40, 300, 720, 300, 1.1)
    ln(d, 40, 300, 40, 356, 0.7, LG)
    ln(d, 720, 300, 720, 356, 0.7, LG)
    pl(d, [(60, 334), (200, 352), (400, 356), (560, 350), (700, 332)], 1.3)
    dashed(d, 90, 386, 690, 386, 22, 0.9)
    mound(d, 150, 268, 300, 32, 1.4)
    shadow(d, 210, 303, 120, 7, 9)
    fig_side(d, 300, 300, 0.9, stride=8, dirx=-1)
    ln(d, 292, 262, 270, 274, 1.3)      # 裸臂前伸
    ln(d, 270, 274, 264, 284, 1.0)
    ln(d, 296, 258, 292, 262, 0.8, LG)
    for r in (1.0, 1.22, 1.46):
        d.arc([C(210 - 66 * r, 300 - 30 * r), C(210 + 66 * r, 300 + 22 * r)],
              192, 348, fill=LG, width=int(0.7 * SS))


def s401(d):
    """邾娄考公之丧：左矮窄框内人捧玉，右高宽框内空席置玉，中竖线封口"""
    gnd(d, 344, 30, 730, 1.0)
    box(d, 92, 176, 236, 320, 1.5)
    fillbox(d, 96, 180, 232, 316, 7)
    sit_front(d, 164, 316, 0.72, hands=True)
    pg(d, [(156, 268), (166, 268), (166, 276), (156, 276)], 0.9, OCH)
    box(d, 360, 96, 660, 320, 1.5)
    fillbox(d, 364, 100, 656, 316, 7)
    mat(d, 420, 280, 600, 292)
    pg(d, [(496, 258), (514, 258), (514, 268), (496, 268)], 1.0, OCH)
    ln(d, 298, 176, 298, 344, 1.6)
    ln(d, 286, 176, 310, 176, 1.6)
    arrow2(d, 172, 356, 596, 344, 1.3)
    xmark(d, 384, 350, 6)
    shadow(d, 300, 366, 240, 9, 10)


def s402(d):
    """子思之母死于卫：左庙门上一断竖，内人影欲入未入；右小屋跪坐掩面"""
    gnd(d, 344, 30, 730, 1.0)
    wordframe(d, 70, 200, 330, 344)
    ln(d, 200, 200, 200, 160, 1.7, OCH)
    ln(d, 200, 160, 200, 142, 0.8, LG)
    fig_side(d, 130, 342, 0.86, stride=8, dirx=1, arm=(150, 306))
    ln(d, 118, 342, 118, 348, 0.6, LG)
    ln(d, 146, 342, 146, 348, 0.6, LG)
    box(d, 486, 210, 700, 340, 1.4)
    ln(d, 478, 208, 706, 208, 1.6)
    fillbox(d, 490, 214, 696, 336, 6)
    sit_front(d, 566, 336, 0.9)
    cover_face(d, 566, 336, 0.9, 1)
    arrow2(d, 344, 268, 470, 268, 1.0, OCH)
    ln(d, 358, 264, 372, 272, 0.9, OCH)
    ln(d, 376, 264, 390, 272, 0.9, OCH)


def s403(d):
    """天子崩三日：时间长轴四刻渐疏，人拄杖／并立／远圈，斧与断木，空框加叉"""
    ln(d, 40, 246, 720, 246, 1.5)
    for x in (40, 716):
        ln(d, x, 246, x, 258, 1.0, LG)
    xs = (120, 232, 372, 548)
    for x in xs:
        ln(d, x, 236, x, 256, 1.3)
    fig_side(d, 120, 244, 0.9, stride=8, dirx=1, arm=(132, 200))
    ln(d, 132, 200, 132, 246, 1.4)
    fig_side(d, 232, 244, 0.98, stride=8, dirx=1, arm=(244, 196))
    ln(d, 244, 196, 244, 246, 1.4)
    fig_side(d, 360, 244, 0.88, stride=7, dirx=1)
    fig_side(d, 396, 244, 0.88, stride=7, dirx=-1)
    ring(d, 548, 232, 6.0, 1.1)
    for x in xs:
        ln(d, x, 250, x, 252, 0.6, LG)
    axe(d, 472, 344, 1.15, True)
    pl(d, [(500, 344), (572, 344)], 1.5)
    ln(d, 500, 334, 572, 334, 1.2, LG)
    pl(d, [(572, 344), (580, 338), (574, 330), (566, 334)], 1.1)
    for k in range(5):
        ln(d, 512 + k * 12, 326, 512 + k * 12, 334, 0.9, LG)
    box(d, 556, 146, 622, 200, 1.0)
    xmark(d, 589, 173, 7, 1.6)
    shadow(d, 470, 350, 60, 8, 10)


def s404(d):
    """齐大饥·黔敖为食于路：一人捧碗持杯，一人覆布佝偻背向，中断折线"""
    gnd(d, 344, 30, 730, 1.2)
    for y in (334, 338, 342):
        ln(d, 40, y + 6, 720, y, 0.5, LG)
    fig_side(d, 180, 344, 1.0, stride=9, dirx=1, arm=(206, 310))
    bowl(d, 214, 312, 30, 16)
    ln(d, 202, 306, 228, 292, 1.2)
    ln(d, 226, 288, 236, 300, 0.8, LG)
    shadow(d, 180, 348, 48, 8, 14)
    bendfig(d, 484, 344, 1.0, dirx=1)
    ln(d, 442, 344, 470, 344, 0.9, LG)
    pl(d, [(478, 300), (494, 296), (508, 302)], 1.6)      # 覆面横布
    ln(d, 490, 288, 494, 300, 0.9, LG)
    pl(d, [(492, 302), (508, 318), (522, 318)], 1.2)      # 拖沓之鞋
    ln(d, 488, 322, 480, 344, 1.1, LG)
    ln(d, 300, 288, 344, 306, 1.3)
    ln(d, 352, 310, 386, 320, 1.3)
    ln(d, 330, 296, 336, 302, 1.0, OCH)
    ln(d, 342, 306, 348, 310, 1.0, OCH)


def s405(d):
    """邾娄定公之时：屋中水波三道，左上一张斜翻席，一人跪坐按地，倒杯"""
    gnd(d, 344, 30, 730, 1.0)
    ln(d, 470, 344, 470, 226, 1.8)
    ln(d, 700, 344, 700, 226, 1.8)
    pl(d, [(456, 228), (470, 202), (700, 202), (714, 228)], 1.9)
    ln(d, 470, 330, 700, 330, 1.3)
    fillbox(d, 474, 208, 696, 328, 7)
    for k in (0, 1, 2):
        y = 300 + k * 11
        pl(d, [(494, y), (528, y - 4), (562, y), (596, y - 4), (630, y), (664, y - 4), (694, y)],
           1.3, OCH if k == 1 else INK)
    pl(d, [(120, 176), (206, 154), (216, 196), (130, 214)], 1.4)
    for k in range(1, 4):
        ln(d, 120 + k * 22, 176 + k * 12, 206 + k * 4, 154 + k * 10, 0.6, LG)
    d.arc([C(116, 214), C(226, 236)], 200, 340, fill=LG, width=int(0.7 * SS))
    sit_front(d, 330, 344, 1.0)
    pl(d, [(314, 316), (306, 344)], 1.2)
    pl(d, [(346, 316), (356, 344)], 1.2)
    ln(d, 322, 296, 322, 288, 1.0)
    pl(d, [(228, 356), (272, 356), (262, 380), (238, 380)], 1.3)
    ln(d, 228, 356, 272, 356, 1.5)
    ln(d, 246, 362, 254, 362, 0.8, LG)
    shadow(d, 330, 350, 60, 9, 12)


SCENES = {394: s394, 395: s395, 396: s396, 397: s397, 398: s398, 399: s399,
          400: s400, 401: s401, 402: s402, 403: s403, 404: s404, 405: s405}

WASH = {
    394: [(150, 140, 336, 318, 120, 126, 118, 10), (396, 140, 568, 318, 176, 138, 88, 8)],
    395: [(540, 232, 720, 344, 96, 100, 108, 14), (60, 300, 320, 348, 176, 138, 88, 10)],
    396: [(292, 214, 510, 344, 176, 138, 88, 12), (492, 140, 560, 230, 168, 96, 56, 12)],
    397: [(40, 82, 310, 176, 96, 100, 108, 16), (30, 290, 470, 350, 176, 138, 88, 10)],
    398: [(40, 226, 250, 344, 120, 120, 116, 12), (550, 206, 720, 344, 176, 138, 88, 10)],
    399: [(90, 232, 280, 344, 96, 100, 108, 12), (420, 250, 590, 350, 176, 138, 88, 10)],
    400: [(240, 286, 400, 306, 168, 132, 86, 10), (60, 330, 700, 392, 96, 100, 108, 12)],
    401: [(84, 168, 246, 324, 120, 126, 118, 10), (352, 88, 664, 324, 176, 138, 88, 10)],
    402: [(64, 192, 336, 344, 176, 138, 88, 12), (478, 202, 706, 340, 120, 132, 116, 12)],
    403: [(40, 220, 720, 260, 120, 126, 120, 10), (460, 300, 600, 350, 176, 138, 88, 10)],
    404: [(40, 280, 540, 350, 176, 138, 88, 12), (440, 280, 520, 340, 120, 116, 104, 10)],
    405: [(450, 196, 714, 344, 96, 100, 108, 14), (100, 148, 230, 236, 176, 138, 88, 10)],
}


def refine(img):
    """精描后处理：墨线渗化 + 右下淡影 + 四角再压。"""
    g = img.convert("L")
    mask = g.point(lambda v: max(0, min(255, int((210 - v) * 1.5))))
    # ① 宣纸洇墨：线周围一圈极淡墨
    bl = mask.filter(ImageFilter.GaussianBlur(int(2.4 * SS)))
    img.paste(Image.new("RGB", img.size, (92, 80, 64)), (0, 0),
              bl.point(lambda v: int(v * 0.10)))
    # ② 全体右下淡影
    sh = Image.new("L", img.size, 0)
    sh.paste(mask, (int(5 * SS), int(7 * SS)))
    sh = sh.filter(ImageFilter.GaussianBlur(int(8 * SS)))
    img.paste(Image.new("RGB", img.size, (146, 128, 106)), (0, 0),
              sh.point(lambda v: int(v * 0.14)))
    # ③ 四角再压 4%
    w, h = img.size
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).rectangle([int(60 * SS), int(30 * SS), w - int(60 * SS), h - int(26 * SS)], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(int(26 * SS))).point(lambda v: 255 - int((255 - v) * 0.04))
    return Image.composite(img, Image.new("RGB", (w, h), (228, 218, 198)), vig)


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
        sh.save("/tmp/lj1d.png")
        print("/tmp/lj1d.png")


if __name__ == "__main__":
    main()
