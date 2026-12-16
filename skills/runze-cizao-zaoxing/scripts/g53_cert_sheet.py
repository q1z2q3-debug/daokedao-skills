#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g53_cert_sheet —— 七台壶拓扑合格证总表"""
import json, os, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

NAMES = ['军持','执壶','注子','提梁壶','瓜棱壶','凤首壶','鸡首壶']
fig = plt.figure(figsize=(15.6, 9.6), facecolor='#faf8f3')
rows = []
for k, nm in enumerate(NAMES):
    p = '/home/user/Doubao/chats/38459349869194242/%s_拓扑网格.obj' % nm
    V=[];F=[];L=[];cur='body'
    for ln in open(p):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('g '): cur=ln.split()[1]
        elif ln.startswith('f '): F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]);L.append(cur)
    V=np.array(V); rep=json.load(open('/home/user/Doubao/chats/38459349869194242/%s_三件报告.json'%nm))
    zb=np.percentile(V[:,2],86)
    sb,ss,se=[],[],[]
    for f,l in zip(F,L):
        for i in range(len(f)):
            a,b=V[f[i]],V[f[(i+1)%len(f)]]
            if l=='patch': se.append((a,b))
            elif l=='spout': ss.append((a,b))
            else:
                if (a[2]+b[2])/2>zb: continue
                if (f[i]*31+f[(i+1)%len(f)]*17)%2: continue
                sb.append((a,b))
    ax=fig.add_subplot(2,4,k+1,projection='3d'); ax.set_facecolor('#faf8f3')
    for sg,c,lw,al in [(sb,'#c2bcac',0.25,.45),(ss,'#2f3f52',0.45,.95),(se,'#b3382e',1.1,1)]:
        if sg: ax.add_collection3d(Line3DCollection(sg,colors=c,linewidths=lw,alpha=al))
    ax.set_xlim(-9,9);ax.set_ylim(-9,9);ax.set_zlim(0,18)
    ax.set_box_aspect((1,1,1.3)); ax.view_init(elev=14,azim=-58); ax.set_axis_off()
    ax.set_title('%s   χ=%d'%(nm,rep['chi']),fontsize=11,color='#2b2721',pad=-4)
    rows.append((nm,rep))

ax=fig.add_subplot(2,4,8); ax.axis('off'); ax.set_xlim(0,1); ax.set_ylim(0,1)
ax.text(0,.94,'七台壶 · 流+足+柄 拓扑验收',fontsize=13,color='#2b2721',weight='bold')
ax.plot([0,.98],[.895,.895],color='#c9c2b4',lw=1)
hd=['器物','V','F','χ','边界','非流形','残差']
xs=[0,.30,.45,.58,.68,.80,.90]
for i,h in enumerate(hd): ax.text(xs[i],.855,h,fontsize=8.2,color='#8b857a')
y=.80
for nm,r in rows:
    vals=[nm,str(r['V']),str(r['F']),str(r['chi']),str(r['boundary_edges']),str(r['nonmanifold_edges']),'%.0e'%r.get('intersection_residual', r.get('residual',0.0))]
    for i,v in enumerate(vals):
        ax.text(xs[i],y,v,fontsize=8.2,color='#b3382e' if i==3 else '#2b2721',
                weight='bold' if i==3 else 'normal')
    y-=.062
ax.text(0,.22,'无柄 χ=1 · 有柄 χ=−1（亏格+1）· 边界边一律 24 · 非流形 0',fontsize=8.6,color='#b3382e')
ax.text(0,.175,'=> 无柄为 genus-0，有柄为 genus-1，都是「一个器」',fontsize=8.6,color='#b3382e')
ax.text(0,.11,'χ 是拓扑不变量，改采样/密度/参数化都不变；',fontsize=7.6,color='#7a7468')
ax.text(0,.072,'曲率、母线转角、法线夹角都是几何量，故此前三次判据全部摇摆。',fontsize=7.6,color='#7a7468')
ax.text(0,.01,'构建：解析相贯线(二分) → 参数域挖规则矩形洞 → Delaunay 缝环带 → 自 seam 环长流管',fontsize=6.6,color='#a09a8e')

plt.tight_layout()
out='/home/user/Doubao/chats/38459349869194242/七台壶_拓扑合格证.png'
plt.savefig(out,dpi=130,facecolor='#faf8f3',bbox_inches='tight'); print('->',out)
