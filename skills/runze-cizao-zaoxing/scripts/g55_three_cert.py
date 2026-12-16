#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g55_three_cert —— 流 / 足 / 柄 三类附加体的拓扑账"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

CASES=[('军持_拓扑网格.obj','军持 · 流 + 足','flow + foot   χ=1  PASS','#2f6b46'),
       ('执壶_三件拓扑.obj','执壶 · 流 + 柄','flow + handle   χ=-13  未闭合','#b3382e')]
fig=plt.figure(figsize=(11.6,7.2),facecolor='#faf8f3')
for k,(fn,t,sub,col) in enumerate(CASES):
    V=[];F=[];L=[];cur='body'
    for ln in open('/home/user/Doubao/chats/38459349869194242/'+fn):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('g '): cur=ln.split()[1]
        elif ln.startswith('f '): F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]);L.append(cur)
    V=np.array(V); zb=np.percentile(V[:,2],86)
    sb,ss,se,sh=[],[],[],[]
    for f,l in zip(F,L):
        for i in range(len(f)):
            a,b=V[f[i]],V[f[(i+1)%len(f)]]
            if l=='patch': se.append((a,b))
            elif l=='spout': ss.append((a,b))
            elif l=='handle': sh.append((a,b))
            else:
                if (a[2]+b[2])/2>zb: continue
                if (f[i]*31+f[(i+1)%len(f)]*17)%2: continue
                sb.append((a,b))
    ax=fig.add_subplot(1,2,k+1,projection='3d'); ax.set_facecolor('#faf8f3')
    for sg,c,lw,al in [(sb,'#a8a294',0.32,.7),(ss,'#2f3f52',0.45,.95),
                       (sh,'#2f6b46',0.7,1.0),(se,'#b3382e',1.1,1)]:
        if sg: ax.add_collection3d(Line3DCollection(sg,colors=c,linewidths=lw,alpha=al))
    ax.set_xlim(-10,10);ax.set_ylim(-10,10);ax.set_zlim(0,20)
    ax.set_box_aspect((1,1,1.25)); ax.view_init(elev=14,azim=-58); ax.set_axis_off()
    ax.set_title(t,fontsize=11.5,color='#2b2721',pad=-2)
    ax.text2D(0.5,0.02,sub,transform=ax.transAxes,ha='center',fontsize=8.5,color=col)
plt.tight_layout()
fig.text(0.055,0.035,"拓扑账：球面 χ=2 → 每挖一洞 −1 → 每接一开口管 ±0 → 每接一两端接壁的柄 −1（亏格+1）",fontsize=9,color='#b3382e')
fig.text(0.055,0.008,"流：χ=2−1=1  PASS（七台）    足：实心踏实底、不围合，χ 不变 PASS    柄：χ=2−3=−1，需两端贯通，本版未闭合",fontsize=8.2,color='#7a7468')
out='/home/user/Doubao/chats/38459349869194242/三类附加体_拓扑账.png'
plt.savefig(out,dpi=130,facecolor='#faf8f3',bbox_inches='tight');print('->',out)
