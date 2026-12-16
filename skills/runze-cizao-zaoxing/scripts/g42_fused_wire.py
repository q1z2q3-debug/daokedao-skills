#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g42_fused_wire —— 军持流根：共享拓扑线框（学自 kundika-fused-topo）

三件事，其余都是细节：
  1. 主体在参数域 (y, θ) 上挖椭圆洞，洞内线段整段跳过 → 出现真正的缺口；
  2. 洞的 4-邻域边界点按椭圆极角排序 → root[]，直接引用主体顶点，不复制；
  3. 流管母线从 rootAt(α) 出发，w=s^0.8，s=0 时与主体共点 → 没有接缝。
"""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import g28_suface as g

W, Hh = 1180, 760
BG = (246, 243, 236); INK = (60, 56, 48); DIM = (176, 170, 158)
NODE = (58, 92, 138); HI = (36, 70, 120)

d, ys, rs = g.load('军持')
H = float(ys.max()); Rm = float(rs.max())

Y0 = 12.4              # 洞中心：肩腹之间
TH0 = 0.0              # 朝向观察者
WY, WTH = 1.35, 0.52   # 洞的纵向 / 环向半轴
NY, NT = 54, 64        # 主体网格
Y_A, Y_B = 6.0, 17.0   # 只画这一段的网格（局部特写）

def r_at(y):
    return float(np.interp(y, ys, rs))

def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi

# ---------------- 主体网格 + 洞 ----------------
hs = np.linspace(Y_A, Y_B, NY)
body = np.zeros((NY, NT, 3)); hole = np.zeros((NY, NT), bool)
for i, y in enumerate(hs):
    r = r_at(y)
    for j in range(NT):
        th = 2 * np.pi * j / NT
        body[i, j] = [r * np.sin(th), y, r * np.cos(th)]   # x, y, z
        hole[i, j] = (wrap(th - TH0) / WTH) ** 2 + ((y - Y0) / WY) ** 2 < 1.0

# ---------------- 共享节点环 ----------------
bd = []
for i in range(NY):
    for j in range(NT):
        if not hole[i, j]:
            continue
        nb = [hole[(i + 1) % NY, j], hole[(i - 1) % NY, j],
              hole[i, (j + 1) % NT], hole[i, (j - 1) % NT]]
        if not all(nb):
            bd.append((np.arctan2((hs[i] - Y0) / WY, wrap(2*np.pi*j/NT - TH0) / WTH), i, j))
bd.sort()
root = np.array([body[o[1], o[2]] for o in bd])
alphas = np.array([o[0] for o in bd])
NR = len(root); rootC = root.mean(0)

def rootAt(a):
    a = a if a <= np.pi else a - 2 * np.pi
    idx = 0
    while idx < NR and alphas[idx] < a:
        idx += 1
    j0, j1 = (idx - 1) % NR, idx % NR
    a0, a1 = alphas[j0], alphas[j1]
    if a1 < a0: a1 += 2 * np.pi
    x = a if a >= a0 else a + 2 * np.pi
    f = min(1.0, max(0.0, (x - a0) / (a1 - a0)))
    return root[j0] * (1 - f) + root[j1] * f

# ---------------- 流管：从共享节点长出来 ----------------
EL = np.radians(38)
dv = np.array([np.cos(EL), np.sin(EL), 0.0])
uv = np.array([-dv[1], dv[0], 0.0]); vv = np.array([0, 0, 1.0])
L = 5.6; RISE = 2.1
RR, TR = 1.45, 0.82
svals = np.concatenate([1 - (1 - np.linspace(0, 1, 16)) ** 2.2,
                        0.90 + np.linspace(0, 1, 22) * 0.10])
svals = np.unique(svals)

def spoutAt(s, a):
    C = rootC + dv * L * s + np.array([0, RISE * s * s, 0])
    rad = RR - (RR - TR) * s
    tgt = C + rad * (np.cos(a) * vv + np.sin(a) * uv)
    w = s ** 0.8
    return rootAt(a) * (1 - w) + tgt * w

# ---------------- 投影 ----------------
sc = 30.0
cx = W * 0.33; cy = Hh * 0.80

def P(p):
    return (cx + p[0] * sc, cy - p[1] * sc), p[2]

img = np.zeros((Hh, W, 3), np.uint8); img[:] = BG

def seg(a, b, col, th=1, dash=False):
    (p, za), (q, zb) = P(a), P(b)
    if dash or (za + zb) / 2 < 0:
        n = max(2, int(np.hypot(q[0]-p[0], q[1]-p[1]) / 7))
        for k in range(0, n, 2):
            t0, t1 = k / n, min(1, (k + 1) / n)
            cv2.line(img, (int(p[0]+(q[0]-p[0])*t0), int(p[1]+(q[1]-p[1])*t0)),
                     (int(p[0]+(q[0]-p[0])*t1), int(p[1]+(q[1]-p[1])*t1)), col, th, cv2.LINE_AA)
    else:
        cv2.line(img, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), col, th, cv2.LINE_AA)

# 主体纬线：洞内整段跳过
for i in range(0, NY, 2):
    for j in range(NT):
        j2 = (j + 1) % NT
        if hole[i, j] and hole[i, j2]:
            continue
        seg(body[i, j], body[i, j2], DIM, 1)
# 主体经线
for j in range(0, NT, 2):
    for i in range(NY - 1):
        if hole[i, j] and hole[i + 1, j]:
            continue
        seg(body[i, j], body[i + 1, j], DIM, 1)

# 流管母线：从共享节点出发
for k in range(120):
    a = 2 * np.pi * k / 120
    pts = [spoutAt(s, a) for s in svals]
    for m in range(len(pts) - 1):
        seg(pts[m], pts[m + 1], INK, 1)

# 截面环（稀疏几圈 + 末端加密）
for s in list(svals[::3]) + [svals[-1]]:
    a = np.linspace(0, 2 * np.pi, 48)
    pts = [spoutAt(s, t) for t in a]
    for m in range(len(pts) - 1):
        seg(pts[m], pts[m + 1], (120, 116, 106) if s < 0.99 else HI, 1)

# 共享节点环（高亮）
for k in range(NR):
    p, q = root[k], root[(k + 1) % NR]
    seg(p, q, NODE, 2)
    (pp, _) = P(p)
    cv2.circle(img, (int(pp[0]), int(pp[1])), 2, NODE, -1, cv2.LINE_AA)

# 流根汇聚谷：从节点向外 3 格的引导线（虚线，不与高亮环争亮）
for k in range(NR):
    o = bd[k]
    for di, dj in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        si, sj = (o[1] + di) % NY, (o[2] + dj) % NT
        if 0 <= o[1] + di < NY and not hole[si, sj]:
            seg(root[k], body[si, sj], (150, 145, 134), 1, dash=True)

out = '/home/user/Doubao/chats/38459349869194242/军持共享拓扑_线框.png'
cv2.imwrite(out, img)
print('NR =', NR, '| bodyC =', np.round(rootC, 2), '| out ->', out)
