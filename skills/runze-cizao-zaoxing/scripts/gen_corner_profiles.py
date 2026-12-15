#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_corner_profiles.py —— 黄档委角方器 5 台

「委角」= 方器四角不做直角，向内凹成一段弧。它不属于剖面：剖面上看，
委角器与直角器的 (y, r) 完全一样。委角只活在两处：
  ① 截面 r(θ)：面中是 r，角部要比 r/cosψ 再往里收；
  ② 光影：角部的明暗交界因此从「一条硬棱」变成「一段渐变」。
所以本期把委角做成 g28/g29/g30/g31 共用的 CORNER 字典，
渲染时按角部占比 cv（深度/半径）与 cw（角两侧各占多少）凹陷。
"""
import json, math, pathlib
import numpy as np

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')

# 五台：(H, D, rim, base, 剖面控制点 [(y, r), ...])
# D 是「对角方向」的最大直径（与既有方器同口径），边长 = D/√2·(面宽系数)
V = {
 '委角方瓶': dict(H=32.0, D=13.8, rim=6.4, base=8.2,
    cp=[(0.0, 4.1), (1.6, 4.4), (5.0, 5.6), (10.0, 6.6), (14.5, 6.9),
        (19.0, 6.6), (23.0, 5.6), (27.0, 4.2), (29.4, 3.5), (31.2, 3.2), (32.0, 3.2)]),
 '委角长方炉': dict(H=13.5, D=19.0, rim=17.0, base=12.6,
    cp=[(0.0, 6.3), (0.9, 6.6), (2.6, 7.9), (5.0, 9.0), (7.8, 9.5),
        (10.4, 9.4), (12.2, 9.0), (13.5, 8.5)]),
 '委角方洗': dict(H=7.2, D=17.4, rim=15.6, base=11.0,
    cp=[(0.0, 5.5), (0.5, 5.9), (1.5, 7.4), (3.2, 8.4), (4.8, 8.7),
        (6.2, 8.4), (7.2, 7.8)]),
 '委角方盒': dict(H=8.6, D=12.6, rim=6.3, base=7.6,
    cp=[(0.0, 3.8), (0.6, 3.9), (1.6, 4.5), (3.2, 5.2), (5.0, 5.6),
        (6.6, 5.5), (7.6, 5.0), (8.3, 3.9), (8.6, 3.3)]),
 '委角方笔筒': dict(H=15.0, D=11.4, rim=5.9, base=7.0,
    cp=[(0.0, 3.5), (1.2, 3.7), (4.0, 4.6), (7.5, 5.4), (11.0, 5.6),
        (13.4, 5.5), (14.6, 5.3), (15.0, 5.2)]),
}


def build(name, d, n=169):
    cp = np.array(d['cp'], float)
    ys = np.linspace(cp[0, 0], cp[-1, 0], n)
    try:
        from scipy.interpolate import PchipInterpolator
        rs = PchipInterpolator(cp[:, 0], cp[:, 1])(ys)
    except Exception:
        rs = np.interp(ys, cp[:, 0], cp[:, 1])
    rs = np.maximum(rs, 0.05)
    pts = [[round(float(y), 3), round(float(r), 3)] for y, r in zip(ys, rs)]
    return dict(H=float(d['H']), D=float(d['D']), rim=float(d['rim']),
                base=float(d['base']), pts=pts, s=1.0, ymax=float(ys[int(np.argmax(rs))]))


if __name__ == '__main__':
    for n, d in V.items():
        o = build(n, d)
        (D / (n + '_剖面.json')).write_text(json.dumps(o, ensure_ascii=False), encoding='utf-8')
        print('%-8s H%5.1f D%5.1f rim%5.1f base%5.1f  rmax %.2f'
              % (n, o['H'], o['D'], o['rim'], o['base'], max(p[1] for p in o['pts'])))
