# -*- coding: utf-8 -*-
"""hulu_profile.py · 葫芦器形实测与饱满化

借 zhiqi-shangxiang/adapt_v13.py 的「逐行取边 → r(f)」思路：
线描图为白底深线，内部为白，故不走 GrabCut，直接以墨线左右极值当外轮廓。

输出：
  - 实测 r(f) 48 点（归一化 r/H）
  - 关键量：底径、下肚径及其高度、腰径腰位、上肚径及其高度、口径
  - 鼓度 s = 2R/h_seg（球的球段 s≈1，瘦长器 <0.85）
  - 与理想椭圆的偏差
"""
import json, math, sys
import numpy as np, cv2

PHI = (1 + 5 ** 0.5) / 2
REF = '/home/user/.doubao/agent_mode/workspace/.sessions/38459349869194242/attachments/attachment_1796889972_0'


def outline(path):
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    h, w = im.shape
    if h > 1600:
        s = 1600.0 / h
        im = cv2.resize(im, (int(w * s), 1600), interpolation=cv2.INTER_AREA)
        h, w = im.shape
    ink = (im < 140).astype(np.uint8)
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    # 取最大连通域（器身外轮廓 + 内部白底，构成一个环）
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = (lab == k).astype(np.uint8)
    L = np.full(h, np.nan); R = np.full(h, np.nan)
    for y in range(h):
        xs = np.where(m[y] > 0)[0]
        if len(xs) < 4:
            continue
        L[y], R[y] = xs.min(), xs.max()
    # 去掉细柄/卷须：只留宽度 ≥ 全幅最大宽 12% 的连续段（器身）
    wd = (R - L)
    keep = wd > 0.12 * np.nanmax(wd)
    idx = np.where(keep)[0]
    segs = np.split(idx, np.where(np.diff(idx) > 4)[0] + 1)
    seg = max(segs, key=len)
    L[:seg[0]] = np.nan; R[:seg[0]] = np.nan
    L[seg[-1] + 1:] = np.nan; R[seg[-1] + 1:] = np.nan
    ys = np.where(~np.isnan(L))[0]
    return L, R, ys


def analyse(path):
    L, R, ys = outline(path)
    y0, y1 = int(ys.min()), int(ys.max())
    rad = (R - L) / 2.0
    cx = np.nanmedian((L + R) / 2)
    Hpx = y1 - y0
    f = (np.arange(len(rad)) - y0) / Hpx          # 0=顶(口) 1=底
    fs = np.linspace(0.001, 0.999, 200)
    rr = np.interp(fs, f[~np.isnan(rad)], rad[~np.isnan(rad)])
    rr = cv2.GaussianBlur(rr.reshape(-1, 1), (1, 9), 0).ravel()
    rh = rr / Hpx                                  # r/H
    rmax = rh.max()
    # 找腰：上肚峰与本肚峰之间的极小
    pk = [i for i in range(3, len(rh) - 3) if rh[i] > rh[i - 1] and rh[i] >= rh[i + 1]]
    pk = sorted(sorted(pk, key=lambda i: -rh[i])[:4])
    if len(pk) >= 2:
        ia, ib = pk[0], pk[-1]
        ilo = ia + int(np.argmin(rh[ia:ib]))
    else:
        ia, ib, ilo = int(np.argmax(rh[:len(rh) // 2])), int(np.argmax(rh)), int(len(rh) * .55)
    waist = float(rh[ilo]); f_waist = float(fs[ilo])
    lower_R, upper_R = float(rh[ib]), float(rh[ia])
    # 段高（以腰为界）
    h_low = (1.0 - f_waist)          # 腰到下，单位 H
    h_up = f_waist                   # 口到腰
    s_low = 2 * lower_R / h_low
    s_up = 2 * upper_R / h_up
    # 椭圆拟合（下肚）
    seg = (fs >= f_waist) & (fs <= 0.995)
    yy, rr2 = fs[seg], rh[seg]
    A = np.stack([yy ** 2, yy, np.ones_like(yy)], 1)
    cu, *_ = np.linalg.lstsq(A, rr2 ** 2, rcond=None)   # r^2 = a y^2 + b y + c
    fit = np.sqrt(np.clip(cu[0] * yy ** 2 + cu[1] * yy + cu[2], 0, None))
    res = float(np.abs(fit - rr2).mean() / lower_R)
    return dict(fs=fs.tolist(), rh=rh.tolist(), rmax=float(rmax),
                f_waist=f_waist, waist=waist, lower_R=lower_R, upper_R=upper_R,
                h_low=float(h_low), h_up=float(h_up), s_low=float(s_low), s_up=float(s_up),
                ell_res=res,
                R_over_H=float(lower_R), waist_over_R=float(waist / lower_R),
                up_over_low=float(upper_R / lower_R), open_ratio=float(rh[0] / lower_R))


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else REF
    d = analyse(p)
    json.dump(d, open('葫芦_实测剖面.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else '…') for k, v in d.items()},
                     ensure_ascii=False))
    print('φ 校验  上肚/下肚 %.3f（1/φ=0.618）  腰/上肚 %.3f（0.618）  腰位 %.3f'
          % (d['up_over_low'], d['waist'] / d['upper_R'], d['f_waist']))
    print('鼓度 下肚 %.3f  上肚 %.3f   （球段=1.0，>0.90 视为饱满）' % (d['s_low'], d['s_up']))
