#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g48_normal_check —— 判据 v3：曲面法线夹角（内蕴量，不依赖参数化）

前两版为什么都不可信：
  v1 曲率      = 2sin/|p2-p0| —— 分母趋零处爆炸，而流根恰是位移趋零处；
  v2 母线转角  = 参数线转角 —— 依赖采样与参数化，改三次都停在 30~40，
                 因为它量的不是几何，是我怎么摆点。
只有曲面法线是内蕴量：两个曲面是不是同一个，看法线在接缝处是否重合。
"""
import sys, numpy as np
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import g28_suface as g
from g47_lip3 import (rootAt, rootC, spoutAt, r_at, bodyAt, TH0, Y0, WY, WTH, NR)

def n_body(y, th):
    h = 1e-3
    r1, r2 = r_at(y - h), r_at(y + h)
    rp = (r2 - r1) / (2*h)
    e_th = np.array([np.cos(th), 0.0, -np.sin(th)])
    e_y  = np.array([rp*np.sin(th), 1.0, rp*np.cos(th)])
    n = np.cross(e_th, e_y); n /= np.linalg.norm(n)
    # 朝外
    if n @ np.array([np.sin(th), 0, np.cos(th)]) < 0: n = -n
    return n

def n_spout(s, a, h=2e-3):
    ps = (spoutAt(s+h, a) - spoutAt(s-h, a)) / (2*h)
    ha = 3e-3
    pa = (spoutAt(s, a+ha) - spoutAt(s, a-ha)) / (2*ha)
    n = np.cross(ps, pa); nn = np.linalg.norm(n)
    if nn < 1e-9: return None
    return n/nn

rows = []
for k in range(48):
    a = -np.pi + 2*np.pi*k/48
    P0 = rootAt(a)
    yy = Y0 + WY*np.sin(a); th = TH0 + WTH*np.cos(a)
    nb = n_body(yy, th)
    for s_probe in (0.02, 0.06, 0.12, 0.25, 0.50):
        ns = n_spout(s_probe, a)
        if ns is None: continue
        ang = np.degrees(np.arccos(np.clip(abs(ns @ nb), -1, 1)))
        rows.append((s_probe, ang))
rows = np.array(rows)
print("曲面法线夹角（流管 vs 器壁，按 s 分档）:")
for s_probe in (0.02, 0.06, 0.12, 0.25, 0.50):
    m = rows[np.isclose(rows[:,0], s_probe)]
    if len(m): print("  s=%.2f   mean %5.1f°   max %5.1f°" % (s_probe, m[:,1].mean(), m[:,1].max()))
