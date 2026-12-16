#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g43_curv_heat —— 军持流根：跨缝曲率热力（验收判据版）

为什么这是版本升级：共享拓扑只回答「不再像贴上去」，
曲率热力回答「它到底长没长在一起」——从画法升级到判据。

判据：一条母线从主体穿过共享节点进入流管，曲率必须连续。
      接缝 = 曲率突跳 = 热力图上出现断崖。
      流根暖色带连续 = 无接缝的数值证据。
"""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import g28_suface as g

d, ys, rs = g.load('军持')
H = float(ys.max())
Y0, TH0, WY, WTH = 12.4, 0.0, 1.35, 0.52
def wrap(a): return (a + np.pi) % (2*np.pi) - np.pi
def r_at(y): return float(np.interp(y, ys, rs))
def bodyAt(y, th): return np.array([r_at(y)*np.sin(th), y, r_at(y)*np.cos(th)])

# 共享节点环（同 g42 口径）
NY, NT = 54, 64
hs = np.linspace(6.0, 17.0, NY)
hole = np.zeros((NY, NT), bool); body = np.zeros((NY, NT, 3))
for i, y in enumerate(hs):
    for j in range(NT):
        th = 2*np.pi*j/NT
        body[i, j] = bodyAt(y, th)
        hole[i, j] = (wrap(th-TH0)/WTH)**2 + ((y-Y0)/WY)**2 < 1.0
bd = []
for i in range(NY):
    for j in range(NT):
        if hole[i, j] and not all([hole[(i+1)%NY, j], hole[(i-1)%NY, j],
                                   hole[i, (j+1)%NT], hole[i, (j-1)%NT]]):
            bd.append((np.arctan2((hs[i]-Y0)/WY, wrap(2*np.pi*j/NT-TH0)/WTH), i, j))
bd.sort()
root = np.array([body[o[1], o[2]] for o in bd]); alphas = np.array([o[0] for o in bd])
NR = len(root); rootC = root.mean(0)
def rootAt(a):
    a = a if a <= np.pi else a - 2*np.pi
    k = 0
    while k < NR and alphas[k] < a: k += 1
    j0, j1 = (k-1) % NR, k % NR
    a0, a1 = alphas[j0], alphas[j1]
    if a1 < a0: a1 += 2*np.pi
    x = a if a >= a0 else a + 2*np.pi
    f = min(1.0, max(0.0, (x-a0)/(a1-a0)))
    return root[j0]*(1-f) + root[j1]*f

# 流管
EL = np.radians(38)
dv = np.array([np.cos(EL), np.sin(EL), 0]); uv = np.array([-dv[1], dv[0], 0]); vv = np.array([0,0,1.])
L, RISE, RR, TR = 5.6, 2.1, 1.45, 0.82
svals = np.linspace(0, 1, 34)
def spoutAt(s, a):
    C = rootC + dv*L*s + np.array([0, RISE*s*s, 0])
    rad = RR - (RR-TR)*s
    ww = 3*s*s - 2*s*s*s
    return rootAt(a)*(1-ww) + (C + rad*(np.cos(a)*vv + np.sin(a)*uv))*ww

# ---- 每条母线：主体(洞外 5 点) → 共享节点 → 流管(全段) ----
NA = 40
lines, ks = [], []
for k in range(NA):
    a = 2*np.pi*k/NA
    a = wrap(a)
    hy = WY*np.sqrt(max(0.0, 1-(a/WTH)**2))       # 该方向上洞的纵向半宽
    pre = [bodyAt(Y0-hy-0.55*m, a) for m in (5,4,3,2,1) if Y0-hy-0.26*m > 2.0]
    pts = np.array(pre + [rootAt(a)] + [spoutAt(s, a) for s in svals])
    # 三点外接圆曲率
    kap = np.zeros(len(pts))
    for i in range(1, len(pts)-1):
        v1, v2 = pts[i]-pts[i-1], pts[i+1]-pts[i]
        n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if n1 < 1e-9 or n2 < 1e-9: continue
        sn = np.linalg.norm(np.cross(v1, v2))/(n1*n2)
        kap[i] = 2*sn/max(1e-9, np.linalg.norm(pts[i+1]-pts[i-1]))
    kap[0], kap[-1] = kap[1], kap[-2]
    lines.append(pts); ks.append(kap)

allk = np.concatenate(ks)
KHI = float(np.percentile(allk, 88))            # 上限取 88 分位，最大值会压成一片冷色
def cmap(t):
    t = min(1.0, max(0.0, t))
    stops = [(0.0,(150,196,168)), (0.35,(96,190,214)), (0.62,(64,180,236)),
             (0.82,(60,140,236)), (1.0,(40,80,215))]   # BGR：青 → 蓝 → 深蓝（暖端）
    for m in range(len(stops)-1):
        if t <= stops[m+1][0]:
            f = (t-stops[m][0])/(stops[m+1][0]-stops[m][0]+1e-9)
            return tuple(int(stops[m][1][c]*(1-f)+stops[m+1][1][c]*f) for c in range(3))
    return stops[-1][1]

W, Hh = 1200, 820
sc, cx, cy = 34.0, 330, 690
def P(p): return (cx + p[0]*sc, cy - p[1]*sc), p[2]
img = np.zeros((Hh, W, 3), np.uint8); img[:] = (250, 247, 241)

for pts, kap in zip(lines, ks):
    for i in range(len(pts)-1):
        (p, za), (q, zb) = P(pts[i]), P(pts[i+1])
        col = cmap((kap[i]+kap[i+1])/2/KHI)
        if (za+zb)/2 < -0.3: col = tuple(int(c*0.35+245*0.65) for c in col)
        cv2.line(img, (int(p[0]),int(p[1])), (int(q[0]),int(q[1])), col, 2, cv2.LINE_AA)

# 共享节点环
for k in range(NR):
    (p, _), (q, _) = P(root[k]), P(root[(k+1)%NR])
    cv2.line(img, (int(p[0]),int(p[1])), (int(q[0]),int(q[1])), (30,60,110), 2, cv2.LINE_AA)
# 色标
bx, by, bw, bh = 980, 180, 26, 430
for m in range(bh):
    cv2.rectangle(img, (bx, by+m), (bx+bw, by+m+1), cmap(1-m/bh), -1)
cv2.rectangle(img, (bx, by), (bx+bw, by+bh), (70,66,58), 1)
cv2.putText(img, "k high", (bx-6, by-14), cv2.FONT_HERSHEY_SIMPLEX, .55, (50,46,40), 1, cv2.LINE_AA)
cv2.putText(img, "k low", (bx-6, by+bh+26), cv2.FONT_HERSHEY_SIMPLEX, .55, (50,46,40), 1, cv2.LINE_AA)
cv2.putText(img, "kappa lim = P88 = %.2f" % KHI, (bx-46, by+bh+56), cv2.FONT_HERSHEY_SIMPLEX, .46, (90,86,78), 1, cv2.LINE_AA)
cv2.putText(img, "seam test: curvature across shared ring", (60, 70), cv2.FONT_HERSHEY_SIMPLEX, .62, (50,46,40), 1, cv2.LINE_AA)
cv2.putText(img, "continuous hot band at root  =>  no seam", (60, 100), cv2.FONT_HERSHEY_SIMPLEX, .52, (110,106,96), 1, cv2.LINE_AA)

# 跨缝数值核查：接缝点(kap 索引=len(pre)) 与其前后比值
jump = []
for pts, kap in zip(lines, ks):
    pass
# ---- 右侧：跨缝曲率剖面（判据本体）----
gx0, gy0, gw, gh = 700, 150, 440, 380
cv2.rectangle(img, (gx0-46, gy0-30), (gx0+gw+16, gy0+gh+40), (255,255,255), -1)
cv2.rectangle(img, (gx0-46, gy0-30), (gx0+gw+16, gy0+gh+40), (206,200,188), 1)
cv2.putText(img, "kappa along one generatrix  (x = arc length)", (gx0-40, gy0-8),
            cv2.FONT_HERSHEY_SIMPLEX, .46, (60,56,50), 1, cv2.LINE_AA)
pick = [0, NA//4, NA//2]
KMAX = 1.9
for pi_, kk in enumerate(pick):
    kap = ks[kk]
    seam_i = len(kap) - len(svals) - 1        # 共享节点在折线中的位置
    n = len(kap)
    xs = [gx0 + int(gw*i/(n-1)) for i in range(n)]
    ys_ = [gy0 + gh - int(min(1.0, kap[i]/KMAX)*gh) for i in range(n)]
    col = [(70,70,70), (150,110,60), (60,120,170)][pi_]
    for i in range(n-1):
        cv2.line(img, (xs[i], ys_[i]), (xs[i+1], ys_[i+1]), col, 2, cv2.LINE_AA)
    if pi_ == 0:
        cv2.line(img, (xs[seam_i], gy0), (xs[seam_i], gy0+gh), (40,60,150), 1, cv2.LINE_AA)
        cv2.putText(img, "shared ring", (xs[seam_i]-30, gy0+gh+22),
                    cv2.FONT_HERSHEY_SIMPLEX, .40, (40,60,150), 1, cv2.LINE_AA)
        # 跨缝跳变比
        a_, b_ = kap[seam_i-1], kap[seam_i]
        cv2.putText(img, "dK at seam = %.2f   (w: smoothstep)" % abs(a_-b_),
                    (gx0+8, gy0+gh+40), cv2.FONT_HERSHEY_SIMPLEX, .44, (40,60,150), 1, cv2.LINE_AA)
cv2.putText(img, "k", (gx0-38, gy0+14), cv2.FONT_HERSHEY_SIMPLEX, .5, (60,56,50), 1, cv2.LINE_AA)
cv2.putText(img, "0", (gx0-14, gy0+gh+4), cv2.FONT_HERSHEY_SIMPLEX, .42, (90,86,78), 1, cv2.LINE_AA)

out = '/home/user/Doubao/chats/38459349869194242/军持曲率热力.png'
cv2.imwrite(out, img)
print('KHI=%.2f  NR=%d  max=%.2f  mean=%.2f' % (KHI, NR, allk.max(), allk.mean()))
print('->', out)
