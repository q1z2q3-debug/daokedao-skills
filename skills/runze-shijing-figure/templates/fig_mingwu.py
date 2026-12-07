# -*- coding: utf-8 -*-
"""名物图骨架：改顶部四参 + 三个 slot 函数即可换篇。

注意：三格现为「豆/鼎/旌」的版式示例，只示范骨架与坐标，器物须按本篇名物另画。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from svgbrush import svg_open, stroke, hair, oval, text, INK, INK2, PAPER, RED, GREY

# ==== 改这里 ====
VOL, TITLE, NUM, QUOTE = "某 风 · 某", "示 例", "〇〇", "引句取经文原句"
KEY, CAPTION = "demo-mingwu", "图一 · 名物 · demo"
NOTES = ["壹 豆　校与圈足", "贰 鼎　三足两耳", "叁 旌　析羽为饰"]
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, KEY + ".svg")
# ================

W, H = 760, 540
g = [svg_open(W, H), '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER)]

g.append(text(44, 58, VOL, 8.6, RED, ls=2))
g.append(text(380, 60, TITLE, 26, INK, anchor='middle', ls=10, weight=700))
g.append(text(716, 58, "诗三百五篇 · 之" + NUM, 8.2, GREY, anchor='end', ls=1.5))
g.append('<line x1="44" y1="96" x2="716" y2="96" stroke="%s" stroke-width="0.8"/>' % GREY)

for i, (x, ch) in enumerate([(118, "壹"), (348, "贰"), (588, "叁")]):
    g.append(text(x, 132, ch, 7.6, RED))


def slot1(g):
    """第一格：豆。此处必须换成器物线描，禁用几何圆充物（图式戒条⑦）。"""
    g.append(oval(148, 210, 40, 9, 0.9))                 # 盘口
    g.append(stroke([(110, 214), (116, 240), (128, 248)], 0.9))
    g.append(stroke([(186, 214), (180, 240), (168, 248)], 0.9))
    g.append(stroke([(128, 248), (130, 268)], 1.2))       # 校
    g.append(stroke([(168, 248), (166, 268)], 1.2))
    g.append(stroke([(130, 268), (124, 292), (148, 296)], 0.9))
    g.append(stroke([(166, 268), (172, 292), (148, 296)], 0.9))


def slot2(g):
    """第二格：鼎（三足两耳）。"""
    g.append(oval(378, 204, 44, 9, 0.9))
    g.append(stroke([(334, 208), (330, 236), (340, 262)], 0.95))
    g.append(stroke([(422, 208), (426, 236), (416, 262)], 0.95))
    g.append(stroke([(340, 262), (366, 276)], 0.8))
    g.append(stroke([(416, 262), (390, 276)], 0.8))
    g.append(stroke([(366, 276), (360, 296)], 1.1))
    g.append(stroke([(390, 276), (396, 296)], 1.1))
    g.append(stroke([(378, 276), (376, 300)], 1.1))
    g.append(stroke([(344, 196), (344, 186), (352, 182)], 0.8))
    g.append(stroke([(412, 196), (412, 186), (404, 182)], 0.8))


def slot3(g):
    """第三格：旌（析羽）。"""
    g.append(stroke([(620, 300), (620, 178)], 1.2))
    g.append(stroke([(624, 300), (624, 178)], 1.2))
    for k in range(3):
        by = 192 + k * 36
        g.append(stroke([(622, by), (600, by - 26), (598, by - 46)], 0.8))
        g.append(stroke([(622, by), (644, by - 26), (646, by - 46)], 0.8))


slot1(g); slot2(g); slot3(g)

for i, s in enumerate(NOTES):
    g.append(text(44 + i * 222, 466, s, 7.8, INK2))
g.append('<line x1="44" y1="478" x2="716" y2="478" stroke="%s" stroke-width="0.8"/>' % GREY)
g.append(text(380, 512, QUOTE, 16, INK, anchor='middle', ls=3))
g.append(text(716, 524, CAPTION, 7.4, GREY, anchor='end', ls=1))
g.append('</svg>')
open(OUT, 'w', encoding='utf-8').write('\n'.join(g))
print("wrote", OUT)
