#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lid_lib —— 盖（第二类附加体）。

耳是"长在侧面"的，盖是"坐在口上"的。两者的差别不在形状，在**装配关系**：
盖比口大、盖压在口沿上、盖可以取下。所以盖的渲染必须做出三件事：
  1. 盖檐超出器口（投影宽度大于口宽）
  2. 檐下一道压影（= 盖压在口上，不是长在口上）
  3. 盖底与口沿之间一条接缝暗线（= 分件边界）

盖自己是一个小回转体：局部坐标 y 从盖底 0 向上，cp 就是它的母线。
不进器身剖面——器身剖面只到口；盖另算。
"""
import numpy as np
import cv2

BODY = (226, 218, 200)
INK = (44, 40, 35)
L = np.array([-0.42, 0.52, 0.74]); L /= np.linalg.norm(L)
HV = L + np.array([0.0, 0.0, 1.0]); HV /= np.linalg.norm(HV)

# 唯一来源：cp = [(局部 y, r), ...] 从盖底(0)向上；knob = (球心局部 y, 球半径)
LID = {
 # 将军罐：短檐墙 + 饱满穹顶 + 小圆台接宝珠钮
 '将军罐·带盖': dict(cp=[(0.0, 9.15), (0.35, 9.15), (0.55, 9.05), (0.95, 8.80),
                        (1.50, 8.45), (2.30, 7.85), (3.10, 7.00), (3.90, 5.85),
                        (4.60, 4.55), (5.20, 3.30), (5.70, 2.40), (6.00, 2.00),
                        (6.30, 1.90)],
                    knob=(7.05, 1.62)),
 # 壮罐：覆钵盖（比将军罐矮、更贴口）
 '壮罐·带盖': dict(cp=[(0.0, 6.60), (0.30, 6.60), (0.55, 6.42), (0.95, 6.05),
                      (1.50, 5.45), (2.10, 4.65), (2.70, 3.65), (3.15, 2.75),
                      (3.45, 2.05), (3.65, 1.62), (3.80, 1.52)],
                  knob=(4.25, 1.02)),
 # 甘露瓶：藏式塔盖，三级收分（每级 0.55 高、收 0.45，台阶必须拉开才读得出）
 '甘露瓶·带盖': dict(cp=[(0.0, 2.75), (0.55, 2.75), (0.62, 2.55), (0.75, 2.50),
                        (1.05, 2.50), (1.12, 2.02), (1.30, 1.98), (1.60, 1.98),
                        (1.68, 1.52), (1.86, 1.48), (2.15, 1.48), (2.24, 1.05),
                        (2.45, 0.98), (2.75, 0.95), (2.92, 0.80)],
                    knob=(3.35, 0.60)),
}


def _prof(lid):
    cp = np.array(lid['cp'], float)
    return cp[:, 0], cp[:, 1]


def render_lid(img, cx, y_base, sc, ss, lid, body=BODY):
    """在器口（屏幕 y_base）上画盖。cx/y_base/sc 与 g28 的 render 同空间。"""
    ys, rs = _prof(lid)
    h = float(ys.max())
    rp = np.gradient(rs, ys)
    for _ in range(3):
        rp = np.convolve(rp, np.array([0.25, 0.5, 0.25]), mode='same')

    sy_top = int(np.floor(y_base - h * sc)) - 1
    sy_bot = int(np.ceil(y_base)) + 1
    sy_top = max(0, sy_top)
    sy_bot = min(img.shape[0] - 1, sy_bot)
    for sy in range(sy_top, sy_bot + 1):
        y = (y_base - sy) / sc              # 局部高度（0 = 盖底）
        if y < -0.02 or y > h:
            continue
        yc = float(np.clip(y, 0, h))
        r = float(np.interp(yc, ys, rs)); rpi = float(np.interp(yc, ys, rp))
        if r <= 1e-3:
            continue
        half = r * sc
        x_lo = max(0, int(np.floor(cx - half)))
        x_hi = min(img.shape[1] - 1, int(np.ceil(cx + half)))
        xs = (np.arange(x_lo, x_hi + 1) - cx) / sc
        m = np.abs(xs) <= r
        if not m.any():
            continue
        x = xs[m]
        z = np.sqrt(np.maximum(r * r - x * x, 0.0))
        n = np.stack([x, np.full_like(x, -r * rpi), z], 1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        lam = np.clip(n @ L, 0, None)
        spec = np.clip(n @ HV, 0, None) ** 24
        sh = 0.30 + 0.70 * lam + 0.50 * spec
        # 盖顶朝上，越往上越受光（与器身的"上端提亮"同向但更强）
        sh = np.clip(sh + 0.16 * np.clip(yc / max(h, 1e-6), 0, 1) ** 1.4, 0, 1.4)
        col = np.clip(np.array(body, float)[None, :] * sh[:, None], 0, 255).astype(np.uint8)
        idx = np.nonzero(m)[0]
        img[sy, x_lo + idx] = col

    # 分件边界：盖底一圈暗线 + 檐下一道压影（盖压在口上，不是长在口上）
    r0 = float(rs[0])
    cv2.ellipse(img, (int(cx), int(round(y_base))), (int(r0 * sc), max(2, int(r0 * sc * 0.13))),
                0, 0, 360, (120, 113, 101), max(1, ss), cv2.LINE_AA)
    # 檐下压影：一条就够。叠三条会在檐下糊成一道粗黑弧，像器口裂了
    cv2.ellipse(img, (int(cx), int(round(y_base + 0.9 * ss))),
                (int(r0 * sc * 0.98), max(2, int(r0 * sc * 0.085))),
                0, 198, 342, (124, 117, 105), max(1, ss), cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(round(y_base + 1.8 * ss))),
                (int(r0 * sc * 0.96), max(2, int(r0 * sc * 0.070))),
                0, 205, 335, (160, 153, 140), max(1, ss), cv2.LINE_AA)

    # 宝珠钮：球体，径向分档
    if lid.get('knob'):
        ky, kr = lid['knob']
        kcy = y_base - ky * sc
        krp = kr * sc
        cv2.circle(img, (int(round(cx)), int(round(kcy))), int(krp), tuple(int(v * 0.62) for v in body), -1, cv2.LINE_AA)
        for i in range(int(krp), 0, -1):
            u = i / max(krp, 1e-6)
            d = np.sqrt(max(0.0, 1 - u * u))
            lam = float(np.clip(np.array([-0.42, 0.52, 0.74]) @ np.array([-d * 0.42, d * 0.52, np.sqrt(max(0, 1 - d * d))]), 0, 1))
            k = 0.55 + 0.62 * (1 - u) ** 1.1
            cv2.circle(img, (int(round(cx - krp * 0.16 * (1 - u))), int(round(kcy - krp * 0.16 * (1 - u)))),
                       i, tuple(int(min(255, v * k)) for v in body), -1, cv2.LINE_AA)
        cv2.circle(img, (int(round(cx)), int(round(kcy))), int(krp), (138, 131, 119), max(1, ss), cv2.LINE_AA)
        # 钮座与盖面的接缝
        cv2.ellipse(img, (int(round(cx)), int(round(y_base - (ky - kr * 0.86) * sc))),
                    (max(2, int(krp * 0.72)), max(1, int(krp * 0.26))),
                    0, 0, 360, (142, 135, 122), max(1, ss), cv2.LINE_AA)


def wire_polys(name, ys_body, rs_body, lid, ntheta=14, nseg=16):
    """盖的线框：返回经线/纬线折线（3D，y 已换算成整器坐标 = 器高 + 局部 y）。"""
    cp = np.array(lid['cp'], float)
    ly, lr = cp[:, 0], cp[:, 1]
    baseY = float(np.max(ys_body))
    polys = []
    for th in np.linspace(0, 2 * np.pi, ntheta, endpoint=False):
        pts = []
        for y in np.linspace(0.02 * ly.max(), ly.max() * 0.99, nseg):
            r = float(np.interp(y, ly, lr))
            pts.append((r * np.sin(th), baseY + y, r * np.cos(th)))
        polys.append(pts)
    # 纬线 3 条（6 条在小图上糊成暗块）+ 底圈（没有底圈，盖会"飘"在罐口上方）
    for y in [0.012 * ly.max(), 0.42 * ly.max(), 0.78 * ly.max()]:
        r = float(np.interp(y, ly, lr))
        polys.append([(r * np.sin(t), baseY + y, r * np.cos(t))
                      for t in np.linspace(0, 2 * np.pi, 34)])
    # 宝珠钮：一圈赤道 + 一条子午线
    if lid.get('knob'):
        ky, kr = lid['knob']
        polys.append([(kr * np.sin(t), baseY + ky + kr * 0.18 * np.cos(t), kr * np.cos(t))
                      for t in np.linspace(0, 2 * np.pi, 34)])
        polys.append([(kr * 0.9 * np.sin(t), baseY + ky + kr * np.cos(t), 0.0)
                      for t in np.linspace(0, np.pi, 14)])
    return polys
