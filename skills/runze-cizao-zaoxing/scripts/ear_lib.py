#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ear_lib —— 耳基元（附加体）的屏幕空间绘制。

回转体框架只有「截面×纵剖」，耳是第三维上的附加体，所以不进剖面、
不改渲染核心，而是在器身画完之后按 EAR 定义补画。

四种基元（坐标都在 render 的超采样空间）：
  tube   贯耳：颈部竖管，投影=圆角竖条+管口椭圆
  loop   环耳：椭圆环，内缘贴壁
  scroll S 耳：贝塞尔带 + 尾端内卷
  boss   铺首衔环：圆凸起 + 下悬活环

明暗统一取左上光：远离中线的外侧受光，靠壁一侧背光。
"""
import numpy as np
import cv2

BODY = (226, 218, 200)      # BGR，与 g28 的 body 一致

# 唯一来源：kind / 纵向区间 y1..y2 / 管径 w(cm) / 外撇 out(cm)
EAR = {
 '贯耳瓶':     dict(kind='tube',   y1=26.8, y2=32.6, w=1.95, out=0.10),
 '双耳瓶':     dict(kind='scroll', y1=23.0, y2=30.5, w=1.4, out=1.30),
 '螭耳瓶':     dict(kind='scroll', y1=20.5, y2=26.0, w=1.6, out=1.20),
 '象耳瓶':     dict(kind='boss',   y1=18.0, y2=27.0, w=2.4, out=0.30),
 '铺首衔环瓶': dict(kind='boss',   y1=15.5, y2=22.0, w=1.75, out=0.20),
 '抱月瓶·双耳': dict(kind='loop',  y1=20.5, y2=27.5, w=1.45, out=-0.15),
 '三足冲耳炉': dict(kind='upright', y1=16.9, y2=19.6, w=1.40, out=0.20),
}


def _shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def _cy(y, y0, sc):
    return y0 - y * sc


def _r_at(ys, rs, y):
    return float(np.interp(y, ys, rs))


def _bez(p, t):
    p = np.asarray(p, float)
    return ((1 - t) ** 3) * p[0] + 3 * ((1 - t) ** 2) * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]


def _upright(img, cx, cy1, cy2, side, w, ss, r_rim, sc):
    """立耳（冲耳）：口沿上竖起的小板。正视为窄竖条 + 顶部薄椭圆。cy1=下端(口沿)，cy2=上端。"""
    hw = w / 2.0 * sc                       # w 传的是 cm，必须乘 sc（乘 ss 会变成 1px 细线）
    xc = cx + side * (r_rim * sc - w * sc * 0.95)
    x0, x1 = int(round(xc - hw)), int(round(xc + hw))
    yt, yb = int(round(cy2)), int(round(cy1))
    for x in range(x0, x1 + 1):
        u = (x - x0) / max(1, (x1 - x0))
        k = 1.02 - 0.30 * u ** 1.6
        cv2.line(img, (x, yt), (x, yb), _shade(BODY, k), 1)
    # 耳是板，顶面朝上：一条亮线 + 薄椭圆
    cv2.ellipse(img, (int(round(xc)), yt), (int(hw), max(1, int(hw * 0.34))), 0, 0, 360,
                _shade(BODY, 1.06), -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(round(xc)), yt), (int(hw), max(1, int(hw * 0.34))), 0, 0, 360,
                (150, 143, 130), max(1, ss), cv2.LINE_AA)
    for xe in (x0, x1):
        cv2.line(img, (xe, yt), (xe, yb), (132, 125, 113), max(1, ss))
    # 耳根与口沿的接口：一道暗线，立耳才像"从口沿长出来"
    cv2.line(img, (x0, yb), (x1, yb), (118, 112, 100), max(1, ss))


def _tube(img, cy1, cy2, xc, w, ss):
    """贯耳：竖管。cy1=上端（口），cy2=下端。"""
    hw = w / 2.0
    x0, x1 = int(round(xc - hw)), int(round(xc + hw))
    yt, yb = int(round(cy1)), int(round(cy2))
    # 管身：左暗右亮（光从左上来，管右侧背光 → 取左亮右暗）
    for x in range(x0, x1 + 1):
        u = (x - x0) / max(1, (x1 - x0))          # 0 左 → 1 右
        k = 1.00 - 0.34 * u ** 1.8
        cv2.line(img, (x, yt), (x, yb), _shade(BODY, k), 1)
    # 管口：椭圆，内壁暗
    cxm = int(round(xc)); eh = max(2, int(hw * 0.80))
    cv2.ellipse(img, (cxm, yt), (int(hw), eh), 0, 0, 360, _shade(BODY, 1.02), -1, cv2.LINE_AA)
    cv2.ellipse(img, (cxm, yt + max(1, ss)), (int(hw * 0.62), max(1, int(eh * 0.62))), 0, 0,
                360, (118, 112, 101), -1, cv2.LINE_AA)
    cv2.ellipse(img, (cxm, yt), (int(hw), eh), 0, 0, 360, (150, 143, 130), max(1, ss), cv2.LINE_AA)
    # 下端与器的接缝
    cv2.line(img, (x0, yb), (x1, yb), _shade(BODY, 0.52), max(1, ss))
    # 外侧（远离中线那侧）轮廓线
    xe = x0 if xc > 0 else x1
    cv2.line(img, (xe, yt), (xe, yb), (146, 139, 127), max(1, ss))


def _loop(img, cx, cy1, cy2, side, w, ss):
    """环耳：椭圆环，内缘贴壁。"""
    cym = (cy1 + cy2) / 2.0
    hh = (cy2 - cy1) / 2.0
    hw = w * 0.52          # 环面朝左右，正视只看得到环的边：窄
    th = max(2, int(round(w * ss)))
    cxe = int(round(cx))
    # 外环（暗）+ 内亮线（受光）
    cv2.ellipse(img, (cxe, int(round(cym))), (int(hw), int(hh)), 0, 0, 360,
                _shade(BODY, 0.62), th, cv2.LINE_AA)
    cv2.ellipse(img, (cxe + int(side * -1 * w * 0.25), int(round(cym - hh * 0.10))),
                (int(hw * 0.92), int(hh * 0.94)), 0, 0, 360,
                _shade(BODY, 0.95), max(1, th // 2), cv2.LINE_AA)
    cv2.ellipse(img, (cxe, int(round(cym))), (int(hw), int(hh)), 0, 0, 360,
                (140, 133, 121), max(1, ss), cv2.LINE_AA)


def _scroll(img, cx, cy1, cy2, side, w, ss, out):
    """S 耳：颈→肩的贝塞尔带，尾端向内卷。cy1=上端，cy2=下端。"""
    xr1, xr2 = cx + side * out * 0.55, cx + side * out * 0.10
    xrm = cx + side * out * 1.45
    P = [(xr1, cy1), (xrm, cy1 + (cy2 - cy1) * 0.30),
         (xrm, cy1 + (cy2 - cy1) * 0.72), (xr2, cy2)]
    pts = np.array([_bez(P, t / 40.0) for t in range(41)], np.int32)
    th = max(2, int(round(w * ss)))
    cv2.polylines(img, [pts], False, _shade(BODY, 0.66), th, cv2.LINE_AA)
    off = int(max(1, round(w * ss * 0.28))) * (1 if side > 0 else -1)
    cv2.polylines(img, [np.array([[x - off, y - off // 2] for x, y in pts], np.int32)],
                  False, _shade(BODY, 1.02), max(1, th // 2), cv2.LINE_AA)
    cv2.polylines(img, [pts], False, (140, 133, 121), max(1, ss), cv2.LINE_AA)
    # 端头加粗成钩（不画内卷小圈：圈会在缩略图里读成"挂钩"，不像耳）
    for pt in (pts[0], pts[-1]):
        rr = max(2, int(w * 0.55 * ss))
        cv2.circle(img, (int(pt[0]), int(pt[1])), rr, _shade(BODY, 0.68), -1, cv2.LINE_AA)
        cv2.circle(img, (int(pt[0]), int(pt[1])), rr, (140, 133, 121), max(1, ss), cv2.LINE_AA)


def _boss(img, cx, cy1, cy2, side, w, ss):
    """铺首衔环：圆凸骨朵 + 中脊 + 两侧云头卷 + 下悬活环。

    缩略图级别不画眼鼻——画了就是表情包。真实铺首的辨识点是「圆凸 + 中线竖脊 + 两侧云头」，
    这三样在 40px 里也站得住。
    """
    r = max(3, int(w * ss))
    cxb, cyb = int(round(cx + side * w * 0.30)), int(round(cy1))
    # 圆凸：由外向内分档提亮（球面感）
    for i in range(r, 0, -1):
        u = i / float(r)
        k = 0.56 + 0.36 * (1 - u) ** 1.5
        cv2.circle(img, (cxb - int(r * 0.10 * (1 - u)), cyb - int(r * 0.10 * (1 - u))), i,
                   _shade(BODY, k), -1, cv2.LINE_AA)
    # 中脊（竖直浅槽）
    cv2.line(img, (cxb, cyb - int(r * 0.55)), (cxb, cyb + int(r * 0.62)),
             _shade(BODY, 0.72), max(1, int(r * 0.20)))
    # 云头两卷：从中心向左右上卷的小弧
    for sgn in (-1, 1):
        cv2.ellipse(img, (cxb + sgn * int(r * 0.58), cyb - int(r * 0.30)),
                    (max(1, int(r * 0.30)), max(1, int(r * 0.36))),
                    0, 200 if sgn > 0 else -20, 340 if sgn > 0 else 160,
                    _shade(BODY, 0.70), max(1, int(r * 0.16)), cv2.LINE_AA)
    # 下缘衔口（挂环的孔）
    cv2.ellipse(img, (cxb, cyb + int(r * 0.82)), (max(1, int(r * 0.30)), max(1, int(r * 0.16))),
                0, 0, 360, (110, 104, 94), -1, cv2.LINE_AA)
    cv2.circle(img, (cxb, cyb), r, (138, 131, 119), max(1, ss), cv2.LINE_AA)
    # 活环：挂在衔口上，环径按凸起定，不再外扩
    rh, rw = int(r * 1.12), int(r * 0.70)
    cyt = cyb + int(r * 0.86) + rh - max(2, int(r * 0.54))
    th = max(2, int(round(w * ss * 0.34)))
    cv2.ellipse(img, (cxb, cyt), (rw, rh), 0, 0, 360, _shade(BODY, 0.60), th, cv2.LINE_AA)
    cv2.ellipse(img, (cxb, cyt), (rw, rh), 0, 0, 360, (136, 129, 117), max(1, ss), cv2.LINE_AA)


def draw(img, name, cx, y0, sc, ss, ys, rs, ear):
    """在器身之上补画左右一对耳。cx/y0/sc 与 g28 的 render 同空间（超采样像素）。"""
    kind = ear['kind']
    y1, y2, w, out = ear['y1'], ear['y2'], ear['w'], ear['out']
    for side in (-1, 1):
        if kind == 'tube':
            r = _r_at(ys, rs, 0.5 * (y1 + y2))
            xc = cx + side * (r * sc + out * sc)
            _tube(img, _cy(y2, y0, sc), _cy(y1, y0, sc), xc, w * sc, ss)
        elif kind == 'loop':
            r = _r_at(ys, rs, y1)          # 按耳的下端（此处器最宽）定位，下端才贴壁
            xc = cx + side * (r * sc + out * sc + w * sc * 0.46)
            _loop(img, xc, _cy(y2, y0, sc), _cy(y1, y0, sc), side, w * sc, ss)
        elif kind == 'scroll':
            r = _r_at(ys, rs, y2)
            xc = cx + side * r * sc
            _scroll(img, xc, _cy(y2, y0, sc), _cy(y1, y0, sc), side, w * sc, ss, out * sc)
        elif kind == 'upright':
            r = _r_at(ys, rs, min(y1, y2))
            _upright(img, cx, _cy(min(y1, y2), y0, sc), _cy(max(y1, y2), y0, sc), side, w, ss, r, sc)
        elif kind == 'boss':
            r = _r_at(ys, rs, y2)
            xc = cx + side * r * sc
            _boss(img, xc, _cy(y2, y0, sc), _cy(y1, y0, sc), side, w * sc, ss)


# ---------------------------------------------------------------- 线框
def wire_polys(name, ys, rs, ear, seg=28):
    """耳的 3D 折线（供 g30 线框图用）。全部贴在器的最宽侧平面附近，
    这样 proj() 一转就自然跟着转，不用另写一套透视。"""
    kind = ear['kind']
    y1, y2, w, out = ear['y1'], ear['y2'], ear['w'], ear['out']
    polys = []
    for side in (-1, 1):
        if kind == 'tube':
            r = _r_at(ys, rs, 0.5 * (y1 + y2))
            xc = side * (r + out)
            hw = w / 2.0
            polys.append([(xc - hw, y1, 0), (xc - hw, y2, 0), (xc + hw, y2, 0), (xc + hw, y1, 0), (xc - hw, y1, 0)])
            polys.append([(xc + hw * np.cos(2 * np.pi * i / seg), y2, hw * np.sin(2 * np.pi * i / seg))
                          for i in range(seg + 1)])
        elif kind == 'loop':
            r = _r_at(ys, rs, y1)
            xc = side * (r + out)
            hh, hw = (y2 - y1) / 2.0, w * 0.52
            yc = (y1 + y2) / 2.0
            polys.append([(xc, yc + hh * np.cos(2 * np.pi * i / seg), hw * np.sin(2 * np.pi * i / seg))
                          for i in range(seg + 1)])
            polys.append([(xc, yc + hh * 0.78 * np.cos(2 * np.pi * i / seg), hw * 0.62 * np.sin(2 * np.pi * i / seg))
                          for i in range(seg + 1)])
        elif kind == 'scroll':
            r = _r_at(ys, rs, y2)
            xr = side * (r + out * 0.1)
            xm = side * (r + out * 1.45)
            P = [(side * (_r_at(ys, rs, y2) + out * 0.55), y2), (xm, y2 + (y1 - y2) * 0.30),
                 (xm, y2 + (y1 - y2) * 0.72), (xr, y1)]
            polys.append([(_bez(P, i / 34.0)[0], _bez(P, i / 34.0)[1], 0.0) for i in range(35)])
        elif kind == 'upright':
            r = _r_at(ys, rs, min(y1, y2))
            xc = side * (r - w * 0.95)
            polys.append([(xc - w / 2, y1, 0), (xc - w / 2, y2, 0), (xc + w / 2, y2, 0), (xc + w / 2, y1, 0), (xc - w / 2, y1, 0)])
        elif kind == 'boss':
            r = _r_at(ys, rs, y2)
            xc = side * (r + out)
            rr = w * 0.95
            polys.append([(xc, y1 + rr * np.cos(2 * np.pi * i / seg), rr * np.sin(2 * np.pi * i / seg))
                          for i in range(seg + 1)])
            rh, rw = rr * 1.10, rr * 0.70
            yc = y1 - rr * 0.86 - rh + rr * 0.54
            polys.append([(xc, yc + rh * np.cos(2 * np.pi * i / seg), rw * np.sin(2 * np.pi * i / seg))
                          for i in range(seg + 1)])
    return polys
