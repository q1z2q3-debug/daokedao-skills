#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g54_flow_handle —— 流 + 柄 + 足 三类附加体进同一张拓扑网格

拓扑后果（不是画法问题，是亏格问题）：
  球面 χ=2
  挖 N 个洞 → χ = 2 − N
  接一个"开口管"（流）→ χ 不变，边界 +1
  接一个"两端都接洞的管"（柄）→ χ 不变，边界 −2，但**多出一个贯通的把手孔，亏格 +1**

  故：无柄器 χ = 2 − 1(流洞) = 1，边界 1 环
      有柄器 χ = 2 − 3(流洞+柄两洞) = −1，边界 1 环
  足为实心踏实底、且不围合，χ 不变，只在网格上留隆起。
"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
from scipy.spatial import Delaunay
from matplotlib.path import Path
import g28_suface as g

NAME = sys.argv[1] if len(sys.argv) > 1 else '执壶'
d, ys, rs = g.load(NAME)
H = float(ys.max())
ys = np.asarray(ys, float); rs = np.asarray(rs, float)
o = np.argsort(ys); ys, rs = ys[o], rs[o]
def radius(z): return max(0.0, float(np.interp(float(np.clip(z, 0, H)), ys, rs)))
def dradius(z):
    h = 1e-3; return (radius(z+h)-radius(z-h))/(2*h)

SP = {'军持': (11.6,15.6,5.30,3.00,1.80,None), '执壶': (13.0,17.8,7.60,3.55,2.25,(8.2,16.6,4.20)),
      '注子': (14.6,20.6,8.40,2.55,1.55,(7.6,15.8,3.50)), '提梁壶': (10.2,14.8,6.00,3.20,1.95,None),
      '瓜棱壶': (14.4,19.2,6.70,3.30,2.05,(8.6,16.8,3.90)), '凤首壶': (15.6,21.4,6.10,3.20,2.10,(9.0,18.0,3.90)),
      '鸡首壶': (11.8,15.4,4.80,3.05,1.90,(7.4,15.0,3.40))}
y1, y2, out, w1, w2, HD = SP[NAME]
FOOT = {'执壶':3, '注子':3, '瓜棱壶':3, '鸡首壶':3, '军持':0, '提梁壶':0, '凤首壶':0}[NAME]

NTH, NZ = 48, 90
ZL = np.linspace(0.0, H, NZ)
def r_at_z(z):
    base = radius(z)
    if FOOT and z < H*0.085:                       # 底部隆起：足为实心踏实底，不改拓扑
        base += 0.55*math.cos(math.pi*(z/(H*0.085)-0.5))
    return base
V=[];F=[];L=[]
def addv(p): V.append([float(x) for x in p]); return len(V)-1
def addf(ids,l): F.append(list(ids)); L.append(l)
def thj(j): return 2*math.pi*j/NTH
GID={(iz,j):addv((r_at_z(z)*math.cos(thj(j)), r_at_z(z)*math.sin(thj(j)), z)) for iz,z in enumerate(ZL) for j in range(NTH)}

def wall_pt(y, th): r=radius(y); return np.array([r*math.cos(th), r*math.sin(th), y])
def wall_n(y, th):
    rp=dradius(y); n=np.array([math.cos(th), math.sin(th), -rp]); return n/np.linalg.norm(n)

HOLES=[]
# ---- 流 ----
ZC=0.5*(y1+y2); EL=math.atan2(y2-y1,out); dv=np.array([math.cos(EL),0,math.sin(EL)])
R0=radius(ZC); P0=np.array([R0,0,ZC])-dv*(w1*0.85); LEN=(out+w1*0.85)/math.cos(EL)*1.02
uu=np.cross(dv,np.array([0.,0.,1.])); uu/=np.linalg.norm(uu); vv=np.cross(dv,uu)
def trad(t): return w1*0.5+(w2*0.5-w1*0.5)*t
def tube(t,phi): return P0+dv*(LEN*t)+(uu*math.cos(phi)+vv*math.sin(phi))*trad(t)
def Ff(t,phi):
    X,Y,Z=tube(t,phi); return X*X+Y*Y-radius(Z)**2
def tint(phi,N=800):
    tp,fp=0.0,Ff(0.0,phi)
    for i in range(1,N+1):
        t=i/N; f=Ff(t,phi)
        if fp<0<=f:
            lo,hi=tp,t
            for _ in range(52):
                m=0.5*(lo+hi)
                if Ff(m,phi)<0: lo=m
                else: hi=m
            return 0.5*(lo+hi)
        tp,fp=t,f
    return 1.0
def w2p(p):
    X,Y,Z=p; return (math.atan2(Y,X), Z)   # 保持 [-pi,pi] 连续；洞一律避开 +-pi 接缝
NS=24; PH=[2*math.pi*k/NS for k in range(NS)]
TI=[tint(p) for p in PH]; RES=max(abs(Ff(a,b)) for a,b in zip(TI,PH))
SEAM=[addv(tube(a,b)) for a,b in zip(TI,PH)]
HOLES.append(dict(name='flow', pts=np.array([w2p(tube(a,b)) for a,b in zip(TI,PH)]), ring=SEAM, n=NS))

# ---- 柄：两端各挖一洞，管在外部连通 → 亏格 +1 ----
HRING=[]
if HD:
    hA,hB,HO=HD
    for (yy,th0,rr) in ((hA,2.55,1.15),(hB,2.55,1.15)):   # 避开 +-pi 接缝
        r0=radius(yy); Cn=16
        pts=[]
        for k in range(Cn):
            al=2*math.pi*k/Cn
            yk=yy+rr*math.sin(al); thk=th0+(rr*math.cos(al))/max(r0,1e-6)
            pts.append(wall_pt(yk,thk))
        ids=[addv(p) for p in pts]
        HOLES.append(dict(name='h', pts=np.array([w2p(p) for p in pts]), ring=ids, n=Cn))
        HRING.append(ids)

# ---- 挖洞（参数域矩形，按网格索引）----
step=2*math.pi/NTH
DIG=[]
for hl in HOLES:
    ps=hl['pts']; pmin,pmax=ps[:,0].min(),ps[:,0].max(); zmin,zmax=ps[:,1].min(),ps[:,1].max()
    jlo=int(math.floor(pmin/step))-2; jhi=int(math.ceil(pmax/step))+2
    izlo=max(1,int(np.searchsorted(ZL,zmin))-3); izhi=min(NZ-2,int(np.searchsorted(ZL,zmax))+3)
    DIG.append((jlo,jhi,izlo,izhi))
def inhole(iz,j):
    for (jlo,jhi,izlo,izhi) in DIG:
        if izlo<=iz<izhi and jlo<=j<jhi: return True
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

# ---- Delaunay 补三个环带 ----
RREF=max(radius(ZC),1e-6)
bpts=[]; bvid=[]; BSEG=[]
for (jlo,jhi,izlo,izhi) in DIG:
    BD=[]
    for j in range(jlo,jhi+1): BD.append((j,izlo))
    for iz in range(izlo+1,izhi+1): BD.append((jhi,iz))
    for j in range(jhi-1,jlo-1,-1): BD.append((j,izhi))
    for iz in range(izhi-1,izlo,-1): BD.append((jlo,iz))
    BD=list(dict.fromkeys(BD))
    st=len(bpts)
    bpts += [(j*step,ZL[iz]) for j,iz in BD]; bvid += [GID[(iz,j%NTH)] for j,iz in BD]
    BSEG.append((st,len(BD)))
allp=np.array([[p*RREF,z] for p,z in bpts]); allvid=list(bvid)
for hl in HOLES:
    allp=np.vstack([allp,np.array([[p*RREF,z] for p,z in hl['pts']])]); allvid+=hl['ring']
from collections import Counter as _C
_BC=_C()
for f,l in zip(F,L):
    if l in ('body','cap'):
        for i in range(len(f)): _BC[tuple(sorted((f[i],f[(i+1)%len(f)])))]+=1
BODY_E={k for k,c in _BC.items() if c>=2}   # 只排除已被两面占满的边；矩形边界边只被 1 面占用，patch 必须用它
import triangle as tr
_pts=list(allp); _seg=[]
for (st,n) in BSEG:
    for k in range(n): _seg.append([st+k, st+(k+1)%n])
_so=len(bpts)
for hl in HOLES:
    n=hl['n']
    for k in range(n): _seg.append([_so+k, _so+(k+1)%n])
    _so += n
_holes=[]
_so=len(bpts)
for hl in HOLES:
    c=np.array([p*RREF for p in hl['pts']]).mean(axis=0)
    _holes.append([float(c[0]),float(c[1])])
    _so += hl['n']
_rp=[]; _sp=[]
for (jlo,jhi,izlo,izhi) in DIG:
    _rp.append(Path([[jlo*step*RREF,ZL[izlo]],[jhi*step*RREF,ZL[izlo]],[jhi*step*RREF,ZL[izhi]],
                     [jlo*step*RREF,ZL[izhi]],[jlo*step*RREF,ZL[izlo]]]))
for hl in HOLES:
    q=[[p*RREF,z] for p,z in hl['pts']]; _sp.append(Path(q+[q[0]]))
_t=tr.triangulate(dict(vertices=np.array(_pts),segments=np.array(_seg),holes=np.array(_holes)), 'p')
patch=0
for t3 in _t['triangles']:
    a,b,cc=[int(x) for x in t3]
    _c=np.array([_pts[a],_pts[b],_pts[cc]]).mean(axis=0)
    pass  # CDT 的 segments 已约束外边界，无需再判矩形
    if any(Pp.contains_point(_c) for Pp in _sp): continue
    cr=(_pts[b][0]-_pts[a][0])*(_pts[cc][1]-_pts[a][1])-(_pts[b][1]-_pts[a][1])*(_pts[cc][0]-_pts[a][0])
    ids=[allvid[a],allvid[b],allvid[cc]] if cr>0 else [allvid[a],allvid[cc],allvid[b]]
    if any(tuple(sorted((ids[i],ids[(i+1)%3]))) in BODY_E for i in range(3)): continue
    addf(ids,"patch"); patch+=1

# ---- 流管 ----
NR=11; rings=[SEAM]
for r in range(1,NR+1):
    t=r/NR; rings.append([addv(tube(ti+(1-ti)*t,p)) for ti,p in zip(TI,PH)])
for r in range(NR):
    for k in range(NS):
        kn=(k+1)%NS
        addf([rings[r][k],rings[r][kn],rings[r+1][kn],rings[r+1][k]],"spout")

# ---- 柄管：seamA → 外弯 → seamB ----
if HD:
    A=HRING[0]; B=HRING[1]; nA=len(A); nB=len(B)
    PAc=np.mean([V[i] for i in A],axis=0); PBc=np.mean([V[i] for i in B],axis=0)
    nOut=wall_n(hA,2.55)
    Cmid=0.5*(PAc+PBc)+nOut*HO
    def bez(t): return (1-t)**2*PAc+2*t*(1-t)*Cmid+t*t*PBc
    e1A=np.array(V[A[0]])-PAc; e1A/=np.linalg.norm(e1A)
    e1B=np.array(V[B[0]])-PBc; e1B/=np.linalg.norm(e1B)
    def slerp(u,v,t):
        dd=float(np.clip(u@v,-1,1)); om=math.acos(dd)
        if om<1e-6: return u.copy()
        return (math.sin((1-t)*om)*u+math.sin(t*om)*v)/math.sin(om)
    M=10; prev=A
    for r in range(1,M):
        t=r/M
        c=bez(t); T=bez(min(1,t+1e-3))-bez(max(0,t-1e-3)); T/=np.linalg.norm(T)
        e1=slerp(e1A,e1B,t); e1=e1-(e1@T)*T; e1/=np.linalg.norm(e1)
        e2=np.cross(T,e1)
        rad=1.15
        ids=[addv(c+rad*(math.cos(2*math.pi*k/nA)*e1+math.sin(2*math.pi*k/nA)*e2)) for k in range(nA)]
        for k in range(nA):
            kn=(k+1)%nA
            addf([prev[k],prev[kn],ids[kn],ids[k]],"handle")
        prev=ids
    for k in range(nA):
        kn=(k+1)%nA
        addf([prev[k],prev[kn],B[kn%nB],B[k%nB]],"handle")

# ---- 压缩 + 验收 ----
used=sorted({i for f in F for i in f}); rm={a:b for b,a in enumerate(used)}
V=[V[i] for i in used]; F=[[rm[i] for i in f] for f in F]
EC={}
for f in F:
    for i in range(len(f)):
        k=tuple(sorted((f[i],f[(i+1)%len(f)]))); EC[k]=EC.get(k,0)+1
nv=len(V); E=len(EC); Fn=len(F); chi=nv-E+Fn
bnd=[k for k,c in EC.items() if c==1]; nonm=[k for k,c in EC.items() if c>2]
rep=dict(name=NAME,V=nv,E=E,F=Fn,chi=chi,boundary_edges=len(bnd),nonmanifold_edges=len(nonm),
         flow_seam=NS,handle_rings=(16 if HD else 0),residual=float(RES),
         expect_chi=(-1 if HD else 1),patch_tris=patch,
         handle_quads=sum(1 for l in L if l=="handle"))
print(json.dumps(rep,ensure_ascii=False,indent=2))
obj='/home/user/Doubao/chats/38459349869194242/%s_三件拓扑.obj'%NAME
ln=["# %s flow+handle+foot | V=%d E=%d F=%d chi=%d"%(NAME,nv,E,Fn,chi)]
for p in V: ln.append("v %.6f %.6f %.6f"%tuple(p))
cur=None
for f,l in zip(F,L):
    if l!=cur: ln.append("g "+l); cur=l
    ln.append("f "+" ".join(str(i+1) for i in f))
open(obj,'w').write("\n".join(ln)+"\n")
json.dump(rep,open('/home/user/Doubao/chats/38459349869194242/%s_三件报告.json'%NAME,'w'),ensure_ascii=False,indent=2)
print('->',obj)

# ---- 诊断 ----
EM={}
for fi,f in enumerate(F):
    for i in range(len(f)):
        k=tuple(sorted((f[i],f[(i+1)%len(f)])))
        EM.setdefault(k,[]).append(LAYOUT[fi] if 'LAYOUT' in globals() else L[fi])
bad3=[(k,v) for k,v in EM.items() if len(v)>2]
bad1=[(k,v) for k,v in EM.items() if len(v)==1]
from collections import Counter
print("非流形边 layer 组合:", Counter(tuple(sorted(v)) for k,v in bad3))
print("边界边 layer 组合:", Counter(tuple(v) for k,v in bad1))
