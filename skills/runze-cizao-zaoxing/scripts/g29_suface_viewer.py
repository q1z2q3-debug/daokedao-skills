# -*- coding: utf-8 -*-
"""g29 素面形制 · 可旋转查看器：单文件零外链 HTML。
JS 逐屏幕行软件渲染回转体（与 g28 同算法），拖动改光照方位 → 器随光转。
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ear_lib, lid_lib, foot_lib, spout_lib

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
ORDER = [
         '天球', '葫芦', '梅瓶', '玉壶春瓶', '花觚', '蒜头瓶', '瓜棱瓶', '菱花盘口瓶', '海棠瓶', '出戟尊', '棱纸槌瓶', '瓜棱罐', '棱腹瓶', '菊瓣瓶', '莲瓣瓶', '葵瓣口瓶', '莲瓣罐', '苹果尊', '太白尊', '橄榄瓶', '观音瓶', '凤尾尊', '弦纹瓶', '纸槌瓶', '棒槌瓶', '油锤瓶', '鸡腿瓶', '胆瓶', '笔筒', '大缸', '将军罐', '壮罐', '灯笼瓶', '盘口瓶', '洗口瓶', '直颈瓶', '长颈瓶', '牛头尊', '鱼篓尊', '石榴尊', '琵琶尊', '双陆尊', '甘露瓶', '藏草瓶', '无挡尊', '莱菔尊', '萝卜瓶', '扁瓶', '抱月瓶', '宝月瓶', '扁壶', '四方瓶', '六方瓶', '八方瓶', '方尊', '方罐', '扁方瓶',
         '贯耳瓶', '双耳瓶', '螭耳瓶', '象耳瓶', '铺首衔环瓶', '抱月瓶·双耳',
         '将军罐·带盖', '壮罐·带盖', '甘露瓶·带盖',
         '三足炉', '四足方炉', '三足冲耳炉', '高足杯',
         '瓜棱壶', '执壶', '注子', '提梁壶', '军持', '凤首壶', '鸡首壶',
         '委角方瓶', '委角长方炉', '委角方洗', '委角方盒', '委角方笔筒']
SHORT = {'天球': '天球瓶', '瓜棱瓶': '瓜棱瓶', '葫芦': '葫芦瓶', '苹果尊': '苹果尊', '太白尊': '太白尊',
         '梅瓶': '梅瓶', '橄榄瓶': '橄榄瓶', '观音瓶': '观音瓶', '凤尾尊': '凤尾尊', '弦纹瓶': '弦纹瓶',
         '纸槌瓶': '纸槌瓶', '棒槌瓶': '棒槌瓶', '油锤瓶': '油锤瓶', '鸡腿瓶': '鸡腿瓶', '胆瓶': '胆瓶',
         '玉壶春瓶': '玉壶春', '蒜头瓶': '蒜头瓶', '花觚': '花觚', '笔筒': '笔筒', '大缸': '大缸',
         '菱花盘口瓶': '菱花盘口', '海棠瓶': '海棠瓶', '出戟尊': '出戟尊',
         '棱纸槌瓶': '棱纸槌', '瓜棱罐': '瓜棱罐', '棱腹瓶': '棱腹瓶',
         '四方瓶': '四方瓶', '六方瓶': '六方瓶', '八方瓶': '八方瓶',
         '方尊': '方尊', '方罐': '方罐', '扁方瓶': '扁方瓶'}
FLAT = {'扁瓶': 0.50, '抱月瓶': 0.40, '宝月瓶': 0.44, '扁壶': 0.44}
CORNER = {'委角方瓶': (0.155, 0.56), '委角长方炉': (0.135, 0.58), '委角方洗': (0.165, 0.56),
          '委角方盒': (0.145, 0.56), '委角方笔筒': (0.125, 0.54)}
SQUARE = {'委角方瓶': (4, 1.00), '委角长方炉': (4, 0.70), '委角方洗': (4, 1.00),
          '委角方盒': (4, 1.00), '委角方笔筒': (4, 1.00),
          '四方瓶': (4, 1.00), '六方瓶': (6, 1.00), '八方瓶': (8, 1.00),
          '方尊': (4, 1.00), '方罐': (4, 1.00), '扁方瓶': (4, 0.66)}
FLUTE = {'瓜棱瓶': (12, 0.055), '瓜棱壶': (12, 0.045), '瓜棱壶': (12, 0.045), '菱花盘口瓶': (6, 0.050), '海棠瓶': (4, 0.075),
         '出戟尊': (4, 0.030), '棱纸槌瓶': (8, 0.050), '瓜棱罐': (14, 0.050), '棱腹瓶': (8, 0.045), '菊瓣瓶': (40, 0.026), '莲瓣瓶': (20, 0.034), '葵瓣口瓶': (8, 0.042), '莲瓣罐': (16, 0.040)}

data = []
for n in ORDER:
    p = D / (n + '_剖面.json')
    if not p.exists():
        p = D / (n.replace('瓶', '') + '_剖面.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    ring = [[round(float(a), 3), round(float(b), 3)] for a, b in d['pts']][::2]   # 隔点取，JS 里足够
    e = ear_lib.EAR.get(n); l = lid_lib.LID.get(n); f = foot_lib.FOOT.get(n)
    E = None if e is None else dict(k=e['kind'], y1=float(e['y1']), y2=float(e['y2']),
                                    w=float(e['w']), out=float(e['out']))
    L = None if l is None else dict(cp=[[float(a), float(b)] for a, b in l['cp']],
                                    kb=[float(l['knob'][0]), float(l['knob'][1])])
    Ff = None if f is None else dict(n=int(f['n']), h=float(f['h']), r=float(f['r']),
                                     ring=float(f['ring']), ph=float(f['phase']), k=f['kind'])
    sp = spout_lib.SPOUT.get(n); hd = spout_lib.HANDLE.get(n)
    SP_ = None if sp is None else dict(th=float(sp['th']), y1=float(sp['y1']), y2=float(sp['y2']),
                                       out=float(sp['out']), w1=float(sp['w1']), w2=float(sp['w2']), tip=sp['tip'])
    HD_ = None if hd is None else dict(kind=hd['kind'], th=float(hd['th']), y1=float(hd['y1']),
                                       y2=float(hd['y2']), out=float(hd['out']), w=float(hd['w']), over=float(hd['over']))
    data.append(dict(n=SHORT.get(n, n), H=d['H'], D=d['D'], rim=d['rim'], base=d['base'],
                     R=ring, F=FLUTE.get(n, (0, 0))[0], FA=FLUTE.get(n, (0, 0))[1],
                     SQ=SQUARE.get(n, None), CN=CORNER.get(n, None), K=FLAT.get(n, 1.0), E=E, L=L, FT=Ff, SPO=SP_, HD=HD_))

HTML = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>素面形制 · 77 台 · 可旋转</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{height:100vh;overflow:hidden;background:#F4F1E9;color:#221F1A;
 font-family:system-ui,-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;overflow:hidden}
#wrap{position:fixed;inset:0;display:flex}
#stage{flex:1;position:relative;min-width:0;overflow:hidden}
#stage canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab}
canvas.drag{cursor:grabbing}
#side{width:300px;border-left:1px solid #E2DBCB;background:#FAF8F3;overflow:auto;padding:18px 18px 26px}
h1{font-size:17px;font-weight:600;letter-spacing:.02em}
h1 span{font-weight:400;font-size:12px;color:#9A9182;margin-left:6px}
#meta{margin-top:14px;font-size:12px;line-height:1.9;color:#6B6458}
#meta b{color:#2A5490;font-weight:600}
#list{margin-top:16px;display:grid;grid-template-columns:1fr 1fr;gap:6px}
#list button{font:inherit;font-size:12px;padding:7px 4px;border:1px solid #E2DBCB;background:#fff;
 color:#4A463E;border-radius:4px;cursor:pointer;transition:.12s}
#list button:hover{border-color:#C4B89E}
#list button.on{background:#2A5490;border-color:#2A5490;color:#fff}
#hint{margin-top:18px;font-size:11px;line-height:1.8;color:#9A9182}
#bar{position:absolute;left:0;right:0;bottom:0;padding:10px 16px;font-size:11px;color:#9A9182;
 display:flex;gap:14px;align-items:center}
#bar label{display:flex;gap:6px;align-items:center;cursor:pointer}
#bar input[type=range]{width:120px}
@media(max-width:880px){#wrap{flex-direction:column}#side{width:100%;border-left:0;border-top:1px solid #E2DBCB;
 max-height:42%;padding:12px}#list{grid-template-columns:1fr 1fr 1fr}h1{font-size:15px}}
</style></head><body>
<div id="wrap">
 <div id="stage"><canvas id="cv"></canvas>
  <div id="bar"><label><input type="checkbox" id="spin" checked> 自转</label>
   <label>光位 <input type="range" id="lt" min="-90" max="90" value="0"></label>
   <span id="ang">0°</span></div>
 </div>
 <aside id="side">
  <h1>素面形制<span>77 forms · 耳7 · 盖3 · 足3 · 流柄7</span></h1>
  <div id="meta"></div>
  <div id="list"></div>
  <div id="hint">拖动左右旋转（光随器转）<br>拖动上下微调俯仰<br>77 台：本体 + 耳/盖/足/流柄四类附加体<br>棱器 r(θ)=r·(1+a·cos nθ)　方器 正 n 边形截面<br>无纹饰、无贴图 —— 只看形。</div>
 </aside>
</div>
<script>
const DATA=__DATA__;
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let cur=0,yaw=0,pitch=0.0,spin=true,drag=null,lt=0,raf=null;
const BG=[238,234,226],BODY=[226,218,200];
function resize(){const d=Math.min(devicePixelRatio||1,2);
 const r=cv.getBoundingClientRect();cv.width=Math.round(r.width*d);cv.height=Math.round(r.height*d);}
function prep(i){const o=DATA[i],R=o.R;const ys=R.map(p=>p[0]),rs=R.map(p=>p[1]);
 const rp=rs.map((v,k)=>{const a=rs[Math.max(k-1,0)],b=rs[Math.min(k+1,rs.length-1)],
  ya=ys[Math.max(k-1,0)],yb=ys[Math.min(k+1,ys.length-1)];return (b-a)/Math.max(yb-ya,1e-6);});
 for(let s=0;s<3;s++){const c=rp.slice();for(let k=0;k<rp.length;k++)
  rp[k]=0.25*c[Math.max(k-1,0)]+0.5*c[k]+0.25*c[Math.min(k+1,c.length-1)];}
 return {o,ys,rs,rp,maxR:Math.max.apply(null,rs),H:ys[ys.length-1]};}
let P=null;
function interp(ys,arr,y){let lo=0,hi=ys.length-1;
 if(y<=ys[0])return arr[0];if(y>=ys[hi])return arr[hi];
 while(hi-lo>1){const m=(lo+hi)>>1;if(ys[m]<=y)lo=m;else hi=m;}
 const t=(y-ys[lo])/Math.max(ys[hi]-ys[lo],1e-9);return arr[lo]+(arr[hi]-arr[lo])*t;}

/* ===== 附加体：耳 / 盖 / 足 —— 与器身同一 yaw，随转 ===== */
function _cc(k){return 'rgb('+Math.round(226*k)+','+Math.round(218*k)+','+Math.round(200*k)+')';}
function drawFeet(ctx,o,cx,y0,sc,yaw){
 const F=o.FT; if(!F)return;
 const list=[];
 for(let i=0;i<F.n;i++){const th=yaw+F.ph*Math.PI/180+2*Math.PI*i/F.n;list.push({x:Math.sin(th),z:Math.cos(th)});}
 list.sort(function(a,b){return a.z-b.z;});
 const hpx=F.h*sc, rpx=F.r*sc, ringpx=F.ring*sc;  /* F.r 是半径(cm)，不要再除2 */
 list.forEach(function(it){
  const X=cx+it.x*ringpx, k=0.58+0.42*(0.5+0.5*it.z);
  const cL=_cc(k*0.80), cM=_cc(k*1.02);
  const topW=(F.k==='ruyi')?rpx*0.96:rpx;   /* 乳足：顶接器底最宽，向下收 */
  const botW=(F.k==='hoof')?rpx*1.06:(F.k==='ruyi'?rpx*0.66:rpx*0.84);
  ctx.beginPath();
  ctx.moveTo(X-topW,y0-2);ctx.lineTo(X+topW,y0-2);
  ctx.lineTo(X+botW,y0+hpx);ctx.lineTo(X-botW,y0+hpx);ctx.closePath();
  var g=ctx.createLinearGradient(X-botW,0,X+botW,0);
  g.addColorStop(0,cL);g.addColorStop(.42,cM);g.addColorStop(1,cL);
  ctx.fillStyle=g;ctx.fill();
  if(F.k==='scol'){
   /* 方足：底是直线不是椭圆，否则一转起来就是圆脚 */
   ctx.beginPath();ctx.moveTo(X-botW,y0+hpx);ctx.lineTo(X+botW,y0+hpx);
   ctx.strokeStyle='rgba(74,70,62,.55)';ctx.lineWidth=1.2;ctx.stroke();
   ctx.beginPath();ctx.rect(X-botW*1.5,y0+hpx+1,botW*3,Math.max(1.5,botW*0.30));
   ctx.fillStyle='rgba(150,146,138,.30)';ctx.fill();
   return;
  }
  ctx.beginPath();ctx.ellipse(X,y0+hpx,botW,Math.max(1.2,botW*0.30),0,0,7);
  ctx.fillStyle=cL;ctx.fill();
  ctx.strokeStyle='rgba(74,70,62,.42)';ctx.lineWidth=1;ctx.stroke();
 });
}
function drawLid(ctx,o,cx,y0,sc){
 const L=o.L; if(!L)return;
 const ytop=y0-P.H*sc, cp=L.cp, rr=cp[0][1]*sc;
 ctx.beginPath();ctx.moveTo(cx-rr,ytop+1);
 for(var k=0;k<cp.length;k++)ctx.lineTo(cx+cp[k][1]*sc, ytop-cp[k][0]*sc);
 for(var k=cp.length-2;k>=0;k--)ctx.lineTo(cx-cp[k][1]*sc, ytop-cp[k][0]*sc);
 ctx.closePath();
 var g=ctx.createLinearGradient(cx-rr,0,cx+rr,0);
 g.addColorStop(0,'#c9c2b2');g.addColorStop(.36,'#f0ebdc');g.addColorStop(.64,'#ded7c6');g.addColorStop(1,'#b8b09e');
 ctx.fillStyle=g;ctx.fill();
 var kb=L.kb, kr=kb[1]*sc, kcy=ytop-(kb[0]-kb[1])*sc;
 var kg=ctx.createRadialGradient(cx-kr*.35,kcy-kr*.4,kr*.1,cx,kcy,kr);
 kg.addColorStop(0,'#fbf8ef');kg.addColorStop(.6,'#e6dfcd');kg.addColorStop(1,'#b3ab99');
 ctx.beginPath();ctx.arc(cx,kcy,kr,0,7);ctx.fillStyle=kg;ctx.fill();
 /* 檐下压影：一条就够，第二条只做过渡 */
 ctx.beginPath();ctx.ellipse(cx,ytop+2,rr*1.004,Math.max(2,rr*0.15),0,0,Math.PI);
 ctx.strokeStyle='rgba(78,72,62,.46)';ctx.lineWidth=2;ctx.stroke();
 ctx.beginPath();ctx.ellipse(cx,ytop-1.5,rr*0.94,Math.max(1.5,rr*0.13),0,0,Math.PI);
 ctx.strokeStyle='rgba(120,112,100,.20)';ctx.lineWidth=1.5;ctx.stroke();
}
function drawEars(ctx,o,cx,y0,sc,yaw){
 const E=o.E; if(!E)return;
 [1,-1].forEach(function(sgn){
  const th=(sgn>0?0:Math.PI), tt=yaw+th, zz=Math.cos(tt);
  if(zz<-0.10)return;                       // 背侧：被器身挡住
  const r1=interp(P.ys,P.rs,E.y1), base=r1+E.out;
  const X=cx+Math.sin(tt)*base*sc;
  const yB=y0-E.y1*sc, yT=y0-E.y2*sc;
  const w=E.w*sc, al=0.55+0.45*(0.5+0.5*zz), cx0=(X+ (sgn>0? w*0.30 : -w*0.30));
  const k=0.62+0.38*(0.5+0.5*zz);
  ctx.globalAlpha=al;
  if(E.k==='tube'){
   var g=ctx.createLinearGradient(cx0-w*0.7,0,cx0+w*0.7,0);
   g.addColorStop(0,_cc(k*0.78));g.addColorStop(.4,_cc(k*1.02));g.addColorStop(1,_cc(k*0.80));
   ctx.beginPath();ctx.moveTo(cx0-w*0.62,yB);ctx.lineTo(cx0-w*0.62,yT);
   ctx.lineTo(cx0+w*0.62,yT);ctx.lineTo(cx0+w*0.62,yB);ctx.closePath();
   ctx.fillStyle=g;ctx.fill();
   ctx.beginPath();ctx.ellipse(cx0,yT,w*0.62,w*0.22,0,0,7);ctx.fillStyle=_cc(k*1.08);ctx.fill();
   ctx.beginPath();ctx.ellipse(cx0,yB,w*0.62,w*0.22,0,0,Math.PI);ctx.fillStyle=_cc(k*0.86);ctx.fill();
   ctx.strokeStyle='rgba(96,90,80,.45)';ctx.lineWidth=1;ctx.stroke();
  }else if(E.k==='loop'){
   const a=w*0.62, b=(yB-yT)/2, myc=(yT+yB)/2;
   ctx.beginPath();ctx.ellipse(X+a*0.75,myc,a,b,0,0,7);
   ctx.strokeStyle=_cc(k*0.92);ctx.lineWidth=w*0.46;ctx.stroke();
   ctx.beginPath();ctx.ellipse(X+a*0.75,myc,a,b,0,0,7);
   ctx.strokeStyle='rgba(96,90,80,.42)';ctx.lineWidth=1;ctx.stroke();
  }else if(E.k==='scroll'){
   const a=w*0.9;const xo=X+(sgn>0?a*0.6:-a*0.6);
   ctx.beginPath();ctx.moveTo(xo,yB);
   ctx.bezierCurveTo(xo+a*1.5,yB-(yB-yT)*0.28, xo-a*1.4,yT+(yB-yT)*0.30, xo,yT);
   ctx.strokeStyle=_cc(k*0.94);ctx.lineWidth=w*0.72;ctx.lineCap='round';ctx.stroke();
   ctx.beginPath();ctx.moveTo(xo,yB);
   ctx.bezierCurveTo(xo+a*1.5,yB-(yB-yT)*0.28, xo-a*1.4,yT+(yB-yT)*0.30, xo,yT);
   ctx.strokeStyle='rgba(96,90,80,.34)';ctx.lineWidth=1;ctx.stroke();
  }else{  /* boss：圆凸骨朵 + 中线竖脊 + 云头卷，不画眼鼻 */
   const myc=(yT+yB)/2, rr=w*0.52;
   var bg=ctx.createRadialGradient(X-rr*.3,myc-rr*.35,rr*.15,X,myc,rr);
   bg.addColorStop(0,_cc(k*1.10));bg.addColorStop(.65,_cc(k*0.92));bg.addColorStop(1,_cc(k*0.68));
   ctx.beginPath();ctx.arc(X,myc,rr,0,7);ctx.fillStyle=bg;ctx.fill();
   ctx.beginPath();ctx.moveTo(X,myc-rr*.8);ctx.lineTo(X,myc+rr*.8);
   ctx.strokeStyle='rgba(92,86,76,.40)';ctx.lineWidth=1.2;ctx.stroke();
   ctx.beginPath();ctx.arc(X,myc+rr*0.95,rr*0.34,Math.PI*0.15,Math.PI*0.85);
   ctx.strokeStyle=_cc(k*0.80);ctx.lineWidth=w*0.22;ctx.stroke();
  }
  ctx.globalAlpha=1;
 });
}


/* ===== 流与柄：锥管 + 环带，第四类附加体 ===== */
function drawSpout(ctx,o,cx,y0,sc,yaw){
 const S=o.SPO; if(!S)return;
 const phi=yaw+S.th-Math.PI/2;          /* θ=0 是"正前"，减 π/2 让 yaw=0 时流在右侧 */
 const sn=Math.sin(phi), cz=Math.cos(phi);
 if(cz<-0.15)return;                     /* 转到背面：被器身挡住 */
 const r1=interp(P.ys,P.rs,S.y1);
 const xR=cx+r1*sn*sc, xT=cx+(r1+S.out)*sn*sc;   /* 别漏 cx：这是屏幕绝对坐标 */
 const yR=y0-S.y1*sc, yT=y0-S.y2*sc;
 if(Math.abs(xT-xR)<1)return;            /* 正对观众：长度缩为 0，由梢口圆代表 */
 /* 中心线：二次贝塞尔，控制点先贴壁后外扬 */
 const cPx=xR+(xT-xR)*0.34, cPy=y0-(S.y1+(S.y2-S.y1)*0.60)*sc;
 const N=26, pts=[], hw=[];
 for(let k=0;k<=N;k++){
  const t=k/N, u=1-t;
  pts.push([u*u*xR+2*u*t*cPx+t*t*xT, u*u*yR+2*u*t*cPy+t*t*yT]);
  hw.push(0.5*(S.w1+(S.w2-S.w1)*Math.pow(t,0.70))*(1+0.30*Math.pow(1-t,2.5))*sc);
 }
 /* 上边界 + 梢口 + 下边界，合成一条封闭路径 */
 const up=[], dn=[];
 for(let k=0;k<=N;k++){
  const a=pts[Math.min(k+1,N)], b=pts[Math.max(k-1,0)];
  let dx=a[0]-b[0], dy=a[1]-b[1]; const L=Math.hypot(dx,dy)||1;
  const nx=-dy/L, ny=dx/L;
  up.push([pts[k][0]+nx*hw[k], pts[k][1]+ny*hw[k]]);
  dn.push([pts[k][0]-nx*hw[k], pts[k][1]-ny*hw[k]]);
 }
 ctx.beginPath(); ctx.moveTo(up[0][0],up[0][1]);
 for(let k=1;k<=N;k++)ctx.lineTo(up[k][0],up[k][1]);
 for(let k=N;k>=0;k--)ctx.lineTo(dn[k][0],dn[k][1]);
 ctx.closePath();
 var g=ctx.createLinearGradient(up[N][0]-hw[N],yT,up[N][0]+hw[N],yT);
 /* 管面横向受光：亮脊偏上 */
 g.addColorStop(0,'#b9b2a2'); g.addColorStop(.34,'#efeade'); g.addColorStop(.68,'#d8d1c0'); g.addColorStop(1,'#a9a292');
 ctx.fillStyle=g; ctx.fill();
 /* 梢口：斜切椭圆 */
 const ang=Math.atan2(pts[N][1]-pts[N-2][1], pts[N][0]-pts[N-2][0]);
 ctx.save(); ctx.translate(pts[N][0],pts[N][1]); ctx.rotate(ang);
 ctx.beginPath(); ctx.ellipse(0,0,Math.max(1.5,hw[N]*0.55),hw[N]*0.92,0,0,7);
 ctx.fillStyle='#8e8778'; ctx.fill();
 ctx.restore();
}

// 方器口沿：必须走多边形（含委角），画椭圆就会与方器身对不上
function rimLoop(ctx,o,cx,cy,r,sc,yaw,ky,scl){
 const ns=o.SQ[0], kk=o.SQ[1], tw=2*Math.PI/ns, CN=o.CN;
 const N=Math.max(180,ns*40);
 for(let k=0;k<=N;k++){
  const th=k*2*Math.PI/N, ang=th+yaw;
  const psi=((ang+Math.PI/ns)%tw+tw)%tw-Math.PI/ns;
  let rr=(r*scl)/Math.max(Math.cos(psi),1e-6);
  if(CN){const p_=Math.abs(psi)/(Math.PI/ns);
         const t_=Math.max(0,Math.min(1,(p_-(1-CN[1]))/CN[1]));
         rr-=CN[0]*r*scl*(0.5-0.5*Math.cos(Math.PI*t_));}
  const x=cx+rr*Math.sin(ang)*sc, y=cy+kk*rr*Math.cos(ang)*sc*ky;
  if(k===0)ctx.moveTo(x,y); else ctx.lineTo(x,y);
 }
 // 不做 closePath：起止点重合自然闭合，closePath 会在接缝处补一条直线
}
function drawHandle(ctx,o,cx,y0,sc,yaw){
 const H=o.HD; if(!H)return;
 if(H.kind==='over'){
  const rim=interp(P.ys,P.rs,P.H), a=rim*sc;
  const base=y0-P.H*sc, top=y0-(P.H+H.over)*sc;
  ctx.beginPath(); ctx.ellipse(cx,(base+top)/2,a,Math.max(2,(base-top)/2),0,Math.PI,2*Math.PI);
  ctx.strokeStyle='#d9d2c1'; ctx.lineWidth=Math.max(2,H.w*sc); ctx.lineCap='round'; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(cx,(base+top)/2,a,Math.max(2,(base-top)/2),0,Math.PI,2*Math.PI);
  ctx.strokeStyle='rgba(88,82,72,.42)'; ctx.lineWidth=1; ctx.stroke();
  return;
 }
 const phi=yaw+H.th-Math.PI/2;
 const sn=Math.sin(phi), cz=Math.cos(phi);
 if(cz<-0.15)return;
 const r1=interp(P.ys,P.rs,H.y1), r2=interp(P.ys,P.rs,H.y2);
 const x1=cx+r1*sn*sc, x2=cx+r2*sn*sc;   /* 同样要加 cx */
 const y1=y0-H.y1*sc, y2=y0-H.y2*sc;
 if(Math.abs(sn)<0.10)return;            /* 正对观众：环缩成一条竖线，不画 */
 const out=cx+(Math.max(r1,r2)+H.out)*sn*sc;
 const mY=(y1+y2)/2;
 ctx.beginPath(); ctx.moveTo(x1,y1);
 ctx.quadraticCurveTo(out,mY,x2,y2);
 ctx.strokeStyle='#ddd6c4'; ctx.lineWidth=Math.max(2,H.w*sc); ctx.lineCap='round'; ctx.stroke();
 ctx.beginPath(); ctx.moveTo(x1,y1);
 ctx.quadraticCurveTo(out,mY,x2,y2);
 ctx.strokeStyle='rgba(88,82,72,.38)'; ctx.lineWidth=1; ctx.stroke();
}

function render(){
 const W=cv.width,H=cv.height,img=ctx.createImageData(W,H),px=img.data;
 for(let k=0;k<px.length;k+=4){px[k]=BG[2];px[k+1]=BG[1];px[k+2]=BG[0];px[k+3]=255;}
 const o=P.o,Hc=P.H,Rm=P.maxR;
 const pad=0.13;
 let hext=0, fdeep=0;
 if(o.L){const c=o.L.cp, kb=o.L.kb; hext=Math.max(c[c.length-1][0], kb[0]+kb[1]);}
 if(o.SPO){const hp=o.SPO.y2+o.SPO.w2*0.5; hext=Math.max(hext, Math.max(0,hp-Hc));}
 if(o.HD){const hp=(o.HD.kind==='over')?o.HD.over:o.HD.y2+o.HD.w*0.5; hext=Math.max(hext, Math.max(0,hp-Hc));}
 if(o.FT) fdeep=o.FT.h;
 let wext=0;
 if(o.SPO) wext=Math.max(wext,o.SPO.out+o.SPO.w2*0.6);
 if(o.HD&&o.HD.kind!=='over') wext=Math.max(wext,o.HD.out+o.HD.w*0.6);
 // 方器的投影半宽不是 Rm：转到对角时外接半径是 √2·Rm（扁方再乘 kk 的影响），
 // 按 Rm 算就会在对角处溢出画幅
 const RmEff=o.SQ ? Rm*1.45*Math.max(1,o.SQ[1]) : Rm;
 const sc=Math.min(H*(1-2*pad)/(Hc+hext+fdeep), W*(1-2*pad)/(2*(RmEff+wext)));
 const cx=W/2, y0=H*(1-pad)-fdeep*sc;
 const ta=Math.tan(pitch*0.5);
 const bestc=new Int32Array(W),bestz=new Float32Array(W);
 // 光位
 const la=0.62*Math.sin(yaw)+lt*Math.PI/180;   /* 光只在 ±35° 内摆：自转能看到明暗移动，但不会转到背面全黑 */
 let L=[Math.sin(la)*-0.42,0.52,Math.cos(la)*0.74];
 const ln=Math.hypot(L[0],L[1],L[2]);L=[L[0]/ln,L[1]/ln,L[2]/ln];
 const Hv=[L[0],L[1],L[2]+1];const hn=Math.hypot(Hv[0],Hv[1],Hv[2]);Hv[0]/=hn;Hv[1]/=hn;Hv[2]/=hn;
 for(let sy=0;sy<H;sy++){
  const yv=(y0-sy)/sc;
  if(yv<P.ys[0]||yv>P.ys[P.ys.length-1])continue;
  const K=o.K||1;
  const r=interp(P.ys,P.rs,yv),rpi=interp(P.ys,P.rp,yv);
  if(r<=1e-4)continue;
  if(o.SQ){                                  /* 方器：正 n 边形截面，面法线恒定 → 平光 + 棱线转折 */
   const ns=o.SQ[0], kk=o.SQ[1];
   const N=Math.max(3200,Math.round(W*3.4)), tw=2*Math.PI/ns;
   const CN=o.CN;
   for(let col=0;col<W;col++){bestc[col]=-1;bestz[col]=-1e9;}
   for(let k=0;k<N;k++){
    const th=-Math.PI+2*Math.PI*k/(N-1);
    const ang=th+yaw;                          /* 方器必须扣 yaw，否则永远一面正对、棱线永不出现 */
    const psi=((ang+Math.PI/ns)%tw+tw)%tw-Math.PI/ns;
    let rr=r/Math.cos(psi);
    if(CN){const p_=Math.abs(psi)/(Math.PI/ns), t_=Math.max(0,Math.min(1,(p_-(1-CN[1]))/CN[1]));
           rr-=CN[0]*r*(0.5-0.5*Math.cos(Math.PI*t_));}
    const xc=rr*Math.sin(ang), zc=kk*rr*Math.cos(ang);
    const col=Math.round(cx+xc*sc);
    if(col<0||col>=W)continue;
    if(zc>bestz[col]){bestz[col]=zc;bestc[col]=k;}
   }
   for(let col=0;col<W;col++){
    const k=bestc[col];if(k<0)continue;
    const th=-Math.PI+2*Math.PI*k/(N-1), ang=th+yaw;
    const fang=Math.floor((ang+Math.PI/ns)/tw)*tw;
    let nx=r*Math.sin(fang),ny=-r*rpi*0.42,nz=r*Math.cos(fang)/kk;
    const nn=Math.hypot(nx,ny,nz)||1;nx/=nn;ny/=nn;nz/=nn;
    const ny2=ny*Math.cos(ta)-nz*Math.sin(ta), nz2=ny*Math.sin(ta)+nz*Math.cos(ta);
    const lam=Math.max(0,(nx*L[0]+ny2*L[1]+nz2*L[2]))*(0.94+0.06*Math.cos(2*th));
    const sp=Math.pow(Math.max(0,nx*Hv[0]+ny2*Hv[1]+nz2*Hv[2]),8);
    let sh=0.26+0.74*lam+0.22*sp;
    if(CN){const psi0=((ang+Math.PI/ns)%tw+tw)%tw-Math.PI/ns;
      const p0=Math.abs(psi0)/(Math.PI/ns), t0=Math.max(0,Math.min(1,(p0-(1-CN[1]))/CN[1]));
      sh=sh+t0*(0.62-sh)*0.55;}                 /* 凹弧法线退化会死黑，往 0.62 拉 55% */
    sh+=0.10*Math.max(0,Math.min(1,(yv/Hc-0.55)/0.45));
    sh=Math.min(sh,1.35);
    const id=(sy*W+col)*4;
    px[id]=Math.min(255,BODY[2]*sh);px[id+1]=Math.min(255,BODY[1]*sh);px[id+2]=Math.min(255,BODY[0]*sh);
   }
   continue;
  }
  if(o.F){                                   /* 真棱：前向映射，按 θ 采样 → 每列取最前 */
   const N=Math.max(2600,Math.round(W*2.6)),nf=o.F,fa=o.FA;   /* 采样数必须 ≫ 屏宽，否则每列有空缺 → 竖白线 */
   for(let col=0;col<W;col++)bestc[col]=-1;
   for(let col=0;col<W;col++)bestz[col]=-1e9;
   for(let k=0;k<N;k++){
    const th=-Math.PI/2+Math.PI*k/(N-1);
    const R=r*(1+fa*Math.cos(nf*th));
    const xc=R*Math.sin(th), zc=R*Math.cos(th);
    const col=Math.round(cx+xc*sc);
    if(col<0||col>=W)continue;
    if(zc>bestz[col]){bestz[col]=zc;bestc[col]=k;}
   }
   for(let col=0;col<W;col++){
    const k=bestc[col];if(k<0)continue;
    const th=-Math.PI/2+Math.PI*k/(N-1);
    const R=r*(1+fa*Math.cos(nf*th));
    const xc=R*Math.sin(th), zc=R*Math.cos(th);
    let nx=xc/R,ny=-rpi,nz=zc/R;
    const nn=Math.hypot(nx,ny,nz)||1;nx/=nn;ny/=nn;nz/=nn;
    const ny2=ny*Math.cos(ta)-nz*Math.sin(ta), nz2=ny*Math.sin(ta)+nz*Math.cos(ta);
    const lobe=Math.max(Math.cos(nf*th),0);
    let lam=Math.max(0,nx*L[0]+ny2*L[1]+nz2*L[2])*(0.46+0.54*lobe);
    const sp=Math.pow(Math.max(0,nx*Hv[0]+ny2*Hv[1]+nz2*Hv[2]),26)*(0.35+0.65*lobe);
    let sh=0.34+0.66*lam+0.50*sp;
    sh+=0.10*Math.max(0,Math.min(1,(yv/Hc-0.55)/0.45));
    sh=Math.min(sh,1.35);
    const id=(sy*W+col)*4;
    px[id]=Math.min(255,BODY[2]*sh);px[id+1]=Math.min(255,BODY[1]*sh);px[id+2]=Math.min(255,BODY[0]*sh);
   }
   continue;
  }
  const half=r*sc;
  const x0=Math.max(0,Math.floor(cx-half)),x1=Math.min(W-1,Math.ceil(cx+half));
  for(let x=x0;x<=x1;x++){
   const xc=(x-cx)/sc;
   if(Math.abs(xc)>r)continue;
   const z=Math.sqrt(Math.max(r*r-xc*xc,0))*K;
   let nx=xc,ny=-r*rpi,nz=z/(K*K);     // 椭圆截面法线：z 分量除 K²，否则扁器被照成圆的
   const nn=Math.hypot(nx,ny,nz)||1;nx/=nn;ny/=nn;nz/=nn;
   // 俯仰：绕 x 轴微转
   const ny2=ny*Math.cos(ta)-nz*Math.sin(ta), nz2=ny*Math.sin(ta)+nz*Math.cos(ta);
   let lam=Math.max(0,nx*L[0]+ny2*L[1]+nz2*L[2]);
   const sp=Math.pow(Math.max(0,nx*Hv[0]+ny2*Hv[1]+nz2*Hv[2]),22);
   let sh=0.34+0.66*lam+0.50*sp;
   sh+=0.10*Math.max(0,Math.min(1,(yv/Hc-0.55)/0.45));
   sh=Math.min(sh,1.35);
   const id=(sy*W+x)*4;
   px[id]=Math.min(255,BODY[2]*sh);px[id+1]=Math.min(255,BODY[1]*sh);px[id+2]=Math.min(255,BODY[0]*sh);
  }
 }
 ctx.putImageData(img,0,0);
 // 口沿 + 底影
 const rtop=P.rs[P.rs.length-1];
 if(rtop>0.2){const cy=y0-Hc*sc,aa=rtop*sc,bb=Math.max(1.5,rtop*0.30*sc*Math.cos(pitch));
  const ky=0.22*Math.cos(pitch);   /* 方口后沿压得更扁，否则顶出一个方块 */
  if(o.SQ){
   // rimLoop 收的是「厘米」，内部自己乘 sc —— 传像素进去就会二次缩放、糊满画布
   const rc=Math.max(0.02,rtop);
   ctx.beginPath();rimLoop(ctx,o,cx,cy,rc,sc,yaw,ky,1.00);ctx.closePath();
   ctx.fillStyle='#8E887C';ctx.fill();
   ctx.strokeStyle='rgba(96,90,80,.55)';ctx.lineWidth=1;ctx.stroke();
   ctx.beginPath();rimLoop(ctx,o,cx,cy+rc*sc*ky*0.62,rc*0.93,sc,yaw,ky,1.00);ctx.closePath();
   ctx.fillStyle='#B3AC9E';ctx.fill();
  }else{
  ctx.beginPath();ctx.ellipse(cx,cy,aa,bb,0,0,7);ctx.fillStyle='#8E887C';ctx.fill();
  ctx.beginPath();ctx.ellipse(cx,cy+bb*0.72,aa*0.94,bb*0.94,0,0,7);ctx.fillStyle='#A9A294';ctx.fill();}}
 // 影
 const g=ctx.createRadialGradient(cx,y0+2,1,cx,y0+2,Rm*sc*0.95);
 g.addColorStop(0,'rgba(90,86,78,.22)');g.addColorStop(1,'rgba(90,86,78,0)');
 ctx.save();ctx.translate(cx,y0);ctx.scale(1,0.12);ctx.translate(-cx,-y0);
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(cx,y0,Rm*sc*0.95,0,7);ctx.fill();ctx.restore();
 drawFeet(ctx,o,cx,y0,sc,yaw);
 drawEars(ctx,o,cx,y0,sc,yaw);
 drawLid(ctx,o,cx,y0,sc);
 drawHandle(ctx,o,cx,y0,sc,yaw);
 drawSpout(ctx,o,cx,y0,sc,yaw);
}
let _u=0;
function loop(){
 if(!_u){_u=1;   /* URL ?i=N 只在首帧解析一次：尾部那句 if(_q.has('i')) 常常到不了（前面任一句抛错就断），分享链接因此一直打不开指定器 */
  try{const q=new URLSearchParams(location.search);if(q.has('i')){const t=+q.get('i');if(t>=0&&t<DATA.length)pick(t);}}catch(e){}
 }
 if(spin&&!drag){yaw+=0.006;render();}
 document.getElementById('ang').textContent=Math.round((yaw*180/Math.PI)%360)+'°';
 raf=requestAnimationFrame(loop);}
function pick(i){cur=i;P=prep(i);
 try{const b=document.querySelectorAll('#list button')[i];if(b)b.scrollIntoView({block:'nearest'});}catch(e){}const o=DATA[i];
 document.getElementById('meta').innerHTML='<b>'+o.n+'</b><br>高 '+o.H.toFixed(1)+' cm　腹径 '+o.D.toFixed(1)+' cm<br>口径 '+o.rim.toFixed(1)+'　底径 '+o.base.toFixed(1)+
 (o.F?'<br>瓜棱 '+o.F+' 道':'')+(o.SQ?('<br>方器 '+o.SQ[0]+' 边'+(o.SQ[1]<0.9?' · 扁':'')):'')
 document.querySelectorAll('#list button').forEach((b,k)=>b.classList.toggle('on',k===i));
 resize();render();}
const box=document.getElementById('list');
DATA.forEach((o,i)=>{const b=document.createElement('button');b.textContent=o.n;
 b.onclick=()=>pick(i);box.appendChild(b);});
cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,yaw,pitch};cv.classList.add('drag');cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',e=>{if(!drag)return;
 yaw=drag.yaw+(e.clientX-drag.x)*0.008;
 pitch=Math.max(-0.5,Math.min(0.5,drag.pitch-(e.clientY-drag.y)*0.004));
 render();});
addEventListener('pointerup',()=>{drag=null;cv.classList.remove('drag');});
document.getElementById('spin').onchange=e=>{spin=e.target.checked;};
document.getElementById('lt').oninput=e=>{lt=+e.target.value;render();};
addEventListener('resize',()=>{resize();render();});
pick(0);if(new URLSearchParams(location.search).has('still')){spin=false;yaw=0.62;pitch=0.04;}loop();
const _q=new URLSearchParams(location.search);if(_q.has('i'))pick(+_q.get('i'));
</script></body></html>"""

HTML = HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
out = D / '素面形制_可旋转.html'
out.write_text(HTML, encoding='utf-8')
print('out %s  %.2f MB' % (out.name, len(HTML.encode()) / 1e6))
