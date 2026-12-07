# -*- coding: utf-8 -*-
"""lj1g —— 礼记图一第 33 批（课 430–441），承 lj1d 精描层（SS3＋refine）。

本批图谱与人物并置：430 三组对照、432 禄位两途、434 命数阶梯、435 命数格、
436 四阶先后、438 朝聘期数、439 巡守周期为图谱；431 监临、437 朝市两景、
440 岱宗巡守、441 简册与市集为人物场景。

新画具：plateau（高台）、risestairs（左低右高四级）、peak3（三重尖峰）、smoke（烟簇）、
circle_r（圆）、radial_tick（径向短竖）、slips_roll（展开竹简）、lattice（方格地面）、
oldman（拄杖老人）、crutchless 俯身者借 bendfig。
用法：python3 scripts/frames/lj1g.py [--sheet]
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
                  ringdots, arc_, pen_, cloth_min, stairs, elbow, xcross, ticks_in)
from lj1e import gate, steps, tent, grid_mat, jied, sun, upface

W, H = L.W, L.H
SS = L.SS


# ---------------- 本批画具 ----------------

def plateau(d, x0, x1, ytop, ybase, inset=14, w=1.4):
    """高台：台面一线、两侧收分、台底一线。"""
    pg(d, [(x0, ytop), (x1, ytop), (x1 - inset, ybase), (x0 + inset, ybase)], w)
    ln(d, x0, ytop + 3, x1, ytop + 3, 0.7, LG)


def risestairs(d, x0, ybase, w, n=4, h=64):
    """左低右高 n 级台阶，返每级台面中心与台面 y。"""
    pts = []
    px, py = x0, ybase
    for k in range(n):
        top = ybase - h * (k + 1)
        ln(d, px, py, px, top, 1.5)
        ln(d, px, top, px + w, top, 1.5)
        pts.append((px + w / 2.0, top))
        px += w
        py = top
    ln(d, px, py, px, ybase, 1.5)
    ln(d, x0, ybase, px, ybase, 0.9, LG)
    return pts


def peak3(d, x0, x1, ybase, w=1.4, col=INK, scale=1.0):
    """三重尖峰山：三峰两谷，峰高不等。"""
    span = x1 - x0
    pts = [(x0, ybase)]
    for i, (cx, top) in enumerate(((0.20, 96), (0.50, 152), (0.80, 118))):
        ax = x0 + span * cx
        valley = ybase - 34 * scale
        top = top * scale
        pts.append((ax - span * 0.14, valley))
        pts.append((ax, ybase - top))
        pts.append((ax + span * 0.14, valley))
    pts.append((x1, ybase))
    pl(d, pts, w, col)



def smoke(d, cx, y, n=7, h=30, col=OCH):
    """烟簇：数条上升短线，长短参差。"""
    for i in range(n):
        x = cx + (i - (n - 1) / 2.0) * 7.0
        ln(d, x, y, x + (1.5 if i % 2 else -1.0), y - h - (i % 3) * 7, 1.0, col)


def circle_r(d, cx, cy, r, w=1.4, col=INK):
    d.ellipse([C(cx - r, cy - r), C(cx + r, cy + r)], outline=col, width=max(1, int(w * SS)))


def radial_tick(d, cx, cy, r, ang, ln_=9, w=1.3, col=INK):
    a = math.radians(ang)
    x0, y0 = cx + math.cos(a) * (r - ln_ * 0.5), cy + math.sin(a) * (r - ln_ * 0.5)
    x1, y1 = cx + math.cos(a) * (r + ln_ * 0.5), cy + math.sin(a) * (r + ln_ * 0.5)
    ln(d, x0, y0, x1, y1, w, col)


def slips_roll(d, cx, ytop, n=8, h=96, w=74, wd=1.1):
    """展开竹简：外框、n-1 道分隔竖、上下横木出头。"""
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    qbox(d, x0, ytop, x1, ytop + h, 1.3)
    for i in range(1, n):
        x = x0 + w * i / float(n)
        ln(d, x, ytop + 2, x, ytop + h - 2, 0.7, LG)
    ln(d, x0 - 8, ytop - 4, x1 + 8, ytop - 4, 1.4)
    ln(d, x0 - 8, ytop + h + 4, x1 + 8, ytop + h + 4, 1.4)


def lattice(d, x0, y0, x1, y1, step=34, w=0.7, col=LG):
    x = x0
    while x <= x1:
        ln(d, x, y0, x, y1, w, col)
        x += step
    y = y0
    while y <= y1:
        ln(d, x0, y, x1, y, w, col)
        y += step


def oldman(d, x, y, s=1.0, dirx=1):
    """拄杖老人：侧身、背微俯、右手持杖。"""
    fig_side(d, x, y, s, stride=6, lean=3, dirx=dirx)
    ln(d, x + 23 * s * dirx, y, x + 26 * s * dirx, y - 54 * s, 1.4, LG)
    ln(d, x + 23 * s * dirx, y, x + 25 * s * dirx, y, 0.8, LG)


def altar(d, x0, x1, ybase, n=3, h=15, dx=13, w=1.3):
    """三级坛台：自下而上收，每级左右带竖边。"""
    for k in range(n):
        yy = ybase - k * h
        ln(d, x0 + k * dx, yy, x1 - k * dx, yy, w)
        if k:
            ln(d, x0 + k * dx, yy, x0 + k * dx, yy + h, w * 0.9)
            ln(d, x1 - k * dx, yy, x1 - k * dx, yy + h, w * 0.9)


def crowd_up(d, x, y, n=3, s=0.62, gap=34):
    """一排仰视的人（小形）。"""
    for i in range(n):
        upface(d, x + i * gap, y, s)


# ---------------- 十二课 ----------------

def s430(d):
    """大国三卿：三横排，每排三卿框＋命线，下缀五小框与点列。"""
    for r, y in enumerate((62, 172, 282)):
        xs = (70, 152, 234)
        for x in xs:
            qbox(d, x, y, x + 66, y + 30, 1.4)
        # 命线：第三框右 → 小方框（赭，每排一处）
        ln(d, 300, y + 15, 356, y + 15, 1.6, OCH)
        qbox(d, 356, y + 3, 396, y + 27, 1.2)
        # 上方横线与连接
        if r == 0:
            ln(d, 70, y - 14, 300, y - 14, 1.2)
            for x in xs:
                ln(d, x + 33, y - 14, x + 33, y, 0.9, LG)
        elif r == 1:
            ln(d, 70, y - 14, 218, y - 14, 1.2)
            for x in xs[:2]:
                ln(d, x + 33, y - 14, x + 33, y, 0.9, LG)
            ln(d, 234, y - 14, 300, y - 14, 1.2)   # 第三框自连一条短线
            ln(d, 267, y - 14, 267, y, 0.9, LG)
        else:
            for x in xs[:2]:                        # 只彼此相连
                ln(d, x + 66, y + 15, x + 82, y + 15, 1.1, LG)
        # 每排下五个小框
        for i in range(5):
            x0 = 70 + i * 46
            qbox(d, x0, y + 42, x0 + 32, y + 58, 0.9)
        dotcol(d, 430, y + 42, 5, gap=6.0, r=1.7)


def s431(d):
    """天子使其大夫为三监：方伯大框内一坐者，上三小框垂线，左右遥指。"""
    qbox(d, 250, 132, 510, 300, 1.7)
    from lj1c import sit_front
    sit_front(d, 380, 288, 0.95, hands=True)
    for x in (270, 370, 470):
        qbox(d, x, 62, x + 60, 98, 1.3)
        ln(d, x + 30, 98, x + 30, 132, 1.1)
        ln(d, x + 30, 120, x + 30, 132, 1.5, OCH)     # 竖线下端赭
    # 左右更小方框，短横线遥指
    qbox(d, 168, 196, 228, 236, 1.2)
    ln(d, 228, 216, 250, 216, 1.3)
    qbox(d, 532, 196, 592, 236, 1.2)
    ln(d, 510, 216, 532, 216, 1.3)
    gnd(d, 336)


def s432(d):
    """天子之县内诸侯禄也：左禄可续（五框相接），右位不可续（一框上留空），中缝缺口。"""
    qbox(d, 96, 88, 300, 300, 1.6)
    for i in range(5):
        qbox(d, 118, 106 + i * 38, 278, 106 + i * 38 + 38, 1.1)
    qbox(d, 440, 88, 634, 300, 1.6)
    qbox(d, 500, 106, 574, 144, 1.1)
    # 中缝：两段，缺口处赭
    ln(d, 370, 88, 370, 176, 1.7)
    xcross(d, 370, 184, 6, 1.7, OCH)
    ln(d, 370, 192, 370, 300, 1.7)
    gnd(d, 336)


def s433(d):
    """外诸侯嗣也：两台承嗣斜线，右台留空一人仰面虚线上指。"""
    # 左台（上）与中台（右下，台身同高）
    plateau(d, 100, 240, 150, 300, inset=0)
    ln(d, 94, 150, 246, 150, 1.3)
    qbox(d, 144, 116, 196, 150, 1.3)
    plateau(d, 292, 432, 170, 320, inset=0)
    ln(d, 286, 170, 438, 170, 1.3)
    qbox(d, 336, 136, 388, 170, 1.3)
    ln(d, 196, 133, 336, 153, 1.6, OCH)        # 承接斜线（赭）
    # 右台：台上留空，人立台下仰面，虚线上指
    plateau(d, 504, 636, 150, 268, inset=0)
    ln(d, 498, 150, 642, 150, 1.3)
    for k in range(9):
        yy = 262 - k * 14
        ln(d, 570, yy, 570, max(156, yy - 8), 0.8, LG)
    upface(d, 570, 316, 0.85)
    gnd(d, 336)


def s434(d):
    """制三公一命卷：四级渐高，每级一框，第四级上虚线框。"""
    pts = risestairs(d, 56, 296, 140, n=4, h=64)
    for cx, cy in pts:
        qbox(d, cx - 21, cy - 26, cx + 21, cy, 1.3)
    # 第四级之虚框
    d4 = pts[-1]
    dashbox(d, d4[0] - 21, d4[1] - 74, d4[0] + 21, d4[1] - 48, w=1.5, step=10, col=OCH)
    # 基线右端封顶
    ln(d, 624, 296, 624, 262, 1.5)


def s435(d):
    """大国之卿不过三命：十字轴，三段竖条递减，横轴一条粗线。"""
    ln(d, 60, 232, 620, 232, 1.2)
    ln(d, 380, 60, 380, 344, 1.2)
    segs = [(168, 2, 78), (340, 3, 62), (500, 2, 46)]
    for cx, n, h in segs:
        for i in range(n):
            x = cx + (i - (n - 1) / 2.0) * 20
            ln(d, x, 232, x, 232 - h, 1.5)
        qbox(d, cx - 12, 232 - h - 26, cx + 12, 232 - h - 12, 1.0)
    for x in (240, 415):                     # 横轴三段之分界
        ln(d, x, 214, x, 250, 0.8, LG)
    ln(d, 140, 232, 526, 232, 2.2, OCH)     # 大夫皆同之粗线
    dot(d, 380, 232, 3.4)
    gnd(d, 346)


def s436(d):
    """凡官民材：四台等高，框内题识递进，横线右向箭头。"""
    centers = (118, 278, 438, 598)
    for i, cx in enumerate(centers):
        qbox(d, cx - 50, 232, cx + 50, 296, 1.2)
        qbox(d, cx - 23, 194, cx + 23, 232, 1.4)
        if i == 0:
            dot(d, cx, 213, 3.0)
        elif i == 1:
            ln(d, cx - 12, 209, cx + 12, 209, 1.0)
            ln(d, cx - 12, 218, cx + 12, 218, 1.0)
        elif i == 2:
            for k in range(3):
                ln(d, cx - 12, 205 + k * 8, cx + 12, 205 + k * 8, 1.0)
        else:
            qbox(d, cx - 12, 200, cx + 12, 224, 1.6, OCH)
            ln(d, cx, 200, cx, 224, 0.8, OCH)
    for i in range(3):
        x0 = centers[i] + 50
        ln(d, x0, 264, centers[i + 1] - 50, 264, 1.2)
        ln(d, x0 + 8, 250, x0 + 34, 250, 1.0)
        ln(d, x0 + 34, 250, x0 + 28, 245, 0.9)
        ln(d, x0 + 34, 250, x0 + 28, 255, 0.9)
    gnd(d, 320)


def s437(d):
    """爵人於朝与士共之：左朝台众仰，右市众背，中以竖线相隔。"""
    ln(d, 380, 62, 380, 340, 0.9, LG)
    # 左：高台
    plateau(d, 140, 250, 176, 300, inset=0, w=1.5)
    ln(d, 132, 176, 258, 176, 1.4)
    for k in range(2):
        ln(d, 152 - k * 8, 300, 152 - k * 8, 300 - k * 10 - 10, 1.0, LG)
    fig_front(d, 195, 176, 0.85)
    ln(d, 140, 178, 250, 178, 1.3, OCH)        # 台沿赭
    for x in (62, 92, 122):
        upface(d, x, 300, 0.62)
    for x in (268, 298, 328):
        upface(d, x, 300, 0.62)
    # 右：方格地面市
    lattice(d, 406, 226, 640, 300, step=39, w=0.7)
    qbox(d, 406, 226, 640, 300, 1.2)
    fig_front(d, 520, 298, 0.85)
    fig_back(d, 442, 298, 0.8)
    fig_back(d, 598, 298, 0.8)
    fig_front(d, 520, 268, 0.55)
    gnd(d, 340)


def s438(d):
    """诸侯之于天子比年一小聘：年月横线带刻度，三组标记。"""
    ln(d, 60, 140, 640, 140, 1.5)
    x = 100
    while x <= 620:
        ln(d, x, 140, x, 147, 0.9, LG)
        x += 40
    # 小聘：六个小圆点
    for k, x in enumerate((104, 160, 216, 272, 328, 384)):
        dot(d, x, 206, 3.0)
        ln(d, x, 200, x, 140, 0.9, LG)
    # 大聘：两个中方框（每三年）
    for x in (452, 512):
        qbox(d, x - 20, 186, x + 20, 216, 1.2)
        ln(d, x, 186, x, 140, 0.9, LG)
    # 亲朝：最右大方框，内一人
    qbox(d, 566, 168, 630, 232, 1.6, OCH)
    fig_front(d, 598, 230, 0.55)
    ln(d, 598, 168, 598, 140, 1.0)
    gnd(d, 336)


def s439(d):
    """天子五年一巡守：正圆五等分，左短右长两线示烦疏。"""
    circle_r(d, 380, 200, 110, 1.6)
    for k in range(5):
        radial_tick(d, 380, 200, 110, -90 + 72 * k, 15, 2.0, OCH)
    qbox(d, 370, 190, 390, 210, 1.2)
    # 左：短横＋更短细线
    ln(d, 118, 200, 206, 200, 1.2)
    ln(d, 140, 214, 190, 214, 0.8, LG)
    # 右：长横＋更短细线
    ln(d, 504, 200, 700, 200, 1.2)
    ln(d, 528, 214, 700, 214, 0.8, LG)
    gnd(d, 342)


def s440(d):
    """岁二月东巡守至于岱宗：三重山、山顶烟、三级坛台与三列人、右侧拄杖与俯身。"""
    peak3(d, 56, 470, 250, 1.4)
    smoke(d, 262, 96, 7, 34, OCH)
    altar(d, 148, 338, 356, n=3, h=16, dx=14)
    fig_front(d, 243, 324, 0.8)
    # 台下三列（后大前小，按高低）
    for x in (82, 110, 138):
        small_fig(d, x, 322, 0.72)
    for x in (74, 104, 134):
        small_fig(d, x, 338, 0.60)
    for x in (80, 108, 136):
        small_fig(d, x, 354, 0.50)
    for x in (350, 378, 406):
        small_fig(d, x, 322, 0.72)
    for x in (360, 390, 420):
        small_fig(d, x, 338, 0.60)
    for x in (368, 396, 424):
        small_fig(d, x, 354, 0.50)
    oldman(d, 540, 340, 0.92, dirx=1)
    bendfig(d, 604, 340, 0.85, dirx=-1)
    gnd(d, 356)


def s441(d):
    """命大师陈诗：左竹简与人诵，右市集框与俯身挑选，两组引线归一。"""
    slips_roll(d, 200, 140, n=5, h=100, w=92)
    fig_front(d, 200, 330, 0.95)
    ln(d, 214, 286, 232, 268, 1.5, INK)        # 抬手作诵
    ln(d, 268, 302, 368, 354, 1.0, LG)
    # 右：市集
    qbox(d, 462, 238, 580, 300, 1.7, OCH)      # 大而空
    qbox(d, 596, 282, 634, 316, 1.2)            # 小而满（并排，不嵌于大框）
    for i in range(3):
        dot(d, 604 + i * 10, 299, 2.2)
    qbox(d, 384, 268, 442, 306, 1.1)
    bendfig(d, 428, 334, 0.85, dirx=-1)
    ln(d, 600, 300, 394, 354, 1.0, LG)
    gnd(d, 356)


SCENES = {430: s430, 431: s431, 432: s432, 433: s433, 434: s434, 435: s435,
          436: s436, 437: s437, 438: s438, 439: s439, 440: s440, 441: s441}

WASH = {
    430: [(50, 66, 320, 350, 140, 142, 124, 8), (198, 70, 292, 130, 176, 140, 92, 8)],
    431: [(236, 118, 524, 314, 140, 146, 118, 9), (262, 50, 542, 108, 176, 140, 92, 8)],
    432: [(88, 80, 308, 308, 150, 140, 116, 10), (432, 80, 642, 308, 176, 138, 88, 9)],
    433: [(88, 108, 652, 320, 140, 144, 122, 9), (280, 160, 444, 320, 176, 140, 92, 8)],
    434: [(48, 78, 630, 308, 140, 142, 124, 9), (486, 30, 580, 100, 176, 140, 92, 8)],
    435: [(110, 70, 560, 300, 140, 144, 120, 9), (300, 150, 560, 250, 176, 140, 92, 8)],
    436: [(58, 180, 660, 328, 140, 144, 120, 8), (552, 186, 648, 240, 176, 140, 92, 9)],
    437: [(52, 160, 340, 330, 140, 146, 118, 9), (398, 218, 648, 308, 176, 140, 92, 8)],
    438: [(52, 130, 648, 240, 140, 142, 124, 9), (556, 158, 640, 240, 176, 140, 92, 9)],
    439: [(252, 78, 508, 322, 140, 146, 118, 8), (108, 190, 212, 224, 176, 140, 92, 8)],
    440: [(48, 80, 430, 260, 130, 148, 120, 10), (160, 250, 340, 340, 176, 140, 92, 9)],
    441: [(140, 150, 290, 350, 140, 144, 120, 9), (368, 250, 600, 330, 176, 138, 88, 9)],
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
        sh.save("/tmp/lj1g.png")
        print("/tmp/lj1g.png")


if __name__ == "__main__":
    main()
