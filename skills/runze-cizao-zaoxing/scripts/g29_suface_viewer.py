# -*- coding: utf-8 -*-
"""g29 素面形制 · 可旋转查看器：单文件零外链 HTML。
JS 逐屏幕行软件渲染回转体（与 g28 同算法），拖动改光照方位 → 器随光转。
"""
import json, pathlib

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
ORDER = [
         '天球', '葫芦', '梅瓶', '玉壶春瓶', '花觚', '蒜头瓶', '瓜棱瓶', '菱花盘口瓶', '海棠瓶', '出戟尊', '棱纸槌瓶', '瓜棱罐', '棱腹瓶', '菊瓣瓶', '莲瓣瓶', '葵瓣口瓶', '莲瓣罐', '苹果尊', '太白尊', '橄榄瓶', '观音瓶', '凤尾尊', '弦纹瓶', '纸槌瓶', '棒槌瓶', '油锤瓶', '鸡腿瓶', '胆瓶', '笔筒', '大缸', '将军罐', '壮罐', '灯笼瓶', '盘口瓶', '洗口瓶', '直颈瓶', '长颈瓶', '牛头尊', '鱼篓尊', '石榴尊', '琵琶尊', '双陆尊', '甘露瓶', '藏草瓶', '无挡尊', '莱菔尊', '萝卜瓶', '扁瓶', '抱月瓶', '宝月瓶', '扁壶', '四方瓶', '六方瓶', '八方瓶', '方尊', '方罐', '扁方瓶']
SHORT = {'天球': '天球瓶', '瓜棱瓶': '瓜棱瓶', '葫芦': '葫芦瓶', '苹果尊': '苹果尊', '太白尊': '太白尊',
         '梅瓶': '梅瓶', '橄榄瓶': '橄榄瓶', '观音瓶': '观音瓶', '凤尾尊': '凤尾尊', '弦纹瓶': '弦纹瓶',
         '纸槌瓶': '纸槌瓶', '棒槌瓶': '棒槌瓶', '油锤瓶': '油锤瓶', '鸡腿瓶': '鸡腿瓶', '胆瓶': '胆瓶',
         '玉壶春瓶': '玉壶春', '蒜头瓶': '蒜头瓶', '花觚': '花觚', '笔筒': '笔筒', '大缸': '大缸',
         '菱花盘口瓶': '菱花盘口', '海棠瓶': '海棠瓶', '出戟尊': '出戟尊',
         '棱纸槌瓶': '棱纸槌', '瓜棱罐': '瓜棱罐', '棱腹瓶': '棱腹瓶',
         '四方瓶': '四方瓶', '六方瓶': '六方瓶', '八方瓶': '八方瓶',
         '方尊': '方尊', '方罐': '方罐', '扁方瓶': '扁方瓶'}
FLAT = {'扁瓶': 0.50, '抱月瓶': 0.40, '宝月瓶': 0.44, '扁壶': 0.44}
SQUARE = {'四方瓶': (4, 1.00), '六方瓶': (6, 1.00), '八方瓶': (8, 1.00),
          '方尊': (4, 1.00), '方罐': (4, 1.00), '扁方瓶': (4, 0.66)}
FLUTE = {'瓜棱瓶': (12, 0.055), '菱花盘口瓶': (6, 0.050), '海棠瓶': (4, 0.075),
         '出戟尊': (4, 0.030), '棱纸槌瓶': (8, 0.050), '瓜棱罐': (14, 0.050), '棱腹瓶': (8, 0.045), '菊瓣瓶': (40, 0.026), '莲瓣瓶': (20, 0.034), '葵瓣口瓶': (8, 0.042), '莲瓣罐': (16, 0.040)}

data = []
for n in ORDER:
    p = D / (n + '_剖面.json')
    if not p.exists():
        p = D / (n.replace('瓶', '') + '_剖面.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    ring = [[round(float(a), 3), round(float(b), 3)] for a, b in d['pts']][::2]   # 隔点取，JS 里足够
    data.append(dict(n=SHORT.get(n, n), H=d['H'], D=d['D'], rim=d['rim'], base=d['base'],
                     R=ring, F=FLUTE.get(n, (0, 0))[0], FA=FLUTE.get(n, (0, 0))[1],
                     SQ=SQUARE.get(n, None), K=FLAT.get(n, 1.0)))

HTML = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>素面形制 · 57 台 · 可旋转</title>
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
  <h1>素面形制<span>57 forms · 11 fluted · 6 squared · 4 flat</span></h1>
  <div id="meta"></div>
  <div id="list"></div>
  <div id="hint">拖动左右旋转（光随器转）<br>拖动上下微调俯仰<br>32 台器 · 7 台有棱 · 6 台方器<br>棱器 r(θ)=r·(1+a·cos nθ)　方器 正 n 边形截面<br>无纹饰、无贴图 —— 只看形。</div>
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
function render(){
 const W=cv.width,H=cv.height,img=ctx.createImageData(W,H),px=img.data;
 for(let k=0;k<px.length;k+=4){px[k]=BG[2];px[k+1]=BG[1];px[k+2]=BG[0];px[k+3]=255;}
 const o=P.o,Hc=P.H,Rm=P.maxR;
 const pad=0.13,sc=Math.min(H*(1-2*pad)/Hc, W*(1-2*pad)/(2*Rm));
 const cx=W/2, y0=H*(1-pad);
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
   const N=Math.max(2600,Math.round(W*2.6)), tw=2*Math.PI/ns;
   for(let col=0;col<W;col++){bestc[col]=-1;bestz[col]=-1e9;}
   for(let k=0;k<N;k++){
    const th=-Math.PI/2+Math.PI*k/(N-1);
    const psi=((th+Math.PI/ns)%tw+tw)%tw-Math.PI/ns;   /* JS 的 % 对负数返回负：必须 +tw 归正，否则半宽变负 */
    const rr=r/Math.cos(psi);
    const xc=rr*Math.sin(th), zc=kk*rr*Math.cos(th);
    const col=Math.round(cx+xc*sc);
    if(col<0||col>=W)continue;
    if(zc>bestz[col]){bestz[col]=zc;bestc[col]=k;}
   }
   for(let col=0;col<W;col++){
    const k=bestc[col];if(k<0)continue;
    const th=-Math.PI/2+Math.PI*k/(N-1);
    const fang=Math.floor((th+Math.PI/ns)/tw)*tw;
    let nx=r*Math.sin(fang),ny=-r*rpi*0.42,nz=r*Math.cos(fang)/kk;
    const nn=Math.hypot(nx,ny,nz)||1;nx/=nn;ny/=nn;nz/=nn;
    const ny2=ny*Math.cos(ta)-nz*Math.sin(ta), nz2=ny*Math.sin(ta)+nz*Math.cos(ta);
    const lam=Math.max(0,(nx*L[0]+ny2*L[1]+nz2*L[2]))*(0.94+0.06*Math.cos(2*th));
    const sp=Math.pow(Math.max(0,nx*Hv[0]+ny2*Hv[1]+nz2*Hv[2]),8);
    let sh=0.26+0.74*lam+0.22*sp;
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
  ctx.beginPath();ctx.ellipse(cx,cy,aa,bb,0,0,7);ctx.fillStyle='#8E887C';ctx.fill();
  ctx.beginPath();ctx.ellipse(cx,cy+bb*0.72,aa*0.94,bb*0.94,0,0,7);ctx.fillStyle='#A9A294';ctx.fill();}
 // 影
 const g=ctx.createRadialGradient(cx,y0+2,1,cx,y0+2,Rm*sc*0.95);
 g.addColorStop(0,'rgba(90,86,78,.22)');g.addColorStop(1,'rgba(90,86,78,0)');
 ctx.save();ctx.translate(cx,y0);ctx.scale(1,0.12);ctx.translate(-cx,-y0);
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(cx,y0,Rm*sc*0.95,0,7);ctx.fill();ctx.restore();
}
function loop(){if(spin&&!drag){yaw+=0.006;render();}
 document.getElementById('ang').textContent=Math.round((yaw*180/Math.PI)%360)+'°';
 raf=requestAnimationFrame(loop);}
function pick(i){cur=i;P=prep(i);const o=DATA[i];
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
pick(0);loop();
const _q=new URLSearchParams(location.search);if(_q.has('i'))pick(+_q.get('i'));
</script></body></html>"""

HTML = HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
out = D / '素面形制_可旋转.html'
out.write_text(HTML, encoding='utf-8')
print('out %s  %.2f MB' % (out.name, len(HTML.encode()) / 1e6))
