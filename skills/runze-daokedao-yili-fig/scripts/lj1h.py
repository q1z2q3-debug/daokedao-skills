# -*- coding: utf-8 -*-
"""lj1h —— 礼记图一第 34 批（课 442–453），承 lj1d 精描层（SS3＋refine）。

本批全为器物与图谱：律管十二辰、四罚一赏、四岳归告、三告二告、出征旗鼓、
无事之朝、授器、国用量入为出、殡葬之期、三年之丧、丧祭两支、七庙昭穆。

新画具：tube（律管）、dial（十二格圆盘）、cloud（云气）、soil（土块置石）、
temple（两柱一檐）、citywall（城郭）、halberd（长柄兵器）、ox（牛）、flag（旗杆）、
drum（鼓）、balance（天平）、granary（圆粮仓）、coffin（棺椁）、pit_grave（县窆土坑）、
bed（卧榻）、shrine（小庙单座）。
用法：python3 scripts/frames/lj1h.py [--sheet]
"""
import os, sys, math
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lj1 as L
from lj1 import (ln, pl, pg, ring, dot, txt, gnd, arrow, fig_front, fig_side,
                 fig_back, kneel_side, bendfig, small_fig, bowl, case_, cart, meat,
                 INK, LG, OCH, PAPER, C)
import lj1d as D
from lj1d import (shadow, box, dashbox, xmark, arrow2, hatch, refine, TONE)
import lj1f as F
from lj1f import (qbox, dashv, dashh, dotcol, dotgrid, grid9, conc, ringticks,
                  arc_, pen_, cloth_min, stairs, xcross, ticks_in)
import lj1g as G
from lj1g import (plateau, risestairs, peak3, smoke, circle_r, radial_tick,
                  slips_roll, lattice, altar, oldman)
from lj1b import bell, scroll
from lj1c import dou

W, H = L.W, L.H
SS = L.SS


# ---------------- 本批画具 ----------------

def tube(d, cx, ytop, ybot, w=13, och_mid=True):
    """律管：竖直细长管，上下口各一道短横，管身双线。"""
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    ln(d, x0, ytop, x0, ybot, 1.4)
    ln(d, x1, ytop, x1, ybot, 1.4)
    ln(d, x0 - 9, ytop, x1 + 9, ytop, 1.5)
    ln(d, x0 - 9, ybot, x1 + 9, ybot, 1.5)
    ln(d, x0 + 3, ytop + 6, x0 + 3, ybot - 6, 0.7, LG)
    ln(d, x1 - 3, ytop + 6, x1 - 3, ybot - 6, 0.7, LG)
    if och_mid:
        ln(d, cx, ytop + 10, cx, ybot - 10, 1.6, OCH)


def dial(d, cx, cy, r=74, n=12, w=1.3):
    """十二格圆盘：外圆＋n 条半径。"""
    circle_r(d, cx, cy, r, w)
    for k in range(n):
        a = math.radians(-90 + 360.0 * k / n)
        ln(d, cx + math.cos(a) * 14, cy + math.sin(a) * 14,
           cx + math.cos(a) * (r - 3), cy + math.sin(a) * (r - 3), 0.9, LG)


def cloud(d, cx, cy, s=1.0, och=False, w=1.3):
    """云气：三条套叠弧线。"""
    col = OCH if och else INK
    for i, (dx, dy, rr) in enumerate(((-16, 4, 15), (0, -3, 19), (16, 4, 14))):
        arc_(d, cx + dx * s, cy + dy * s, rr * s, rr * 0.82 * s, 180, 360, w, col)
    ln(d, cx - 30 * s, cy + 6 * s, cx + 30 * s, cy + 6 * s, w * 0.9, col)


def soil(d, cx, y, w=54, h=26, och=False):
    """土块：方台，上置一小竖石。"""
    qbox(d, cx - w / 2.0, y - h, cx + w / 2.0, y, 1.3)
    ln(d, cx - w / 2.0, y - h / 2.0, cx + w / 2.0, y - h / 2.0, 0.7, LG)
    ln(d, cx, y - h - 11, cx, y - h, 1.5)
    dot(d, cx, y - h - 12, 2.6)


def temple(d, cx, y, w=96, h=84, posts=2, ridge=False, och_ridge=False, hang=None):
    """小庙／学宫：两柱一檐（檐为两坡）。"""
    half = w / 2.0
    # 檐：两坡
    ln(d, cx - half, y - h * 0.55, cx, y - h * 0.82, 1.6)
    ln(d, cx, y - h * 0.82, cx + half, y - h * 0.55, 1.6)
    ln(d, cx - half - 4, y - h * 0.55, cx + half + 4, y - h * 0.55, 1.4)
    if ridge:
        ln(d, cx - half * 0.72, y - h * 0.82, cx + half * 0.72, y - h * 0.82,
           1.8, OCH if och_ridge else INK)
    # 柱
    if posts == 2:
        xs = (cx - half * 0.72, cx + half * 0.72)
    else:
        xs = (cx - half * 0.8, cx, cx + half * 0.8)
    for x in xs:
        ln(d, x, y - h * 0.55, x, y, 1.5)
    ln(d, cx - half - 6, y, cx + half + 6, y, 1.3)
    if hang:
        ln(d, cx, y - h * 0.5, cx, y - h * 0.5 + 16, 0.9, LG)
        for k in range(4):
            ln(d, cx - 9, y - h * 0.5 + 10 + k * 4, cx + 9, y - h * 0.5 + 10 + k * 4, 0.6, LG)


def citywall(d, cx, y, w=110, h=64):
    """城郭：城墙带垛口，中开一门。"""
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    qbox(d, x0, y - h, x1, y, 1.4)
    cren = 6
    sw = w / float(cren * 2)
    for k in range(cren):
        xa = x0 + k * sw * 2
        pg(d, [(xa, y - h), (xa, y - h - 9), (xa + sw, y - h - 9), (xa + sw, y - h)], 1.1)
    # 门
    ln(d, cx - 12, y - 26, cx - 12, y, 1.2)
    ln(d, cx + 12, y - 26, cx + 12, y, 1.2)
    arc_(d, cx, y - 26, 12, 10, 180, 360, 1.1)
    ln(d, x0, y - h / 2.0, x1, y - h / 2.0, 0.7, LG)


def halberd(d, x, y, h=96, och_tip=True, dirx=1):
    """长柄兵器：竖柄带尖，侧出一援。"""
    ln(d, x, y, x, y - h, 1.5)
    pg(d, [(x, y - h), (x - 6 * dirx, y - h - 12), (x, y - h - 22),
           (x + 6 * dirx, y - h - 12)], 1.4, col=OCH if och_tip else INK)
    if och_tip:
        dot(d, x, y - h - 22, 2.8, OCH)
    ln(d, x, y - h * 0.78, x + 14 * dirx, y - h * 0.78, 1.1)
    ln(d, x, y - h * 0.9, x, y, 0.7, LG)


def ox(d, cx, y, w=74, h=34, dirx=1):
    """牛：方身、小头、双角、四短腿。"""
    bw = w * 0.72
    x0 = cx - bw / 2.0
    pg(d, [(x0, y - h), (x0 + bw, y - h), (x0 + bw, y - h * 0.45),
           (x0, y - h * 0.45)], 1.3)
    # 头
    hx = x0 + bw + 6 * dirx
    pg(d, [(x0 + bw, y - h * 0.92), (hx + 12 * dirx, y - h * 0.8),
           (hx + 10 * dirx, y - h * 0.5), (x0 + bw, y - h * 0.42)], 1.3)
    ln(d, hx + 2 * dirx, y - h * 0.9, hx + 16 * dirx, y - h * 0.98, 0.9)
    ln(d, hx + 8 * dirx, y - h * 0.84, hx + 18 * dirx, y - h * 0.9, 0.9)
    for k in range(4):
        lx = x0 + 6 + k * (bw - 12) / 3.0
        ln(d, lx, y - h * 0.45, lx, y, 1.0)
    ln(d, x0, y - h * 0.78, x0 - 7 * dirx, y - h * 0.5, 0.8, LG)


def flag(d, x, ybase, h=140, w=44):
    """旗杆与旗：竖杆、杆顶小圆、横旗带两道褶。"""
    ln(d, x, ybase, x, ybase - h, 1.7)
    dot(d, x, ybase - h - 4, 3.0)
    pg(d, [(x, ybase - h + 6), (x + w, ybase - h + 12),
           (x + w - 6, ybase - h + 40), (x, ybase - h + 46)], 1.3)
    for k in range(3):
        ln(d, x + 3, ybase - h + 18 + k * 8, x + w - 5, ybase - h + 24 + k * 8, 0.6, LG)


def drum(d, cx, y, w=54, h=26, stand=True):
    """鼓：横卧椭圆桶，两侧各一短柱。"""
    pg(d, [(cx - w / 2.0, y - h), (cx - w / 2.0 - 6, y - h / 2.0),
           (cx - w / 2.0, y), (cx + w / 2.0, y),
           (cx + w / 2.0 + 6, y - h / 2.0), (cx + w / 2.0, y - h)], 1.3)
    for k in (-1, 1):
        ln(d, cx + k * w / 3.0, y - h * 0.8, cx + k * w / 3.0, y - h * 0.2, 0.7, LG)
    if stand:
        ln(d, cx - w / 2.0 - 4, y, cx - w / 2.0 - 4, y + 10, 1.1)
        ln(d, cx + w / 2.0 + 4, y, cx + w / 2.0 + 4, y + 10, 1.1)


def balance(d, cx, cy, w=170, drop=44):
    """天平：横梁、中柱、两盘吊绳。返两盘中心 y。"""
    ln(d, cx - w / 2.0, cy, cx + w / 2.0, cy, 1.8)
    ln(d, cx, cy, cx, cy + drop + 26, 1.5)
    ln(d, cx - 26, cy + drop + 26, cx + 26, cy + drop + 26, 1.4)
    for sx in (-1, 1):
        px = cx + sx * (w / 2.0 - 8)
        ln(d, px, cy, px, cy + drop, 0.9, LG)
        ln(d, px, cy + drop, px - 26, cy + drop + 14, 0.9, LG)
        ln(d, px, cy + drop, px + 26, cy + drop + 14, 0.9, LG)
        ln(d, px - 26, cy + drop + 14, px + 26, cy + drop + 14, 1.2)
    dot(d, cx, cy, 3.2)
    return cy + drop + 14


def granary(d, cx, y, r=62, h=26):
    """圆粮仓：直壁圆柱、穹顶、底横线。"""
    ln(d, cx - r, y, cx - r, y - h, 1.5)
    ln(d, cx + r, y, cx + r, y - h, 1.5)
    ln(d, cx - r, y, cx + r, y, 1.4)                 # 底
    ln(d, cx - r, y - h, cx + r, y - h, 1.1)         # 檐
    arc_(d, cx, y - h, r, h, 180, 360, 1.5)          # 穹顶至檐
    for k in (-1, 1):
        ln(d, cx + k * r / 2.0, y, cx + k * r / 2.0, y - h, 0.9, LG)


def grainheap(d, cx, y, w=26):
    """谷堆：一拱弧加底横。"""
    arc_(d, cx, y, w, w * 0.7, 180, 360, 1.1)
    ln(d, cx - w, y, cx + w, y, 1.0)


def coffin(d, cx, y, w=84, h=26, lid=True):
    """棺椁侧影：长方，盖略出檐。"""
    qbox(d, cx - w / 2.0, y - h, cx + w / 2.0, y, 1.4)
    if lid:
        ln(d, cx - w / 2.0 - 5, y - h, cx + w / 2.0 + 5, y - h, 1.6)
        ln(d, cx - w / 2.0 - 5, y - h, cx - w / 2.0 - 5, y - h + 4, 1.0)
        ln(d, cx + w / 2.0 + 5, y - h, cx + w / 2.0 + 5, y - h + 4, 1.0)


def pit_grave(d, cx, ybase, w=120, h=96):
    """县窆：土坑两条竖线、横木、垂绳、悬棺。"""
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    ln(d, x0, ybase, x0, ybase - h, 1.4)
    ln(d, x1, ybase, x1, ybase - h, 1.4)
    ln(d, x0 - 10, ybase - h, x1 + 10, ybase - h, 1.6)
    for k in (-1, 1):
        rx = cx + k * 26
        ln(d, rx, ybase - h, rx, ybase - h + 34, 0.9, LG)
    qbox(d, cx - 34, ybase - h + 34, cx + 34, ybase - h + 58, 1.3)


def bed(d, cx, y, w=88, h=12):
    """卧榻：低横板，两端各一矮足。"""
    ln(d, cx - w / 2.0, y - h, cx + w / 2.0, y - h, 1.5)
    ln(d, cx - w / 2.0, y, cx + w / 2.0, y, 1.2)
    for k in (-1, 1):
        ln(d, cx + k * (w / 2.0 - 6), y - h, cx + k * (w / 2.0 - 6), y, 1.2)
    ln(d, cx + w / 2.0, y - h, cx + w / 2.0 - 4, y, 0.9)


def shrine(d, cx, y, w=40, h=42):
    """极小庙形：一檐两柱。"""
    half = w / 2.0
    ln(d, cx - half, y - h * 0.62, cx, y - h, 1.3)
    ln(d, cx, y - h, cx + half, y - h * 0.62, 1.3)
    ln(d, cx - half - 3, y - h * 0.62, cx + half + 3, y - h * 0.62, 1.1)
    ln(d, cx - half * 0.66, y - h * 0.62, cx - half * 0.66, y, 1.2)
    ln(d, cx + half * 0.66, y - h * 0.62, cx + half * 0.66, y, 1.2)
    ln(d, cx - half - 4, y, cx + half + 4, y, 1.0)


# ---------------- 十二课 ----------------

def s442(d):
    """命典礼考时月定日：律管居中，左十二盘，右四器正之使正。"""
    tube(d, 380, 92, 300, 13, True)
    dial(d, 196, 200, 74, 12, 1.3)
    # 右四物
    qbox(d, 470, 130, 500, 174, 1.2)          # 玉片
    bell(d, 552, 200, 0.9)                     # 钟（借 lj1b）
    qbox(d, 600, 140, 636, 174, 1.2)          # 方版
    cloth_min(d, 676, 160, 1.1, och=False)     # 衣形
    ln(d, 462, 300, 700, 300, 1.3)             # 正之使正
    gnd(d, 344)


def s443(d):
    """四罚一赏：上层四罚，下层田加。"""
    # 1 山被横线截去下半
    peak3(d, 62, 174, 122, 1.2)
    ln(d, 54, 124, 182, 124, 1.7)
    # 2 小庙被斜木牌挡住
    temple(d, 254, 150, 84, 62, 1.0)
    pg(d, [(228, 150), (268, 92), (280, 96), (240, 154)], 1.3)
    # 3 人向外走，身后长横线
    fig_side(d, 396, 152, 1.15, stride=16, dirx=1)
    ln(d, 348, 152, 452, 152, 1.2, LG)
    # 4 城郭被长柄兵器所指
    citywall(d, 560, 150, 104, 58)
    halberd(d, 520, 152, 92, True, 1)
    for x in (110, 258, 400, 560):
        ln(d, x - 42, 176, x + 42, 176, 1.0, LG)
    # 下层：田亩＋虚外框＋方牌
    qbox(d, 150, 236, 300, 306, 1.4)
    for i in range(2):
        ln(d, 150 + 50 * (i + 1), 236, 150 + 50 * (i + 1), 306, 0.8, LG)
        ln(d, 150, 236 + 35 * (i + 1), 300, 236 + 35 * (i + 1), 0.8, LG)
    dashbox(d, 136, 224, 314, 318, 1.1, 12, LG)
    qbox(d, 344, 272, 380, 306, 1.2)
    ln(d, 344, 288, 380, 288, 0.8, LG)
    gnd(d, 344)


def s444(d):
    """五月南巡守至于南岳：王城居中，四岳四向，下缘庙人牛。"""
    qbox(d, 344, 180, 416, 250, 1.6)
    peak3(d, 168, 232, 236, 1.2, INK, 0.62)       # 西
    peak3(d, 534, 598, 236, 1.2, INK, 0.62)       # 东
    peak3(d, 340, 420, 172, 1.1, INK, 0.46)       # 北
    peak3(d, 340, 420, 330, 1.1, INK, 0.46)       # 南
    dashh(d, 200, 232, 340, 10, 0.9, OCH)         # 西（用横虚线）
    dashh(d, 268, 416, 534, 10, 0.9, INK)
    dashv(d, 380, 152, 180, 10, 0.9, INK)
    dashv(d, 380, 250, 296, 10, 0.9, INK)
    temple(d, 138, 372, 78, 56, 2)
    fig_side(d, 210, 372, 0.8, stride=10, dirx=1)
    ox(d, 290, 372, 74, 32, 1)
    gnd(d, 376)


def s445(d):
    """天子将出类乎上帝：左三告，右二告，上方空处以短横示意缺。"""
    cloud(d, 130, 96, 1.0, True)
    soil(d, 130, 184, 54, 26)
    temple(d, 130, 268, 84, 58, 2)
    dashv(d, 130, 112, 268, 12, 0.9, LG)
    for y in (120, 200, 250):
        ln(d, 130 - 5, y, 130, y + 6, 0.9)
        ln(d, 130 + 5, y, 130, y + 6, 0.9)
    ln(d, 320, 60, 320, 340, 0.9, LG)             # 两列间隔
    soil(d, 470, 184, 54, 26)
    temple(d, 470, 268, 84, 58, 2)
    ln(d, 440, 108, 500, 108, 1.2)                # 空处一道短横（示意缺）
    ln(d, 452, 112, 452, 108, 0.7, LG)
    ln(d, 470, 112, 470, 108, 0.7, LG)
    ln(d, 488, 112, 488, 108, 0.7, LG)
    gnd(d, 344)


def s446(d):
    """天子将出征：上三告，中旗坛鼓，下学宫与折回箭头。"""
    cloud(d, 118, 84, 1.0, False)
    soil(d, 330, 138, 60, 30)
    temple(d, 552, 138, 88, 70, 2)
    for x, yy in ((118, 104), (330, 148), (552, 148)):
        dashv(d, x, yy, 172, 10, 0.9, LG)
    # 中部旷野：旗、坛、鼓
    flag(d, 300, 288, 128, 42)
    altar(d, 258, 340, 288, n=2, h=11, dx=10)
    drum(d, 380, 288, 52, 24, True)
    # 下部学宫
    temple(d, 240, 396, 118, 86, 2, hang=True)
    qbox(d, 306, 384, 344, 396, 1.1)
    for k in range(2):
        arc_(d, 316 + k * 16, 384, 5, 4, 180, 360, 0.9)
    # 折回箭头
    ln(d, 300, 300, 300, 356, 0.9, LG)
    ln(d, 300, 356, 292, 350, 0.8, LG)
    ln(d, 300, 356, 292, 362, 0.8, LG)
    ln(d, 300, 356, 288, 356, 0.9, LG)
    gnd(d, 400)


def s447(d):
    """天子无事与诸侯相见曰朝：堂中一人，堂前四小，堂外左简右兵玉牌。"""
    temple(d, 330, 268, 200, 150, 2)
    fig_front(d, 330, 268, 0.95)
    ln(d, 200, 292, 460, 292, 1.2)
    for x in (246, 300, 360, 414):
        small_fig(d, x, 330, 0.66)
    scroll(d, 122, 320, 76)
    ln(d, 512, 270, 512, 330, 1.3)
    pg(d, [(512, 270), (521, 258), (530, 270)], 1.2)
    qbox(d, 546, 306, 578, 330, 1.1)
    qbox(d, 600, 302, 632, 326, 1.1)
    ln(d, 600, 314, 632, 314, 0.7, LG)
    cloud(d, 620, 96, 0.8, False)
    ln(d, 604, 108, 636, 92, 1.5, OCH)
    gnd(d, 340)


def s448(d):
    """天子赐诸侯乐则以柷将之：二人授受，中悬三器，下三物，右杯与坛。"""
    fig_side(d, 96, 300, 0.95, stride=8, dirx=1)
    ln(d, 126, 262, 158, 258, 1.3)                # 捧物前伸
    fig_side(d, 640, 300, 0.95, stride=8, dirx=-1)
    ln(d, 612, 262, 580, 258, 1.3)
    # 三器悬于其间
    qbox(d, 250, 132, 286, 176, 1.3)              # 方筒
    ln(d, 262, 140, 262, 168, 0.8)
    ln(d, 274, 140, 274, 168, 0.8)
    drum(d, 340, 172, 46, 22, False)              # 小鼓
    ln(d, 366, 160, 388, 156, 1.1)
    pg(d, [(404, 136), (422, 136), (420, 168), (406, 168)], 1.2)   # 带柄杯
    ln(d, 422, 144, 438, 140, 1.1)
    # 三垂线及下三物
    for x, ytop, ybot in ((268, 176, 236), (340, 184, 236), (414, 168, 236)):
        ln(d, x, ytop, x, ybot, 0.9, LG)
    # 弓
    arc_(d, 258, 268, 14, 28, 130, 230, 1.5)
    ln(d, 246, 243, 246, 293, 1.0)                     # 弦
    ln(d, 246, 268, 286, 268, 0.8, LG)                 # 箭
    ln(d, 286, 268, 280, 264, 0.8)
    ln(d, 286, 268, 280, 272, 0.8)
    # 钺
    ln(d, 340, 240, 340, 292, 1.3)
    pg(d, [(322, 240), (346, 232), (352, 256), (326, 262)], 1.3)
    # 小坛
    pg(d, [(396, 290), (432, 290), (426, 262), (402, 262)], 1.2)
    ln(d, 394, 262, 434, 262, 1.1)
    # 右下：同杯＋短斜线，旁小坛
    pg(d, [(560, 306), (578, 306), (576, 338), (562, 338)], 1.2)
    ln(d, 578, 314, 594, 310, 1.1)
    ln(d, 574, 314, 592, 296, 1.6, OCH)
    pg(d, [(606, 340), (642, 340), (636, 314), (612, 314)], 1.2)
    ln(d, 604, 314, 644, 314, 1.1)
    gnd(d, 344)


def s449(d):
    """冢宰制国用必于岁之杪：圆仓四格三实一虚，右天平，下九仓，右下一人举爵。"""
    granary(d, 268, 240, 64, 26)
    # 四格
    for k in range(3):
        grainheap(d, 222 + k * 44, 228, 16)
    # 第四格虚圈（赭）
    d.ellipse([C(300, 210), C(316, 228)], outline=OCH, width=max(1, int(1.5 * SS)))
    # 天平
    py = balance(d, 520, 168, 160, 40)
    bowl(d, 520 - 74, py, 34, 18)
    for k in range(3):
        bowl(d, 520 + 60 + k * 22, py, 20, 12)
    # 九小方仓
    for i in range(9):
        x0 = 96 + i * 66
        if i < 6:
            qbox(d, x0, 296, x0 + 50, 336, 1.2)
            ln(d, x0, 316, x0 + 50, 316, 0.7, LG)
        else:
            dashbox(d, x0, 296, x0 + 50, 336, 1.0, 11, LG)
    # 右下一人举爵
    ln(d, 470, 356, 700, 356, 1.2)
    fig_front(d, 596, 356, 0.9)
    ln(d, 616, 316, 632, 296, 1.3)
    pg(d, [(632, 288), (648, 288), (646, 306), (634, 306)], 1.2)
    gnd(d, 372)


def s450(d):
    """殡葬之期：三组棺椁长短递减，各缀横线与七日点。"""
    specs = [(112, 96, 236, 7), (330, 72, 250, 5), (528, 50, 264, 3)]
    for cx, w, y, ndot in specs:
        coffin(d, cx, y, w, 24)
        ln(d, cx - w / 2.0 - 10, y + 22, cx + w / 2.0 + 10, y + 22, 1.3)
        for k in range(ndot):
            dot(d, cx - w / 2.0 - 6 + k * 13, y + 42, 2.4)
    for cx in (112, 330, 528):
        dashv(d, cx, 300, 344, 10, 0.9, LG)
    ln(d, 60, 348, 612, 348, 1.4)
    ln(d, 112 + 96 / 2.0 + 10, 258, 112 + 96 / 2.0 + 22, 258, 1.5, OCH)
    gnd(d, 368)


def s451(d):
    """三年之丧自天子达：左竖线三级，右县窆土坑不封不树。"""
    ln(d, 150, 88, 150, 320, 1.6)
    qbox(d, 128, 88, 172, 112, 1.4)
    qbox(d, 134, 196, 166, 216, 1.2)
    dot(d, 150, 300, 4.0)
    ln(d, 150, 220, 150, 248, 1.8, OCH)
    pit_grave(d, 430, 320, 130, 96)
    ln(d, 348, 320, 372, 320, 1.2)
    ln(d, 488, 320, 514, 320, 1.2)
    for k in range(6):
        ln(d, 362 + k * 26, 140, 352 + k * 26, 168, 0.9, LG)
    gnd(d, 344)


def s452(d):
    """丧从死者祭从生者支子不祭：天平持平，左適支断线，右三框一点。"""
    py = balance(d, 380, 150, 190, 46)
    coffin(d, 380 - 78, py, 62, 20)
    dou(d, 380 + 62, py, 1.0)
    pg(d, [(380 + 88, py), (380 + 118, py), (380 + 112, py - 22), (380 + 94, py - 22)], 1.2)
    ln(d, 60, 300, 700, 300, 1.2)
    qbox(d, 108, 236, 208, 300, 1.5)
    qbox(d, 248, 252, 318, 300, 1.2)
    ln(d, 208, 268, 240, 268, 1.1, LG)
    ln(d, 226, 268, 236, 268, 1.1, LG)
    xcross(d, 233, 268, 5, 1.6, OCH)
    for i in range(3):
        x0 = 512 + i * 62
        qbox(d, x0, 246, x0 + 50, 300, 1.2)
        dot(d, x0 + 25, 273, 2.8)
    gnd(d, 340)


def s453(d):
    """天子七庙三昭三穆：七庙并列，下四级台阶递减。"""
    ln(d, 60, 196, 700, 196, 1.3)
    centers = (110, 196, 282, 380, 478, 564, 650)
    for i, cx in enumerate(centers):
        if i == 3:
            shrine(d, cx, 180, 52, 56)
            ln(d, cx - 36, 180 - 56.0, cx + 36, 180 - 56.0, 1.9, OCH)
        else:
            shrine(d, cx, 186, 40, 40)
    for cx in (110, 196, 282):
        dashh(d, 140, cx + 20, 358, 11, 0.8, LG)
    for cx in (478, 564, 650):
        dashh(d, 140, 402, cx - 20, 11, 0.8, LG)
    # 四级台阶，逐级降低
    pts, ys = stairs(d, 96, 396, 132, n=4, h=34, lw=1.4)
    counts = (5, 3, 1, 0)
    for i, ((cx, cy), n) in enumerate(zip(pts, counts)):
        w = 132 / (n + 1) if n else 0
        for k in range(n):
            sx = cx - 132 / 2.0 + 20 + k * (132 - 40) / max(1, n - 1 if n > 1 else 1)
            shrine(d, sx, cy - 2, 22, 20)
        if i == 3:
            bed(d, cx, cy - 2, 76, 10)
    gnd(d, 396)


SCENES = {442: s442, 443: s443, 444: s444, 445: s445, 446: s446, 447: s447,
          448: s448, 449: s449, 450: s450, 451: s451, 452: s452, 453: s453}

WASH = {
    442: [(110, 110, 290, 300, 140, 146, 118, 9), (350, 80, 420, 312, 176, 146, 92, 8)],
    443: [(48, 84, 640, 190, 140, 142, 124, 8), (130, 218, 390, 324, 176, 140, 92, 8)],
    444: [(320, 168, 440, 262, 140, 148, 116, 9), (150, 96, 620, 340, 168, 140, 96, 7)],
    445: [(80, 66, 190, 288, 140, 148, 116, 9), (430, 96, 520, 288, 176, 140, 92, 8)],
    446: [(76, 60, 610, 200, 140, 146, 120, 9), (200, 260, 460, 400, 176, 140, 92, 8)],
    447: [(200, 110, 470, 300, 140, 146, 118, 9), (586, 76, 660, 130, 176, 140, 92, 8)],
    448: [(70, 120, 680, 350, 140, 144, 122, 8), (390, 120, 450, 320, 176, 140, 92, 8)],
    449: [(190, 170, 340, 250, 140, 148, 118, 9), (420, 130, 660, 260, 176, 140, 92, 8)],
    450: [(60, 176, 620, 350, 140, 142, 124, 8), (90, 130, 590, 200, 176, 140, 92, 7)],
    451: [(110, 70, 200, 330, 140, 146, 120, 9), (350, 120, 520, 330, 96, 100, 108, 14)],
    452: [(60, 120, 700, 320, 140, 142, 124, 8), (330, 100, 460, 220, 176, 140, 92, 9)],
    453: [(60, 100, 700, 390, 140, 142, 122, 8), (330, 96, 420, 148, 176, 140, 92, 9)],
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
        sh.save("/tmp/lj1h.png")
        print("/tmp/lj1h.png")


if __name__ == "__main__":
    main()
