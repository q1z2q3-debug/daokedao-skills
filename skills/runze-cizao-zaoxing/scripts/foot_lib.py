#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""foot_lib —— 足（第三类附加体）。

耳长在侧壁、盖压在口上、足**从器底往下走**。三类的共同点：都不在「截面×纵剖」里。
不同点在装配：足与器身是同一件（不像盖可拆），但它改变了器的**站姿**——
器底被抬离地面，所以足必须同时给出「足位分布（n / ring / phase）」和「接地阴影」。

一个反例要记住：**轴心足（高足杯的柄+盘）不必做成附加体**——它在旋转轴上，
母线自己就能表达，写进剖面更简单也更准。只有「绕轴分布的多个足」才需要这套。

```python
FOOT = {'三足炉': dict(n=3, kind='ruyi', h=3.5, r=1.6, ring=5.0, phase=90), ...}
# n=足数 · ring=足心距轴 · phase=起始方位角(°) · 90 = 一只正后，两只在前侧（青铜器正面观感）
# kind: column 柱足 / ruyi 乳足（下端圆头）/ hoof 蹄足（下端外撇）
"""
import numpy as np
import cv2

BODY = (226, 218, 200)
L = np.array([-0.42, 0.52, 0.74]); L /= np.linalg.norm(L)

FOOT = {
 '三足炉':   dict(n=3, kind='ruyi',   h=4.00, r=2.05, ring=4.30, phase=90.0),
 '四足方炉': dict(n=4, kind='column', h=3.60, r=1.30, ring=5.60, phase=45.0),   # 足心必须落在器底的投影范围内（ring ≈ 底半径），否则足顶与器底之间露背景、读作"悬空"
 '三足冲耳炉': dict(n=3, kind='hoof', h=4.10, r=1.85, ring=4.15, phase=90.0),
}


def foot_heights(name):
    f = FOOT.get(name)
    return f['h'] if f else 0.0


def render_feet(img, cx, y_base, sc, ss, foot, body=BODY):
    """在器底（屏幕 y_base）下方画 n 只足。按 z 从远到近画，前面的足压住后面的。"""
    n = foot['n']; kind = foot['kind']
    h = foot['h']; r = foot['r']; ring = foot['ring']
    ph = np.deg2rad(foot['phase'])
    items = []
    for i in range(n):
        th = ph + 2 * np.pi * i / n
        X, Z = ring * np.sin(th), ring * np.cos(th)
        items.append((Z, X))
    items.sort()                                   # z 小 = 远，先画

    for Z, X in items:
        sx = cx + X * sc
        y_t = y_base - 0.7 * ss          # 足顶往里插一点：器底是曲面、足在 ring 处，不插会露出背景成"悬空"
        y_b = y_base + h * sc                           # 足底
        hw = r * sc
        x_lo = int(np.floor(sx - hw)); x_hi = int(np.ceil(sx + hw))
        y_lo = int(np.floor(y_t)); y_hi = int(np.ceil(y_b))
        y_lo = max(0, y_lo); y_hi = min(img.shape[0] - 1, y_hi)
        x_lo = max(0, x_lo); x_hi = min(img.shape[1] - 1, x_hi)
        if x_hi <= x_lo or y_hi <= y_lo:
            continue
        # 远处的足压暗（大气/遮挡感）
        dep = 0.82 + 0.18 * (Z / max(ring, 1e-6))
        for sy in range(y_lo, y_hi + 1):
            # 乳足/蹄足：下端收成圆头或外撇
            t = (sy - y_t) / max(h * sc, 1e-6)          # 0 顶 → 1 底
            if kind == 'ruyi':
                # 乳足是锥形（顶粗底细）+ 末端收圆，直筒加圆头读作"柱脚"
                if t < 0.80:
                    wid = 1.0 - 0.26 * t
                else:
                    wid = (1.0 - 0.26 * 0.80) * (float(np.sqrt(max(0.0, 1 - ((t - 0.80) / 0.20) ** 2))) * 0.88 + 0.12)
            elif kind == 'hoof':
                wid = 1.0 + 0.22 * max(t, 0.0) ** 1.6    # t 会因 floor 取整落到 <0，负数的分数次幂直接返回 complex
            else:
                wid = 1.0
            hwv = float(hw) * float(wid)
            xa = max(0, int(np.floor(float(sx) - float(hwv)))); xb = min(img.shape[1] - 1, int(np.ceil(float(sx) + float(hwv))))
            if xb < xa:
                continue
            xs = (np.arange(xa, xb + 1) - float(sx)) / max(float(hwv), 1e-6)
            m = np.abs(xs) <= 1.0
            if not m.any():
                continue
            phi = np.arcsin(np.clip(xs[m], -1, 1))
            nvec = np.stack([np.sin(phi), np.zeros_like(phi), np.cos(phi)], 1)
            lam = np.clip(nvec @ L, 0, None)
            sh = (0.28 + 0.72 * lam) * dep
            # 足底接地处收暗
            sh = sh * (1.0 - 0.30 * np.clip((t - 0.86) / 0.14, 0, 1))
            col = np.clip(np.array(body, float)[None, :] * sh[:, None], 0, 255).astype(np.uint8)
            idx = np.nonzero(m)[0]
            img[sy, xa + idx] = col
        # 轮廓
        cv2.ellipse(img, (int(round(sx)), int(round(y_b - (0.0 if kind != 'ruyi' else hw * 0.2)))),
                    (int(max(1, hw * (0.92 if kind == 'ruyi' else 1.0))), max(2, int(hw * 0.30))),
                    0, 0, 360, (146, 139, 127), max(1, ss), cv2.LINE_AA)
        # 接地阴影
        cv2.ellipse(img, (int(round(sx)), int(round(y_b + hw * 0.16))),
                    (int(max(2, hw * 1.6)), max(2, int(hw * 0.50))), 0, 0, 360,
                    (216, 211, 200), max(1, int(ss * 2.2)), cv2.LINE_AA)


def wire_polys(name, ys_body, rs_body, foot, nseg=12):
    """足的线框：上下两圈 + 4 条竖直母线。
    母线必须只沿 y 走（x、z 固定）——x、z 同时随 t 变就成了螺旋，画出来是"蝴蝶结"。"""
    n = foot['n']; h = foot['h']; r = foot['r']; ring = foot['ring']
    ph = np.deg2rad(foot['phase'])
    polys = []
    for i in range(n):
        th = ph + 2 * np.pi * i / n
        X, Z = ring * np.sin(th), ring * np.cos(th)
        polys.append([(X + r * np.sin(t), -h * 0.01, Z + r * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 26)])
        polys.append([(X + r * 0.78 * np.sin(t), -h, Z + r * 0.78 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 26)])
        for ang in (0.0, np.pi / 2, np.pi, 3 * np.pi / 2):
            x = X + r * np.cos(ang); z = Z + r * np.sin(ang)
            polys.append([(x, -h * 0.01, z), (x, -h, z)])
    return polys
