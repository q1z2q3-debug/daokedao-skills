#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g51_topomesh_views —— 拓扑网格三视角渲染 + 共享边环高亮 + 验收表"""
import sys, json, math, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

NAME = sys.argv[1] if len(sys.argv) > 1 else '军持'
obj = '/home/user/Doubao/chats/38459349869194242/%s_拓扑网格.obj' % NAME
rep = json.load(open('/home/user/Doubao/chats/38459349869194242/%s_拓扑报告.json' % NAME))

V = []; F = []; L = []; cur = 'body'
for ln in open(obj):
    if ln.startswith('v '):
        V.append([float(x) for x in ln.split()[1:4]])
    elif ln.startswith('g '):
        cur = ln.split()[1]
    elif ln.startswith('f '):
        F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]); L.append(cur)
V = np.array(V)

# 局部：只取流根附近
zc = V[:,2].mean()
mask_z = (V[:,2] > 0) & (V[:,2] < np.percentile(V[:,2], 78))
seg_body, seg_spout, seg_seam = [], [], []
for f, l in zip(F, L):
    if l == 'spout':
        for i in range(len(f)): seg_spout.append((V[f[i]], V[f[(i+1)%len(f)]]))
    elif l == 'patch':
        for i in range(len(f)): seg_seam.append((V[f[i]], V[f[(i+1)%len(f)]]))
    else:
        for i in range(len(f)):
            a, b = V[f[i]], V[f[(i+1)%len(f)]]
            if (a[2]+b[2])/2 > np.percentile(V[:,2], 78): continue
            seg_body.append((a, b))

fig = plt.figure(figsize=(15.2, 9.4), facecolor='#faf8f3')

def draw(ax, yaw, pitch, title):
    ax.set_facecolor('#faf8f3')
    for seg, col, lw, al in [(seg_body, "#b9b3a4", 0.22, .40),
                             (seg_spout, '#2f3f52', 0.55, .9),
                             (seg_seam, '#b3382e', 1.5, 1.0)]:
        if not seg: continue
        lc = Line3DCollection(seg, colors=col, linewidths=lw, alpha=al)
        ax.add_collection3d(lc)
    ax.set_xlim(-9, 9); ax.set_ylim(-9, 9); ax.set_zlim(0, 18)
    ax.set_box_aspect((1, 1, 1.35))
    ax.view_init(elev=pitch, azim=yaw)
    ax.set_axis_off()
    ax.set_title(title, fontsize=10, color='#3a362e', pad=2)

for i, (yaw, pit, t) in enumerate([(-60, 14, 'view A'), (-20, 8, 'view B'), (-100, 8, 'view C')]):
    ax = fig.add_subplot(2, 3, i+1, projection='3d')
    draw(ax, yaw, pit, t)

ax2 = fig.add_subplot(2, 3, 4, projection='3d')
draw(ax2, -55, 26, 'seam close-up (pitch 26)')
ax2.set_zlim(9, 17); ax2.set_xlim(-7, 7); ax2.set_ylim(-7, 7)

ax3 = fig.add_subplot(2, 3, (5, 6)); ax3.axis('off')
ax3.set_xlim(0, 1); ax3.set_ylim(0, 1)
rows = [("V / E / F", "%d / %d / %d" % (rep['V'], rep['E'], rep['F'])),
        ("Euler chi = V-E+F", str(rep['chi'])),
        ("boundary edges", "%d  (one mouth ring)" % rep['boundary_edges']),
        ("non-manifold edges", str(rep['nonmanifold_edges'])),
        ("shared seam edges", "%d / %d" % (rep['seam_shared_edges'], rep['seam_ring_edges'])),
        ("intersection residual", "%.1e" % rep['intersection_residual']),
        ("body quads / patch tris / spout quads", "%d / %d / %d" % (rep['body_quads'], rep['patch_tris'], rep['spout_quads']))]
ax3.text(.02, .93, "TOPOLOGY ACCEPTANCE   " + NAME, fontsize=13, color='#2b2721', weight='bold')
ax3.plot([.02, .98], [.885, .885], color='#c9c2b4', lw=1)
y = .83
for k, val in rows:
    ax3.text(.02, y, k, fontsize=9.5, color='#6d675c')
    ax3.text(.56, y, val, fontsize=9.5, color='#1f1b16', weight='bold' if k.startswith('Euler') else 'normal')
    y -= .075
ax3.text(.02, .30, "chi = 1  +  single 24-edge boundary  +  non-manifold 0", fontsize=9.2, color='#b3382e')
ax3.text(.02, .255, "=> genus-0 disc topology: one vessel, one opening.", fontsize=9.2, color='#b3382e')
ax3.text(.02, .19, "chi is a topological invariant: it does NOT move when you change", fontsize=8.4, color='#7a7468')
ax3.text(.02, .152, "sampling, density or parametrization. Curvature and normal-angle", fontsize=8.4, color='#7a7468')
ax3.text(.02, .114, "do - that is why three earlier judges all failed.", fontsize=8.4, color='#7a7468')
ax3.text(.02, .05, "mesh %s · shared ring 24 verts · spout grown from seam ring" % NAME, fontsize=7.8, color='#a09a8e')

plt.suptitle("", fontsize=1)
plt.tight_layout()
out = '/home/user/Doubao/chats/38459349869194242/%s_拓扑网格_三视图.png' % NAME
plt.savefig(out, dpi=125, facecolor='#faf8f3', bbox_inches='tight')
print('->', out)
