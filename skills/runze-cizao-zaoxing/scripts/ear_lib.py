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
 '贯耳瓶':     dict(kind='tube',   y1=27.4, y2=31.8, w=1.95, out=1.05),
 '双耳瓶':     dict(kind='scroll', y1=23.0, y2=30.5, w=1.4, out=1.30),
 '螭耳瓶':     dict(kind='scroll', y1=20.5, y2=26.0, w=1.6, out=1.20),
 '象耳瓶':     dict(kind='boss',   y1=18.0, y2=27.0, w=2.4, out=0.30),
 '铺首衔环瓶': dict(kind='beast',  y1=15.5, y2=22.0, w=1.30, out=0.50),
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


def _tube(img, cy1, cy2, xc, w, ss, out_px=0.0):
    """贯耳：竖管。cy1=上端（口），cy2=下端。"""
    hw = w / 2.0
    x0, x1 = int(round(xc - hw)), int(round(xc + hw))
    yt, yb = int(round(cy1)), int(round(cy2))
    cxm = int(round(xc))
    # ---- 0. 耳投在器身上的淡影（光自左上，影落右下）。先影后管，管不被自己压暗
    pad = int(hw * 2.6) + 2
    y0_, y1_ = max(0, yt - pad), min(img.shape[0], yb + pad * 2)
    x0_, x1_ = max(0, x0 - pad), min(img.shape[1], x1 + pad * 2)
    if y1_ > y0_ and x1_ > x0_:
        m = np.zeros((y1_ - y0_, x1_ - x0_), np.uint8)
        cv2.ellipse(m, (int((x1_ - x0_) * 0.5 + hw * 0.60), int((y1_ - y0_) * 0.54)),
                    (int(hw * 1.10), int((yb - yt) * 0.55)), 0, 0, 360, 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), max(1.6, hw * 0.72)).astype(np.float32) / 255.0 * 0.30
        sub = img[y0_:y1_, x0_:x1_].astype(np.float32)
        img[y0_:y1_, x0_:x1_] = (sub * (1 - m[..., None])).astype(np.uint8)

    # ---- 1. 管身：逐行画，宽度随 y 向下外扩 —— 根部自然摊进器壁，不另画"垫片"
    nh = max(1, yb - yt)
    side = 1 if xc > img.shape[1] * 0.5 else -1   # 耳在器轴哪一侧
    for yy in range(yt, yb + 1):
        t = (yy - yt) / nh
        ww = hw * (1.0 + 0.10 * t ** 3.0)          # 管身：细微喇叭
        # 管根朝壁面张开：内侧扩到 (out+管半径)，与器壁相交处自然收住
        grow = max(0.0, out_px - hw) * t ** 2.2
        xa = cxm - ww - (grow if side > 0 else 0.0)
        xb = cxm + ww + (grow if side < 0 else 0.0)
        ia, ib = int(round(xa)), int(round(xb))
        for x in range(ia, ib + 1):
            u = min(1.0, max(0.0, 0.5 + (x - cxm) / max(1e-3, 2.0 * hw)))
            if u < 0.32:
                k = 0.90 + 0.20 * (u / 0.32)
            elif u < 0.44:
                k = 1.10                            # 最亮带
            elif u < 0.86:
                k = 1.10 - 0.48 * ((u - 0.44) / 0.42)
            else:
                k = 0.62 + 0.32 * ((u - 0.86) / 0.14)
            # 根部最后 20%：逐渐压暗，直接融进壁面（好泥接是看不出来的）
            if t > 0.72:                            # 贴壁区压暗，融进壁面
                k *= 1.0 - 0.26 * ((t - 0.72) / 0.28)
            img[yy, x] = _shade(BODY, k)

    # ---- 2. 管口三层：唇（亮）／壁厚／内腔（深暗，读作"通"）
    eh = max(3, int(hw * 0.74))
    cv2.ellipse(img, (cxm, yt), (int(hw), eh), 0, 0, 360, _shade(BODY, 1.14), -1, cv2.LINE_AA)
    iw, ih = max(2, int(hw * 0.60)), max(2, int(eh * 0.60))
    cv2.ellipse(img, (cxm, yt + max(1, ss // 2)), (iw, ih), 0, 0, 360, (74, 70, 64), -1, cv2.LINE_AA)
    # 内腔上沿一线微反光（管腔深处仍有一点光，不是纯黑洞）
    cv2.ellipse(img, (cxm - int(iw * 0.10), yt + max(1, int(ih * 0.40))),
                (max(1, int(iw * 0.62)), max(1, int(ih * 0.26))), 0, 180, 360,
                (104, 99, 91), -1, cv2.LINE_AA)
    cv2.ellipse(img, (cxm, yt + max(1, ss // 2)), (iw, ih), 0, 0, 360, (128, 122, 112), max(1, ss), cv2.LINE_AA)
    cv2.ellipse(img, (cxm, yt), (int(hw), eh), 0, 0, 360, (150, 143, 130), max(1, ss), cv2.LINE_AA)

    # ---- 3. 根部：不画接缝。管子下来变宽、变暗、直接没入壁面即为"抹平"
    #      （真器耳根几乎看不出交界，画线反而是破绽；只保留底部极浅的一条影）
    cv2.ellipse(img, (cxm, yb + max(1, int(hw * 0.02))), (int(hw * 0.96), max(2, int(hw * 0.20))),
                0, 30, 150, _shade(BODY, 0.84), max(1, ss), cv2.LINE_AA)

    # ---- 4. 两侧轮廓线（外侧暗、贴壁侧更暗）
    cv2.line(img, (x0, yt + max(1, ss)), (x0, yb), (146, 139, 127), max(1, ss), cv2.LINE_AA)
    cv2.line(img, (x1, yt + max(1, ss)), (x1, yb), (134, 127, 116), max(1, ss), cv2.LINE_AA)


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
    # 不画硬描边：铺首边缘是没入壁面的，一圈硬轮廓立刻读成"贴上去的圆盘"。
    # 改为在鼓包下缘压一道极淡的接触影，让"鼓"由明暗自己说
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.circle(m, (cxb + int(r * 0.16), cyb + int(r * 0.30)), int(r * 1.12), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(1.6, r * 0.34)).astype(np.float32) / 255.0 * 0.22
    img[:] = (img.astype(np.float32) * (1 - m[..., None])).astype(np.uint8)
    # 活环：挂在衔口上，环径按凸起定，不再外扩
    rh, rw = int(r * 1.12), int(r * 0.70)
    cyt = cyb + int(r * 0.86) + rh - max(2, int(r * 0.54))
    th = max(2, int(round(w * ss * 0.34)))
    cv2.ellipse(img, (cxb, cyt), (rw, rh), 0, 0, 360, _shade(BODY, 0.60), th, cv2.LINE_AA)
    cv2.ellipse(img, (cxb, cyt), (rw, rh), 0, 0, 360, (136, 129, 117), max(1, ss), cv2.LINE_AA)


# ---------------------------------------------------------------- 深度遮回
def occlude(img, base, cx, y0, sc, ys, rs, cxb, cyb, R, z_surf, band=0.15):
    """逐像素比 z：器壁在前的部分从 base 贴回。

    z_surf(px, py) -> 附加体表面在该像素的 z（cm，朝观察者为正）。
    过渡带 band(cm) 很重要：硬边界读成"被切了一刀"，渐变才像被壁吞进去。
    """
    x_lo, x_hi = max(0, cxb - R - 2), min(img.shape[1], cxb + R + 3)
    y_lo, y_hi = max(0, cyb - R - 2), min(img.shape[0], cyb + R + 3)
    for py in range(y_lo, y_hi):
        y_cm = (y0 - py) / sc
        rw = _r_at(ys, rs, y_cm)
        for px in range(x_lo, x_hi):
            x_cm = (px - cx) / sc
            if abs(x_cm) >= rw:
                continue                      # 在轮廓外：器壁不挡
            z_wall = (max(0.0, rw * rw - x_cm * x_cm)) ** 0.5
            a = min(1.0, max(0.0, (z_wall - z_surf(px, py) + band) / (2 * band)))
            if a > 0.0:
                img[py, px] = (img[py, px] * (1 - a) + base[py, px] * a).astype(np.uint8)


# ---------------------------------------------------------------- 兽首
def relief(img, cx, cy, RX, RY, bumps, blade=0.52, base=0.54, gain=0.62, edge=None):
    """高度场浮雕：不画任何线，让曲面在单光源下自己生出明暗交界线。

    bumps: [(u, v, su, sv, amp)] —— 归一化坐标下的高斯凸起，amp<0 为凹。
    光与器身同一个 L（左上），所以浮雕读起来属于同一件器。

    「圆就是线的极致」：一个球冠的明暗交界线本身就是最准确的形，
    再往上贴五官只会把它毁成表情包。骨相全交给高度场。
    """
    x0 = max(0, int(cx - RX * 1.7)); x1 = min(img.shape[1], int(cx + RX * 1.7))
    y0 = max(0, int(cy - RY * 1.7)); y1 = min(img.shape[0], int(cy + RY * 1.7))
    if x1 <= x0 or y1 <= y0:
        return
    ys_, xs_ = np.mgrid[y0:y1, x0:x1]
    u = (xs_ - cx) / RX; v = (ys_ - cy) / RY
    rr = np.sqrt(u * u + v * v)
    # 外轮廓：椭圆是"面模"的根源。给 edge 就换成按纵向半宽插值的盾形，
    # 额角外扩、颧骨最宽、下颌收窄 —— 轮廓本身先有了骨相，明暗才有处落
    if edge is not None:
        vd, wd = edge
        we = np.interp(v, vd, wd)
        # 分段线性会让脸缘出折线台阶：沿纵向做一次高斯平滑，边缘才连续
        if we.ndim == 2:
            k = np.exp(-0.5 * (np.arange(-6, 7) / 2.6) ** 2); k /= k.sum()
            wp = np.pad(we, ((6, 6), (0, 0)), mode='edge')   # 沿行方向补边，valid 卷积后行数还原
            we = np.apply_along_axis(lambda c: np.convolve(c, k, 'valid'), 0, wp)   # 沿纵向平滑（axis=0），不是横向
        re = np.abs(u) / np.maximum(we, 1e-3)        # 归一化到边界：1 正好在边上
    else:
        re = rr
    H = 1.35 * np.exp(-(re ** 2) / 1.15)            # 基底球冠
    for dx, dy, su, sv, amp in bumps:
        H += amp * np.exp(-(((u - dx) / su) ** 2 + ((v - dy) / sv) ** 2))
    H *= np.clip((1.18 - re) / 0.30, 0, 1)          # 边缘切平 → 脸缘自然收住
    gy, gx = np.gradient(H)          # 注意：对像素索引求导，须乘回转半径才回到 dH/du 量纲
    nx, ny, nz = -gx * RX * blade, -gy * RY * blade, np.ones_like(H)
    nrm = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / nrm, ny / nrm, nz / nrm
    L = np.array([-0.42, 0.52, 0.74]); L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sh = base + gain * lam
    col = np.clip(np.array(BODY)[None, None, :] * sh[..., None], 0, 255).astype(np.uint8)
    # 不用硬遮罩（硬切会出现台阶）：按 re 做 alpha 过渡，边缘自己融进壁面
    a = np.clip((1.12 - re) / 0.26, 0, 1)[..., None]
    sub = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (sub * (1 - a) + col.astype(np.float32) * a).astype(np.uint8)


# 兽面轮廓：不是圆。额角外扩 → 颧骨最宽 → 下颌收 → 口下收尖
BEAST_EDGE = (
    np.array([-1.06, -0.92, -0.76, -0.58, -0.40, -0.18, 0.06, 0.30, 0.52, 0.72, 0.90, 1.06]),
    np.array([0.46, 0.76, 0.96, 0.90, 0.84, 0.96, 1.10, 1.06, 0.92, 0.74, 0.48, 0.18]),
)

# 兽面骨相：额脊／眉弓／眼窝／鼻梁／蒜头／颧／口／颌
BEAST = [
    (0.00, -0.62, 0.55, 0.30, 0.46),    # 额脊
    (-0.36, -0.34, 0.30, 0.16, 0.42),   # 眉弓 左
    (0.36, -0.34, 0.30, 0.16, 0.42),    # 眉弓 右
    (-0.34, -0.06, 0.23, 0.17, -0.34),  # 眼窝 左
    (0.34, -0.06, 0.23, 0.17, -0.34),   # 眼窝 右
    (0.00, 0.02, 0.13, 0.34, 0.34),     # 鼻梁
    (0.00, 0.30, 0.24, 0.16, 0.50),     # 蒜头鼻
    (-0.66, 0.06, 0.24, 0.28, 0.30),    # 颧 左
    (0.66, 0.06, 0.24, 0.28, 0.30),     # 颧 右
    (0.00, 0.52, 0.50, 0.11, -0.42),    # 口（横长凹槽）
    (0.00, 0.74, 0.34, 0.14, 0.40),     # 下颌
    (-0.44, 0.50, 0.12, 0.10, 0.34),    # 口角 左
    (0.44, 0.50, 0.12, 0.10, 0.34),     # 口角 右
]


def _beast(img, cx, cy1, cy2, side, w, ss):
    """兽首衔环：脸是高度场，环是真几何。"""
    r = max(7, int(w * ss))
    cxb = int(round(cx + side * w * 0.30)); cyb = int(round(cy1))
    # edge=BEAST_EDGE 暂不启用：盾形轮廓已实现（edge 参数），但纵向半宽插值
    # 在边缘留下横向层阶，查因未清。宁可先给干净的圆轮廓，也不上带瑕疵的脸。
    relief(img, cxb, cyb, int(r * 1.30), int(r * 1.02), BEAST)
    # 衔口：口下一个深孔
    cv2.ellipse(img, (cxb, cyb + int(r * 0.80)), (max(1, int(r * 0.22)), max(1, int(r * 0.11))),
                0, 0, 360, (100, 95, 87), -1, cv2.LINE_AA)
    # 活环
    rh, rw2 = int(r * 0.92), int(r * 0.46)
    cyt = cyb + int(r * 0.84) + rh - max(2, int(r * 0.42))
    th = max(2, int(round(w * ss * 0.30)))
    cv2.ellipse(img, (cxb, cyt), (rw2, rh), 0, 0, 360, _shade(BODY, 0.56), th, cv2.LINE_AA)
    cv2.ellipse(img, (cxb, cyt), (rw2, rh), 0, 0, 360, (132, 125, 113), max(1, ss), cv2.LINE_AA)


def draw(img, name, cx, y0, sc, ss, ys, rs, ear):
    """在器身之上补画左右一对耳。cx/y0/sc 与 g28 的 render 同空间（超采样像素）。"""
    kind = ear['kind']
    y1, y2, w, out = ear['y1'], ear['y2'], ear['w'], ear['out']
    for side in (-1, 1):
        if kind == 'tube':
            r = _r_at(ys, rs, 0.5 * (y1 + y2))
            xc = cx + side * (r * sc + out * sc)
            _tube(img, _cy(y2, y0, sc), _cy(y1, y0, sc), xc, w * sc, ss, out * sc)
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
        elif kind in ('boss', 'beast'):
            r = _r_at(ys, rs, y2)
            xc = cx + side * (r * sc + out * sc)
            cyp = _cy(y2, y0, sc)
            base = img.copy()                     # 器身备份
            if kind == 'boss':
                _boss(img, xc, cyp, _cy(y1, y0, sc), side, w * sc, ss)
            else:
                _beast(img, xc, cyp, _cy(y1, y0, sc), side, w * sc, ss)
            R = max(3, int(w * sc * ss))
            cxb = int(round(xc + side * w * sc * 0.30)); cyb = int(round(cyp))
            occlude(img, base, cx, y0, sc, ys, rs, cxb, cyb, R,
                    lambda px, py, _R=R, _cxb=cxb, _cyb=cyb, _o=out:
                        _o + (max(0.0, _R * _R - (px - _cxb) ** 2 - (py - _cyb) ** 2)) ** 0.5 / sc)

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
