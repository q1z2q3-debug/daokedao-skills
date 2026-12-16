#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g60_uv_wrap —— 真 UV 展铺：把纹饰按 (θ, z) 贴到军持曲面上

为什么这是"真"的而不是"贴片"：
军持器身是旋转面，正交投影下任一点满足 x²+y²=r(z)²。
所以屏幕每个像素 (x,z) 只有一个前表面点 y=−√(r²−x²)，
它的 UV 不是猜的，是**解析**出来的：u=(θ+π)/2π，v=z/H。
转视角只等于 u 加一个偏移量 —— 纹饰随器转，不随屏幕转。
这样"接缝"才有确定位置（u=0/1），才能被数值检验。
"""
import json, math, numpy as np, sys
sys.path.insert(0,'/home/user/Doubao/chats/38459349869194242/scripts')
from PIL import Image
import g28_suface as g
D='/home/user/Doubao/chats/38459349869194242/'

d,ys,rs=g.load('军持')
ys=np.asarray(ys,float); rs=np.asarray(rs,float)
o=np.argsort(ys); ys,rs=ys[o],rs[o]; H=float(ys.max())
def R(z): return max(1e-6,float(np.interp(np.clip(z,0,H),ys,rs)))
def dR(z):
    h=1e-3; return (R(z+h)-R(z-h))/(2*h)

# ---------- 纹饰：无缝化（左右交叉混合，把 u=0 的断口融掉） ----------
src=Image.open('/tmp/huluwa.png').convert('RGB')
A=np.asarray(src).astype(np.float32); W0=A.shape[1]
# 环形闭合：两端各向"镜像对折"过渡，使第0列与末列严格同色（B[0]=B[-1]=½(A[0]+A[-1])）
OV=64
B=A.copy(); rv=A[:,::-1]
al=np.linspace(0.5,0.0,OV)[None,:,None]
B[:,:OV]  = A[:,:OV ]*(1-al)+rv[:,:OV ]*al
al2=np.linspace(0.0,0.5,OV)[None,:,None]
B[:,-OV:] = A[:,-OV:]*(1-al2)+rv[:,-OV:]*al2
IMG=B; IH,IW=IMG.shape[:2]
print('纹饰 环形闭合: %dx%d，两端对折过渡 %d 列'%(IW,IH,OV))

def sample(u,v):
    fx=np.clip(u,0,0.999999)*(IW-1); fy=np.clip(1-v,0,0.999999)*(IH-1)
    x0=int(fx); y0=int(fy); x1=min(x0+1,IW-1); y1=min(y0+1,IH-1)
    ax=fx-x0; ay=fy-y0
    c=(IMG[y0,x0]*(1-ax)*(1-ay)+IMG[y0,x1]*ax*(1-ay)
       +IMG[y1,x0]*(1-ax)*ay+IMG[y1,x1]*ax*ay)
    return c

L=np.array([-0.42,-0.62,0.66]); L/=np.linalg.norm(L)

def render(azim, Wp=680, Hp=880, zh=1.06, xh=1.30):
    rmax=max(rs); Zt=H*zh; Xt=rmax*xh
    img=np.zeros((Hp,Wp,3),np.float32); 
    zs=np.linspace(0,Zt,Hp); xs=np.linspace(-Xt,Xt,Wp)
    U=np.zeros((Hp,Wp),np.float32); V=np.zeros((Hp,Wp),np.float32); M=np.zeros((Hp,Wp),bool)
    for iy,z in enumerate(zs[::-1]):
        r=R(z); k=abs(dR(z)); nz=-dR(z)
        for ix,x in enumerate(xs):
            if abs(x)>=r: continue
            y=-math.sqrt(max(r*r-x*x,0.0))
            th=math.atan2(y,x)-azim
            u=((th+math.pi)/(2*math.pi))%1.0
            v=z/H
            nx,ny=x/r,y/r
            nn=math.sqrt(nx*nx+ny*ny+nz*nz)
            lam=max(0.0,(nx*L[0]+ny*L[1]+nz*L[2])/nn)
            sh=0.34+0.80*lam
            img[iy,ix]=np.clip(sample(u,v)*sh,0,255)
            U[iy,ix]=u; V[iy,ix]=v; M[iy,ix]=True
    return img.astype(np.uint8),U,V,M

# ---------- 接缝数值检验：u 跨 0/1 的色差 vs 普通相邻色差 ----------
def seam_test():
    vals=[]
    for z in np.linspace(H*0.08,H*0.92,60):
        a=sample(0.9995,z/H); b=sample(0.0005,z/H)
        vals.append(float(np.linalg.norm(a-b)))
    return np.array(vals)

jd=seam_test()
seam_mean=float(jd.mean())
# 普通相邻色差基准
ref=[]
for _ in range(400):
    u=np.random.rand()*0.9+0.05; v=np.random.rand()*0.8+0.1
    ref.append(np.linalg.norm(sample(u,v)-sample(u+0.0006,v)))
ref_mean=float(np.mean(ref))
print('接缝色差均值 %.2f ｜ 普通相邻色差均值 %.2f ｜ 比值 %.2f'%(seam_mean,ref_mean,seam_mean/max(ref_mean,1e-6)))
print('判定:', 'PASS 无缝' if seam_mean/ref_mean<2.5 else 'FAIL 可见断口')

views=[(0.0,'正面'),(math.pi/2,'右转90°'),(math.pi,'背面'),(-math.pi/2,'左转90°')]
outs=[]
for az,tag in views:
    im,U,V,M=render(az); outs.append(im)
    print('渲染',tag)

fig=np.concatenate([np.pad(o,((0,0),(8,8),(0,0)),constant_values=245) for o in outs],axis=1)
Image.fromarray(fig).save(D+'军持_UV展铺_四视角.png')
Image.fromarray(outs[0]).save(D+'军持_UV展铺_正面.png')
print('->',D+'军持_UV展铺_四视角.png')
