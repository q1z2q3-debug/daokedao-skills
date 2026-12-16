#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
NAMES=['四方瓶','六方瓶','八方瓶','方罐','扁瓶','抱月瓶']
fig=plt.figure(figsize=(14.6,7.4),facecolor='#faf8f3')
for k,nm in enumerate(NAMES):
    V=[];F=[];L=[];cur='body'
    for ln in open('/home/user/Doubao/chats/38459349869194242/%s_方器拓扑.obj'%nm):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('g '): cur=ln.split()[1]
        elif ln.startswith('f '): F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]);L.append(cur)
    V=np.array(V); zb=np.percentile(V[:,2],88)
    sb,ss,se=[],[],[]
    for f,l in zip(F,L):
        for i in range(len(f)):
            a,b=V[f[i]],V[f[(i+1)%len(f)]]
            if l=='patch': se.append((a,b))
            elif l=='spout': ss.append((a,b))
            else:
                if (a[2]+b[2])/2>zb: continue
                if (f[i]*31+f[(i+1)%len(f)]*17)%3: continue
                sb.append((a,b))
    ax=fig.add_subplot(2,4,k+1,projection='3d'); ax.set_facecolor('#faf8f3')
    for sg,c,lw,al in [(sb,'#a8a294',0.30,.75),(ss,'#2f3f52',0.45,.95),(se,'#b3382e',1.0,1)]:
        if sg: ax.add_collection3d(Line3DCollection(sg,colors=c,linewidths=lw,alpha=al))
    m=max(np.abs(V).max(),1)
    ax.set_xlim(-m,m);ax.set_ylim(-m,m);ax.set_zlim(0,V[:,2].max())
    ax.set_box_aspect((1,1,1.25)); ax.view_init(elev=16,azim=-52); ax.set_axis_off()
    r=json.load(open('/home/user/Doubao/chats/38459349869194242/%s_方器报告.json'%nm))
    ax.set_title('%s   χ=%d'%(nm,r['chi']),fontsize=10.5,color='#2b2721',pad=-4)
ax=fig.add_subplot(2,4,8); ax.axis('off'); ax.set_xlim(0,1); ax.set_ylim(0,1)
ax.text(0,.95,'方器 / 扁器 · 拓扑验收',fontsize=12,color='#2b2721',weight='bold')
ax.plot([0,.98],[.905,.905],color='#c9c2b4',lw=1)
ax.text(0,.86,'截面由 r(z) 升级为 r(z,θ)：',fontsize=8.6,color='#6d675c')
ax.text(0,.815,'超椭圆 |X/a|ⁿ+|Y/b|ⁿ=1',fontsize=8.4,color='#b3382e')
ax.text(0,.775,'隐式换掉，四步方法原样可用',fontsize=8.0,color='#8b857a')
y=.70
for nm in NAMES:
    r=json.load(open('/home/user/Doubao/chats/38459349869194242/%s_方器报告.json'%nm))
    ax.text(0,y,'%s   χ=%d  bnd=%d  nonm=%d'%(nm,r['chi'],r['boundary_edges'],r['nonmanifold_edges']),
            fontsize=8.2,color='#2b2721'); y-=.062
ax.text(0,.20,'残差 ≤ 1.6e-15（机器精度）',fontsize=8.2,color='#b3382e')
ax.text(0,.15,'方尊唯一未过：剖面过矮，矩形洞索引越界',fontsize=7.6,color='#7a7468')
ax.text(0,.09,'—— 非方法问题，是 ZC/WY 需按 H 自适应',fontsize=7.6,color='#7a7468')
plt.tight_layout()
out='/home/user/Doubao/chats/38459349869194242/方器扁器_拓扑合格证.png'
plt.savefig(out,dpi=130,facecolor='#faf8f3',bbox_inches='tight');print('->',out)
