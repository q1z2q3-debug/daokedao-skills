# -*- coding: utf-8 -*-
"""义理图骨架：三格 150×150、两箭头、两尺。改 CELLS 与 SCALES 即换篇。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from svgbrush import svg_open, stroke, text, INK, INK2, PAPER, RED, GREY

TITLE, SUB, NUM = "尚 寐 无 聪", "罗 → 罦 → 罿 · 无吪 → 无觉 → 无聪", "七十"
KEY = "sj070b-shang-mei-wu-cong"
CELLS = [("罗", "捕鸟之网", "初"), ("罦", "加覆于网", "中"), ("罿", "网益密", "极")]
SCALES = ("无吪", "无觉", "无聪")
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), "out")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, KEY + ".svg")

W, H = 760, 540
g = [svg_open(W, H), '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER)]
g.append('<rect x="10" y="10" width="740" height="500" fill="none" stroke="%s" stroke-width="0.5"/>' % GREY)
g.append('<rect x="16" y="16" width="728" height="488" fill="none" stroke="%s" stroke-width="1.1"/>' % INK)
g.append(text(380, 52, TITLE, 21, INK, anchor='middle', ls=8, weight=700))
g.append(text(380, 74, SUB, 9.6, INK2, anchor='middle', ls=2))

for i, (big, small, stage) in enumerate(CELLS):
    x0 = 70 + i * 220
    g.append('<rect x="%d" y="150" width="150" height="150" fill="none" stroke="%s" stroke-width="0.4"/>' % (x0, GREY))
    g.append(text(x0 + 75, 220, big, 28, INK, anchor='middle', ls=2))
    g.append(text(x0 + 75, 244, small, 10, INK2, anchor='middle', ls=1))
    g.append(text(x0 + 75, 272, stage, 8, INK2, anchor='middle'))

for x in (220, 440):
    g.append('<path d="M%d,225 L%d,225" stroke="%s" stroke-width="0.9" fill="none"/>' % (x, x + 58, RED))
    g.append('<path d="M%d,221 L%d,225 L%d,229" stroke="%s" stroke-width="0.9" fill="none"/>' % (x + 54, x + 58, x + 54, RED))

g.append('<line x1="70" y1="360" x2="690" y2="360" stroke="%s" stroke-width="0.5"/>' % GREY)
for i, s in enumerate(SCALES):
    g.append(text(230 + i * 300, 392, s, 13, INK, anchor='middle', ls=2))
g.append(text(380, 446, "诗 · 王风 七十", 7.4, GREY, anchor='middle'))
g.append('</svg>')
open(OUT, 'w', encoding='utf-8').write('\n'.join(g))
print("wrote", OUT)
