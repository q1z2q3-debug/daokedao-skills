# -*- coding: utf-8 -*-
"""lj1i —— 礼记图一第 35 批（课 047/048/054/055/056/057），器物特写。

此六课皆「一物一位」的近景：门限、院门空阶、案上两物、五牌、冠架、俎豆。
不画人（047/048/054/056），故本批以桌案、门、架、器为骨。
用法：python3 scripts/frames/lj1i.py [--sheet]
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
from lj1b import sheaf, mat, scroll, jade, tree
from lj1c import dou, mound, horse
from lj1e import gate, steps, grid_mat, stall

W, H = L.W, L.H
SS = L.SS


# ---------------- 本批画具 ----------------

def table(d, x0, x1, ytop, h=13, legs=(0.18, 0.82), w=1.6, top=1.3):
    """长条案：面板两块＋两足。"""
    ln(d, x0, ytop, x1, ytop, w)
    ln(d, x0, ytop + h, x1, ytop + h, top)
    for t in legs:
        lx = x0 + (x1 - x0) * t
        ln(d, lx, ytop + h, lx, ytop + h + 24, top)
    ln(d, x1, ytop, x1, ytop + h, top)


def leaf(d, x, y0, y1, dx=0, w=1.3):
    """门扇：以 x 为轴，dx 为开度。"""
    pl(d, [(x, y0), (x, y1), (x + dx, y1 - 14), (x + dx, y0 + 18)], w)


def slips(d, cx, y, n=3, w=26, h=42, skew=6):
    """散落简牍：n 片斜置小长方。"""
    for k in range(n):
        x = cx - (n - 1) * (w + 8) / 2.0 + k * (w + 8)
        pl(d, [(x, y - h), (x + w, y - h - skew), (x + w, y - skew), (x, y)], 1.3)
        ln(d, x + w * 0.5, y - h - skew * 0.5, x + w * 0.5, y - skew * 0.5, 0.7, LG)


def seal(d, cx, cy, r=6, och=True):
    """封泥：小圆，中有按痕。"""
    d.ellipse([C(cx - r, cy - r), C(cx + r, cy + r)],
              outline=OCH if och else INK, width=max(1, int(1.3 * SS)))
    dot(d, cx, cy, 1.8, OCH if och else INK)


def reed(d, x0, x1, ytop, ybot, n=9, w=1.4):
    """织机筘：框内一排齿。"""
    pg(d, [(x0, ytop), (x1, ytop), (x1, ybot), (x0, ybot)], w)
    ln(d, x0, ytop + 6, x1, ytop + 6, 0.8)
    for k in range(n):
        x = x0 + 6 + k * (x1 - x0 - 12) / (n - 1)
        ln(d, x, ytop + 8, x, ybot - 4, 0.9, LG)


def yarn(d, cx, cy, r=26):
    """线卷：两只套环＋一条垂线。"""
    circle_r(d, cx, cy, r, 1.4)
    circle_r(d, cx, cy, r - 7, 1.0, LG)
    ln(d, cx + r - 2, cy + 4, cx + r + 22, cy + 26, 0.9, LG)
    ln(d, cx + r + 10, cy + 12, cx + r + 24, cy + 32, 0.7, LG)


def shoe(d, x, y, w=24, dirx=1, och=False):
    """布鞋侧影：鞋底、鞋面、鞋口。"""
    pl(d, [(x, y), (x + w * dirx, y), (x + w * dirx - 3 * dirx, y - 11),
           (x + 5 * dirx, y - 14), (x, y - 8)], 1.3)
    ln(d, x + 2, y - 8, x + w * 0.7 * dirx, y - 3, 0.7, LG)


def glume(d, cx, y, h=54, och=True):
    """谷穗：一茎、穗粒两列、芒三笔。"""
    ln(d, cx, y, cx, y - h, 1.4)
    for k in range(4):
        yy = y - h + 8 + k * 8
        ln(d, cx - 5, yy, cx, yy - 5, 0.8)
        ln(d, cx + 5, yy, cx, yy - 5, 0.8)
    ln(d, cx - 5, y - h - 2, cx - 11, y - h - 14, 0.9, OCH if och else LG)
    ln(d, cx, y - h - 4, cx, y - h - 16, 0.9, OCH if och else LG)
    ln(d, cx + 5, y - h - 2, cx + 11, y - h - 14, 0.9, OCH if och else LG)


def plaque(d, x0, x1, ytop, ybot, w=1.4):
    """木牌：竖长方，两侧各一薄边。"""
    qbox(d, x0, ytop, x1, ybot, w)
    ln(d, x0 + 4, ytop + 4, x0 + 4, ybot - 4, 0.7, LG)
    ln(d, x1 - 4, ytop + 4, x1 - 4, ybot - 4, 0.7, LG)


def crownrack(d, cx, y, w=54, h=26):
    """冠架：三足小架。"""
    ln(d, cx - w / 2.0, y, cx - w / 2.0, y - h, 1.3)
    ln(d, cx + w / 2.0, y, cx + w / 2.0, y - h, 1.3)
    ln(d, cx - w / 2.0, y - h, cx + w / 2.0, y - h, 1.4)
    ln(d, cx, y, cx, y - h + 6, 1.1)


def crown(d, cx, cy, w=50, h=26, och_tie=False):
    """冠：上平、下敞、两侧出缨。"""
    pl(d, [(cx - w / 2.0, cy), (cx - w / 2.0 + 4, cy - h), (cx + w / 2.0 - 4, cy - h),
           (cx + w / 2.0, cy)], 1.4)
    ln(d, cx - w / 2.0, cy - h, cx + w / 2.0, cy - h, 1.5)
    ln(d, cx - w / 2.0 + 3, cy - h + 7, cx + w / 2.0 - 3, cy - h + 7, 0.7, LG)
    for sx in (-1, 1):
        ln(d, cx + sx * w / 2.0, cy - 3, cx + sx * (w / 2.0 + 9), cy + 9,
           1.2, OCH if och_tie else INK)


def pin(d, x0, x1, y, och_head=True, w=1.3):
    """簪／笄：细长横线，两端各一小点。"""
    ln(d, x0, y, x1, y, w)
    dot(d, x1, y, 2.6, OCH if och_head else INK)


def hairlock(d, x, y, n=6, h=96, spread=26):
    """一束未绾的长发：数条垂曲线，梢端散开。"""
    for k in range(n):
        sx = x - spread / 2.0 + k * spread / (n - 1.0)
        pl(d, [(sx, y), (sx - 5 + k * 2, y + h * 0.4), (sx - 3 + k * 3, y + h * 0.75),
               (sx - 7 + k * 4, y + h)], 0.9, LG if k % 2 else INK)


def silk(d, cx, y, w=64, h=18):
    """素帛：一段折叠布。"""
    pg(d, [(cx - w / 2.0, y), (cx + w / 2.0, y - 6), (cx + w / 2.0 - 6, y - h),
           (cx - w / 2.0 - 6, y - h - 6)], 1.2)
    for k in range(3):
        ln(d, cx - w / 2.0 + 4 + k * 8, y - 2, cx - w / 2.0 + 4 + k * 8, y - h - 2, 0.6, LG)


def zu(d, x0, x1, ytop, ybot, bone=True, och_leg=False):
    """俎：长方台，两端出足，上置带骨肉。"""
    ln(d, x0, ytop, x1, ytop, 1.6)
    ln(d, x0, ybot, x1, ybot, 1.2)
    for x in (x0 + 6, x1 - 6):
        ln(d, x, ytop, x, ybot, 1.2, OCH if och_leg else INK)
    ln(d, x0, ytop, x0, ybot, 1.1)
    ln(d, x1, ytop, x1, ybot, 1.1)
    if bone:
        cx = (x0 + x1) / 2.0
        arc_(d, cx, ytop - 12, 26, 13, 200, 340, 1.2)
        ln(d, cx - 12, ytop - 6, cx + 12, ytop - 6, 1.0)
        ln(d, cx - 26, ytop - 22, cx - 18, ytop - 12, 0.9)
        ln(d, cx + 26, ytop - 22, cx + 18, ytop - 12, 0.9)


def gui(d, cx, y, w=48, h=30):
    """簋：圆腹、圈足、盖拱。"""
    arc_(d, cx, y - h, w / 2.0, h, 180, 360, 1.4)
    ln(d, cx - w / 2.0, y - h, cx - w / 2.0, y - 8, 1.2)
    ln(d, cx + w / 2.0, y - h, cx + w / 2.0, y - 8, 1.2)
    ln(d, cx - w / 2.0 - 6, y - 8, cx + w / 2.0 + 6, y - 8, 1.4)
    ln(d, cx - w / 2.0 + 4, y, cx + w / 2.0 - 4, y, 1.2)
    arc_(d, cx, y - h - 18, w / 2.0 - 6, 12, 180, 360, 1.2)


def soup(d, cx, y, w=52, h=28, och_spoon=True):
    """羹器：圆口、深腹、一勺斜出。"""
    pg(d, [(cx - w / 2.0, y - h), (cx - w / 2.0 + 6, y), (cx + w / 2.0 - 6, y),
           (cx + w / 2.0, y - h)], 1.4)
    ln(d, cx - w / 2.0, y - h, cx + w / 2.0, y - h, 1.5)
    ln(d, cx + 6, y - h + 4, cx + 26, y - h - 22, 1.3, OCH if och_spoon else INK)
    arc_(d, cx + 6, y - h + 6, 7, 5, 0, 180, 1.1)


# ---------------- 六课 ----------------

def s047(d):
    """外言不入于梱：高门限半开，外侧简牍封泥，内侧筘与线卷。"""
    gate(d, 246, 470, 92, 306)
    qbox(d, 232, 288, 482, 308, 1.7)          # 门限（厚重木）
    ln(d, 232, 298, 482, 298, 0.7, LG)
    ln(d, 330, 296, 398, 296, 1.8, OCH)        # 磨损
    pl(d, [(248, 118), (304, 148), (304, 274), (248, 298)], 1.4)   # 左扇半开内推
    pl(d, [(336, 112), (462, 112), (462, 294), (336, 294)], 1.4)   # 右扇闭合
    ring(d, 372, 196, 6, 1.1)                  # 门环
    slips(d, 170, 300, 3, 26, 42, 6)           # 外侧简牍
    seal(d, 234, 296, 6, True)                 # 封泥
    reed(d, 524, 600, 250, 300, 9, 1.3)        # 织机筘
    yarn(d, 654, 272, 24)                      # 线卷
    gnd(d, 340)


def s048(d):
    """女子许嫁缨：院门空阶，席与二器，门环丝绳，阶下鞋印。"""
    gate(d, 206, 400, 92, 306)
    leaf(d, 214, 112, 300, 168, 1.3)           # 一扇大开门
    ring(d, 296, 152, 7, 1.1)
    for k in range(5):                          # 五色丝绳（墨线代色）
        ln(d, 314 + k * 3, 150 + k * 2, 314 + k * 3, 214 + k * 3, 0.8, INK if k % 2 else LG)
    ln(d, 312, 150, 326, 150, 1.2, OCH)         # 绳端
    ln(d, 313, 218, 327, 222, 1.2, OCH)
    risestairs(d, 430, 306, 74, n=2, h=30)
    grid_mat(d, 486, 212, 570, 242, 3, 1.3)     # 最高一级阶上的空席
    dou(d, 530, 242, 38)                        # 席边食器
    dou(d, 622, 306, 34)                        # 席外三尺之器
    for x, dx in ((420, 1), (612, -1)):         # 两只反向鞋印
        ln(d, x, 312, x + 14 * dx, 306, 1.2)
        ln(d, x, 312, x + 12 * dx, 318, 1.2)
        ln(d, x - 3, 300, x - 3, 322, 0.8, LG)
    gnd(d, 340)


def s054(d):
    """贫者不以货财为礼：一案，左空豆一穗，右杖与并拢布鞋。"""
    table(d, 116, 648, 252, 13, (0.16, 0.84))
    dou(d, 244, 252, 46)
    glume(d, 244, 250, 52, True)                # 豆中一枚谷穗
    ln(d, 244, 226, 244, 250, 1.2)
    ln(d, 552, 344, 614, 178, 1.8)              # 齐眉木杖斜倚
    ln(d, 610, 186, 618, 168, 2.0, OCH)         # 杖头
    shoe(d, 560, 336, 30, 1)
    shoe(d, 560, 322, 28, 1)
    ln(d, 552, 344, 640, 344, 1.1, LG)
    gnd(d, 344)


def s055(d):
    """名子者不以国：五牌，前四赭线划去，第五空白立于案。"""
    table(d, 84, 690, 300, 12, (0.1, 0.9))
    xs = (112, 208, 304, 400, 496)
    for i, x in enumerate(xs):
        top = 186 if i == 4 else 196
        plaque(d, x, x + 76, top, 300, 1.4)
    # 一：国字形痕（外框内一点）
    qbox(d, 130, 220, 170, 268, 1.0)
    dot(d, 150, 244, 2.4)
    # 二：两短横如干支
    ln(d, 226, 236, 262, 236, 1.2)
    ln(d, 226, 256, 262, 256, 1.2)
    # 三：牌心一处阴影
    hatch(d, 322, 226, 362, 268, 5, 0.8, LG)
    # 四：山形
    pl(d, [(418, 266), (434, 234), (448, 248), (462, 222), (476, 266)], 1.2)
    for i, x in enumerate(xs[:4]):               # 赭线斜划
        ln(d, x + 8, 288, x + 68, 202, 1.7, OCH)
    gnd(d, 340)


def s056(d):
    """男女异长：一架两格，上冠与簪，下笄与发帛；架前案上两牌。"""
    qbox(d, 200, 80, 580, 282, 1.7)
    ln(d, 200, 190, 580, 190, 1.6)
    ln(d, 200, 80, 200, 282, 1.7)
    ln(d, 580, 80, 580, 282, 1.7)
    # 上格：冠架与冠、簪
    crownrack(d, 352, 178, 64, 26)
    crown(d, 352, 152, 66, 36, True)
    pin(d, 288, 416, 122, True, 1.2)
    ln(d, 306, 138, 340, 92, 0.9, LG)
    # 下格：笄、发、帛
    pin(d, 232, 372, 250, True, 1.3)
    hairlock(d, 428, 200, 6, 74, 24)
    silk(d, 528, 258, 62, 16)
    # 架前案与两牌
    table(d, 140, 660, 336, 11, (0.14, 0.86))
    plaque(d, 296, 358, 258, 336, 1.3)
    ln(d, 312, 282, 342, 282, 1.1)
    ln(d, 312, 302, 342, 302, 1.1)
    plaque(d, 452, 512, 258, 336, 1.3)
    ln(d, 482, 276, 482, 318, 1.2)
    gnd(d, 352)


def s057(d):
    """凡进食之礼左殽右胾：矮案俯视，中空坐处，四器环之。"""
    qbox(d, 88, 46, 692, 356, 1.8)               # 案面
    ln(d, 88, 46, 692, 56, 0.8, LG)
    ln(d, 88, 356, 692, 346, 1.0)
    dashbox(d, 320, 158, 462, 276, 1.2, 14, LG)  # 中央空处
    # 左：俎带骨肉
    zu(d, 142, 302, 158, 268, True, True)
    # 右：豆与切肉片
    circle_r(d, 542, 212, 56, 1.6)
    circle_r(d, 542, 212, 40, 1.0, LG)
    for k in range(4):
        arc_(d, 542, 212 + k * 4, 26 - k * 3, 7, 190, 350, 0.9)
    # 俎豆之内：左簋饭、右羹器
    gui(d, 196, 142, 46, 26)
    ln(d, 174, 122, 174, 112, 0.9, LG)
    soup(d, 596, 142, 50, 26, True)
    gnd(d, 376)


SCENES = {47: s047, 48: s048, 54: s054, 55: s055, 56: s056, 57: s057}

WASH = {
    47: [(60, 70, 400, 320, 140, 144, 120, 8), (470, 240, 700, 320, 176, 140, 92, 8)],
    48: [(180, 80, 420, 330, 140, 146, 118, 9), (420, 230, 700, 330, 176, 140, 92, 8)],
    54: [(100, 140, 660, 320, 140, 142, 124, 8), (200, 150, 320, 260, 176, 140, 92, 8)],
    55: [(70, 170, 600, 330, 140, 142, 122, 8), (100, 180, 580, 220, 176, 140, 92, 7)],
    56: [(180, 70, 600, 350, 140, 142, 124, 8), (300, 110, 420, 190, 176, 140, 92, 8)],
    57: [(80, 40, 700, 370, 140, 140, 126, 7), (300, 140, 480, 290, 176, 140, 92, 8)],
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
        p = build(n); made.append(Image.open(p))
        print("%d %s %dKB" % (n, os.path.basename(p), os.path.getsize(p) // 1024))
    if sheet and made:
        cw, ch, cols = 444, 234, 3
        rows = (len(made) + cols - 1) // cols
        sh = Image.new("RGB", (cw * cols, ch * rows), (238, 238, 234))
        for i, im in enumerate(made):
            sh.paste(im.resize((cw - 6, ch - 6)), ((i % cols) * cw + 3, (i // cols) * ch + 3))
        sh.save("/tmp/lj1i.png")
        print("/tmp/lj1i.png")


if __name__ == "__main__":
    main()
