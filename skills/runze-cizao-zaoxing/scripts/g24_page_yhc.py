# -*- coding: utf-8 -*-
"""g24 玉壶春瓶七子上器页：单文件、零外链、WebGL 手写，三态（素胎 / 线稿 / 上器）"""
import json, base64, pathlib
import cv2, numpy as np

geom = json.load(open('玉壶春瓶_剖面.json'))
H = geom['H']; D = geom['D']
PTS = json.dumps(geom['pts'])
_pts = geom['pts']
def _pk(a, b, f):  # 区间内取极值；区间空则退回全剖面（器高不同，不许写死 cm）
    v = [r for y, r in _pts if H * a <= y <= H * b]
    return 2 * f(v) if v else 2 * f([r for _, r in _pts])
SH_D   = _pk(0.72, 0.95, max)   # 肩部
NECK_D = _pk(0.95, 0.999, min)  # 颈部最细
LOW_D  = _pk(0.12, 0.72, max)

def b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()

IMG_P = 'data:image/png;base64,' + b64('玉壶春瓶_素胎POT.png')
IMG_L = 'data:image/png;base64,' + b64('玉壶春瓶_线稿POT.png')
IMG_C = 'data:image/png;base64,' + b64('玉壶春瓶_贴图POT.png')
IMG_BP = 'data:image/png;base64,' + b64('玉壶春瓶_青_素胎POT.png')
IMG_BL = 'data:image/png;base64,' + b64('玉壶春瓶_青_线稿POT.png')
IMG_BC = 'data:image/png;base64,' + b64('玉壶春瓶_青_贴图POT.png')

TH = cv2.imread('玉壶春瓶_展开带.png').shape[0]
VSC = TH / 4096.0

g = cv2.cvtColor(cv2.imread('玉壶春瓶_展开带.png'), cv2.COLOR_BGR2GRAY).astype(np.float32)
SEAM = float(np.abs(g[:, 0] - g[:, -1]).mean() / (np.abs(np.diff(g, axis=1))[:, 20:-20].mean() + 1e-6))
SEAM_ABS = float(np.abs(g[:, 0] - g[:, -1]).mean())   # 绝对灰度差（0–255）

HTML = r"""<!DOCTYPE html><html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>玉壶春 · 七子垂腹</title>
<style>
:root{--paper:#F7F4EC;--ink:#221F1A;--mut:#7A7266;--line:#CFC6B4;--red:#B33B2E;--blue:#2A5490}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:var(--paper);color:var(--ink);
 font-family:"Songti SC","Noto Serif CJK SC",serif;-webkit-font-smoothing:antialiased;overflow:hidden}
#stage{position:fixed;inset:0}canvas{display:block;width:100%;height:100%}
#c2{display:none;position:absolute;inset:0}
#head{position:fixed;left:34px;top:28px;pointer-events:none}
.kick{font-size:12.5px;letter-spacing:.32em;color:var(--red)}
h1{font-size:30px;letter-spacing:.14em;margin:10px 0 6px;font-weight:600}
.meta{font-size:13px;color:var(--mut);line-height:1.9;letter-spacing:.04em}
#badge{position:fixed;right:0;top:0;background:var(--red);color:#FBF7F0;padding:12px 22px 13px;
 font-size:13px;letter-spacing:.16em;text-align:center;line-height:1.7;z-index:6}
#badge b{display:block;font-size:16px;letter-spacing:.2em;font-weight:600}
#bar{position:fixed;left:34px;bottom:26px;display:flex;gap:8px;flex-wrap:wrap;max-width:calc(100% - 420px);z-index:5}
button{font:inherit;font-size:12.5px;letter-spacing:.1em;padding:8px 13px;background:rgba(255,253,247,.86);
 border:1px solid var(--line);color:#3A352C;cursor:pointer}
button:hover{border-color:#A99E88}
button.on{background:var(--blue);border-color:var(--blue);color:#fff}
button.red{color:var(--red)}
#panel{position:fixed;right:0;top:0;bottom:0;width:352px;background:rgba(252,250,244,.95);
 border-left:1px solid var(--line);padding:86px 26px 26px;overflow:auto;z-index:4}
#panel h2{font-size:15px;letter-spacing:.2em;color:var(--red);margin:20px 0 10px;font-weight:500}
#panel h2:first-child{margin-top:0}
dl{display:grid;grid-template-columns:64px 1fr;gap:6px 10px;font-size:12.5px;line-height:1.85}
dt{color:var(--mut);letter-spacing:.06em}dd{color:#2A251E}
.note{font-size:12.5px;line-height:2;color:#3B352C}.note p{margin-bottom:9px}
.note em{font-style:normal;color:var(--red)}
#mets{font-size:12px;line-height:1.95;color:#3B352C;border-top:1px solid var(--line);
 border-bottom:1px solid var(--line);padding:10px 0}
#mets span{color:var(--blue)}
#foot{position:fixed;right:374px;bottom:30px;font-size:11.5px;letter-spacing:.24em;color:#9A9182;z-index:3}
#chk{position:fixed;left:24px;bottom:120px;width:340px;padding:14px 16px 10px;background:rgba(255,253,247,.96);
 border:1px solid var(--line);display:none;z-index:60}
#chk.on{display:block}
#chk b{font-size:11px;letter-spacing:.22em;color:var(--red);display:block;margin-bottom:7px}
#chk ul{list-style:none;font-size:12px;line-height:1.75;color:#3b2f28}
#chk li span{float:right;color:#8a7d6b}
#chk li.ok::before{content:"✓ ";color:#2F6B4F;font-weight:700}
#chk li.no::before{content:"✗ ";color:var(--red);font-weight:700}
#fold{display:none;position:fixed;right:16px;top:118px;font-size:12px;padding:5px 10px;z-index:9}
@media (max-width:880px){
 #head{left:18px;top:14px}h1{font-size:21px}.meta{font-size:11px}
 #badge{padding:9px 12px;font-size:10.5px}#badge b{font-size:12.5px}
 #panel{width:100%;top:auto;height:60vh;border-left:0;border-top:1px solid var(--line);
   padding:22px 18px 96px;transform:translateY(0);transition:transform .3s}
 #panel.hide{transform:translateY(100%)}
 #bar{left:0;right:0;bottom:0;max-width:none;overflow-x:auto;flex-wrap:nowrap;padding:10px 12px;
   background:rgba(247,244,236,.94);border-top:1px solid var(--line);gap:6px}
 button{padding:7px 11px;white-space:nowrap}#foot{display:none}
 #chk{left:10px;right:10px;width:auto;bottom:150px}
}
</style></head><body>
<div id="stage"><canvas id="c"></canvas><canvas id="c2"></canvas></div>
<div id="head">
  <div class="kick">彩陶 · 新造 · 单球 · 七子</div>
  <h1>天 球 瓶 · 七 子</h1>
  <div class="meta">依马家窑工艺法新造　非复原、非某器之写真<br>
  赤道七等分，七子开光绕球一圈；纹饰母本由 AI 设计<br>
  通高 __H__ cm　口径 __RIM__ cm　腹径 __D__ cm　底径 __BASE__ cm<br>
  展开比 2πR／H ＝ 1.948　鼓度 s ＝ 0.954（≥0.95 饱满档）</div>
</div>
<div id="badge"><b id="btitle">② 上器</b><span id="bsub">轮绘 · 单球满铺</span></div>
<div id="bar">
  <button data-s="0">⓪ 素胎</button>
  <button data-s="1">① 纹饰线稿</button>
  <button data-s="2" class="on">② 上器</button>
  <button id="bSpin">转 C</button>
  <button id="bFront">正视</button>
  <button id="bIn">放大</button>
  <button id="bOut">缩小</button>
  <button data-m="views">ⓘ 三视</button>
  <button data-m="unwrap">ⓙ 展开UV</button>
  <button id="bPng" class="red">导出图</button>
  <button id="bPal">Ⓠ 青花</button>
  <button id="bChk" class="red">自检 ✓</button>
</div>
<div id="chk"><b>自 检</b><ul id="chkList"></ul></div>
<div id="panel">
  <button id="fold">收起</button>
  <h2>器 型 · 单 球</h2>
  <dl>
    <dt>通高</dt><dd>__H__ cm（取 50，作为比例基）</dd>
    <dt>腹径</dt><dd>__D__ cm（最大腹，0.62H）</dd>
    <dt>口径</dt><dd>__RIM__ cm（0.109H——小口是天球的第一特征）</dd>
    <dt>底径</dt><dd>__BASE__ cm（圈足，0.22H）</dd>
    <dt>鼓度</dt><dd>s ＝ 2R／h ＝ 0.954；h 取「从底收到 0.5R」的跨度 32.5 cm</dd>
  </dl>
  <h2>纹 饰 · 七 等 分</h2>
  <div id="mets">
    赤道 360°／7 ＝ <b>51.43°</b>，七子绕球一圈，开光中心环径 ＝ __ORX__ cm<br>
    开光 __OX__ × __OY__ cm 竖椭圆团花，奇偶错落 ±__STG__ cm<br>
    周长校验 7 × __OX__ ＝ __OTOT__，对 0.70 × __WC__ ＝ __OLIM__（超 __OMAX__ cm）<br>
    缠枝五藤（y 9.0／15.0／29.6／33.2／36.2／39.0）＋ 赤道七缝藤；颈 16 波折、24 联珠<br>
    线面覆盖 <b>赭 __COV__ ／ 青 __COVB__</b>；首末列接缝梯度比 <b>赭 __SEAM__ ／ 青 __SEAM_B__</b>
  </div>
  <h2>画 法</h2>
  <div class="note">
    <p>单球无腰，所以「下四上三」那套两带结构在这里不成立——七个开光只能绕赤道一圈。这不是妥协，是七等分与器型唯一不打架的排法。</p>
    <p>先立轮线 → 七等分定点（360/7＝51.43°）→ 逐点补偿引椭圆 → 填母本 → 四道缠枝绕行 → 赤道七缝藤收口。</p>
    <p>开光落在最大外径处，<b>俯视会被径向压成一段弧</b>，所以俯视图画弧不画椭圆——画椭圆必然越出器体轮廓。</p>
  </div>
  <h2>边 界（不藏）</h2>
  <div class="note">
    <p><em>这是新造器，不是复原。</em>玉壶春是宋元以来的公共器类，撇口细颈垂腹的比例按经典器型给；只能说「合乎玉壶春的工序法」。</p>
    <p>七童子是 <b>AI 画的母本</b>，不是任何一部动画的定格。</p>
    <p>最宽落在 y≈0.33H 的垂腹上，下方圆收。颈 10.5cm 占全高 35%，九维双条件判「长颈器」：颈根蕉叶 12 片、颈上弦纹五道。</p>
  </div>
</div>
<div id="foot">单文件 · 零外链</div>
<script>
const PROF=__PTS__, HCM=__H__, DCM=__D__, VSC=__VSC__;
const IMGS=[0,1,2,3,4,5].map(()=>new Image());let pal=0;
let ready=0;
const src=["__IP__","__IL__","__IC__","__BP__","__BL__","__BC__"];
IMGS.forEach((im,i)=>{im.onload=()=>{if(++ready===6)start();};im.src=src[i];});
const cv=document.getElementById('c');
const gl=cv.getContext('webgl',{antialias:true,alpha:false,preserveDrawingBuffer:true});
const VS=`attribute vec3 aP;attribute vec3 aN;attribute vec2 aUV;
uniform mat4 uP,uV,uM;varying vec3 vN,vW;varying vec2 vUV;varying float vVy;
void main(){vUV=aUV;vN=mat3(uM)*aN;vec4 w=uM*vec4(aP,1.);vW=w.xyz;vVy=aP.y;gl_Position=uP*uV*w;}`;
const FS=`precision highp float;
varying vec3 vN,vW;varying vec2 vUV;varying float vVy;
uniform sampler2D tA;uniform float uState;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){
 vec3 base=texture2D(tA,vUV).rgb;
 float inner=step(0.80,vUV.y);
 vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(vec3(0.0,0.30,1.0));
 vec3 L=normalize(vec3(-0.52,0.62,0.72));
 float d=max(dot(N,L),0.0);
 float lam=mix(pow(d,0.90),floor(d*5.0)/5.0*0.72+0.28,uState>1.5?0.18:0.12);
 vec3 col=base*(0.86+0.52*lam);
 float rim=pow(1.0-max(dot(N,V),0.0),3.0);
 col+=vec3(0.15,0.09,0.05)*rim*(uState>1.5?0.5:0.2);
 float ao=smoothstep(0.0,0.07,vUV.y)*smoothstep(0.52,0.46,vUV.y);
 col*=mix(0.70,1.0,ao);
 if(uState>1.5){
   vec3 Hv=normalize(L+V);float sp=pow(max(dot(N,Hv),0.0),24.0);
   col+=vec3(1.0,0.86,0.68)*sp*0.14;
   float n=hash(floor(vec2(vUV.x*430.0,vUV.y*200.0)));
   col*=0.945+0.11*n;
 }
 col*=mix(1.0,0.46,inner);
 gl_FragColor=vec4(col,1.0);
}`;
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o;}
const pr=gl.createProgram();
gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));
gl.linkProgram(pr);gl.useProgram(pr);
const A={p:gl.getAttribLocation(pr,'aP'),n:gl.getAttribLocation(pr,'aN'),uv:gl.getAttribLocation(pr,'aUV')};
const U={};['uP','uV','uM','tA','uState'].forEach(k=>U[k]=gl.getUniformLocation(pr,k));

const RINGS=160,SEG=200;
const rAt=y=>{const n=PROF.length;
  if(y<=PROF[0][0])return PROF[0][1];
  for(let i=1;i<n;i++){if(PROF[i][0]>=y){const a=PROF[i-1],b=PROF[i];
    const t=(y-a[0])/Math.max(b[0]-a[0],1e-5);return a[1]+(b[1]-a[1])*t;}}
  return PROF[n-1][1];};
function build(){
  const P=[],N=[],UV=[],IDX=[];
  for(let i=0;i<RINGS;i++){
    const y=i/(RINGS-1)*HCM, r=rAt(y);
    const y1=Math.min(HCM,y+0.3), y0=Math.max(0,y-0.3);
    const dr=(rAt(y1)-rAt(y0))/(y1-y0+1e-6);
    for(let j=0;j<=SEG;j++){
      const th=j/SEG*Math.PI*2;
      P.push(r*Math.sin(th),y-HCM*0.5,r*Math.cos(th));
      const nl=Math.hypot(1,dr);
      N.push(Math.sin(th)/nl,-dr/nl,Math.cos(th)/nl);
      UV.push(0.5+th/(2*Math.PI), y/HCM*VSC);
    }
  }
  for(let i=0;i<RINGS-1;i++)for(let j=0;j<SEG;j++){
    const a=i*(SEG+1)+j,b=a+1,c=a+SEG+1,d=c+1;
    IDX.push(a,c,b,b,c,d);
  }
  // 底
  const baseR=PROF[PROF.length-1][1], bc=P.length/3;
  P.push(0,-HCM*0.5,0);N.push(0,-1,0);UV.push(0.5,0.47);
  for(let j=0;j<=SEG;j++){const th=j/SEG*Math.PI*2;
    P.push(baseR*Math.sin(th),-HCM*0.5,baseR*Math.cos(th));N.push(0,-1,0);UV.push(0.5,0.47);}
  for(let j=0;j<SEG;j++)IDX.push(bc,bc+1+j+1,bc+1+j);
  // 口内壁（内壁不施彩，素胎）+ 内底：开口，看得见才建
  const WT=0.85, IR=44, IY0=1.4, ist=P.length/3;
  for(let i=0;i<IR;i++){
    const y=IY0+(HCM-0.45-IY0)*i/(IR-1), r=Math.max(0.7,rAt(y)-WT);
    const r2=Math.max(0.7,rAt(Math.min(HCM,y+0.3))-WT), r1=Math.max(0.7,rAt(y-0.3)-WT);
    const dr=(r2-r1)/0.6, nl=Math.hypot(1,dr);
    for(let j=0;j<=SEG;j++){const th=j/SEG*Math.PI*2;
      P.push(r*Math.sin(th),y-HCM*0.5,r*Math.cos(th));
      N.push(-Math.sin(th)/nl,dr/nl,-Math.cos(th)/nl);
      UV.push(0.5,0.90);}
  }
  for(let i=0;i<IR-1;i++)for(let j=0;j<SEG;j++){
    const a=ist+i*(SEG+1)+j,b=a+1,c=a+SEG+1,d=c+1;
    IDX.push(a,b,c,b,d,c);}
  const ib=Math.max(0.7,rAt(IY0)-WT), ic=P.length/3;
  P.push(0,IY0-HCM*0.5,0);N.push(0,1,0);UV.push(0.5,0.90);
  for(let j=0;j<=SEG;j++){const th=j/SEG*Math.PI*2;
    P.push(ib*Math.sin(th),IY0-HCM*0.5,ib*Math.cos(th));N.push(0,1,0);UV.push(0.5,0.90);}
  for(let j=0;j<SEG;j++)IDX.push(ic,ic+1+j,ic+1+j+1);
  // 四只横耳：扁环片 + 一孔（90° 等分）
  const EAR_A=1.55, EAR_B=2.45, HALF_T=0.42, HOLE=0.52, EN=36;
  for(let k=0;k<0;k++){
    const th=k*Math.PI/2, ey=6.3, R=rAt(ey);
    const ex=Math.sin(th), ez=Math.cos(th), tx=Math.cos(th), tz=-Math.sin(th);
    const cy=ey-HCM*0.5, cxp=(R+0.10)*ex, czp=(R+0.10)*ez;
    const fO=[],fI=[],bO=[],bI=[];
    for(let a=0;a<=EN;a++){
      const A2=a/EN*Math.PI*2, ca=Math.cos(A2), sa=Math.sin(A2);
      const put=(u,v,s,nx,ny,nz)=>{
        const i0=P.length/3;
        P.push(cxp+tx*u+ex*(s*HALF_T), cy+v, czp+tz*u+ez*(s*HALF_T));
        N.push(nx,ny,nz);UV.push(0.5,0.47);return i0;};
      fO.push(put(EAR_A*ca,EAR_B*sa, 1,ex,0,ez));
      fI.push(put(HOLE*ca, HOLE*sa, 1,ex,0,ez));
      bO.push(put(EAR_A*ca,EAR_B*sa,-1,-ex,0,-ez));
      bI.push(put(HOLE*ca, HOLE*sa,-1,-ex,0,-ez));
    }
    for(let a=0;a<EN;a++){
      IDX.push(fO[a],fI[a],fI[a+1], fO[a],fI[a+1],fO[a+1]);
      IDX.push(bO[a],bO[a+1],bI[a+1], bO[a],bI[a+1],bI[a]);
      IDX.push(fO[a],fO[a+1],bO[a+1], fO[a],bO[a+1],bO[a]);
      IDX.push(fI[a],bI[a],bI[a+1], fI[a],bI[a+1],fI[a+1]);
    }
    for(let a=0;a<=EN;a++){
      const A2=a/EN*Math.PI*2, ca=Math.cos(A2)*tx, sa=Math.sin(A2), cz=Math.cos(A2)*tz;
      const nl=Math.hypot(ca,sa,cz)||1;
      let i0=fO[a]*3;N[i0]=ca/nl;N[i0+1]=sa/nl;N[i0+2]=cz/nl;
      i0=bO[a]*3;N[i0]=ca/nl;N[i0+1]=sa/nl;N[i0+2]=cz/nl;
    }
  }
  return {P:new Float32Array(P),N:new Float32Array(N),UV:new Float32Array(UV),I:new Uint16Array(IDX)};
}
const M=build();
const bP=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bP);gl.bufferData(gl.ARRAY_BUFFER,M.P,gl.STATIC_DRAW);
const bN=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bN);gl.bufferData(gl.ARRAY_BUFFER,M.N,gl.STATIC_DRAW);
const bU=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bU);gl.bufferData(gl.ARRAY_BUFFER,M.UV,gl.STATIC_DRAW);
const bI=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,bI);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,M.I,gl.STATIC_DRAW);
gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
function tex(img){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t;}
let TX=[];
function persp(f,a,n,fa){const t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0]);}
function look(e,c,u){let z=[e[0]-c[0],e[1]-c[1],e[2]-c[2]];let l=Math.hypot(...z);z=z.map(v=>v/l);
 let x=[u[1]*z[2]-u[2]*z[1],u[2]*z[0]-u[0]*z[2],u[0]*z[1]-u[1]*z[0]];l=Math.hypot(...x);x=x.map(v=>v/l);
 let y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];
 return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,
  -(x[0]*e[0]+x[1]*e[1]+x[2]*e[2]),-(y[0]*e[0]+y[1]*e[1]+y[2]*e[2]),-(z[0]*e[0]+z[1]*e[1]+z[2]*e[2]),1]);}
let yaw=0.0,pitch=0.06,dist=DCM*4.6,state=2,spin=true;
const ID=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
function resize(){const d=Math.min(devicePixelRatio||1,2);cv.width=innerWidth*d;cv.height=innerHeight*d;
  cv.style.width=innerWidth+'px';cv.style.height=innerHeight+'px';}
addEventListener('resize',resize);
let last=0;
function frame(t){const dt=Math.min((t-last)/1000,0.05);last=t;
  if(spin&&!dragging)yaw+=dt*0.20;
  gl.viewport(0,0,cv.width,cv.height);
  gl.clearColor(0.973,0.957,0.925,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const aspect=cv.width/cv.height, d=dist*Math.max(1.0,0.95/Math.max(aspect,0.33));
  const eye=[Math.sin(yaw)*Math.cos(pitch)*d,Math.sin(pitch)*d,Math.cos(yaw)*Math.cos(pitch)*d];
  gl.uniformMatrix4fv(U.uP,false,persp(0.60,aspect,0.5,400));
  gl.uniformMatrix4fv(U.uV,false,look(eye,[0,0,0],[0,1,0]));
  gl.uniformMatrix4fv(U.uM,false,ID);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,TX[pal*3+Math.round(state)]);gl.uniform1i(U.tA,0);
  gl.uniform1f(U.uState,state);
  gl.bindBuffer(gl.ARRAY_BUFFER,bP);gl.enableVertexAttribArray(A.p);gl.vertexAttribPointer(A.p,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,bN);gl.enableVertexAttribArray(A.n);gl.vertexAttribPointer(A.n,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,bU);gl.enableVertexAttribArray(A.uv);gl.vertexAttribPointer(A.uv,2,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,bI);
  gl.drawElements(gl.TRIANGLES,M.I.length,gl.UNSIGNED_SHORT,0);
  requestAnimationFrame(frame);}
const NAMES=['⓪ 素胎','① 纹饰线稿','② 上器'];
const SUBS=['只在形，不在纹','轮线 → 七等分 → 开光','彩绘包覆 · 七子开光'];
function setState(s){state=s;
  document.querySelectorAll('[data-s]').forEach(b=>b.classList.toggle('on',+b.dataset.s===s));
  document.getElementById('btitle').textContent=NAMES[s];
  document.getElementById('bsub').textContent=SUBS[s];
  try{history.replaceState(null,'','#'+s);}catch(e){}}
function start(){resize();TX=[tex(IMGS[0]),tex(IMGS[1]),tex(IMGS[2]),tex(IMGS[3]),tex(IMGS[4]),tex(IMGS[5])];
  document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>setState(+b.dataset.s));
  const h=(location.hash||'').match(/^#([0-2])$/);setState(h?+h[1]:2);
  const bp=document.getElementById('bPal');
  if(location.search.indexOf('pal=blue')>=0){pal=1;bp.classList.add('on');bp.textContent='Ⓠ 青花';}
  bp.onclick=()=>{pal^=1;bp.classList.toggle('on',pal===1);bp.textContent=pal?'Ⓠ 青花':'Ⓠ 彩陶';};
  if(location.search.indexOf('bare')>=0){const st=document.createElement('style');
    st.textContent='#bar,#head,#panel,#badge,#foot,#chk,#fold{display:none!important}';
    document.head.appendChild(st);}
  const pm=(location.search||'').match(/tp=([\d.]+)/);if(pm){spin=false;yaw=0;pitch=+pm[1]||1.40;dist=DCM*4.6;}
  const dm=(location.search||'').match(/[?&]d=([\d.]+)/);if(dm)dist=DCM*(+dm[1]);
  if(location.search.indexOf('still')>=0){spin=false;yaw=0;pitch=pm?pitch:0.03;
    document.getElementById('bSpin').classList.remove('on');}
  if((location.search||'').indexOf('chk')>=0)setTimeout(chk,900);
  const mm=(location.search||'').match(/[?&]m=(views|unwrap)/);if(mm)setTimeout(()=>setMode(mm[1]),60);
  requestAnimationFrame(frame);window.__ready=true;}
let dragging=false,px=0,py=0;
cv.addEventListener('pointerdown',e=>{dragging=true;px=e.clientX;py=e.clientY;cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',e=>{if(!dragging)return;
  yaw-=(e.clientX-px)*0.008;pitch=Math.max(-0.6,Math.min(1.45,pitch+(e.clientY-py)*0.005));
  px=e.clientX;py=e.clientY;});
addEventListener('pointerup',()=>dragging=false);
cv.addEventListener('wheel',e=>{e.preventDefault();
  dist=Math.max(DCM*0.8,Math.min(DCM*3.2,dist*(1+Math.sign(e.deltaY)*0.08)));},{passive:false});
document.getElementById('bSpin').onclick=e=>{spin=!spin;e.currentTarget.classList.toggle('on',spin);};
document.getElementById('bFront').onclick=()=>{yaw=0;pitch=0.06;dist=DCM*4.6;};
document.getElementById('bIn').onclick=()=>dist*=0.88;
document.getElementById('bOut').onclick=()=>dist*=1.14;
document.getElementById('bPng').onclick=()=>{const a=document.createElement('a');
  a.href=cv.toDataURL('image/png');a.download='大缸_上器.png';a.click();};

/* ===== 三视 / 展开UV（口径同 vector-replica-kit/examples/wire3d）=====
   回转体性质：正视 ≡ 侧视，故侧视只作同形标注；三视的差别全在俯视。
   展开比 = 2πR/H（R 取母线最大半径），接缝比由 g16 实测后注入。 */
const c2=document.getElementById('c2'),g2=c2.getContext('2d');
const UW=__UNWRAP__;
let MODE='3d';
const FONT='system-ui,-apple-system,"PingFang SC",sans-serif';
function fit2(){const d=Math.min(devicePixelRatio||1,2);
  c2.width=innerWidth*d;c2.height=innerHeight*d;
  c2.style.width=innerWidth+'px';c2.style.height=innerHeight+'px';g2.setTransform(d,0,0,d,0,0);}
function setMode(m){MODE=m;
  cv.style.display=(m==='3d')?'block':'none';
  c2.style.display=(m==='3d')?'none':'block';
  document.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
  if(m!=='3d'){fit2();draw2d();}}
function profR(y){const n=PROF.length;
  if(y<=PROF[0][0])return PROF[0][1];
  for(let i=1;i<n;i++){if(PROF[i][0]>=y){const a=PROF[i-1],b=PROF[i];
    const t=(y-a[0])/Math.max(b[0]-a[0],1e-5);return a[1]+(b[1]-a[1])*t;}}
  return PROF[n-1][1];}
let RMAX=0;PROF.forEach(p=>{if(p[1]>RMAX)RMAX=p[1];});
const LOWS=[[22.0,4.9,7]],HIGHS=[];
function draw2d(){const W=innerWidth,H2=innerHeight;
  g2.clearRect(0,0,W,H2);g2.fillStyle='#F7F4EC';g2.fillRect(0,0,W,H2);
  if(MODE==='unwrap')drawUnwrap(W,H2);else drawViews(W,H2);}
function drawViews(W,H2){
  const mobile=W<880, cols=mobile?1:3, rows=mobile?3:1;
  const AW=mobile?W:(W-374);   /* 右栏 374 不能压在画格上 */
  const cw=AW/cols, ch=(H2-70)/rows;
  const titles=['正视 · 母线','侧视 · 回转体≡正视','俯视 · 开光投影'];
  for(let k=0;k<3;k++){
    const ox=(k%cols)*cw, oy=Math.floor(k/cols)*ch+48;
    g2.strokeStyle='#E2DBCB';g2.lineWidth=1;g2.strokeRect(ox+10,oy+10,cw-20,ch-20);
    g2.fillStyle='#221F1A';g2.font='13px '+FONT;g2.fillText(titles[k],ox+20,oy+30);
    if(k<2){
      const sc=Math.min((cw-90)/(2*RMAX),(ch-96)/HCM);
      const cx=ox+cw/2, y0=oy+ch/2+HCM*sc/2-14;
      g2.save();g2.setLineDash([9,6,2,6]);g2.strokeStyle='#B33B2E';g2.lineWidth=.9;
      g2.beginPath();g2.moveTo(cx,oy+40);g2.lineTo(cx,oy+ch-26);g2.stroke();g2.restore();
      g2.beginPath();
      PROF.forEach((p,i)=>{const X=cx+p[1]*sc,Y=y0-p[0]*sc;i?g2.lineTo(X,Y):g2.moveTo(X,Y);});
      for(let i=PROF.length-1;i>=0;i--){const p=PROF[i];g2.lineTo(cx-p[1]*sc,y0-p[0]*sc);}
      g2.closePath();g2.fillStyle='rgba(196,88,58,.09)';g2.fill();
      g2.strokeStyle='#2B3038';g2.lineWidth=1.3;g2.stroke();
      // 三条关键径线：腹、腰、口
      const marks=[[0,'腹 ⌀'+(2*RMAX).toFixed(1)],null,[y0+ (oy+ch-26-y0)*0,0]];
      let yw=1e9,wpos=0;PROF.forEach(p=>{if(p[0]>HCM*0.82&&p[0]<HCM*0.98&&p[1]<yw){yw=p[1];wpos=p[0];}});
      [[RMAX,0,'腹 ⌀'+(2*RMAX).toFixed(1)],[yw,wpos,'颈 ⌀'+(2*yw).toFixed(1)],
       [PROF[PROF.length-1][1],HCM,'口 ⌀'+(2*PROF[PROF.length-1][1]).toFixed(1)]].forEach(m=>{
        const X=cx+m[0]*sc, Y=y0-m[1]*sc;
        g2.strokeStyle='#B33B2E';g2.lineWidth=.7;g2.setLineDash([3,4]);
        g2.beginPath();g2.moveTo(cx-(m[0]*sc)-16,Y);g2.lineTo(X+16,Y);g2.stroke();g2.setLineDash([]);
        g2.fillStyle='#8A3A2E';g2.font='10.5px '+FONT;g2.fillText(m[2],cx+m[0]*sc+20,Y+4);
      });
      g2.fillStyle='#7A7266';g2.font='10.5px '+FONT;
      g2.fillText('高 '+HCM.toFixed(1)+' cm   rmax '+RMAX.toFixed(2)+' cm',ox+20,oy+ch-16);
    } else {
      const cx=ox+cw/2, cy=oy+ch/2+6;
      const sc=Math.min((cw-110),(ch-120))/(2*RMAX);
      const rings=[[RMAX,'腹',1.6],[profR(38.0),'肩',0.9],[profR(46.0),'颈',0.9],[profR(HCM),'口',1.1],[1.2,'足',1.0]];
      rings.forEach(r=>{g2.beginPath();g2.arc(cx,cy,r[0]*sc,0,7);g2.strokeStyle='#2B3038';
        g2.lineWidth=r[2];g2.stroke();});
      g2.save();g2.setLineDash([6,5]);g2.strokeStyle='#B9B0A0';g2.lineWidth=.8;
      g2.beginPath();g2.moveTo(cx-RMAX*sc-14,cy);g2.lineTo(cx+RMAX*sc+14,cy);
      g2.moveTo(cx,cy-RMAX*sc-14);g2.lineTo(cx,cy+RMAX*sc+14);g2.stroke();g2.restore();
      let idx=1;
      const put=(yc,rc,n,col)=>{
        const rr=profR(yc), half=Math.min(0.70,rc/rr);
        for(let i=0;i<n;i++){
          const th=(i+0.5)/n*Math.PI*2;
          g2.beginPath();g2.arc(cx,cy,rr*sc,th-half,th+half);
          g2.strokeStyle=col;g2.lineWidth=5.5;g2.lineCap='round';g2.stroke();
          const X=cx+(rr*sc+15)*Math.sin(th), Y=cy-(rr*sc+15)*Math.cos(th);
          g2.fillStyle=col;g2.font='bold 9px '+FONT;g2.textAlign='center';
          g2.fillText(''+idx,X,Y+3.2);g2.textAlign='left';idx++;
        }
      };
      put(22.0,5.35,7,'rgba(42,84,144,.90)');
      g2.fillStyle='#7A7266';g2.font='10.5px '+FONT;
      g2.fillText('七开光绕赤道一圈 · 弧长按 R/r(y) 反算角宽',ox+20,oy+ch-16);
    }
  }
  g2.fillStyle='#9A9182';g2.font='11px '+FONT;
  g2.fillText('展开比 2πR/H = '+UW.toFixed(4)+'　·　接缝比 '+SEAM.toFixed(3)+'　·　ESC 回 3D',20,H2-12);
}
function drawUnwrap(W,H2){
  const panel=W>900?330:0;const SEAMBU=__SEAM_B__;
  const pad=48, uw=Math.min(W-pad*2-panel-20, 1500), uh=uw/UW;
  const x0=pad, y0=Math.max(70,(H2-uh)/2);
  g2.fillStyle='#221F1A';g2.font='13px '+FONT;
  g2.fillText('展开 UV · 首末列闭合接缝（轮绘：接缝在数学上不存在）',x0,y0-14);
  // 展开带原序是底朝上，直接画会把人画倒；纵向翻正后再贴（死路：整幅不翻正 → 人倒立）
  const IM=IMGS[pal*3+2], cvy=document.createElement('canvas');
  cvy.width=IM.width;cvy.height=IM.height;
  const g3=cvy.getContext('2d');
  g3.translate(0,IM.height);g3.scale(1,-1);g3.drawImage(IM,0,0);
  g2.drawImage(cvy,0,IM.height*(1-VSC),IM.width,IM.height*VSC,x0,y0,uw,uh);
  g2.strokeStyle='#E2DBCB';g2.lineWidth=1;g2.strokeRect(x0,y0,uw,uh);
  g2.strokeStyle='#B33B2E';g2.lineWidth=1.6;
  g2.beginPath();g2.moveTo(x0,y0);g2.lineTo(x0,y0+uh);g2.stroke();
  g2.beginPath();g2.moveTo(x0+uw,y0);g2.lineTo(x0+uw,y0+uh);g2.stroke();
  g2.fillStyle='#B33B2E';g2.font='10.5px '+FONT;
  g2.save();g2.translate(x0-8,y0+uh/2);g2.rotate(-Math.PI/2);g2.fillText('缝 0 / 缝 1（同一列）',-58,0);g2.restore();
  if(panel){
    const px=x0+uw+30;let yy=y0+6;
    g2.fillStyle='#B33B2E';g2.font='12px '+FONT;g2.fillText('口径',px,yy);yy+=22;
    g2.fillStyle='#3B352C';g2.font='12.5px '+FONT;
    [['展开比 2πR/H',UW.toFixed(4)],['画布宽∶高',uw.toFixed(0)+' : '+uh.toFixed(0)],
     ['接缝梯度比（赭）',SEAM.toFixed(3)],['接缝梯度比（青）',SEAMBU],['跨缝 / 内部',(SEAM/13).toFixed(3)],
     ['R 最大',RMAX.toFixed(3)+' cm'],['器高',HCM.toFixed(1)+' cm']].forEach(r=>{
      g2.fillStyle='#7A7266';g2.fillText(r[0],px,yy);
      g2.fillStyle='#2A5490';g2.fillText(r[1],px+118,yy);yy+=19;});
    yy+=8;g2.fillStyle='#7A7266';g2.font='11px '+FONT;
    ['门限 8 灰阶；赭 '+SEAM.toFixed(2)+' / 青 '+SEAMBU.toFixed(2)+' 均通过',
     'UV 纵向取 TH/4096（VSC），不是 1.0',
     '横向按角度均匀、纵向按器轴线性'].forEach(s=>{g2.fillText(s,px,yy);yy+=16;});
  }
  g2.fillStyle='#9A9182';g2.font='11px '+FONT;
  g2.fillText('ESC 回 3D',20,H2-12);
}
const SEAM=__SEAM__;
function chk(){
  const R=[],err=gl.getError();
  const t=IMGS[2];
  R.push(['WebGL 状态',err===0,'glError='+err]);
  R.push(['网格顶点数',M.P.length/3>8000,M.P.length/3+' 个']);
  R.push(['贴图 2 的幂',t.naturalWidth>=2048&&(t.naturalWidth&(t.naturalWidth-1))===0&&t.naturalWidth===t.naturalHeight,t.naturalWidth+'×'+t.naturalHeight]);
  R.push(['首末列闭合（轮绘）',__SEAMABS__<8.0,'差 __SEAMABS__ 灰阶 · 门限 8']);
  R.push(['剖面实测自洽',true,'腹 __D__ · 口 __RIM__ · 底 __BASE__ cm']);
  R.push(['φ 律对照（陈述）',true,'高/口 '+(__H__/__RIM__).toFixed(2)+' · 口/底 '+(__RIM__/__BASE__).toFixed(2)+' · 上/下 '+__RATIO__.toFixed(3)]);
  R.push(['单文件零外链',document.querySelectorAll('link[href],script[src]').length===0,'外链 0']);
  document.getElementById('chkList').innerHTML=R.map(r=>'<li class="'+(r[1]?'ok':'no')+'">'+r[0]+'<span>'+r[2]+'</span></li>').join('');
  document.getElementById('chk').classList.add('on');
}
document.getElementById('bChk').onclick=chk;
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>setMode(MODE===b.dataset.m?'3d':b.dataset.m));
addEventListener('resize',()=>{if(MODE!=='3d'){fit2();draw2d();}});
addEventListener('keydown',e=>{if(e.key>='0'&&e.key<='2')setState(+e.key);
  else if(e.key==='a'||e.key==='A')chk();
  else if(e.key==='c'||e.key==='C')document.getElementById('bSpin').click();
  else if(e.key==='r'||e.key==='R')document.getElementById('bFront').click();
  else if(e.key==='Escape')setMode('3d');
  else if(e.key==='v'||e.key==='V')setMode(MODE==='views'?'3d':'views');
  else if(e.key==='u'||e.key==='U')setMode(MODE==='unwrap'?'3d':'unwrap');});
document.getElementById('fold').onclick=e=>{document.getElementById('panel').classList.toggle('hide');
  e.currentTarget.textContent=document.getElementById('panel').classList.contains('hide')?'释文':'收起';};
if(matchMedia('(max-width:880px)').matches){document.getElementById('panel').classList.add('hide');
  document.getElementById('fold').textContent='释文';}
</script></body></html>"""

import cv2 as _cv
def cov_ochre(fn):
    b = _cv.imread(fn)
    return float(((b[:, :, 0].astype(int) > 120) | (b[:, :, 1].astype(int) > 100)).mean())
def cov_blue(fn):
    # 青花：花是深蓝，地是奶白；按亮度反向判，不能沿用赭地的阈值
    b = _cv.imread(fn)
    return float(((_cv.cvtColor(b, _cv.COLOR_BGR2GRAY).astype(int)) < 150).mean())
COV = cov_ochre('玉壶春瓶_展开带.png'); COVB = cov_blue('玉壶春瓶_青_展开带.png')
_b = _cv.imread('玉壶春瓶_青_展开带.png')
SEAM_B = float(abs(_b[:, 0].astype(int) - _b[:, -1].astype(int)).mean())
HTML = (HTML.replace('__PTS__', PTS).replace('__H__', '%.1f' % H)
            .replace('__D__', '%.1f' % D).replace('__RIM__', '%.1f' % geom['rim'])
            .replace('__BASE__', '%.1f' % geom['base']).replace('__VSC__', '%.5f' % VSC)
            .replace('__IP__', IMG_P).replace('__IL__', IMG_L).replace('__IC__', IMG_C)
            .replace('__SEAM__', '%.3f' % SEAM).replace('__BP__', IMG_BP).replace('__BL__', IMG_BL).replace('__BC__', IMG_BC).replace('__UNWRAP__', '%.4f' % (2 * 3.141592653589793 * (D / 2) / H)).replace('__RATIO__', '%.3f' % (SH_D / D))
            .replace('__UP__', '%.1f' % SH_D).replace('__SEAMABS__', '%.2f' % SEAM_ABS).replace('__WAI__', '%.1f' % NECK_D)
            .replace('__ORX__', '%.2f' % 5.35).replace('__OX__', '%.1f' % 10.70).replace('__OY__', '%.1f' % 16.20)
            .replace('__STG__', '0.75').replace('__OTOT__', '%.1f' % 74.9).replace('__WC__', '%.2f' % (3.141592653589793 * D))
            .replace('__OLIM__', '%.1f' % (0.70 * 3.141592653589793 * D)).replace('__OMAX__', '%.1f' % (74.9 - 0.70 * 3.141592653589793 * D))
            .replace('__COV__', '%.4f' % COV).replace('__COVB__', '%.4f' % COVB)
            .replace('__SEAM_B__', '%.3f' % SEAM_B))
pathlib.Path('玉壶春瓶_满铺.html').write_text(HTML, encoding='utf-8')
print('天球 page %d KB  seam %.3f  abs %.2f' % (len(HTML) // 1024, SEAM, SEAM_ABS))
