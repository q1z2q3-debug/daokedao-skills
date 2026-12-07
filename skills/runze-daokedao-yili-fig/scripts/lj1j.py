# -*- coding: utf-8 -*-
"""lj1j —— 礼记图一第 35 批之末（课 454–458），王制祭祀与田制图谱。

454 四时祭四格连心；455 三层祭祀与五岳四渎；456 犆礿祫祭两栏反向；
457 大牢少牢角渐长；458 公田藉而不税（九格藉田、关门不征、圭田无征、岁三日）。
至此全帙 2642 课图一齐。
用法：python3 scripts/frames/lj1j.py [--sheet]
"""
import os, sys, math
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lj1 as L
from lj1 import (ln, pl, pg, ring, dot, txt, gnd, arrow, small_fig,
                 INK, LG, OCH, PAPER, C)
import lj1d as D
from lj1d import (shadow, box, dashbox, xmark, arrow2, hatch, refine, TONE)
import lj1f as F
from lj1f import (qbox, dashv, dashh, dotcol, dotgrid, grid9, conc, ringticks,
                  arc_, pen_, cloth_min, stairs, xcross, ticks_in)
import lj1g as G
from lj1g import (plateau, risestairs, peak3, smoke, circle_r, radial_tick,
                  slips_roll, lattice, altar, oldman)
from lj1b import sheaf
from lj1e import gate, steps, grid_mat

W, H = L.W, L.H
SS = L.SS


# ---------------- 本批画具 ----------------

def leafveg(d, cx, y, s=1.0):
    """新菜：一茎三叶。"""
    ln(d, cx, y, cx, y - 26 * s, 1.2)
    for sx, dy, ln_ in ((-1, -12, 14), (1, -16, 16), (0, -26, 12)):
        pl(d, [(cx, y + dy * s), (cx + sx * ln_ * s, y + (dy - 12) * s),
               (cx + sx * (ln_ + 6) * s, y + (dy - 4) * s)], 1.0)


def ding(d, cx, y, w=44, h=26):
    """小鼎：方腹敛口、双耳、三足。"""
    pg(d, [(cx - w / 2.0, y - h), (cx + w / 2.0, y - h), (cx + w / 2.0 - 4, y - 8),
           (cx - w / 2.0 + 4, y - 8)], 1.5)                 # 腹
    ln(d, cx - w / 2.0 - 4, y - h, cx + w / 2.0 + 4, y - h, 1.6)
    ln(d, cx - w / 2.0, y - h + 6, cx + w / 2.0, y - h + 6, 0.8, LG)
    for sx in (-1, 1):                                       # 双耳
        ln(d, cx + sx * (w / 2.0 - 6), y - h, cx + sx * (w / 2.0 - 6), y - h - 12, 1.2)
        ln(d, cx + sx * (w / 2.0 - 6), y - h - 12, cx + sx * (w / 2.0 - 12), y - h - 12, 1.0)
    ln(d, cx - w / 2.0 + 4, y - 8, cx + w / 2.0 - 4, y - 8, 1.3)
    for sx in (-0.8, 0, 0.8):                                # 三足
        ln(d, cx + sx * (w / 3.0), y - 8, cx + sx * (w / 3.0 + 4), y, 1.2)


def glume2(d, cx, y, n=3, h=48, och=False):
    """一排谷穗：n 根，各带芒。"""
    for k in range(n):
        x = cx - (n - 1) * 9 + k * 18
        ln(d, x, y, x, y - h, 1.2)
        for j in range(4):
            yy = y - h + 8 + j * 9
            ln(d, x - 4, yy, x, yy - 5, 0.8, LG)
            ln(d, x + 4, yy, x, yy - 5, 0.8, LG)
        ln(d, x, y - h - 3, x, y - h - 15, 1.0, OCH if och else LG)


def graindots(d, cx, y, n=3, r=3):
    """谷粒堆：n 堆小点。"""
    for k in range(n):
        x = cx - (n - 1) * 11 + k * 22
        for j in range(3):
            dot(d, x - 5 + (j % 2) * 10, y - 6 - j * 5, r * 0.9, LG)
        ln(d, x - 9, y, x + 9, y, 0.9)


def stone(d, cx, y, w=22, h=16):
    """石：立石一枚。"""
    pl(d, [(cx - w / 2.0, y), (cx - w / 2.0 + 3, y - h), (cx + w / 2.0 - 4, y - h - 2),
           (cx + w / 2.0, y)], 1.3)


def flood(d, x0, x1, y, n=4, amp=5, w=1.1):
    """曲流水纹：n 条波线。"""
    for k in range(n):
        yy = y + k * 7
        px = x0
        while px < x1 - 12:
            arc_(d, px + 6, yy, 6, amp, 180, 360, w, LG)
            arc_(d, px + 12, yy, 6, amp, 0, 180, w, LG)
            px += 12


def oxhead(d, cx, y, horn=0, w=64, h=40):
    """牛头侧影：horn 0 两小圆粒、1 短可握、2 长出一段。"""
    pg(d, [(cx - 18, y), (cx - 28, y - h), (cx + 14, y - h), (cx + 26, y - 8),
           (cx + 8, y)], 1.6)                                 # 面与下颌
    ln(d, cx - 28, y - h, cx + 14, y - h, 1.3)                # 额
    ln(d, cx + 8, y - 14, cx + 26, y - 8, 0.9, LG)            # 鼻梁
    ln(d, cx + 12, y - 4, cx + 24, y - 6, 1.0)                # 口
    dot(d, cx + 2, y - h + 12, 2.0)                           # 眼
    arc_(d, cx - 22, y - h + 8, 10, 6, 190, 350, 1.0)         # 耳
    hx = cx - 22
    if horn == 0:
        dot(d, hx - 2, y - h - 2, 3.0); dot(d, hx + 10, y - h - 2, 3.0)
    elif horn == 1:
        ln(d, hx - 2, y - h - 1, hx - 8, y - h - 14, 1.7)
        ln(d, hx - 8, y - h - 14, hx - 14, y - h - 12, 1.3)
        ln(d, hx + 10, y - h - 1, hx + 16, y - h - 14, 1.7)
    else:
        pl(d, [(hx - 2, y - h - 1), (hx - 16, y - h - 20), (hx - 30, y - h - 18),
               (hx - 10, y - h + 3)], 1.7)
        ln(d, hx + 10, y - h - 1, hx + 22, y - h - 22, 1.7)
        ln(d, hx + 22, y - h - 22, hx + 30, y - h - 26, 1.3)


def bladeclump(d, cx, y, n=5):
    """一束韭叶：数条斜叶。"""
    for k in range(n):
        sx = -8 + k * 4
        ln(d, cx + sx * 0.4, y, cx + sx * 1.6, y - 26, 1.0)


def egg(d, cx, y, r=8):
    arc_(d, cx, y, r, r * 1.3, 0, 360, 1.1)


def fish(d, cx, y, w=30):
    pl(d, [(cx - w / 2.0, y), (cx, y - 8), (cx + w / 2.0, y), (cx, y + 8)], 1.1)
    ln(d, cx + w / 2.0, y, cx + w / 2.0 + 8, y - 6, 1.0)
    ln(d, cx + w / 2.0, y, cx + w / 2.0 + 8, y + 6, 1.0)
    dot(d, cx - w / 4.0, y, 1.6)


def pig(d, cx, y, w=32, h=16):
    """豚：小身、拱鼻、卷尾、四短腿。"""
    pg(d, [(cx - w / 2.0, y - h), (cx + w / 2.0, y - h), (cx + w / 2.0, y - 4),
           (cx - w / 2.0, y - 4)], 1.2)
    arc_(d, cx - w / 2.0 - 4, y - h + 4, 6, 5, 0, 360, 1.2)     # 头
    ln(d, cx - w / 2.0 - 8, y - h + 6, cx - w / 2.0 - 8, y - h + 1, 0.9)
    ln(d, cx + w / 2.0, y - h + 2, cx + w / 2.0 + 8, y - h - 4, 1.0)  # 尾
    ln(d, cx + w / 2.0 + 8, y - h - 4, cx + w / 2.0 + 6, y - h - 9, 0.8)
    for sx in (-0.7, 0.7):
        ln(d, cx + sx * w / 3.0, y - 4, cx + sx * w / 3.0, y + 4, 1.0)


def goose(d, cx, y, w=34):
    """雁：扁身、长颈、斜喙、一翅。"""
    pl(d, [(cx - w / 2.0, y - 2), (cx - w / 3.0, y - 10), (cx + w / 4.0, y - 10),
           (cx + w / 2.0, y - 6), (cx + w / 3.0, y)], 1.3)
    arc_(d, cx - w / 3.0, y - 10, 8, 6, 200, 340, 1.1)          # 翅
    ln(d, cx + w / 3.0, y - 10, cx + w / 3.0 + 6, y - 20, 1.2)  # 颈
    ln(d, cx + w / 3.0 + 6, y - 20, cx + w / 3.0 + 14, y - 22, 1.1)  # 喙
    dot(d, cx + w / 3.0 + 9, y - 23, 1.6)


def box_(d, x0, y0, x1, y1, w=1.3):
    """小箱。"""
    qbox(d, x0, y0, x1, y1, w)
    ln(d, x0, y0 + 6, x1, y0 + 6, 0.7, LG)
    ln(d, (x0 + x1) / 2.0, y0, (x0 + x1) / 2.0, y0 + 6, 0.8)


def guiform(d, cx, y, w=16, h=34):
    """圭形：上尖下方，中脊一线。"""
    ln(d, cx - w / 2.0, y, cx - w / 2.0, y - h, 1.5)
    ln(d, cx + w / 2.0, y, cx + w / 2.0, y - h, 1.5)
    ln(d, cx - w / 2.0, y - h, cx, y - h - 12, 1.5)
    ln(d, cx + w / 2.0, y - h, cx, y - h - 12, 1.5)
    ln(d, cx - w / 2.0 - 3, y, cx + w / 2.0 + 3, y, 1.4)
    ln(d, cx, y - h - 4, cx, y, 0.8, LG)


def tinyfig(d, cx, y, s=1.0):
    """小竖人形：不具面目。"""
    dot(d, cx, y - 26 * s, 3.2 * s)
    ln(d, cx, y - 22 * s, cx, y - 8 * s, 1.2)
    ln(d, cx, y - 18 * s, cx - 6 * s, y - 10 * s, 0.9)
    ln(d, cx, y - 18 * s, cx + 6 * s, y - 10 * s, 0.9)
    ln(d, cx - 5 * s, y, cx + 5 * s, y, 0.8)


def field9(d, x0, y0, x1, y1, mint=True, w=1.4):
    """九格藉田：两竖两横，中央格淡赭与三苗。"""
    qbox(d, x0, y0, x1, y1, w)
    cx0, cx1 = x0 + (x1 - x0) / 3.0, x0 + (x1 - x0) * 2 / 3.0
    cy0, cy1 = y0 + (y1 - y0) / 3.0, y0 + (y1 - y0) * 2 / 3.0
    ln(d, cx0, y0, cx0, y1, 1.0)
    ln(d, cx1, y0, cx1, y1, 1.0)
    ln(d, x0, cy0, x1, cy0, 1.0)
    ln(d, x0, cy1, x1, cy1, 1.0)
    if mint:
        d.rectangle([C(cx0, cy0), C(cx1, cy1)], fill=(176, 140, 92, 26))
        for k in range(3):
            leafveg(d, cx0 + 14 + k * 18, cy1 - 8, 0.7)


# ---------------- 五课 ----------------

def s454(d):
    """春礿夏禘秋尝冬烝：四格四角连心，外虚框右侧留缺。"""
    # 外虚框（右侧留缺口）
    dashh(d, 40, 120, 560, 16, 1.1, LG)
    dashv(d, 120, 40, 340, 16, 1.1, LG)
    dashh(d, 340, 120, 640, 16, 1.1, LG)
    dashv(d, 640, 40, 168, 16, 1.1, LG)
    dashv(d, 640, 230, 340, 16, 1.1, LG)
    # 四格
    for (x0, y0) in ((152, 72), (466, 72), (152, 236), (466, 236)):
        qbox(d, x0, y0, x0 + 142, y0 + 76, 1.4)
    # 各格连心
    ln(d, 293, 110, 344, 168, 0.9, LG)
    ln(d, 466, 110, 416, 168, 0.9, LG)
    ln(d, 293, 274, 344, 212, 0.9, LG)
    ln(d, 466, 274, 416, 212, 0.9, LG)
    # 左上：新菜三叶
    leafveg(d, 222, 140, 1.3)
    # 左下：麦穗
    glume2(d, 222, 300, 3, 46, True)
    # 右上：小鼎
    ding(d, 536, 140, 42, 24)
    # 右下：三小堆谷粒
    graindots(d, 536, 300, 3, 3)
    # 中心圆赭
    circle_r(d, 380, 190, 44, 1.8, OCH)
    qbox(d, 375, 185, 385, 195, 1.1)
    gnd(d, 344)


def s455(d):
    """天子祭天地诸侯祭社稷：三层递降，右五岳四渎。"""
    # 层一：天圆地方
    circle_r(d, 168, 88, 34, 1.6)
    qbox(d, 214, 52, 296, 118, 1.5)
    ln(d, 148, 124, 190, 124, 1.3)
    # 层二：社坛、稷坛
    qbox(d, 104, 210, 180, 232, 1.4)
    stone(d, 142, 210, 22, 16)
    qbox(d, 214, 210, 290, 232, 1.4)
    glume2(d, 252, 214, 3, 44, False)
    # 层三：五祀五小点
    for k in range(5):
        dot(d, 104 + k * 22, 284, 3.4)
    # 层间竖线（赭）两端小横
    for y0, y1 in ((132, 202), (240, 276)):
        ln(d, 62, y0, 62, y1, 1.6, OCH)
        ln(d, 56, y0, 68, y0, 1.2, OCH)
        ln(d, 56, y1, 68, y1, 1.2, OCH)
    # 右：五岳
    for k in range(5):
        x0 = 410 + k * 40
        pl(d, [(x0, 196), (x0 + 20, 196 - 44 - (12 if k == 2 else 0)),
               (x0 + 40, 196)], 1.2)
    ln(d, 404, 190, 616, 190, 1.3)
    xcross(d, 596, 176, 4, 1.0, OCH)
    dot(d, 584, 172, 2.4); dot(d, 592, 166, 2.4); dot(d, 600, 172, 2.4)
    # 四渎
    flood(d, 410, 606, 236, 4, 5, 1.0)
    ln(d, 404, 222, 616, 222, 1.2)
    dot(d, 576, 208, 2.4); dot(d, 586, 208, 2.4)
    gnd(d, 340)


def s456(d):
    """天子犆礿祫禘祫尝祫烝：两栏反向箭头。"""
    # 上栏：四小框
    xs = (140, 244, 348, 452)
    for i, x in enumerate(xs):
        qbox(d, x, 102, x + 70, 152, 1.3)
        ln(d, x + 14, 127, x + 56, 127, 1.1)
    for x in xs[1:]:
        qbox(d, x - 6, 50, x + 76, 92, 1.3)      # 稍大方框（二三四）
    ln(d, 140, 40, 500, 40, 1.1, LG)
    ln(d, 500, 40, 490, 35, 0.9); ln(d, 500, 40, 490, 45, 0.9)
    dashv(d, 200, 92, 102, 5, 0.6, LG)
    dashv(d, 304, 92, 102, 5, 0.6, LG)
    dashv(d, 408, 92, 102, 5, 0.6, LG)
    # 两栏间长横线，中段断开
    ln(d, 120, 186, 372, 186, 1.4)
    ln(d, 402, 186, 620, 186, 1.4)
    ln(d, 366, 178, 366, 194, 1.2, OCH)
    ln(d, 408, 178, 408, 194, 1.2, OCH)
    # 下栏
    for i, x in enumerate(xs):
        qbox(d, x, 252, x + 70, 302, 1.3)
        ln(d, x + 14, 277, x + 56, 277, 1.1)
    for x in xs[:3]:                              # 前三框上端短箭向下
        ln(d, x + 35, 238, x + 35, 250, 1.0)
        ln(d, x + 31, 244, x + 35, 250, 0.8)
        ln(d, x + 39, 244, x + 35, 250, 0.8)
    qbox(d, 446, 202, 528, 244, 1.3)              # 末框上方稍大方框
    ln(d, 620, 330, 140, 330, 1.1, LG)
    ln(d, 140, 330, 150, 325, 0.9); ln(d, 140, 330, 150, 335, 0.9)
    gnd(d, 344)


def s457(d):
    """天子社稷大牢诸侯少牢：三角渐长，四时荐物不逾。"""
    for cx, hn in ((150, 0), (380, 1), (610, 2)):
        oxhead(d, cx, 156, hn)
        ln(d, cx - 40, 166, cx + 40, 166, 1.1, LG)
    ln(d, 596, 156 - 44, 604, 156 - 48, 1.6, OCH)   # 最右牛角根
    # 四框时荐
    xs = (116, 258, 400, 542)
    for x in xs:
        qbox(d, x, 232, x + 96, 336, 1.4)
    bladeclump(d, 148, 320, 5); egg(d, 196, 306, 8)          # 韭＋卵
    sheaf(d, 292, 320, 1.2); fish(d, 338, 300, 28)           # 麦＋鱼
    ln(d, 434, 316, 434, 288, 1.1); pig(d, 466, 316, 26, 14) # 黍＋豚
    for k in range(3):
        ln(d, 428 + k * 6, 316, 424 + k * 8, 306, 0.9)
    sheaf(d, 434, 292, 1.0); goose(d, 480, 300, 30)
    ln(d, 566, 320, 566, 292, 1.1); goose(d, 616, 316, 30)   # 稻＋雁
    for k in range(3):
        ln(d, 560 + k * 6, 320, 556 + k * 8, 312, 0.9)
    # 不逾：双线夹
    ln(d, 106, 220, 650, 220, 1.3)
    ln(d, 96, 196, 660, 196, 1.4)
    for x in (300, 470):
        ln(d, x, 196, x, 220, 1.1)
    gnd(d, 344)


def s458(d):
    """古者公田藉而不税：九格藉田、关门不征、圭田无征、岁三日。"""
    # 左：九格藉田＋虚外框
    field9(d, 66, 86, 254, 246, True, 1.5)
    dashbox(d, 52, 72, 268, 258, 1.0, 14, LG)
    # 中：关门与呵察
    gate(d, 330, 424, 130, 300, True)
    ln(d, 330, 130, 424, 130, 1.8)
    tinyfig(d, 456, 300, 1.1)                     # 门侧呵察者
    box_(d, 352, 260, 402, 296, 1.2)              # 门内行人之物
    circle_r(d, 377, 264, 9, 1.0)
    ln(d, 370, 271, 384, 257, 1.3)                # 圈加斜线（不征）
    # 右：圭田无征
    qbox(d, 520, 208, 660, 300, 1.4)
    leafveg(d, 566, 288, 1.2)
    guiform(d, 622, 288, 18, 36)
    # 下：三小竖人各缀三点
    for k, x in enumerate((300, 380, 460)):
        tinyfig(d, x, 344, 1.2)
        for j in range(3):
            dot(d, x - 8 + j * 8, 358, 2.4)
    gnd(d, 352)


SCENES = {454: s454, 455: s455, 456: s456, 457: s457, 458: s458}

WASH = {
    454: [(120, 50, 640, 336, 140, 144, 122, 8), (330, 140, 430, 240, 176, 140, 92, 9)],
    455: [(90, 50, 300, 240, 140, 148, 116, 9), (400, 160, 620, 260, 168, 140, 96, 8)],
    456: [(120, 40, 620, 340, 140, 142, 124, 8), (350, 170, 500, 210, 176, 140, 92, 8)],
    457: [(100, 110, 660, 340, 140, 142, 122, 8), (580, 90, 660, 180, 176, 140, 92, 8)],
    458: [(60, 70, 280, 270, 140, 146, 118, 9), (320, 80, 470, 310, 176, 140, 92, 8)],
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
        sh.save("/tmp/lj1j.png")
        print("/tmp/lj1j.png")


if __name__ == "__main__":
    main()
