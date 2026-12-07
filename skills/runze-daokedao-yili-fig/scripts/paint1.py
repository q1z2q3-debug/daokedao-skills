# -*- coding: utf-8 -*-
"""把白描稿「设色上纸」：纸底、纸纹、淡彩分区、朱印，出 1328 宽 JPG。

用法：python3 scripts/frames/paint1.py 346 347 ...
产物：assets/fig1/ljNNNa.jpg
"""
import os, sys, io, random, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import cairosvg

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "fig1")
W = 1328
PAPER = (245, 238, 222)

# 每课的淡彩分区：(x0,y0,x1,y1,r,g,b,alpha) 以 760×540 稿面坐标给
WASH = {
    346: [(180, 200, 360, 340, 176, 118, 60, 24), (400, 200, 560, 340, 90, 96, 108, 20)],
    347: [(240, 230, 360, 300, 176, 118, 60, 22), (400, 240, 540, 300, 120, 132, 128, 18)],
    348: [(230, 210, 350, 290, 80, 84, 96, 20), (390, 220, 540, 290, 176, 118, 60, 22)],
    349: [(180, 250, 620, 330, 176, 140, 88, 20)],
    350: [(110, 180, 380, 340, 176, 140, 88, 20), (470, 210, 640, 340, 70, 76, 90, 26)],
    351: [(150, 190, 600, 310, 120, 132, 128, 16)],
    352: [(200, 170, 480, 320, 96, 88, 84, 24)],
    353: [(150, 200, 500, 340, 150, 132, 96, 20), (520, 280, 670, 340, 176, 118, 60, 18)],
    354: [(160, 250, 330, 340, 176, 140, 88, 20), (440, 240, 620, 340, 120, 124, 112, 24)],
    355: [(160, 240, 430, 340, 120, 124, 112, 24), (430, 290, 670, 336, 176, 140, 88, 20)],
    356: [(160, 250, 640, 336, 176, 140, 88, 18)],
    357: [(140, 190, 660, 310, 120, 132, 128, 16)],
}


def build(n):
    svg = os.path.join(ROOT, "book", "story", "lj%03da-tu1.html" % n)
    png = cairosvg.svg2png(url=svg, output_width=W)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    h = im.size[1]
    canvas = Image.new("RGB", (W, h), PAPER)

    # 纸纹
    random.seed(n)
    px = canvas.load()
    for _ in range(int(W * h * 0.0016)):
        x, y = random.randrange(W), random.randrange(h)
        d = random.choice([-4, -3, 3, 5])
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    canvas = canvas.filter(ImageFilter.GaussianBlur(0.4))

    # 淡彩分区
    wash = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    s = W / 760.0
    for (x0, y0, x1, y1, r, g, b, a) in WASH.get(n, []):
        wd.ellipse([x0 * s, y0 * s, x1 * s, y1 * s], fill=(r, g, b, a))
    wash = wash.filter(ImageFilter.GaussianBlur(36))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), wash)

    # 白描层
    canvas = Image.alpha_composite(canvas, im)

    # 四边压旧
    vig = Image.new("L", (W, h), 0)
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, h], fill=0)
    vd.rectangle([10, 10, W - 10, h - 10], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(40)).point(lambda v: 255 - int((255 - v) * 0.10))
    canvas = Image.composite(canvas, Image.new("RGBA", (W, h), (226, 216, 196, 255)), vig)

    # 朱印（右下）
    d = ImageDraw.Draw(canvas, "RGBA")
    sx, sy, ss = W - 106, h - 118, 64
    d.rounded_rectangle([sx, sy, sx + ss, sy + ss], radius=5, fill=(170, 76, 54, 200))
    # 白文田字格，取「印」意，不写字
    d.rectangle([sx + 12, sy + 12, sx + ss - 12, sy + ss - 12], outline=(247, 242, 229, 210), width=3)
    d.line([sx + ss / 2, sy + 12, sx + ss / 2, sy + ss - 12], fill=(247, 242, 229, 200), width=3)
    d.line([sx + 12, sy + ss / 2, sx + ss - 12, sy + ss / 2], fill=(247, 242, 229, 200), width=3)

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "lj%03da.jpg" % n)
    canvas.convert("RGB").save(p, quality=90, optimize=True)
    return p


if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or list(range(346, 358))
    for n in ns:
        print("ok", build(n))
