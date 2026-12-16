#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g56_square_topomesh —— 方器/扁器进拓扑网格：截面由 r(z) 升级为 r(z,θ)

为什么不能直接用 g50：旋转面是 r(z)，一个 z 只有一个半径；
方器的截面是**超椭圆** R(z,θ) = r(z) · (|cosθ|^n + |sinθ|^n)^(−1/n)
  n=2   → 圆（退化回旋转面）
  n=4   → 圆角方（委角方器的真实截面）
  n=12  → 近直角方
扁器是 n=2 但两轴不等：x 半轴 a(z)、y 半轴 b(z) → 椭圆截面。

相贯求解随之变形：F(t,φ)= (X/a)^2 + (Y/b)^2 − 1  （椭圆）
                    或  |X/a|^n + |Y/b|^n − 1       （超椭圆）
二分依旧成立（单变量 t 扫变号），所以四步方法不用改，只换隐式方程。
"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
from scipy.spatial import Delaunay
import triangle as tr
from matplotlib.path import Path
import g28_suface as g

NAME = sys.argv[1] if len(sys.argv) > 1 else '四方瓶'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'sq'      # sq=超椭圆方, fl=扁椭圆
NEXP = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
FLAT = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0

d, ys, rs = g.load(NAME)
H = float(ys.max())
ys = np.asarray(ys, float); rs = np.asarray(rs, float)
o = np.argsort(ys); ys, rs = ys[o], rs[o]
def R(z): return max(1e-6, float(np.interp(float(np.clip(z, 0, H)), ys, rs)))
def dR(z):
    h = 1e-3; return (R(z+h)-R(z-h))/(2*h)

# 半轴：方器用 超椭圆（对角半径 = R·2^(1/n)·? ），扁器 y 轴压扁
def ax(z): return R(z)
def by(z): return R(z) * FLAT

def surf(pt):
    """隐式：>0 在体外"""
    X, Y, Z = pt
    a, b = ax(Z), by(Z)
    if MODE == 'sq':
        return abs(X/a)**NEXP + abs(Y/b)**NEXP - 1.0
    return (X/a)**2 + (Y/b)**2 - 1.0

def surf_pt(z, th):
    a, b = ax(z), by(z)
    if MODE == 'sq':
        c, s = math.cos(th), math.sin(th)
        k = (abs(c)**NEXP + abs(s)**NEXP) ** (-1.0/NEXP)
        return np.array([a*k*c, b*k*s, z])
    return np.array([a*math.cos(th), b*math.sin(th), z])

# ---- 流 ----
ZC = H * 0.62
EL = math.radians(38)
dv = np.array([math.cos(EL), 0.0, math.sin(EL)])
SP0 = surf_pt(ZC, 0.0)
# 矮器身（方尊）上，管径必须同时受 H 约束，否则起点直接落在体外
w1 = min(R(ZC) * 0.42, H * 0.20); w2 = w1 * 0.62
P0 = SP0 - dv * (w1 * 1.05)
_k = 0
while surf(P0) > 0 and _k < 60:          # 起点必须在体内，否则二分找不到交点
    P0 = P0 - dv * (w1 * 0.12); _k += 1
LEN = (max(ax(ZC), by(ZC)) * 0.95 + w1*1.05 + _k*w1*0.12) / math.cos(EL)
uu = np.cross(dv, np.array([0., 0., 1.])); uu /= np.linalg.norm(uu)
vv = np.cross(dv, uu)
def trad(t): return w1*0.5 + (w2*0.5 - w1*0.5)*t
def tube(t, phi): return P0 + dv*(LEN*t) + (uu*math.cos(phi) + vv*math.sin(phi))*trad(t)
def Ft(t, phi): return surf(tube(t, phi))   # 体内为负、体外为正，与 g50 同号
def tint(phi, N=900):
    tp, fp = 0.0, Ft(0.0, phi)
    for i in range(1, N+1):
        t = i/N; f = Ft(t, phi)
        if fp < 0 <= f:
            lo, hi = tp, t
            for _ in range(52):
                m = 0.5*(lo+hi)
                if Ft(m, phi) < 0: lo = m
                else: hi = m
            return 0.5*(lo+hi)
        tp, fp = t, f
    return 1.0

NTH, NZ, NS = 64, 96, 24
ZL = np.linspace(0.0, H, NZ)
V=[];F=[];L=[]
def addv(p): V.append([float(x) for x in p]); return len(V)-1
def addf(ids,l): F.append(list(ids)); L.append(l)
GID={(iz,j):addv(surf_pt(ZL[iz], 2*math.pi*j/NTH)) for iz in range(NZ) for j in range(NTH)}
PH=[2*math.pi*k/NS for k in range(NS)]
TI=[tint(p) for p in PH]
RES=max(abs(Ft(a,b)) for a,b in zip(TI,PH))
SEAM=[addv(tube(a,b)) for a,b in zip(TI,PH)]
def w2p(p):
    X,Y,Z=p; return (math.atan2(Y*ax(Z)/by(Z) if MODE!='sq' else Y, X), Z)
SPTS=np.array([w2p(tube(a,b)) for a,b in zip(TI,PH)])
pmin,pmax=SPTS[:,0].min(),SPTS[:,0].max(); zmin,zmax=SPTS[:,1].min(),SPTS[:,1].max()
step=2*math.pi/NTH
jlo=int(math.floor(pmin/step))-2; jhi=int(math.ceil(pmax/step))+2
izlo=max(1,int(np.searchsorted(ZL,zmin))-3); izhi=min(NZ-2,int(np.searchsorted(ZL,zmax))+3)
def inhole(iz,j):
    if not (izlo<=iz<izhi): return False
    if jlo<=j<jhi: return True
    if jlo<=j-NTH<jhi: return True
    return False
for iz in range(NZ-1):
    for j in range(NTH):
        jn=(j+1)%NTH
        if inhole(iz,j): continue
        addf([GID[(iz,j)],GID[(iz,jn)],GID[(iz+1,jn)],GID[(iz+1,j)]],"body")
bot=addv((0.,0.,0.)); top=addv((0.,0.,H))
for j in range(NTH):
    addf([bot,GID[(0,(j+1)%NTH)],GID[(0,j)]],"cap")
    addf([GID[(NZ-1,j)],GID[(NZ-1,(j+1)%NTH)],top],"cap")

from collections import Counter as _C
_BC=_C()
for f,l in zip(F,L):
    if l in ('body','cap'):
        for i in range(len(f)): _BC[tuple(sorted((f[i],f[(i+1)%len(f)])))]+=1
BODY_E={k for k,c in _BC.items() if c>=2}

BD=[]
for j in range(jlo,jhi+1): BD.append((j,izlo))
for iz in range(izlo+1,izhi+1): BD.append((jhi,iz))
for j in range(jhi-1,jlo-1,-1): BD.append((j,izhi))
for iz in range(izhi-1,izlo,-1): BD.append((jlo,iz))
BD=list(dict.fromkeys(BD))
RREF=max(ax(ZC),by(ZC))
loc=np.array([[j*step*RREF,ZL[iz]] for j,iz in BD]+[[p*RREF,z] for p,z in SPTS])
lid=[GID[(iz,j%NTH)] for j,iz in BD]+SEAM
n=len(BD); sn=NS
seg=[[k,(k+1)%n] for k in range(n)]+[[n+k,n+(k+1)%sn] for k in range(sn)]
cen=np.array([[p*RREF,z] for p,z in SPTS]).mean(axis=0)
t=tr.triangulate(dict(vertices=loc,segments=np.array(seg),
                      holes=np.array([[float(cen[0]),float(cen[1])]])),'p')
# triangle 可能插 Steiner 点（len(vertices)>len(loc)），必须按 2D 坐标反算回曲面
TV=np.asarray(t['vertices'],float)
_ext={}
for i in range(len(loc),len(TV)):
    u,v=TV[i]; _ext[i]=addv(surf_pt(v,u/RREF))
def vid(i): return lid[i] if i<len(loc) else _ext[i]
patch=0
for tri in t['triangles']:
    a_,b_,c_=[int(x) for x in tri]
    cr=(TV[b_,0]-TV[a_,0])*(TV[c_,1]-TV[a_,1])-(TV[b_,1]-TV[a_,1])*(TV[c_,0]-TV[a_,0])
    ids=[vid(a_),vid(b_),vid(c_)] if cr>0 else [vid(a_),vid(c_),vid(b_)]
    addf(ids,"patch"); patch+=1

NR=11; rings=[SEAM]
for r in range(1,NR+1):
    tt=r/NR; rings.append([addv(tube(a+(1-a)*tt,b)) for a,b in zip(TI,PH)])
for r in range(NR):
    for k in range(NS):
        kn=(k+1)%NS
        addf([rings[r][k],rings[r][kn],rings[r+1][kn],rings[r+1][k]],"spout")

used=sorted({i for f in F for i in f}); rm={a:b for b,a in enumerate(used)}
V=[V[i] for i in used]; F=[[rm[i] for i in f] for f in F]
EC={}
for f in F:
    for i in range(len(f)):
        k=tuple(sorted((f[i],f[(i+1)%len(f)]))); EC[k]=EC.get(k,0)+1
nv=len(V);E=len(EC);Fn=len(F);chi=nv-E+Fn
bnd=len([k for k,c in EC.items() if c==1]); nonm=len([k for k,c in EC.items() if c>2])
rep=dict(name=NAME,mode=MODE,nexp=NEXP,flat=FLAT,V=nv,E=E,F=Fn,chi=chi,
         boundary_edges=bnd,nonmanifold_edges=nonm,residual=float(RES),patch_tris=patch)
print(json.dumps(rep,ensure_ascii=False))
obj='/home/user/Doubao/chats/38459349869194242/%s_方器拓扑.obj'%NAME
ln=["# %s mode=%s chi=%d"%(NAME,MODE,chi)]
for p in V: ln.append("v %.6f %.6f %.6f"%tuple(p))
cur=None
for f,l in zip(F,L):
    if l!=cur: ln.append("g "+l); cur=l
    ln.append("f "+" ".join(str(i+1) for i in f))
open(obj,'w').write("\n".join(ln)+"\n")
json.dump(rep,open('/home/user/Doubao/chats/38459349869194242/%s_方器报告.json'%NAME,'w'))
