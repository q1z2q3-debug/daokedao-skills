#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g50_topomesh —— 把「军持_拓扑突破」的四步搬到本技能剖面体系

学到的四步（与我此前 2D 挖椭圆的根本差别）：
  ① 解析相贯线：流管是 t 的参数化锥管、器身是 r(z) 的旋转面，
     相贯条件 F(t,φ)=X²+Y²−r(Z)²=0，逐 φ 扫描变号 + 二分 → 精确 t_int(φ)；
  ② 挖「规则矩形」洞：相贯线投到 (ψ,z) 平面取包围盒 + 2 圈余量，
     **按网格索引挖 quad**，洞边界天然是网格顶点（我挖椭圆，边界只能靠 4-邻域毛挑）；
  ③ Delaunay 缝环带：约束点 = 矩形边上的网格顶点 + seam 点，质心在矩形内且在 seam 外
     → 三角形补丁，完成 quad→tri 局部重布线（无 T 节点）；
  ④ 流管以 seam 环为第 0 圈生长，口沿不封面（容器本有口）。

验收：χ=V−E+F 必须 =1（单连通圆盘），非流形边 0，边界边 = 口沿一圈。
注意：χ 是拓扑不变量 —— 改采样、改密度、改参数化都不变，这正是我前三次判据（曲率 / 母线转角 / 法线夹角）做不到的。
"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
from scipy.spatial import Delaunay
from matplotlib.path import Path
import g28_suface as g

NAME = sys.argv[1] if len(sys.argv) > 1 else '军持'
d, ys, rs = g.load(NAME)
H = float(ys.max())
ys = np.asarray(ys, float); rs = np.asarray(rs, float)
order = np.argsort(ys); ys, rs = ys[order], rs[order]
def radius(z):
    return max(0.0, float(np.interp(float(np.clip(z, 0, H)), ys, rs)))

SP = {'军持': (11.6, 15.6, 5.30, 3.00, 1.80),
      '执壶': (13.0, 17.8, 7.60, 3.55, 2.25),
      '注子': (14.6, 20.6, 8.40, 2.55, 1.55),
      '提梁壶': (10.2, 14.8, 6.00, 3.20, 1.95),
      '瓜棱壶': (14.4, 19.2, 6.70, 3.30, 2.05),
      '凤首壶': (15.6, 21.4, 6.10, 3.20, 2.10),
      '鸡首壶': (11.8, 15.4, 4.80, 3.05, 1.90)}
y1, y2, out, w1, w2 = SP[NAME]
ZC = 0.5 * (y1 + y2)
EL = math.atan2(y2 - y1, out)
dvec = np.array([math.cos(EL), 0.0, math.sin(EL)])
R0 = radius(ZC)
P0B = np.array([R0, 0.0, ZC])
P0 = P0B - dvec * (w1 * 0.85)           # 让管从壁内起始，保证 F 有变号
L = (out + w1 * 0.85) / math.cos(EL) * 1.02
u = np.cross(dvec, np.array([0., 0., 1.])); u /= np.linalg.norm(u)
v = np.cross(dvec, u)
def tube_radius(t): return w1 * 0.5 + (w2 * 0.5 - w1 * 0.5) * t
def tube_point(t, phi):
    return P0 + dvec * (L * t) + (u * math.cos(phi) + v * math.sin(phi)) * tube_radius(t)
def F(t, phi):
    X, Y, Z = tube_point(t, phi); return X*X + Y*Y - radius(Z)**2
def t_int(phi, N=800):
    tp, fp = 0.0, F(0.0, phi)
    for i in range(1, N+1):
        t = i / N; f = F(t, phi)
        if fp < 0 <= f:
            lo, hi = tp, t
            for _ in range(52):
                mid = 0.5*(lo+hi)
                if F(mid, phi) < 0: lo = mid
                else: hi = mid
            return 0.5*(lo+hi)
        tp, fp = t, f
    return 1.0

NTH, NZ, NS = 48, 90, 24
ZL = np.linspace(0.0, H, NZ)
V = []; FACES = []; LAYER = []
def addv(p): V.append([float(x) for x in p]); return len(V)-1
def addf(ids, layer): FACES.append(list(ids)); LAYER.append(layer)
def thj(j): return 2*math.pi*j/NTH
GID = {}
for iz, z in enumerate(ZL):
    for j in range(NTH):
        GID[(iz, j)] = addv((radius(z)*math.cos(thj(j)), radius(z)*math.sin(thj(j)), z))

PHIS = [2*math.pi*k/NS for k in range(NS)]
TI = [t_int(ph) for ph in PHIS]
RESID = max(abs(F(ti, ph)) for ti, ph in zip(TI, PHIS))
SEAM = [addv(tube_point(ti, ph)) for ti, ph in zip(TI, PHIS)]

def wrap(a): return (a + math.pi) % (2*math.pi) - math.pi
SEAM_P = []
for ti, ph in zip(TI, PHIS):
    X, Y, Z = tube_point(ti, ph)
    SEAM_P.append((wrap(math.atan2(Y, X)), Z))
SEAM_P = np.array(SEAM_P)
psilo, psihi = float(SEAM_P[:,0].min()), float(SEAM_P[:,0].max())
zlo, zhi = float(SEAM_P[:,1].min()), float(SEAM_P[:,1].max())
step = 2*math.pi/NTH
jlo = int(math.floor(psilo/step)) - 2; jhi = int(math.ceil(psihi/step)) + 2
izlo = max(1, int(np.searchsorted(ZL, zlo)) - 3)
izhi = min(NZ-2, int(np.searchsorted(ZL, zhi)) + 3)
QJ = set(j % NTH for j in range(jlo, jhi))

for iz in range(NZ-1):
    for j in range(NTH):
        jn = (j+1) % NTH
        if izlo <= iz < izhi and j in QJ: continue
        addf([GID[(iz,j)], GID[(iz,jn)], GID[(iz+1,jn)], GID[(iz+1,j)]], "body")
bot = addv((0.,0.,0.))
for j in range(NTH): addf([bot, GID[(0,(j+1)%NTH)], GID[(0,j)]], "body_cap")
top = addv((0.,0.,H))
for j in range(NTH): addf([GID[(NZ-1,j)], GID[(NZ-1,(j+1)%NTH)], top], "body_cap")

RREF = max(radius(ZC), 1e-6)
BORDER = []
for j in range(jlo, jhi+1): BORDER.append((j, izlo))
for iz in range(izlo+1, izhi+1): BORDER.append((jhi, iz))
for j in range(jhi-1, jlo-1, -1): BORDER.append((j, izhi))
for iz in range(izhi-1, izlo, -1): BORDER.append((jlo, iz))
BORDER = list(dict.fromkeys(BORDER))
bpts = [(j*step, ZL[iz]) for j, iz in BORDER]
bvid = [GID[(iz, j % NTH)] for j, iz in BORDER]
allp = np.array([[p*RREF, z] for p, z in bpts] + [[p*RREF, z] for p, z in SEAM_P])
allvid = bvid + SEAM
tri = Delaunay(allp)
rect_path = Path([[jlo*step*RREF, ZL[izlo]], [jhi*step*RREF, ZL[izlo]],
                  [jhi*step*RREF, ZL[izhi]], [jlo*step*RREF, ZL[izhi]], [jlo*step*RREF, ZL[izlo]]])
_sp = [[p*RREF, z] for p, z in SEAM_P]; seam_path = Path(_sp + [_sp[0]])
patch_tris = 0
for s in tri.simplices:
    c = allp[s].mean(axis=0)
    if not rect_path.contains_point(c): continue
    if seam_path.contains_point(c): continue
    a_, b_, c_ = s
    cr = (allp[b_,0]-allp[a_,0])*(allp[c_,1]-allp[a_,1]) - (allp[b_,1]-allp[a_,1])*(allp[c_,0]-allp[a_,0])
    ids = [allvid[a_], allvid[b_], allvid[c_]] if cr > 0 else [allvid[a_], allvid[c_], allvid[b_]]
    addf(ids, "patch"); patch_tris += 1

NR = 11
ring_ids = [SEAM]
for r in range(1, NR+1):
    t = r/NR
    ring_ids.append([addv(tube_point(ti + (1-ti)*t, ph)) for ti, ph in zip(TI, PHIS)])
for r in range(NR):
    for k in range(NS):
        kn = (k+1) % NS
        addf([ring_ids[r][k], ring_ids[r][kn], ring_ids[r+1][kn], ring_ids[r+1][k]], "spout")

used = sorted({i for f in FACES for i in f})
rm = {old: new for new, old in enumerate(used)}
V = [V[i] for i in used]
FACES = [[rm[i] for i in f] for f in FACES]
SEAM = [rm[i] for i in SEAM]
seam_pairs = {tuple(sorted((SEAM[k], SEAM[(k+1) % NS]))) for k in range(NS)}

def edges_of(f): return [(f[i], f[(i+1) % len(f)]) for i in range(len(f))]
EC = {}
for f in FACES:
    for a_, b_ in edges_of(f):
        k = tuple(sorted((a_, b_))); EC[k] = EC.get(k, 0) + 1
E = len(EC); Fn = len(FACES); nv = len(V); chi = nv - E + Fn
boundary = [k for k, c in EC.items() if c == 1]
nonmani = [k for k, c in EC.items() if c > 2]
seam_edges = [k for k in EC if k in seam_pairs]
report = dict(V=nv, E=E, F=Fn, chi=chi, boundary_edges=len(boundary),
              nonmanifold_edges=len(nonmani), seam_vertices=NS, seam_ring_edges=NS,
              seam_shared_edges=len([k for k in seam_edges if EC[k] == 2]),
              body_quads=sum(1 for l in LAYER if l == "body"),
              cap_tris=sum(1 for l in LAYER if l == "body_cap"), patch_tris=patch_tris,
              spout_quads=sum(1 for l in LAYER if l == "spout"),
              t_int_range=[round(min(TI),6), round(max(TI),6)],
              intersection_residual=float(RESID), hole_iz=[izlo, izhi], hole_j=[jlo, jhi])
print(json.dumps(report, ensure_ascii=False, indent=2))

outobj = '/home/user/Doubao/chats/38459349869194242/%s_拓扑网格.obj' % NAME
lines = ["# %s 拓扑网格 | V=%d E=%d F=%d chi=%d boundary=%d nonmanifold=%d" % (NAME, nv, E, Fn, chi, len(boundary), len(nonmani))]
for p in V: lines.append("v %.6f %.6f %.6f" % tuple(p))
cur = None
for f, l in zip(FACES, LAYER):
    if l != cur: lines.append("g " + l); cur = l
    lines.append("f " + " ".join(str(i+1) for i in f))
open(outobj, 'w').write("\n".join(lines) + "\n")
json.dump(report, open('/home/user/Doubao/chats/38459349869194242/%s_拓扑报告.json' % NAME, 'w'), ensure_ascii=False, indent=2)
print('->', outobj)
