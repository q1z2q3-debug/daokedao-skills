# -*- coding: utf-8 -*-
"""spout_lib —— 第四类附加体：流与柄。

与耳/足/盖的区别：流是**锥管**，从器壁斜上出，根部与器壁的接缝是一条
斜椭圆（不在同一水平面上）；柄是**环带**，两端各接一处。二者都不是
回转体，也不该进剖面。

约定（唯一来源）：
    SPOUT  = {器名: dict(th, y1, y2, out, w1, w2, tip)}
    HANDLE = {器名: dict(kind, th, y1, y2, out, w, over)}
        th   方位角(rad)，0=右、π=左（流与柄通常相对）
        y1   根/下接点高度(cm，从器底量)
        y2   口/上接点高度(cm)
        out  横向外伸量(cm，从该高度处的器壁算起)
        w1/w2 根/梢管径(cm)
        tip  梢部处理：'open' 开口 / 'beak' 鸟首式 / 'cut' 斜切
        kind 'c' C形柄 / 'over' 提梁（跨顶）/ 'loop' 立环
"""
import numpy as np
import cv2

SPOUT = {
    '瓜棱壶':   dict(th=0.0,           y1=14.4, y2=19.2, out=6.70, w1=3.30, w2=2.05, tip='cut'),
    '执壶':     dict(th=0.0,           y1=13.0, y2=17.8, out=7.60, w1=3.55, w2=2.25, tip='cut'),
    '注子':     dict(th=0.0,           y1=14.6, y2=20.6, out=8.40, w1=2.55, w2=1.55, tip='cut'),
    '提梁壶':   dict(th=0.0,           y1=10.2, y2=14.8, out=6.00, w1=3.20, w2=1.95, tip='cut'),
    '军持':     dict(th=0.0,           y1=11.6, y2=15.6, out=5.30, w1=3.00, w2=1.80, tip='cut'),
    '凤首壶':   dict(th=0.0,           y1=15.6, y2=21.4, out=6.10, w1=3.20, w2=2.10, tip='beak'),
    '鸡首壶':   dict(th=0.0,           y1=11.8, y2=15.4, out=4.80, w1=3.05, w2=1.90, tip='beak'),
}

HANDLE = {
    '瓜棱壶':   dict(kind='c',    th=np.pi, y1=8.4,  y2=22.0, out=3.90, w=2.85, over=0.0),
    '执壶':     dict(kind='c',    th=np.pi, y1=7.6,  y2=21.4, out=4.20, w=3.00, over=0.0),
    '注子':     dict(kind='c',    th=np.pi, y1=7.4,  y2=20.6, out=3.50, w=2.55, over=0.0),
    '提梁壶':   dict(kind='over', th=0.0,   y1=0.0,  y2=0.0,  out=0.00, w=2.70, over=5.60),
    '军持':     None,
    '凤首壶':   dict(kind='c',    th=np.pi, y1=8.8,  y2=23.6, out=3.90, w=2.80, over=0.0),
    '鸡首壶':   dict(kind='c',    th=np.pi, y1=7.2,  y2=19.2, out=3.40, w=2.70, over=0.0),
}


def heights(name):
    """附加体竖向总占位（cm）：给 g28/g30 算 sc 与 y0 用。"""
    h = 0.0
    sp = SPOUT.get(name)
    if sp:
        h = max(h, sp['y2'] + sp['w2'] * 0.5)
    hd = HANDLE.get(name)
    if hd:
        if hd['kind'] == 'over':
            h = max(h, hd['over'])
        else:
            h = max(h, hd['y2'] + hd['w'] * 0.5)
    return h


def _bez(p0, p1, p2, t):
    return ((1 - t) ** 2) * p0 + 2 * (1 - t) * t * p1 + (t ** 2) * p2


def _spout_axis(name, sp, cx, y0, sc, ys, rs, ss, n=48):
    """流中心线（屏幕空间）+ 半宽。根部先在器壁上竖直起，再向外斜上 ——
    真实流不是一条直线接上去，根部有一段"贴壁"再转折。"""
    th = sp['th']
    r1 = float(np.interp(sp['y1'], ys, rs))
    x_rt = cx + np.cos(th) * 0.0 + (r1 - sp['w1'] * 0.55) * sc * np.sign(np.cos(th) or 1.0)
    # 根点：贴在器壁内侧一点，避免管与壁之间露缝
    P0 = np.array([x_rt, y0 - sp['y1'] * sc])
    # 梢点
    x_tip = cx + (r1 + sp['out']) * sc * np.sign(np.cos(th) or 1.0)
    P2 = np.array([x_tip, y0 - sp['y2'] * sc])
    # 控制点：先贴壁上行，再外扬
    P1 = np.array([x_rt + (x_tip - x_rt) * 0.34, y0 - (sp['y1'] + (sp['y2'] - sp['y1']) * 0.60) * sc])
    pts, hw = [], []
    for k in range(n + 1):
        t = k / n
        p = _bez(P0, P1, P2, t)
        pts.append(p)
        # 共享拓扑（学自 kundika-fused-topo）：
        # 根部膨大 30% 是"插了根管子"的画法。真做法是宽度由 0 长起 ——
        # s=0 时与器壁共点，p 段由壁面连续渐变到圆管。w = t^0.55 即此意。
        wq = 0.5 * (sp['w1'] + (sp['w2'] - sp['w1']) * t ** 0.70) * min(1.0, (t / 0.22) ** 0.65)
        hw.append(wq * sc)
    return pts, hw


def render_spout(img, name, cx, y0, sc, ss, ys, rs, body, sp=None):
    """锥管画笔：沿中心线分条带上色（横向着色 = 管面的圆）。"""
    sp = sp or SPOUT.get(name)
    if sp is None:
        return
    th = sp['th']
    sgn = 1.0 if np.cos(th) >= 0 else -1.0
    pts, hw = _spout_axis(name, sp, cx, y0, sc, ys, rs, ss)
    M = 9
    # 管面横向明暗：0 左缘、M-1 右缘
    prof = np.array([0.62, 0.86, 1.06, 1.16, 1.10, 0.96, 0.80, 0.66, 0.56])[:M]
    if sgn < 0:
        prof = prof[::-1]
    # V 形汇聚谷：隆起取负号（内凹），把器身表面朝流根引过去。
    # 取正号外推会把"嘴"推到轮廓之外——看着融合顺滑，其实是悬空的。
    _p0 = pts[0]
    cv2.ellipse(img, (int(_p0[0] + sgn * sp['w1'] * sc * 0.10), int(_p0[1] - sp['w1'] * sc * 0.05)),
                (max(2, int(sp['w1'] * sc * 0.80)), max(2, int(sp['w1'] * sc * 0.30))),
                0, 200 if sgn > 0 else 340, 340 if sgn > 0 else 200,
                tuple(int(c * 0.66) for c in body[::-1]), max(2, int(sp['w1'] * sc * 0.16)), cv2.LINE_AA)
    for k in range(len(pts) - 1):
        for m in range(M):
            u0 = -1 + 2 * m / M
            u1 = -1 + 2 * (m + 1) / M
            q = np.array([[pts[k][0] + u0 * hw[k], pts[k][1]],
                          [pts[k][0] + u1 * hw[k], pts[k][1]],
                          [pts[k + 1][0] + u1 * hw[k + 1], pts[k + 1][1]],
                          [pts[k + 1][0] + u0 * hw[k + 1], pts[k + 1][1]]], np.int32)
            sh = prof[m] * (0.92 + 0.12 * np.sin(np.pi * k / max(1, len(pts) - 2)))
            col = tuple(int(min(255, c * sh)) for c in body[::-1])
            cv2.fillPoly(img, [q], col, cv2.LINE_8)
    # 梢口：斜切一个椭圆（cut）或鸟首（beak）
    p_end = pts[-1]
    w2 = hw[-1]
    ang = np.degrees(np.arctan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0]))
    if sp['tip'] == 'beak':
        # 凤首/鸡首：管口上缘挑出一个喙，用一个三角 + 圆眼
        beak = np.array([[p_end[0] - w2 * 1.5, p_end[1] - w2 * 0.2],
                         [p_end[0] + w2 * 2.6 * sgn, p_end[1] + w2 * 0.5],
                         [p_end[0] - w2 * 1.4, p_end[1] + w2 * 1.15]], np.int32)
        cv2.fillPoly(img, [beak], tuple(int(c * 0.80) for c in body[::-1]), cv2.LINE_8)
        cv2.circle(img, (int(p_end[0]), int(p_end[1] - w2 * 0.55)), max(1, int(w2 * 0.30)),
                   tuple(int(c * 0.42) for c in body[::-1]), -1, cv2.LINE_AA)
    else:
        cxp, cyp = int(p_end[0]), int(p_end[1])
        cv2.ellipse(img, (cxp, cyp), (max(2, int(w2 * 0.92)), max(1.5, int(w2 * 0.46))),
                    ang, 0, 360, tuple(int(c * 0.52) for c in body[::-1]), -1, cv2.LINE_AA)
        cv2.ellipse(img, (cxp, cyp), (max(2, int(w2 * 0.92)), max(1.5, int(w2 * 0.46))),
                    ang, 0, 360, tuple(int(c * 0.34) for c in body[::-1]), max(1, ss // 2), cv2.LINE_AA)


def render_handle(img, name, cx, y0, sc, ss, ys, rs, body, hd=None):
    hd = hd or HANDLE.get(name)
    if hd is None:
        return
    if hd['kind'] == 'over':
        _render_over(img, name, cx, y0, sc, ss, ys, rs, body, hd)
        return
    th = hd['th']
    sgn = 1.0 if np.cos(th) >= 0 else -1.0
    r1 = float(np.interp(hd['y1'], ys, rs))
    r2 = float(np.interp(hd['y2'], ys, rs))
    P0 = np.array([cx + (r1 - hd['w'] * 0.85) * sc * sgn, y0 - hd['y1'] * sc])
    P2 = np.array([cx + (r2 - hd['w'] * 0.85) * sc * sgn, y0 - hd['y2'] * sc])
    P1 = np.array([cx + (max(r1, r2) + hd['out']) * sc * sgn, y0 - (hd['y1'] + hd['y2']) * 0.5 * sc])
    n = 40
    pts = np.array([_bez(P0, P1, P2, k / n) for k in range(n + 1)])
    w = hd['w'] * sc
    for k in range(n):
        a, b = pts[k], pts[k + 1]
        d = b - a
        L = np.hypot(d[0], d[1]) or 1.0
        nrm = np.array([-d[1], d[0]]) / L * w * 0.5
        q = np.array([a + nrm, b + nrm, b - nrm, a - nrm], np.int32)
        cv2.fillPoly(img, [q], tuple(int(c * 0.94) for c in body[::-1]), cv2.LINE_8)
    # 中间一道受光脊
    cv2.polylines(img, [pts.astype(np.int32)], False,
                  tuple(int(min(255, c * 1.10)) for c in body[::-1]), max(1, int(w * 0.34)), cv2.LINE_AA)
    # 两端加粗成圆头（收尾圆润，不做挂钩）
    for P in (P0, P2):
        cv2.circle(img, (int(P[0]), int(P[1])), max(1, int(w * 0.46)),
                   tuple(int(c * 0.90) for c in body[::-1]), -1, cv2.LINE_AA)


def _render_over(img, name, cx, y0, sc, ss, ys, rs, body, hd):
    """提梁：跨顶的拱。三维上是半圆（x 方向跨度 = 口径），投影后是扁拱。"""
    rim_y = float(ys[-1])
    r_rim = float(rs[-1])
    a = r_rim * sc
    top = y0 - (rim_y + hd['over']) * sc
    base = y0 - rim_y * sc
    n = 56
    pts = []
    for k in range(n + 1):
        t = k / n
        ang = np.pi * t
        pts.append(np.array([cx - a * np.cos(ang), base - (base - top) * np.sin(ang)]))
    pts = np.array(pts)
    w = hd['w'] * sc
    for k in range(n):
        A, B = pts[k], pts[k + 1]
        d = B - A
        L = np.hypot(d[0], d[1]) or 1.0
        nrm = np.array([-d[1], d[0]]) / L * w * 0.5
        q = np.array([A + nrm, B + nrm, B - nrm, A - nrm], np.int32)
        # 拱的左右段受光不同：靠近中轴的最亮
        sh = 0.80 + 0.28 * np.sin(np.pi * (k / n))
        cv2.fillPoly(img, [q], tuple(int(c * sh) for c in body[::-1]), cv2.LINE_8)
    cv2.polylines(img, [pts.astype(np.int32)], False,
                  tuple(int(min(255, c * 1.10)) for c in body[::-1]), max(1, int(w * 0.30)), cv2.LINE_AA)


def wire_polys(name, ys, rs):
    """线框：流与柄的 3D 折线。流要四条母线 + 两圈，只给两条会读成"两根牙签"。"""
    out = []
    sp = SPOUT.get(name)
    if sp:
        th = sp['th']
        r1 = float(np.interp(sp['y1'], ys, rs))
        sn, cn = np.sin(th), np.cos(th)
        r2 = r1 + sp['out']
        def rix(t):
            return r1 + (r2 - r1) * (t ** 1.25)
        def wy(t):
            return 0.5 * (sp['w1'] + (sp['w2'] - sp['w1']) * t ** 0.70) * (1.0 + 0.30 * (1 - t) ** 2.5)
        def yy(t):
            return sp['y1'] + (sp['y2'] - sp['y1']) * t
        # 四条母线：切向 ±（管的左右）与径向 ±（管的上下）
        for sgn in (-1, 1):
            out.append([(rix(t / 16) * sn + sgn * wy(t / 16) * cn, yy(t / 16),
                         rix(t / 16) * cn - sgn * wy(t / 16) * sn) for t in range(17)])
            out.append([((rix(t / 16) + sgn * wy(t / 16)) * sn, yy(t / 16),
                         (rix(t / 16) + sgn * wy(t / 16)) * cn) for t in range(17)])
        # 梢口 + 根部各一圈
        for tt, n in ((1.0, 24), (0.02, 20)):
            circ = []
            for k in range(n + 1):
                a = k * 2 * np.pi / n
                rr = rix(tt) + wy(tt) * np.cos(a)
                circ.append((rr * sn + wy(tt) * np.sin(a) * cn, yy(tt),
                             rr * cn - wy(tt) * np.sin(a) * sn))
            out.append(circ)
    hd = HANDLE.get(name)
    if hd:
        if hd['kind'] == 'over':
            rim_y = float(ys[-1]); r_rim = float(rs[-1])
            for zz in (-1, 1):
                out.append([(-r_rim * np.cos(np.pi * k / 24),
                             rim_y + hd['over'] * np.sin(np.pi * k / 24),
                             zz * hd['w'] * 0.5) for k in range(25)])
            # 法向双线：z± 在正视里完全重合，等于只画了一条线
            for sgn in (-1, 1):
                ln = []
                for k in range(25):
                    ang = np.pi * k / 24
                    bx, by = -r_rim * np.cos(ang), rim_y + hd['over'] * np.sin(ang)
                    tx, ty = r_rim * np.sin(ang), hd['over'] * np.cos(ang)
                    L = np.hypot(tx, ty) or 1.0
                    ln.append((bx - sgn * hd['w'] * 0.5 * ty / L, by + sgn * hd['w'] * 0.5 * tx / L, 0.0))
                out.append(ln)
            for tt in (0.25, 0.5, 0.75):
                ang = np.pi * tt
                out.append([(-r_rim * np.cos(ang), rim_y + hd['over'] * np.sin(ang),
                             hd['w'] * 0.5 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 13)])
        else:
            th = hd['th']; sn, cn = np.sin(th), np.cos(th)
            r1 = float(np.interp(hd['y1'], ys, rs))
            r2 = float(np.interp(hd['y2'], ys, rs))
            for zz in (-1, 1):
                line = []
                for k in range(21):
                    t = k / 20
                    rr = r1 + (max(r1, r2) + hd['out'] - r1) * np.sin(np.pi * t) ** 0.85
                    yv = hd['y1'] + (hd['y2'] - hd['y1']) * t
                    line.append((rr * sn + zz * hd['w'] * 0.5 * cn, yv,
                                 rr * cn - zz * hd['w'] * 0.5 * sn))
                out.append(line)
            # 法向双线（外凸方向上下各一条），否则正视里只剩一条无宽度的曲线
            for sgn in (-1, 1):
                ln = []
                for k in range(21):
                    t = k / 20
                    rr = r1 + (max(r1, r2) + hd['out'] - r1) * np.sin(np.pi * t) ** 0.85
                    yv = hd['y1'] + (hd['y2'] - hd['y1']) * t
                    # 切向用差分近似
                    t2 = min(1.0, t + 0.02)
                    rr2 = r1 + (max(r1, r2) + hd['out'] - r1) * np.sin(np.pi * t2) ** 0.85
                    yv2 = hd['y1'] + (hd['y2'] - hd['y1']) * t2
                    tx, ty = (rr2 - rr) * sn, yv2 - yv
                    L = np.hypot(tx, ty) or 1.0
                    ln.append(((rr - sgn * hd['w'] * 0.5 * ty / L) * sn,
                               yv + sgn * hd['w'] * 0.5 * tx / L,
                               (rr - sgn * hd['w'] * 0.5 * ty / L) * cn))
                out.append(ln)
            # 中脊（外侧最凸的一条）+ 两端接口
            ridge = []
            for k in range(21):
                t = k / 20
                rr = r1 + (max(r1, r2) + hd['out'] - r1) * np.sin(np.pi * t) ** 0.85 + hd['w'] * 0.5
                ridge.append((rr * sn, hd['y1'] + (hd['y2'] - hd['y1']) * t, rr * cn))
            out.append(ridge)
            for yv in (hd['y1'], hd['y2']):
                rr = float(np.interp(yv, ys, rs)) - hd['w'] * 0.3
                out.append([(rr * sn + hd['w'] * 0.5 * cn * np.cos(a), yv,
                             rr * cn - hd['w'] * 0.5 * sn * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 11)])
    return out
