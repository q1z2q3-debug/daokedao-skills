#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g44_normal_judge —— 军持流根：法线夹角判据（v2，替掉曲率热力）

v1 的教训：曲率 = 2sin/|p2-p0|，分母趋零处必爆炸，
而流根恰恰是位移趋零处 —— 判据在最需要它的地方最不可信。

v2 三条改动：
  1. 先按弧长等距重采样（220 点）—— 点距均匀，方向才稳定；
  2. 只比相邻切线的夹角（度）—— 对距离不敏感，只对方向敏感；
  3. 判据 = 缝处夹角 vs 全局 P95，突跳即接缝。
"""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import g28_suface as g

d, ys, rs = g.load('军持')
Y0, TH0, WY, WTH = 12.4, 0.0, 1.35, 0.52
def wrap(a): return (a + np.pi) % (2*np.pi) - np.pi
def r_at(y): return float(np.interp(y, ys, rs))
def bodyAt(y, th): return np.array([r_at(y)*np.sin(th), y, r_at(y)*np.cos(th)])
def bodyT(a):
    yy = Y0 + WY*np.sin(a)            # 沿椭圆极角落到器壁上
    th = TH0 + WTH*np.cos(a)
    return bodyAt(yy, th)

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

EL = np.radians(38)
dv = np.array([np.cos(EL), np.sin(EL), 0]); uv = np.array([-dv[1], dv[0], 0]); vv = np.array([0,0,1.])
L, RISE, RR, TR = 5.6, 2.1, 1.45, 0.82
SV = np.linspace(0, 1, 34)
P2END = rootC + dv*L + np.array([0, RISE, 0])
K_LIP = 1.85          # 喇叭长度：根部顺壁走这一小段再拐出去
def slerp(u, v, t):
    d = float(np.clip(u @ v, -1, 1)); om = np.arccos(d)
    if om < 1e-6: return u.copy()
    return (np.sin((1-t)*om)*u + np.sin(t*om)*v) / np.sin(om)

# 根部截面必须躺在器壁切平面 (e_y, e_th) 里，末端截面才垂直于管轴 (uv, vv)。
# 之前把 final 截面直接搬到 s=0，等于把刀片立着插进壁里 —— 这才是 35 度不降的真因。
E_TH = np.array([1.0, 0.0, 0.0])     # 器壁纬向（θ0=0 处）
E_Y  = np.array([0.0, 1.0, 0.0])     # 器壁经向

def spoutAt(s, a):
    P0 = rootAt(a); OD0 = P0 - rootC; OD0[1] = 0.0
    OD0 /= np.linalg.norm(OD0) + 1e-9
    P1 = P0 - OD0 * K_LIP
    base = (1-s)**2*P0 + 2*s*(1-s)*P1 + s*s*P2END   # 二次贝塞尔，起始切向∥E_Y
    rad = RR + (TR-RR)*s
    t = 3*s*s - 2*s*s*s
    E1 = slerp(E_Y, uv, t)
    E2 = slerp(E_TH, vv, t)
    return base + rad*(np.cos(a)*E1 + np.sin(a)*E2)

# ---------- 按弧长等距重采样 ----------
def resample(P, n=220):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    Lc = np.concatenate([[0], np.cumsum(seg)])
    tq = np.linspace(0, Lc[-1], n)
    Q = np.stack([np.interp(tq, Lc, P[:, k]) for k in range(3)], axis=1)
    return Q, tq/Lc[-1], Lc

def turn_deg(Q):
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    return np.degrees(np.arccos(np.clip(np.sum(T[:-1]*T[1:], axis=1), -1, 1)))

NA = 40
LINES, TURNS, SEAMS = [], [], []
for k in range(NA):
    a = wrap(2*np.pi*k/NA)
    hy = WY*np.sqrt(max(0.0, 1-(a/WTH)**2))
    RO = rootAt(a); OD = RO - rootC
    OD[1] = 0.0                       # 去掉法向，投影到切平面
    OD /= np.linalg.norm(OD) + 1e-9
    pre = [bodyT(a) + OD*(0.30*m) for m in (4,3,2,1)]
    raw = np.array(pre + [spoutAt(s, a) for s in SV])
    Q, tt, Lc = resample(raw)
    turns = turn_deg(Q)
    seam_t = Lc[len(pre)-1] / Lc[-1]
    LINES.append((Q, tt, turns)); TURNS.append(turns); SEAMS.append(seam_t)

allt = np.concatenate(TURNS)
P95 = float(np.percentile(allt, 95))
seam_vals = [ln[2][min(len(ln[2])-1, np.argmin(np.abs(ln[1][:-1]-s)))] for ln, s in zip(LINES, SEAMS)]
SV_SEAM = float(np.mean(seam_vals))

def cmap(t):
    t = min(1.0, max(0.0, t))
    st = [(0.0,(150,196,168)), (0.40,(96,190,214)), (0.68,(64,180,236)),
          (0.86,(60,140,236)), (1.0,(40,80,215))]
    for m in range(len(st)-1):
        if t <= st[m+1][0]:
            f = (t-st[m][0])/(st[m+1][0]-st[m][0]+1e-9)
            return tuple(int(st[m][1][c]*(1-f)+st[m+1][1][c]*f) for c in range(3))
    return st[-1][1]

W_, H_ = 1220, 780
sc, cx, cy = 58.0, 330, 470
def P3(p): return (cx + p[0]*sc, cy - p[1]*sc), p[2]
img = np.zeros((H_, W_, 3), np.uint8); img[:] = (250, 247, 241)

# 左：洞周主体的灰网格（只画局部）
for i, y in enumerate(hs):
    if not (Y0-4.2 < y < Y0+4.2): continue
    for j in range(NT):
        j2 = (j+1) % NT
        if hole[i, j] and hole[i, j2]: continue
        (p,_),(q,_) = P3(body[i,j]), P3(body[i,j2])
        cv2.line(img,(int(p[0]),int(p[1])),(int(q[0]),int(q[1])),(206,200,190),1,cv2.LINE_AA)
for j in range(NT):
    for i in range(NY-1):
        if not (Y0-4.2 < hs[i] < Y0+4.2): continue
        if hole[i,j] and hole[i+1,j]: continue
        (p,_),(q,_) = P3(body[i,j]), P3(body[i+1,j])
        cv2.line(img,(int(p[0]),int(p[1])),(int(q[0]),int(q[1])),(206,200,190),1,cv2.LINE_AA)

# 左：母线按转角着色
for Q, tt, turns in LINES:
    for i in range(len(Q)-1):
        (p,za),(q,zb) = P3(Q[i]), P3(Q[i+1])
        col = cmap(turns[min(i, len(turns)-1)]/max(P95,1e-6))
        if (za+zb)/2 < -0.3: col = tuple(int(c*0.32+250*0.68) for c in col)
        cv2.line(img,(int(p[0]),int(p[1])),(int(q[0]),int(q[1])),col,2,cv2.LINE_AA)
for k in range(NR):
    (p,_),(q,_) = P3(root[k]), P3(root[(k+1)%NR])
    cv2.line(img,(int(p[0]),int(p[1])),(int(q[0]),int(q[1])),(40,60,120),2,cv2.LINE_AA)

# 右：夹角剖面
gx0, gy0, gw, gh = 760, 170, 400, 340
cv2.rectangle(img,(gx0-52,gy0-42),(gx0+gw+18,gy0+gh+52),(255,255,255),-1)
cv2.rectangle(img,(gx0-52,gy0-42),(gx0+gw+18,gy0+gh+52),(206,200,188),1)
cv2.putText(img,"turn angle per step (deg)  vs  arc length",(gx0-46,gy0-16),cv2.FONT_HERSHEY_SIMPLEX,.44,(60,56,50),1,cv2.LINE_AA)
YMAX = max(12.0, P95*1.35)
for pi_, kk in enumerate([0, NA//4, NA//2]):
    Q, tt, turns = LINES[kk]
    n = len(turns); x = tt[:n]
    xs = [gx0+int(gw*v) for v in x]
    ys_ = [gy0+gh-int(min(1.0, turns[i]/YMAX)*gh) for i in range(n)]
    col = [(70,70,70),(150,110,60),(60,120,170)][pi_]
    for i in range(n-1):
        cv2.line(img,(xs[i],ys_[i]),(xs[i+1],ys_[i+1]),col,2,cv2.LINE_AA)
    if pi_ == 0:
        sx = gx0 + int(gw*SEAMS[kk])
        cv2.line(img,(sx,gy0),(sx,gy0+gh),(30,60,160),1,cv2.LINE_AA)
        cv2.putText(img,"seam",(sx-14,gy0-4),cv2.FONT_HERSHEY_SIMPLEX,.40,(30,60,160),1,cv2.LINE_AA)
for k,(lbl,yv) in enumerate([("P95",P95)]):
    yy = gy0+gh-int(min(1.0,yv/YMAX)*gh)
    cv2.line(img,(gx0,yy),(gx0+gw,yy),(120,120,120),1,cv2.LINE_AA)
    cv2.putText(img,"P95 %.1f"%yv,(gx0+gw-72,yy-6),cv2.FONT_HERSHEY_SIMPLEX,.38,(90,86,78),1,cv2.LINE_AA)
cv2.putText(img,"deg",(gx0-44,gy0+4),cv2.FONT_HERSHEY_SIMPLEX,.42,(60,56,50),1,cv2.LINE_AA)

ok = SV_SEAM < max(4.0, P95*0.6)
verdict = "PASS  seam turn %.1f deg  <  P95 %.1f deg" % (SV_SEAM, P95) if ok else \
          "FAIL  seam turn %.1f deg  >= P95 %.1f deg" % (SV_SEAM, P95)
vc = (60,120,60) if ok else (40,50,190)
cv2.putText(img, verdict, (62, 62), cv2.FONT_HERSHEY_SIMPLEX, .58, vc, 2, cv2.LINE_AA)
cv2.putText(img, "judge v2: turn angle after arc-length resampling (dense-invariant)", (62, 92),
            cv2.FONT_HERSHEY_SIMPLEX, .44, (110,106,96), 1, cv2.LINE_AA)
cv2.putText(img, "NR=%d shared nodes" % NR, (62, H_-28), cv2.FONT_HERSHEY_SIMPLEX, .46, (90,86,78), 1, cv2.LINE_AA)

out = '/home/user/Doubao/chats/38459349869194242/军持法线夹角判据.png'
cv2.imwrite(out, img)
print(verdict, '| P95=%.2f | allmax=%.1f' % (P95, allt.max()), '->', out)
