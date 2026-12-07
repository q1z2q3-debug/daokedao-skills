# -*- coding: utf-8 -*-
"""lj1 —— 礼记图一「纸本分层作画」（Python3 + Pillow，不用 SVG、不用生图模型）。

画具几何与已上线 22 批白描同源（fig_front / fig_side / fig_back / bendfig /
small_fig / bowl / case_ / cart），故人与物笔法与全书一致；纸底、纸纹、淡彩、
压旧、朱印同 paint1，故纸味与第 26 批一致。

稿面 760×400，2 倍超采样作画，缩到 1328 宽出 JPG。
用法：python3 scripts/frames/lj1.py 358 359 ... [--sheet]
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "fig1")

W, H = 760, 400
SS = 2
PXW, PXH = W * SS, H * SS
PAPER = (245, 238, 222)
INK = (52, 48, 44, 255)
LG = (118, 112, 102, 170)
OCH = (164, 92, 48, 235)
KW = 1.35
FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"


def C(x, y):
    return (x * SS, y * SS)


def ring(d, cx, cy, r, w=1.1, col=INK):
    d.ellipse([C(cx - r, cy - r), C(cx + r, cy + r)], outline=col, width=max(1, int(w * SS * KW)))


def dot(d, cx, cy, r, col=INK):
    d.ellipse([C(cx - r, cy - r), C(cx + r, cy + r)], fill=col)


def ln(d, x1, y1, x2, y2, w=1.2, col=INK):
    d.line([C(x1, y1), C(x2, y2)], fill=col, width=max(1, int(w * SS * KW)))


def pl(d, pts, w=1.2, col=INK):
    d.line([C(*p) for p in pts], fill=col, width=max(1, int(w * SS * KW)), joint="curve")


def pg(d, pts, w=1.2, col=INK, fill=None):
    d.polygon([C(*p) for p in pts], outline=col, width=max(1, int(w * SS * KW)),
              fill=fill if fill is not None else None)


def txt(d, x, y, s, size=17, col=INK):
    try:
        f = ImageFont.truetype(FONT, int(size * SS))
    except Exception:
        f = ImageFont.load_default()
    d.text(C(x, y), s, font=f, fill=col, anchor="mm")


def paper(seed, washes):
    img = Image.new("RGB", (PXW, PXH), PAPER)
    random.seed(seed)
    px = img.load()
    for _ in range(int(PXW * PXH * 0.0012)):
        x, y = random.randrange(PXW), random.randrange(PXH)
        v = random.choice([-4, -3, 3, 5])
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v)))
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(lay)
    for (x0, y0, x1, y1, r, g, b, a) in washes:
        wd.ellipse([C(x0, y0), C(x1, y1)], fill=(r, g, b, a))
    lay = lay.filter(ImageFilter.GaussianBlur(36 * SS))
    return Image.alpha_composite(img.convert("RGBA"), lay)


def finish(img):
    w, h = img.size
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).rectangle([10 * SS, 10 * SS, w - 10 * SS, h - 10 * SS], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(40 * SS)).point(lambda v: 255 - int((255 - v) * 0.10))
    img = Image.composite(img, Image.new("RGBA", (w, h), (226, 216, 196, 255)), vig)
    d = ImageDraw.Draw(img, "RGBA")
    s = 64 * SS
    x0, y0 = w - 106 * SS, h - 118 * SS
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], radius=5 * SS, fill=(170, 76, 54, 200))
    a = 12 * SS
    d.rectangle([x0 + a, y0 + a, x0 + s - a, y0 + s - a], outline=(247, 242, 229, 210), width=3 * SS)
    d.line([x0 + s / 2, y0 + a, x0 + s / 2, y0 + s - a], fill=(247, 242, 229, 200), width=3 * SS)
    d.line([x0 + a, y0 + s / 2, x0 + s - a, y0 + s / 2], fill=(247, 242, 229, 200), width=3 * SS)
    return img


def fig_front(d, x, y, s=1.0, collar=True):
    ring(d, x, y - 58 * s, 8.0 * s, 1.2)
    ln(d, x, y - 50 * s, x, y - 44 * s, 1.0)
    ln(d, x - 19 * s, y - 43 * s, x + 19 * s, y - 43 * s, 1.8)
    pg(d, [(x - 19 * s, y - 43 * s), (x + 19 * s, y - 43 * s), (x + 22 * s, y), (x - 22 * s, y)], 1.3, fill=PAPER)
    ln(d, x - 9 * s, y, x - 9 * s, y + 3.5 * s, 1.2)
    ln(d, x + 9 * s, y, x + 9 * s, y + 3.5 * s, 1.2)
    if collar:
        ln(d, x - 6 * s, y - 42 * s, x, y - 30 * s, 1.2)
        ln(d, x + 6 * s, y - 42 * s, x, y - 30 * s, 1.2)


def fig_side(d, x, y, s=1.0, stride=14, lean=0, dirx=1, arm=None):
    """侧影：头、颈、背、两足、一臂；外加衣袍轮廓与一袖，使成「人」而非骨。"""
    ring(d, x + 5 * s * dirx, y - 60 * s, 6.6 * s, 1.2)
    hip = (x + lean * s, y - 26 * s)
    ln(d, x + 3 * s * dirx, y - 53 * s, x + 1.5 * s * dirx, y - 42 * s, 2.2)
    ln(d, x + 1.5 * s * dirx, y - 42 * s, hip[0], hip[1], 2.2)
    ln(d, hip[0], hip[1], x - stride / 2 * s * dirx, y, 1.5)
    ln(d, hip[0], hip[1], x + stride / 2 * s * dirx, y, 1.5)
    ln(d, x - stride / 2 * s * dirx, y, x - stride / 2 * s * dirx + 5 * s * dirx, y, 1.2)
    ln(d, x + stride / 2 * s * dirx, y, x + stride / 2 * s * dirx + 5 * s * dirx, y, 1.2)
    pg(d, [(x - 9 * s * dirx, y - 42 * s), (x + 10 * s * dirx, y - 42 * s),
            (x + 15 * s * dirx, y - 6 * s), (x - 13 * s * dirx, y - 6 * s)], 1.3, fill=PAPER)   # 衣
    pg(d, [(x + 8 * s * dirx, y - 42 * s),  (x + 17 * s * dirx, y - 38 * s),
           (x + 15 * s * dirx, y - 22 * s), (x + 6 * s * dirx, y - 24 * s)], 1.1, fill=PAPER)  # 袖
    ax, ay = (x + 8 * s * dirx, y - 22 * s) if arm is None else arm
    ln(d, x + 3 * s * dirx, y - 40 * s, ax, ay, 1.2)


def fig_back(d, x, y, s=1.0):
    ring(d, x, y - 62 * s, 7.4 * s, 1.2)
    dot(d, x + 4 * s, y - 70 * s, 3.0 * s)
    pg(d, [(x - 17 * s, y - 50 * s), (x + 17 * s, y - 50 * s), (x + 21 * s, y - 20 * s), (x - 21 * s, y - 20 * s)], 1.3, fill=PAPER)
    ln(d, x - 21 * s, y - 20 * s, x - 27 * s, y - 2 * s, 1.3)
    ln(d, x + 21 * s, y - 20 * s, x + 27 * s, y - 2 * s, 1.3)
    ln(d, x - 27 * s, y - 2 * s, x - 15 * s, y, 1.2)
    ln(d, x + 27 * s, y - 2 * s, x + 15 * s, y, 1.2)


def kneel_side(d, x, y, s=1.0, dirx=1):
    ring(d, x + 4 * s * dirx, y - 54 * s, 7.2 * s, 1.2)
    sh = (x + 2 * s * dirx, y - 44 * s)
    hip = (x - 2 * s * dirx, y - 24 * s)
    knee = (x + 20 * s * dirx, y - 22 * s)
    ln(d, x + 4 * s * dirx, y - 47 * s, sh[0], sh[1], 2.2)
    ln(d, sh[0], sh[1], hip[0], hip[1], 2.2)
    ln(d, hip[0], hip[1], knee[0], knee[1], 2.0)
    ln(d, knee[0], knee[1], x + 22 * s * dirx, y, 1.4)
    ln(d, x + 22 * s * dirx, y, x + 8 * s * dirx, y, 1.2)
    pg(d, [(sh[0], sh[1]), (hip[0], hip[1]), (knee[0], knee[1]),
           (x + 14 * s * dirx, y - 2 * s), (x - 6 * s * dirx, y - 2 * s)], 1.1, fill=PAPER)
    ln(d, x - 10 * s * dirx, y, x - 18 * s * dirx, y, 1.1)


def bendfig(d, x, y, s=1.0, dirx=1):
    ring(d, x - 6 * s * dirx, y - 42 * s, 6.0 * s, 1.2)
    ln(d, x - 2 * s * dirx, y - 36 * s, x + 6 * s * dirx, y - 26 * s, 2.0)
    pg(d, [(x + 6 * s * dirx, y - 26 * s), (x + 12 * s * dirx, y), (x - 4 * s * dirx, y),
           (x - 8 * s * dirx, y - 22 * s)], 1.1, fill=PAPER)


def small_fig(d, x, y, s=1.0, dirx=1):
    ring(d, x, y - 34 * s, 4.6 * s, 1.0)
    pg(d, [(x - 7 * s, y - 32 * s), (x + 7 * s, y - 32 * s), (x + 10 * s, y - 12 * s), (x - 10 * s, y - 12 * s)], 1.0)
    pl(d, [(x - 5 * s, y - 38 * s), (x, y - 42 * s), (x + 5 * s, y - 38 * s)], 1.0)
    ln(d, x - 6 * s, y - 12 * s, x - 8 * s, y, 1.0)
    ln(d, x + 6 * s, y - 12 * s, x + 8 * s, y, 1.0)
    ln(d, x + 2 * s * dirx, y - 30 * s, x + 9 * s * dirx, y - 20 * s, 1.0)


def bowl(d, x, y, w=64, h=40, rice=False, och_rim=False, residue=False):
    hw = w / 2
    pl(d, [(x - hw, y - h), (x - hw * 0.85, y - h * 0.35), (x - hw * 0.4, y),
           (x + hw * 0.4, y), (x + hw * 0.85, y - h * 0.35), (x + hw, y - h)], 1.4)
    ln(d, x - hw, y - h, x + hw, y - h, 2.0, OCH if och_rim else INK)
    ln(d, x - hw * 0.78, y - h * 0.72, x + hw * 0.78, y - h * 0.72, 0.8, LG)
    if rice:
        pl(d, [(x - hw * 0.7, y - h * 0.74), (x - hw * 0.2, y - h * 0.88),
               (x + hw * 0.2, y - h * 0.86), (x + hw * 0.7, y - h * 0.72)], 1.0)


def case_(d, x, y, w=64, h=34, lid=True, och_top=False):
    pg(d, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], 1.3)
    ln(d, x - w / 2, y - h + 4, x + w / 2, y - h + 4, 0.8, LG)
    if lid:
        pg(d, [(x - w / 2, y - h), (x - w / 2 - 7, y - h - 12), (x + w / 2 - 2, y - h - 12), (x + w / 2, y - h)], 1.2)
    ln(d, x - w / 2, y - h, x + w / 2, y - h, 1.6, OCH if och_top else INK)


def cart(d, x, y, w=56, h=30):
    pg(d, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y - 14), (x - w / 2, y - 14)], 1.2)
    ring(d, x, y - 14, 13, 1.2)
    ln(d, x - 13, y - 14, x + 13, y - 14, 0.9, LG)
    ln(d, x - w / 2, y - 14, x - w / 2 - 9, y - 22, 1.2, LG)


def meat(d, x, y, w=28, och_tie=False):
    pg(d, [(x - w / 2, y - 12), (x + w / 2, y - 12), (x + w / 2, y), (x - w / 2, y)], 1.2)
    ln(d, x - w / 6, y - 12, x - w / 6, y, 1.0, OCH if och_tie else LG)
    ln(d, x + w / 6, y - 12, x + w / 6, y, 1.0, OCH if och_tie else LG)


def gnd(d, y, x0=44, x1=716, w=0.8, col=LG):
    ln(d, x0, y, x1, y, w, col)


def arrow(d, pts, w=0.9, col=INK):
    pl(d, pts, w, col)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    for k in (1, -1):
        b = a + k * 0.45
        ln(d, x1, y1, x1 - 8 * math.cos(b), y1 - 8 * math.sin(b), w, col)


# ---------------- 十二课 ----------------

def s358(d):
    """君临臣丧：门内执长笤帚，门外执桃枝，深处二执戈"""
    pg(d, [(456, 132), (620, 132), (620, 336), (456, 336)], 1.8)
    ln(d, 456, 162, 456, 336, 1.1, LG)
    ln(d, 620, 162, 620, 336, 1.1, LG)
    pg(d, [(458, 140), (518, 140), (518, 336), (458, 336)], 1.3)      # 左扇
    ln(d, 458, 182, 518, 182, 0.6, LG)
    ln(d, 458, 244, 518, 244, 0.6, LG)
    pl(d, [(520, 144), (616, 186), (616, 300), (520, 336)], 1.2)      # 右扇半开
    ln(d, 520, 144, 520, 336, 1.0, LG)
    # 门外左：执桃枝，停步
    fig_side(d, 336, 344, 1.35, stride=10, dirx=1, arm=(336, 314))
    ln(d, 336, 314, 366, 264, 1.4)
    for k in range(4):
        pl(d, [(366 - k * 5, 264 + k * 7), (380 - k * 9, 250 + k * 9)], 0.9, LG)
    # 门内右：执长笤帚（唯一赭：帚柄）
    fig_side(d, 566, 336, 1.2, stride=8, dirx=-1, arm=(560, 312))
    ln(d, 560, 310, 536, 232, 2.0, OCH)
    for k in range(6):
        pl(d, [(536 - k * 2, 232), (530 - k * 5, 210 + k * 5)], 0.8, LG)
    ln(d, 530, 210, 546, 234, 0.8, LG)
    # 门内深处：二执戈
    small_fig(d, 600, 330, 1.15, dirx=1)
    ln(d, 612, 300, 620, 258, 1.1)
    pl(d, [(620, 258), (614, 270)], 1.1)
    small_fig(d, 618, 302, 1.0, dirx=1)
    ln(d, 628, 276, 634, 240, 1.1)
    pl(d, [(634, 240), (628, 252)], 1.1)
    gnd(d, 346)
def s359(d):
    """丧有死之道：长线中断，缺口下散点，缺口上垂布"""
    ln(d, 60, 196, 300, 196, 2.0)
    ln(d, 492, 196, 700, 196, 2.0)
    random.seed(359)
    for _ in range(36):
        x, y = random.uniform(306, 486), random.uniform(222, 266)
        dot(d, x, y, random.uniform(1.0, 2.2), LG)
    pl(d, [(330, 248), (352, 254), (372, 246)], 0.9, LG)
    pl(d, [(430, 260), (452, 252), (472, 258)], 0.9, LG)
    # 垂布：上沿平直，两侧下垂，底边齐，中为褶
    pl(d, [(298, 144), (492, 144)], 1.5)
    pl(d, [(298, 144), (290, 172), (300, 190)], 1.3)
    pl(d, [(492, 144), (500, 172), (490, 190)], 1.3)
    pl(d, [(300, 190), (490, 190)], 1.4)
    for x, w_, c in ((350, 1.0, LG), (400, 1.2, OCH), (446, 1.0, LG)):
        pl(d, [(x, 146), (x - 2, 168), (x, 188)], w_, c)
def s360(d):
    """宅—庙—路：迁柩之序"""
    pg(d, [(80, 336), (80, 246), (190, 246), (190, 336)], 1.4)
    pg(d, [(100, 268), (168, 268), (168, 336), (100, 336)], 1.2)
    ln(d, 134, 268, 134, 336, 1.0)
    ln(d, 80, 286, 50, 286, 1.2)
    ln(d, 50, 286, 50, 336, 1.2)
    # 庙：三开间，中门敞
    pg(d, [(298, 336), (298, 204), (502, 204), (502, 336)], 1.8)
    ln(d, 290, 204, 510, 204, 1.2)
    pl(d, [(290, 204), (300, 182), (500, 182), (510, 204)], 1.4)
    ln(d, 300, 186, 500, 186, 0.9, LG)
    for x in (366, 434):
        ln(d, x, 204, x, 336, 1.1)
    for x0 in (310, 378, 446):
        pg(d, [(x0, 336), (x0, 250), (x0 + 44, 250), (x0 + 44, 336)], 1.1)
        ln(d, x0 + 22, 250, x0 + 22, 336, 0.8, LG)
    ln(d, 366, 218, 366, 336, 1.8, OCH)          # 唯一赭：中门一道框
    gnd(d, 338, 60, 720)
    pl(d, [(516, 338), (700, 292)], 1.2)
    pl(d, [(516, 328), (700, 292)], 0.8, LG)
    pl(d, [(672, 294), (688, 266), (706, 294)], 1.2)
    arrow(d, [(200, 306), (250, 306), (250, 272), (290, 272)])
    arrow(d, [(508, 272), (524, 272), (524, 306), (538, 306)])
def s361(d):
    """明器：陶器四事／茅草人马／木偶"""
    gnd(d, 306, 60, 700, 1.4)
    bowl(d, 116, 306, 62, 38)                      # 鼎腹
    ln(d, 96, 268, 136, 268, 1.5)
    ln(d, 100, 262, 100, 268, 1.1)
    ln(d, 132, 262, 132, 268, 1.1)
    for dx in (-18, 0, 18):
        ln(d, 116 + dx, 304, 116 + dx * 1.2, 306, 1.5)
    bowl(d, 190, 260, 50, 18)                      # 豆
    ln(d, 184, 260, 186, 306, 1.4)
    ln(d, 196, 260, 194, 306, 1.4)
    ln(d, 178, 306, 202, 306, 1.5)
    pl(d, [(250, 264), (240, 274), (238, 294), (242, 306)], 1.4)     # 壶
    pl(d, [(250, 264), (260, 274), (262, 294), (258, 306)], 1.4)
    ln(d, 240, 274, 260, 274, 0.9, LG)
    ln(d, 246, 256, 254, 256, 1.4)
    bowl(d, 300, 306, 58, 14)                      # 盘
    for x in (100, 184, 250, 300):
        ln(d, x - 14, 294, x + 14, 293, 0.7, LG)
    # 中组：茅草人形与马形
    ring(d, 372, 226, 10, 1.3)
    ln(d, 372, 236, 372, 306, 1.7)
    ln(d, 352, 252, 392, 252, 1.2)
    for k in range(6):
        pl(d, [(362 + k * 4, 306), (356 + k * 7, 266)], 0.8, LG)
    pl(d, [(424, 306), (424, 274), (462, 274), (462, 306)], 1.4)
    pl(d, [(462, 278), (476, 256), (480, 274)], 1.4)
    ln(d, 424, 282, 412, 264, 1.1, LG)
    ln(d, 430, 306, 430, 290, 1.0)
    ln(d, 456, 306, 456, 290, 1.0)
    # 右组：木偶（头躯双臂、刻眼鼻口、关节、短杆）
    ln(d, 560, 306, 560, 276, 1.3)
    ln(d, 560, 276, 560, 238, 1.8)
    ring(d, 560, 220, 14, 1.4)
    dot(d, 555, 217, 1.6)
    dot(d, 565, 217, 1.6)
    ln(d, 560, 220, 560, 226, 1.0)
    ln(d, 554, 230, 566, 230, 1.0)
    ln(d, 560, 238, 536, 258, 1.4)
    ln(d, 560, 238, 584, 258, 1.4)
    ln(d, 536, 258, 536, 278, 1.1)
    ln(d, 584, 258, 584, 278, 1.1)
    for q in ((560, 238), (536, 258), (584, 258)):
        ring(d, q[0], q[1], 3.4, 1.1, OCH)         # 唯一赭：关节
def s362(d):
    """穆公问子思：中线中段留空，上托起、下推落，左方框「礼」"""
    ln(d, 380, 76, 380, 168, 1.8)
    ln(d, 380, 268, 380, 336, 1.8)
    # 托者：只画双手双臂，掌心向上
    pl(d, [(306, 210), (330, 178), (352, 162)], 1.8)
    pl(d, [(454, 210), (430, 178), (408, 162)], 1.8)
    pl(d, [(352, 162), (356, 154), (364, 158)], 1.6)
    pl(d, [(408, 162), (404, 154), (396, 158)], 1.6)
    ln(d, 356, 158, 404, 158, 1.3)
    fig_side(d, 380, 156, 1.0, stride=8, dirx=1, arm=(392, 136))
    # 下：推落，手张开
    fig_side(d, 380, 302, 1.0, stride=14, dirx=-1, arm=(356, 264))
    ln(d, 380, 278, 402, 262, 1.3)
    # 深渊缺口
    ln(d, 298, 320, 462, 320, 2.4)
    pl(d, [(300, 320), (302, 330)], 1.8, OCH)      # 唯一赭：缺口边沿
    pl(d, [(460, 320), (458, 330)], 1.8, OCH)
    pl(d, [(332, 348), (350, 338), (372, 352), (394, 338), (418, 350), (438, 340)], 0.9, LG)
    # 左方框与细线
    pg(d, [(120, 200), (196, 200), (196, 256), (120, 256)], 1.4)
    txt(d, 158, 228, "礼", 26)
    ln(d, 196, 228, 356, 224, 0.9, LG)
def s363(d):
    """为君何食：盂粥未动，右器饭已过半"""
    ln(d, 60, 152, 700, 152, 0.8, LG)              # 墙下缘
    ln(d, 200, 290, 424, 290, 1.6)                 # 案面
    ln(d, 214, 290, 214, 330, 1.2)
    ln(d, 410, 290, 410, 330, 1.2)
    ln(d, 204, 292, 196, 300, 0.9, LG)
    bowl(d, 240, 290, 54, 30, och_rim=True)        # 盂粥（唯一赭：沿口）
    ln(d, 240 - 27, 262, 240 + 27, 262, 1.6, OCH)
    ln(d, 278, 268, 292, 288, 1.0)                 # 箸
    ln(d, 286, 266, 300, 286, 1.0)
    bowl(d, 342, 264, 38, 12)                      # 豆盘
    ln(d, 337, 264, 339, 290, 1.2)
    ln(d, 347, 264, 345, 290, 1.2)
    pl(d, [(331, 290), (353, 290)], 1.3)
    kneel_side(d, 306, 352, 1.0, dirx=1)           # 跪坐，手放膝
    ln(d, 314, 322, 332, 330, 1.0, LG)
    # 右：略高食器，饭已空半
    pg(d, [(452, 256), (516, 256), (520, 292), (448, 292)], 1.4)
    pl(d, [(452, 256), (462, 268), (506, 268), (516, 256)], 1.0, LG)
    for k in range(6):
        dot(d, 466 + k * 8, 274 + (k % 2) * 3, 1.6, (92, 84, 70, 220))
    ln(d, 448, 292, 444, 302, 1.2)
    ln(d, 520, 292, 524, 302, 1.2)
    gnd(d, 304, 470, 540, 0.9)


def s364(d):
    """卫司徒敬子死：阶下加绖欲上，门内扶框"""
    for i in range(3):
        y = 300 + i * 18
        ln(d, 300, y, 392, y, 1.8)
        ln(d, 300, y, 300, y + 18, 1.0, LG)
        ln(d, 392, y, 392, y + 18, 1.0, LG)
    ln(d, 300, 300, 300, 356, 1.1)
    pg(d, [(392, 168), (540, 168), (540, 300), (392, 300)], 1.6)
    pg(d, [(394, 176), (462, 176), (462, 300), (394, 300)], 1.3)
    pl(d, [(464, 178), (536, 210), (536, 268), (464, 300)], 1.2)
    # 阶下：首绖（唯一赭）
    fig_front(d, 262, 354, 1.4)
    ln(d, 240, 300, 284, 300, 2.0, OCH)
    pl(d, [(240, 300), (234, 306)], 1.5, OCH)
    pl(d, [(284, 300), (290, 306)], 1.5, OCH)
    # 门内：扶框
    fig_side(d, 430, 300, 1.15, stride=6, dirx=1, arm=(452, 258))
    ln(d, 452, 258, 466, 244, 1.0)
    # 阶旁：小案叠丧服
    case_(d, 196, 300, 76, 22, lid=False)
    pl(d, [(164, 276), (228, 276), (222, 262), (170, 262), (164, 276)], 1.3)
    ln(d, 182, 269, 206, 271, 0.7, LG)
    gnd(d, 358, 150, 300, 1.0)
def s365(d):
    """晏子知礼：左七车右五车，空档一束牲"""
    ys = 318
    xs1 = [72 + i * 58 for i in range(7)]
    xs2 = [502 + i * 58 for i in range(5)]
    for x in xs1 + xs2:
        cart(d, x, ys)
        meat(d, x, 288, 26)
    meat(d, 474, 296, 26, och_tie=True)              # 唯一赭：空档束牲的捆绳
    gnd(d, ys + 4, 60, 740, 1.0)
    # 左下：旧裘，补丁三道
    pl(d, [(64, 372), (152, 364), (158, 342), (70, 348), (64, 372)], 1.5)
    for px, py in ((86, 356), (110, 352), (134, 350)):
        pg(d, [(px - 5, py), (px + 5, py), (px + 5, py + 7), (px - 5, py + 7)], 0.7, LG)


def s366(d):
    """国昭子之母死：主图相对而立，小图尽朝右"""
    ln(d, 316, 82, 316, 340, 1.8)
    ln(d, 444, 82, 444, 340, 1.8)
    for y in (146, 236, 326):
        fig_side(d, 274, y, 1.1, stride=6, dirx=1, arm=(288, y - 34))
        fig_side(d, 486, y, 1.1, stride=6, dirx=-1, arm=(472, y - 34))
    ln(d, 548, 70, 548, 164, 1.2)
    ln(d, 668, 70, 668, 164, 1.2)
    for y in (116, 156):
        small_fig(d, 522, y, 1.0, dirx=1)
        small_fig(d, 692, y, 1.0, dirx=1)
    ln(d, 682, 100, 700, 100, 1.6, OCH)              # 唯一赭：小图右排肩线
    gnd(d, 342, 300, 720, 1.1)
def s367(d):
    """穆伯之丧，敬姜昼哭：夫半影／子全影"""
    pg(d, [(120, 104), (620, 104), (620, 142), (120, 142)], 1.5)
    pg(d, [(124, 108), (370, 108), (370, 138), (124, 138)], 1.5)   # 左半填影
    ln(d, 124, 108, 370, 108, 1.4, OCH)              # 唯一赭：上段左半条
    txt(d, 664, 124, "夫", 20)
    pg(d, [(120, 180), (620, 180), (620, 218), (120, 218)], 1.5)
    pg(d, [(124, 184), (616, 184), (616, 214), (124, 214)], 1.2, LG)
    txt(d, 664, 198, "子", 20)
    # 矮床侧影与折衣角
    pg(d, [(190, 286), (556, 286), (556, 306), (190, 306)], 1.5)
    ln(d, 190, 286, 190, 300, 1.2)
    ln(d, 556, 286, 556, 300, 1.2)
    ln(d, 196, 306, 550, 306, 1.1)
    ln(d, 202, 318, 202, 350, 1.3)
    ln(d, 544, 318, 544, 350, 1.3)
    pl(d, [(196, 276), (238, 276), (232, 262), (200, 266), (196, 276)], 1.2)
    gnd(d, 352, 180, 570, 0.8)


def s368(d):
    """陈亵衣：大案俯视三层衣，一手拈最下层角"""
    pg(d, [(120, 132), (600, 132), (628, 316), (148, 316)], 1.8)
    pg(d, [(136, 148), (588, 150), (608, 300), (158, 298)], 0.9, LG)
    pg(d, [(196, 172), (516, 180), (528, 264), (208, 258)], 1.6)      # 上层深衣
    for x in (280, 360, 440):
        pl(d, [(x, 176), (x + 6, 258)], 0.9, LG)
    pg(d, [(180, 204), (548, 212), (558, 296), (190, 292)], 1.4)      # 中层中衣
    for x in (250, 340, 430, 500):
        pl(d, [(x, 210), (x + 8, 292)], 0.8, LG)
    pl(d, [(160, 264), (330, 266), (326, 304), (168, 302)], 1.2, LG)  # 下层贴身
    pl(d, [(160, 264), (168, 302)], 1.3)
    ln(d, 322, 290, 286, 264, 1.6)
    ln(d, 286, 264, 264, 252, 1.3)
    ln(d, 264, 252, 238, 246, 2.0, OCH)             # 唯一赭：袖口
    for k in range(3):
        pl(d, [(318 - k * 4, 286 - k * 3), (306 - k * 5, 278 - k * 3)], 0.9, LG)
def s369(d):
    """有子子游见孺子慕者：背影耸动，门内一灯，右尺九格递密"""
    gnd(d, 352, 60, 700, 1.1)
    fig_back(d, 300, 352, 1.35)
    pl(d, [(272, 268), (262, 278)], 0.9, LG)
    pl(d, [(328, 268), (338, 278)], 0.9, LG)
    pg(d, [(440, 336), (440, 212), (536, 212), (536, 336)], 1.5)
    ln(d, 430, 212, 546, 212, 1.3)
    ln(d, 488, 212, 488, 336, 0.8, LG)
    ln(d, 506, 234, 506, 250, 1.1)
    ring(d, 506, 262, 13, 1.3)
    ln(d, 506, 262, 506, 270, 1.6, OCH)              # 唯一赭：灯芯
    xs = [574]
    st = 22
    for i in range(9):
        xs.append(xs[-1] + st)
        st *= 0.86
    ln(d, 572, 324, xs[-1] + 6, 324, 1.8)
    for i, x in enumerate(xs):
        ln(d, x, 310, x, 338, 1.2, OCH if i == 9 else INK)
SCENES = {358: s358, 359: s359, 360: s360, 361: s361, 362: s362, 363: s363,
          364: s364, 365: s365, 366: s366, 367: s367, 368: s368, 369: s369}

WASH = {
    358: [(200, 200, 340, 344, 176, 138, 88, 14), (470, 160, 620, 340, 88, 92, 102, 20)],
    359: [(300, 142, 500, 200, 176, 138, 88, 16), (306, 220, 486, 262, 96, 92, 86, 14)],
    360: [(76, 244, 190, 340, 176, 138, 88, 16), (298, 190, 502, 340, 96, 92, 88, 12), (620, 262, 712, 340, 120, 128, 122, 12)],
    361: [(92, 240, 300, 310, 176, 138, 88, 16), (340, 230, 470, 310, 120, 132, 116, 12), (520, 210, 596, 310, 88, 92, 96, 16)],
    362: [(300, 100, 460, 176, 176, 138, 88, 12), (296, 300, 462, 352, 70, 72, 82, 24)],
    363: [(196, 250, 424, 296, 176, 138, 88, 16), (444, 250, 526, 302, 120, 132, 116, 12)],
    364: [(300, 290, 540, 358, 130, 132, 126, 14), (150, 288, 240, 310, 176, 138, 88, 14)],
    365: [(64, 262, 740, 322, 176, 138, 88, 12), (56, 338, 164, 376, 96, 82, 68, 16)],
    366: [(316, 82, 444, 340, 120, 132, 116, 14), (548, 70, 668, 164, 176, 138, 88, 12)],
    367: [(120, 104, 372, 142, 176, 138, 88, 18), (120, 180, 620, 218, 112, 112, 108, 18)],
    368: [(140, 150, 600, 306, 176, 138, 88, 14), (176, 200, 558, 300, 96, 96, 106, 10)],
    369: [(240, 250, 340, 352, 176, 138, 88, 14), (430, 212, 540, 336, 70, 74, 84, 20)],
}


def build(n):
    img = paper(n, WASH.get(n, []))
    d = ImageDraw.Draw(img, "RGBA")
    SCENES[n](d)
    img = finish(img).convert("RGB").resize((1328, int(1328 * H / W)), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "lj%03da-tu1.jpg" % n)
    img.save(p, "JPEG", quality=90, optimize=True)
    return p


def main():
    args = sys.argv[1:]
    sheet = "--sheet" in args
    ns = [int(a) for a in args if not a.startswith("--")] or sorted(SCENES)
    made = []
    for n in ns:
        if n not in SCENES:
            print("no scene:", n)
            continue
        p = build(n)
        made.append(Image.open(p))
        print("%d %s %dKB" % (n, os.path.basename(p), os.path.getsize(p) // 1024))
    if sheet and made:
        cw, ch, cols = 444, 234, 4
        rows = (len(made) + cols - 1) // cols
        sh = Image.new("RGB", (cw * cols, ch * rows), (238, 238, 234))
        for i, im in enumerate(made):
            sh.paste(im.resize((cw - 6, ch - 6)), ((i % cols) * cw + 3, (i // cols) * ch + 3))
        sh.save("/tmp/lj1sheet.png")
        print("sheet /tmp/lj1sheet.png")


if __name__ == "__main__":
    main()
