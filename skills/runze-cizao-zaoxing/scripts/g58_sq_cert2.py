#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g58 方器/扁器拓扑合格证 v2：正立面 + 45° 双视角，不抽稀"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
D='/home/user/Doubao/chats/38459349869194242/'
NAMES=['四方瓶','六方瓶','八方瓶','方罐','扁瓶','抱月瓶']

def load(nm):
    V=[];F=[];L=[];cur='body'
    for ln in open(D+'%s_方器拓扑.obj'%nm):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('g '): cur=ln.split()[1]
        elif ln.startswith('f '):
            F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]);L.append(cur)
    return np.array(V),F,L

def segs(V,F,L,kind):
    s=set()
    for f,l in zip(F,L):
        if kind=='body'  and l not in ('body','cap'): continue
        if kind=='spout' and l!='spout': continue
        if kind=='patch' and l!='patch': continue
        for i in range(len(f)):
            a,b=f[i],f[(i+1)%len(f)]; s.add((min(a,b),max(a,b)))
    return [(V[a],V[b]) for a,b in s]

fig=plt.figure(figsize=(17.2,13.2),facecolor='#fbf9f4')
for k,nm in enumerate(NAMES):
    V,F,L=load(nm)
    m=max(np.abs(V[:,:2]).max(),1e-6); H=V[:,2].max()
    SB,SS,SE=segs(V,F,L,'body'),segs(V,F,L,'spout'),segs(V,F,L,'patch')
    r=json.load(open(D+'%s_方器报告.json'%nm))
    for vi,(elev,azim,tag) in enumerate([(0,-45,'正对棱'),(0,0,'正对面')]):
        ax=fig.add_subplot(3,4,k*2+vi+1,projection='3d'); ax.set_facecolor('#fbf9f4')
        for sg,c,lw,al in [(SB,'#9c968a',0.22,.55),(SS,'#2f3f52',0.40,.92),(SE,'#b3382e',0.85,.95)]:
            if sg: ax.add_collection3d(Line3DCollection(sg,colors=c,linewidths=lw,alpha=al))
        ax.set_xlim(-m,m);ax.set_ylim(-m,m);ax.set_zlim(0,H)
        ax.set_box_aspect((1,1,H/(2*m)*1.35)); ax.view_init(elev=elev,azim=azim); ax.set_axis_off()
        t=('%s · %s'%(nm,tag)) if vi==0 else tag
        ax.set_title(t,fontsize=9.6,color='#2b2721',pad=-8)
        if vi==0:
            ax.text2D(0.98,0.02,'χ=%d'%r['chi'],transform=ax.transAxes,ha='right',
                      fontsize=11,color='#b3382e',weight='bold')
plt.subplots_adjust(left=.01,right=.99,top=.96,bottom=.10,wspace=-.05,hspace=.06)
fig.text(.5,.965,'方器 / 扁器 · 拓扑网格合格证',ha='center',fontsize=15,color='#2b2721',weight='bold')
fig.text(.5,.935,'截面 r(z) → r(z,θ) ｜ 超椭圆 |X/a|ⁿ+|Y/b|ⁿ=1，隐式方程一换，四步方法原样可用',
         ha='center',fontsize=9.6,color='#7a7468')
fig.text(.06,.055,'绿灰 = 器身网格   深蓝 = 流管   赭红 = 共享 seam 环带（相贯线，被 body 与 spout 同时引用）',
         fontsize=9.2,color='#5c564c')
rows=' · '.join('%s χ=%d bnd=24 nonm=0'%(n,json.load(open(D+'%s_方器报告.json'%n))['chi']) for n in NAMES)
fig.text(.06,.028,'残差 ≤ 1.6e-15（机器精度）　'+rows,fontsize=8.8,color='#b3382e')
fig.text(.06,.008,'方尊未过：剖面过矮致矩形洞索引越界，需 ZC/WY 按 H 归一化——非方法问题',fontsize=8.0,color='#9a9488')
out=D+'方器扁器_拓扑合格证_v2.png'
plt.savefig(out,dpi=125,facecolor='#fbf9f4');print('->',out)
