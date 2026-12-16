#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g52_make_viewer —— 生成离线可旋转拓扑查看器（canvas 自投影，零外链）"""
import json, os
NAMES = ['军持', '执壶', '注子', '提梁壶', '瓜棱壶', '凤首壶', '鸡首壶']
DATA = []
for nm in NAMES:
    p = '/home/user/Doubao/chats/38459349869194242/%s_三件拓扑.obj' % nm
    if not os.path.exists(p): continue
    V = []; F = []; L = []; cur = 'body'
    for ln in open(p):
        if ln.startswith('v '): V.append([round(float(x), 2) for x in ln.split()[1:4]])
        elif ln.startswith('g '): cur = ln.split()[1]
        elif ln.startswith('f '): F.append([int(x.split('/')[0])-1 for x in ln.split()[1:]]); L.append(cur)
    keep_v = set(); E = []; SE = []; H = []
    for f, l in zip(F, L):
        n = len(f)
        for i in range(n):
            a, b = f[i], f[(i+1) % n]
            if l == 'patch': SE.append([a, b]); keep_v |= {a, b}
            elif l == 'spout':
                E.append([a, b]); keep_v |= {a, b}
            elif l == 'handle':
                H.append([a, b]); keep_v |= {a, b}
            else:
                if (a*31+b*17) % 3 == 0: E.append([a, b]); keep_v |= {a, b}
    ids = sorted(keep_v); mp = {o: k for k, o in enumerate(ids)}
    V2 = [[V[i][0], V[i][2], -V[i][1]] for i in ids]   # 转成 y 向上、z 朝前
    E2 = [[mp[a], mp[b]] for a, b in E if a in mp and b in mp]
    SE2 = [[mp[a], mp[b]] for a, b in SE if a in mp and b in mp]
    H2 = [[mp[a], mp[b]] for a, b in H if a in mp and b in mp]
    rep = json.load(open('/home/user/Doubao/chats/38459349869194242/%s_三件报告.json' % nm))
    DATA.append(dict(n=nm, v=V2, e=E2, s=SE2, h=H2,
                r=[rep['V'], rep['E'], rep['F'], rep['chi'],
                   rep['boundary_edges'], rep['nonmanifold_edges'],
                   rep.get('intersection_residual', rep.get('residual', 0.0))]))
    print(nm, 'verts', len(V2), 'edges', len(E2), 'seam', len(SE2))

payload = json.dumps(DATA, separators=(',', ':'), ensure_ascii=False)
HTML = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>器物拓扑网格查看器</title><style>
html,body{margin:0;height:100%;background:#faf8f3;font-family:-apple-system,"PingFang SC",sans-serif;color:#2b2721;overflow:hidden}
#c{display:block;width:100%;height:100%;cursor:grab}#c.drag{cursor:grabbing}
#hud{position:fixed;left:22px;top:20px;font-size:12px;line-height:1.7}
#hud b{font-size:15px;letter-spacing:.5px}
#tab{position:fixed;left:22px;bottom:20px;display:flex;gap:6px;flex-wrap:wrap;max-width:60vw}
#tab button{border:1px solid #cfc8ba;background:#fffdf8;color:#4a453c;padding:5px 11px;border-radius:3px;
font-size:12px;cursor:pointer}
#tab button.on{background:#2b2721;color:#f7f3ea;border-color:#2b2721}
#rep{position:fixed;right:22px;top:20px;font-size:11.5px;line-height:1.85;text-align:right;color:#6d675c}
#rep b{color:#b3382e;font-size:13px}
#tip{position:fixed;right:22px;bottom:20px;font-size:11px;color:#a09a8e}
</style></head><body><canvas id="c"></canvas>
<div id="hud"><b id="nm"></b><div id="sub" style="color:#8b857a"></div></div>
<div id="rep"></div><div id="tab"></div>
<div id="tip">拖拽旋转 · 滚轮缩放 · 红色 = 共享 seam 环带 · 绿色 = 柄</div>
<script>
const D=__DATA__;let ci=Math.max(0,parseInt(new URLSearchParams(location.search).get('i')||'0')||0),yaw=-0.9,pitch=0.22,zoom=1,auto=true;
const cv=document.getElementById('c'),ctx=cv.getContext('2d');
function rs(){cv.width=innerWidth*devicePixelRatio;cv.height=innerHeight*devicePixelRatio;
cv.style.width=innerWidth+'px';cv.style.height=innerHeight+'px';}
rs();addEventListener('resize',rs);
const tab=document.getElementById('tab');
D.forEach((d,i)=>{const b=document.createElement('button');b.textContent=d.n;
b.onclick=()=>{ci=i;auto=false;sync();};tab.appendChild(b);});
function sync(){[...tab.children].forEach((b,i)=>b.classList.toggle('on',i===ci));
const d=D[ci];document.getElementById('nm').textContent=d.n+' · 拓扑网格';
document.getElementById('sub').textContent=d.r[0]+' verts · '+d.r[1]+' edges · '+d.r[2]+' faces';
document.getElementById('rep').innerHTML='<b>χ = '+d.r[3]+'</b><br>边界边 '+d.r[4]+' (口沿一环)<br>非流形边 '+d.r[5]+
'<br>相贯残差 '+d.r[6].toExponential(1)+'<br><span style="color:#b3382e">'+((d.r[3]===1)?'genus-0 · 无柄':'genus-1 · 有柄（亏格+1）')+'</span>';}
let drag=false,lx=0,ly=0;
cv.onmousedown=e=>{drag=true;auto=false;lx=e.clientX;ly=e.clientY;cv.classList.add('drag');};
addEventListener('mouseup',()=>{drag=false;cv.classList.remove('drag');});
addEventListener('mousemove',e=>{if(!drag)return;yaw+=(e.clientX-lx)*0.008;pitch+=(e.clientY-ly)*0.006;
pitch=Math.max(-1.35,Math.min(1.35,pitch));lx=e.clientX;ly=e.clientY;});
cv.onwheel=e=>{e.preventDefault();zoom*=e.deltaY>0?0.93:1.07;zoom=Math.max(.35,Math.min(6,zoom));};
let tx=0,ty=0;
cv.ontouchstart=e=>{auto=false;tx=e.touches[0].clientX;ty=e.touches[0].clientY;};
cv.ontouchmove=e=>{e.preventDefault();yaw+=(e.touches[0].clientX-tx)*0.01;pitch+=(e.touches[0].clientY-ty)*0.008;
pitch=Math.max(-1.35,Math.min(1.35,pitch));tx=e.touches[0].clientX;ty=e.touches[0].clientY;};
function draw(){
  const W=cv.width,H=cv.height;ctx.clearRect(0,0,W,H);
  const d=D[ci],v=d.v;
  const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
  let mnx=1e9,mxx=-1e9,mny=1e9,mxy=-1e9,mnz=1e9,mxz=-1e9;
  const P=new Array(v.length);
  for(let i=0;i<v.length;i++){
    const x=v[i][0],y=v[i][1],z=v[i][2];
    let X=x*cy+z*sy, Z=-x*sy+z*cy;
    let Y=y*cp-Z*sp; Z=y*sp+Z*cp;
    P[i]=[X,Y,Z];
    if(X<mnx)mnx=X;if(X>mxx)mxx=X;if(Y<mny)mny=Y;if(Y>mxy)mxy=Y;if(Z<mnz)mnz=Z;if(Z>mxz)mxz=Z;
  }
  const s=Math.min(W/(mxx-mnx+2),H/(mxy-mny+2))*0.82*zoom*devicePixelRatio;
  const ox=W/2-(mnx+mxx)/2*s, oy=H/2+(mny+mxy)/2*s;
  function pr(p){return [ox+p[0]*s, oy-p[1]*s, p[2]];}
  const segs=[];
  for(const e of d.e)segs.push([e,P[e[0]],P[e[1]],0]);
  for(const e of d.s)segs.push([e,P[e[0]],P[e[1]],1]);
  for(const e of (d.h||[]))segs.push([e,P[e[0]],P[e[1]],2]);
  segs.sort((a,b)=>((a[1][2]+a[2][2])-(b[1][2]+b[2][2])));
  const zr=mxz-mnz+1e-6;
  for(const [e,A,B,kind] of segs){
    const p=pr(A),q=pr(B);
    const dep=((A[2]+B[2])/2-mnz)/zr;
    if(kind===1){ctx.strokeStyle='rgba(179,56,46,'+(0.45+0.55*dep)+')';ctx.lineWidth=1.5*devicePixelRatio;}
    else if(kind===2){ctx.strokeStyle='rgba(38,102,64,'+(0.40+0.60*dep)+')';ctx.lineWidth=1.15*devicePixelRatio;}
    else{const a=0.10+0.62*dep;ctx.strokeStyle='rgba(58,52,42,'+a+')';ctx.lineWidth=0.55*devicePixelRatio;}
    ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.stroke();
  }
  if(auto)yaw+=0.0035;
  requestAnimationFrame(draw);
}
sync();draw();
</script></body></html>"""
open('/home/user/Doubao/chats/38459349869194242/器物拓扑网格_可旋转.html', 'w').write(HTML.replace('__DATA__', payload))
print('html bytes', len(payload))
