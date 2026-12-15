# -*- coding: utf-8 -*-
"""g31 拓扑线图 · 可旋转查看器（单文件零外链）
真三维旋转：每帧把经纬线投影、按深度分 7 档、分档批量 stroke（不是逐段 stroke，否则掉帧）。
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
FLUTE = {'瓜棱瓶': (12, 0.055), '瓜棱壶': (12, 0.045), '菱花盘口瓶': (6, 0.050), '海棠瓶': (4, 0.075),
         '出戟尊': (4, 0.030), '棱纸槌瓶': (8, 0.050), '瓜棱罐': (14, 0.050), '棱腹瓶': (8, 0.045), '菊瓣瓶': (40, 0.026), '莲瓣瓶': (20, 0.034), '葵瓣口瓶': (8, 0.042), '莲瓣罐': (16, 0.040)}
CORNER = {'委角方瓶': (0.155, 0.56), '委角长方炉': (0.135, 0.58), '委角方洗': (0.165, 0.56),
          '委角方盒': (0.145, 0.56), '委角方笔筒': (0.125, 0.54)}
SQUARE = {'委角方瓶': (4, 1.00), '委角长方炉': (4, 0.70), '委角方洗': (4, 1.00),
          '委角方盒': (4, 1.00), '委角方笔筒': (4, 1.00),
          '四方瓶': (4, 1.00), '六方瓶': (6, 1.00), '八方瓶': (8, 1.00),
          '方尊': (4, 1.00), '方罐': (4, 1.00), '扁方瓶': (4, 0.66)}

data = []
for n in ORDER:
    p = D / (n + '_剖面.json')
    if not p.exists():
        p = D / (n.replace('瓶', '') + '_剖面.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    ring = [[round(float(a), 3), round(float(b), 3)] for a, b in d['pts']][::2]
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
    sp = spout_lib.SPOUT.get(n); hd = spout_lib.HANDLE.get(n)
    SP_ = None if sp is None else dict(th=float(sp['th']), y1=float(sp['y1']), y2=float(sp['y2']),
                                       out=float(sp['out']), w1=float(sp['w1']), w2=float(sp['w2']), tip=sp['tip'])
    HD_ = None if hd is None else dict(kind=hd['kind'], th=float(hd['th']), y1=float(hd['y1']),
                                       y2=float(hd['y2']), out=float(hd['out']), w=float(hd['w']), over=float(hd['over']))
    data.append(dict(n=SHORT.get(n, n), H=d['H'], D=d['D'], rim=d['rim'], base=d['base'], R=ring,
                     F=FLUTE.get(n, (0, 0))[0], FA=FLUTE.get(n, (0, 0))[1], SQ=SQUARE.get(n), CN=CORNER.get(n),
                     K=FLAT.get(n, 1.0), E=E, L=L, FT=Ff, SPO=SP_, HD=HD_))

HTML = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>拓扑线图 · 77 台 · 可旋转</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{height:100vh;overflow:hidden;background:#F7F5F0;color:#221F1A;
 font-family:system-ui,-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}
#wrap{position:fixed;inset:0;display:flex}
#stage{flex:1;position:relative;min-width:0;overflow:hidden}
#stage canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab}
#stage canvas.drag{cursor:grabbing}
#side{width:290px;border-left:1px solid #E4DED0;background:#FBFAF6;overflow:auto;padding:18px 16px 24px}
h1{font-size:17px;font-weight:600}
h1 span{font-weight:400;font-size:11.5px;color:#9A9182;margin-left:6px;display:block;margin-top:3px}
#meta{margin-top:13px;font-size:12px;line-height:1.85;color:#6B6458}
#meta b{color:#8A3A2E;font-weight:600}
#list{margin-top:14px;display:grid;grid-template-columns:1fr 1fr;gap:5px}
#list button{font:inherit;font-size:11.5px;padding:6px 3px;border:1px solid #E4DED0;background:#fff;
 color:#4A463E;border-radius:3px;cursor:pointer}
#list button:hover{border-color:#C4B89E}
#list button.on{background:#8A3A2E;border-color:#8A3A2E;color:#fff}
.ctl{margin-top:14px;font-size:11.5px;color:#6B6458}
.ctl label{display:flex;justify-content:space-between;align-items:center;margin-bottom:7px}
.ctl input[type=range]{width:130px}
#hint{margin-top:14px;font-size:11px;line-height:1.75;color:#9A9182}
#bar{position:absolute;left:0;right:0;bottom:0;padding:9px 16px;font-size:11px;color:#9A9182;
 display:flex;gap:16px;align-items:center;background:linear-gradient(transparent,#F7F5F0)}
#bar label{display:flex;gap:5px;align-items:center;cursor:pointer}
@media(max-width:880px){#wrap{flex-direction:column}#side{width:100%;border-left:0;border-top:1px solid #E4DED0;
 max-height:44%;padding:12px}#list{grid-template-columns:1fr 1fr 1fr}h1{font-size:15px}}
</style></head><body>
<div id="wrap">
 <div id="stage"><canvas id="cv"></canvas>
  <div id="bar"><label><input type="checkbox" id="spin" checked> 自转</label>
   <span id="ang">yaw 0°　pitch −9°</span>
   <span id="fps"></span></div>
 </div>
 <aside id="side">
  <h1>拓扑线图<span>82 forms · 耳 / 盖 / 足 / 流柄 / 委角</span></h1>
  <div id="meta"></div>
  <div class="ctl">
   <label>经线 <input type="range" id="nt" min="8" max="48" value="16" step="4"></label>
   <label>纬线 <input type="range" id="ny" min="10" max="60" value="22" step="2"></label>
  </div>
  <div id="list"></div>
  <div id="hint">拖动 = 真三维旋转（近深远淡）<br>滚轮 = 缩放<br>线是经纬网格：经线沿母线、纬线沿水平截面<br>不填色、不贴图 —— 只有拓扑。附加体（耳/盖/足）走同一投影。</div>
 </aside>
</div>
<script>
const DATA=__DATA__;
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let cur=0,yaw=0.30,pitch=-0.16,spin=true,drag=null,zoom=1,NT=16,NY=22;
const INK=[36,32,28],PALE=[192,186,174],BG='#F7F5F0';
function resize(){const d=Math.min(devicePixelRatio||1,2);
 const r=cv.getBoundingClientRect();cv.width=Math.round(r.width*d);cv.height=Math.round(r.height*d);
 ctx.setTransform(1,0,0,1,0,0);}
function prep(i){const o=DATA[i],R=o.R,ys=R.map(p=>p[0]),rs=R.map(p=>p[1]);
 let nt=NT;
 if(o.SQ)nt=Math.min(32,Math.max(12,o.SQ[0]*4));
 else if(o.F)nt=Math.min(48,o.F>24?o.F:(o.F>=8?o.F*2:o.F*4));
 let nper=1;
 if(o.SQ)nper=Math.max(1,nt/o.SQ[0]);
 else if(o.F)nper=Math.max(1,nt/o.F[0]);
 let nth=72;
 if(o.SQ)nth=Math.min(300,Math.max(72,o.SQ[0]*12));
 else if(o.F)nth=Math.min(300,Math.max(72,o.F*8));
 return{o,ys,rs,H:ys[ys.length-1],maxR:Math.max.apply(null,rs),nt,nth,nper};}
let P=null;
function interp(ys,arr,y){if(y<=ys[0])return arr[0];if(y>=ys[ys.length-1])return arr[arr.length-1];
 let lo=0,hi=ys.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(ys[m]<=y)lo=m;else hi=m;}
 const t=(y-ys[lo])/Math.max(ys[hi]-ys[lo],1e-9);return arr[lo]+(arr[hi]-arr[lo])*t;}
function draw(){
 const W=cv.width,H=cv.height,o=P.o;
 ctx.fillStyle=BG;ctx.fillRect(0,0,W,H);
 const Hc=P.H,Rm=P.maxR;
 const YO=o.FT?o.FT.h:0;
 let lh=0;if(o.L){const c=o.L.cp;lh=Math.max(c[c.length-1][0],o.L.kb[0]+o.L.kb[1]);}
 if(o.SPO)lh=Math.max(lh,Math.max(0,o.SPO.y2+o.SPO.w2*0.5-Hc));
 let wext=0;
 if(o.SPO)wext=Math.max(wext,o.SPO.out+o.SPO.w2*0.6);
 if(o.HD&&o.HD.kind!=='over')wext=Math.max(wext,o.HD.out+o.HD.w*0.6);
 const HcAll=Hc+YO+lh;
 // 方器转到对角时投影半宽是 √2·Rm，按 Rm 定画幅会在对角处顶出边框
 const RmE=o.SQ?Rm*1.42*Math.max(1,o.SQ[1]):Rm;
 const pad=0.12,sc=Math.min(H*(1-2*pad)/HcAll,W*(1-2*pad)/(2*RmE*1.35))*zoom;
 const cx=W/2,cy=H/2;
 const ca=Math.cos(yaw),sa=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 function rAt(y){return interp(P.ys,P.rs,y);}
 function pt(th,y){
  const r=rAt(y);
  if(o.SQ){const ns=o.SQ[0],kk=o.SQ[1],tw=2*Math.PI/ns;
   const psi=((th+Math.PI/ns)%tw+tw)%tw-Math.PI/ns;
   let rr=r/Math.max(Math.cos(psi),1e-6);
   if(o.CN){const p_=Math.abs(psi)/(Math.PI/ns), t_=Math.max(0,Math.min(1,(p_-(1-o.CN[1]))/o.CN[1]));
            rr-=o.CN[0]*r*(0.5-0.5*Math.cos(Math.PI*t_));}   /* 委角：角部往内凹 */
   return[rr*Math.sin(th),y,kk*rr*Math.cos(th)];}
  if(o.F){const R2=r*(1+o.FA*Math.cos(o.F*th));return[R2*Math.sin(th),y,R2*Math.cos(th)];}
  return[r*Math.sin(th),y,r*Math.cos(th)*o.K];}
 const K=7,paths=[];for(let k=0;k<K;k++)paths.push(new Path2D());
 const xbuf=[];   // 附加体单独一层：贴壁小件会被密集经纬网格淹没，必须另起一道重线
 let zlo=1e9,zhi=-1e9;
 const buf=[];  // [z, x1,y1,x2,y2]
 // 经线
 for(let a=0;a<P.nt;a++){
  const th=a*2*Math.PI/P.nt;
  const ridge=(P.nper>1&&a%P.nper===0);
  let prev=null;
  for(let j=0;j<=40;j++){
   const y=Hc*j/40,p3=pt(th,y);
   const x1=p3[0]*ca+p3[2]*sa, z1=-p3[0]*sa+p3[2]*ca;
   const y2=(p3[1]+YO-HcAll/2)*cp-z1*sp, z2=(p3[1]+YO-HcAll/2)*sp+z1*cp;
   const sx=cx+x1*sc, sy=cy-y2*sc;
   if(prev)buf.push([(z2+prev[2])/2,prev[0],prev[1],sx,sy,ridge,0]);
   prev=[sx,sy,z2];
  }
 }
 // 纬线
 for(let b=0;b<=NY;b++){
  const y=Hc*(0.004+0.992*b/NY);let prev=null;
  const NS=P.nth;
  for(let k=0;k<=NS;k++){
   const th=k*2*Math.PI/NS,p3=pt(th,y);
   const x1=p3[0]*ca+p3[2]*sa, z1=-p3[0]*sa+p3[2]*ca;
   const y2=(p3[1]+YO-HcAll/2)*cp-z1*sp, z2=(p3[1]+YO-HcAll/2)*sp+z1*cp;
   const sx=cx+x1*sc, sy=cy-y2*sc;
   if(prev)buf.push([(z2+prev[2])/2,prev[0],prev[1],sx,sy,false,0]);
   prev=[sx,sy,z2];
  }
 }

 // ===== 附加体：耳 / 盖 / 足 的 3D 折线，与器身同一条投影 =====
 function P3(x,y,z){
  const x1=x*ca+z*sa, z1=-x*sa+z*ca;
  const y2=(y+YO-HcAll/2)*cp-z1*sp, z2=(y+YO-HcAll/2)*sp+z1*cp;
  return [cx+x1*sc, cy-y2*sc, z2];
 }
 function seg(p,q,ex){const s=[(p[2]+q[2])/2,p[0],p[1],q[0],q[1],false,ex?1:0];buf.push(s);if(ex)xbuf.push(s);}
 function ring(y,rc,X0,Z0,ns,ex){
  let prev=null;
  for(let k=0;k<=ns;k++){const a=k*2*Math.PI/ns;
   const q=P3(X0+rc*Math.sin(a),y,Z0+rc*Math.cos(a));
   if(prev)seg(prev,q,ex);prev=q;}
 }
 if(o.FT){
  const F=o.FT, ph=F.ph*Math.PI/180;
  for(let i=0;i<F.n;i++){
   const th=ph+2*Math.PI*i/F.n, X0=F.ring*Math.sin(th), Z0=F.ring*Math.cos(th);
   ring(YO-F.h,F.r,X0,Z0,20,1); ring(YO-0.02,F.r,X0,Z0,20,1);
   for(let a=0;a<4;a++){const an=a*Math.PI/2;
    seg(P3(X0+F.r*Math.cos(an),YO-0.02,Z0+F.r*Math.sin(an)),
        P3(X0+F.r*Math.cos(an),YO-F.h ,Z0+F.r*Math.sin(an)),1);}
  }
 }
 if(o.L){
  const cp2=o.L.cp, yb=Hc+YO;
  [0.012,0.42,0.78,1.0].forEach(function(f,idx){
   const k=Math.min(cp2.length-1,Math.round(f*(cp2.length-1)));
   ring(yb+cp2[k][0],cp2[k][1],0,0,26,1);
  });
  for(let a=0;a<4;a++){const an=a*Math.PI/2;
   let prev=null;
   for(let k=0;k<cp2.length;k++){
    const q=P3(cp2[k][1]*Math.cos(an),yb+cp2[k][0],cp2[k][1]*Math.sin(an));
    if(prev)seg(prev,q,1);prev=q;}}
  /* 钮：一个球，两圈纬 + 两条经就够 */
  const ky=yb+o.L.kb[0], kr=o.L.kb[1];
  [-0.55,0.55].forEach(function(f){ring(ky+kr*f, kr*Math.sqrt(1-f*f),0,0,16,1);});
  [0,Math.PI/2].forEach(function(an){
   let prev=null;
   for(let k=0;k<=12;k++){const a=k*Math.PI/12;
    const q=P3(kr*Math.sin(a)*Math.cos(an), ky+kr*Math.cos(a), kr*Math.sin(a)*Math.sin(an));
    if(prev)seg(prev,q,1);prev=q;}});
 }

 // 流与柄：3D 折线（锥管 4 母线 + 两圈；环带 2 条 + 法向 2 条 + 两端）
 if(o.SPO){
  const S=o.SPO, th=Math.PI/2-S.th;      /* g31 约定：θ=0 正前，流的 th=0 转成"右侧" */
  const sn=Math.sin(th), cn=Math.cos(th);
  const r1=interp(P.ys,P.rs,S.y1), r2=r1+S.out;
  const rix=function(t){return r1+(r2-r1)*Math.pow(t,1.25);};
  const wy=function(t){return 0.5*(S.w1+(S.w2-S.w1)*Math.pow(t,0.70))*(1+0.30*Math.pow(1-t,2.5));};
  const yy=function(t){return S.y1+(S.y2-S.y1)*t;};
  // 母线与截面基向量：e1 水平切向、e2 竖直（正右时 e1 与视线重合，故必须靠 e2 给出管径）
  for(let a=0;a<4;a++){
   const ca=Math.cos(a*Math.PI/2), sa=Math.sin(a*Math.PI/2);
   let prev=null;
   for(let k=0;k<=16;k++){const t=k/16, rr=rix(t), ww=wy(t);
    const q=P3(rr*sn+ww*ca*cn, yy(t)+YO+ww*sa, rr*cn-ww*ca*sn);
    if(prev)seg(prev,q,1); prev=q;}}
  [1.0,0.03].forEach(function(tt){
   let prev=null;
   for(let k=0;k<=20;k++){const a=k*2*Math.PI/20;
    const rr=rix(tt)+wy(tt)*Math.cos(a);
    const q=P3(rr*sn+wy(tt)*Math.sin(a)*cn, yy(tt)+YO, rr*cn-wy(tt)*Math.sin(a)*sn);
    if(prev)seg(prev,q,1);prev=q;}});
 }
 if(o.HD){
  const H=o.HD;
  if(H.kind==='over'){
   const rim=interp(P.ys,P.rs,P.H);
   for(let sg=-1;sg<=1;sg+=2){
    let prev=null;
    for(let k=0;k<=24;k++){const a=Math.PI*k/24;
     const q=P3(-rim*Math.cos(a), P.H+YO+H.over*Math.sin(a), sg*H.w*0.5);
     if(prev)seg(prev,q,1);prev=q;}}
  }else{
   const th2=Math.PI/2+H.th;
   const sn2=Math.sin(th2), cn2=Math.cos(th2);
   const ra=interp(P.ys,P.rs,H.y1), rb=interp(P.ys,P.rs,H.y2);
   for(let sg=-1;sg<=1;sg+=2){
    let prev=null;
    for(let k=0;k<=20;k++){const t=k/20;
     const rr=ra+(Math.max(ra,rb)+H.out-ra)*Math.pow(Math.sin(Math.PI*t),0.85);
     const q=P3(rr*sn2+sg*H.w*0.5*cn2, H.y1+(H.y2-H.y1)*t+YO, rr*cn2-sg*H.w*0.5*sn2);
     if(prev)seg(prev,q,1);prev=q;}}
  }
 }
 if(o.E){
  const E=o.E;
  /* 耳在侧壁左右两侧（θ=±90°），不是前后 —— 用 0/π 会落到器中轴上，被经线淹没 */
  [Math.PI/2,-Math.PI/2].forEach(function(th){
   const sn=Math.sin(th),cn=Math.cos(th);
   const r1=interp(P.ys,P.rs,E.y1), r2=interp(P.ys,P.rs,E.y2);
   const b1=r1+E.out, b2=r2+E.out, hw=E.w/2;
   // 四条竖线 = 耳的侧面轮廓：贴着 θ 方向向外偏 ±hw
   [[-1,-1],[1,-1],[-1,1],[1,1]].forEach(function(sg){
    let prev=null;
    for(let k=0;k<=6;k++){
     const yy=E.y1+(E.y2-E.y1)*k/6;
     const rr=interp(P.ys,P.rs,yy)+E.out;
     const px=(rr)*sn + sg[0]*hw*cn, pz=(rr)*cn - sg[0]*hw*sn;
     const q=P3(px,yy+YO,pz);
     if(prev)seg(prev,q,1);prev=q;}});
   // 上下两端各一圈（缩略尺度下就是两条短横）
   [E.y1,E.y2].forEach(function(yy){
    const rr=interp(P.ys,P.rs,yy)+E.out;
    const p1=P3(rr*sn+hw*cn,yy+YO,rr*cn-hw*sn), p2=P3(rr*sn-hw*cn,yy+YO,rr*cn+hw*sn);
    seg(p1,p2,1);});
  });
 }
 for(const s of buf){if(s[0]<zlo)zlo=s[0];if(s[0]>zhi)zhi=s[0];}
 const zr=Math.max(zhi-zlo,1e-6);
 for(const s of buf){
  let t=(s[0]-zlo)/zr;t=Math.pow(t,2.0);
  let k=Math.min(K-1,Math.floor(t*K));
  if(s[5])k=Math.max(k,K-2);
  paths[k].moveTo(s[1],s[2]);paths[k].lineTo(s[3],s[4]);
 }
 ctx.lineCap='round';
 for(let k=0;k<K;k++){
  const t=(k+0.5)/K;
  const c=[Math.round(PALE[0]+(INK[0]-PALE[0])*t),Math.round(PALE[1]+(INK[1]-PALE[1])*t),Math.round(PALE[2]+(INK[2]-PALE[2])*t)];
  ctx.strokeStyle='rgb('+c[0]+','+c[1]+','+c[2]+')';
  ctx.lineWidth=(1.15+1.5*t)*(cv.width/1400);
  ctx.stroke(paths[k]);
 }
 if(xbuf.length){
  const xp=new Path2D();
  for(const s of xbuf){xp.moveTo(s[1],s[2]);xp.lineTo(s[3],s[4]);}
  ctx.strokeStyle='rgba(46,40,33,.95)';
  ctx.lineWidth=1.85*(cv.width/1400);
  ctx.stroke(xp);
 }
}
let last=performance.now(),fpsAcc=0,fpsN=0;
let _u=0;
function loop(now){
 if(!_u){_u=1;  /* ?i=N 只在首帧解析一次：尾部那句到不了，分享链接才一直打不开指定器 */
  try{const q=new URLSearchParams(location.search);if(q.has('i')){const t=+q.get('i');if(t>=0&&t<DATA.length)pick(t);}}catch(e){}
 }
 if(spin&&!drag){yaw+=0.006;}
 draw();
 const dt=now-last;last=now;fpsAcc+=dt;fpsN++;
 if(fpsN>=20){document.getElementById('fps').textContent=Math.round(1000/(fpsAcc/fpsN))+' fps';fpsAcc=0;fpsN=0;}
 document.getElementById('ang').textContent='yaw '+Math.round(((yaw*180/Math.PI)%360+360)%360)+'°　pitch '+Math.round(pitch*180/Math.PI)+'°';
 requestAnimationFrame(loop);
}
function pick(i){cur=i;P=prep(i);const o=DATA[i];
 if(o.K<0.9){yaw=0.96;pitch=-0.14;}   // 扁器斜到 55°，否则看不出厚薄
 document.getElementById('meta').innerHTML='<b>'+o.n+'</b><br>高 '+o.H.toFixed(1)+'　'+(o.K<0.9?'宽 '+o.D.toFixed(1)+'　厚 '+(o.D*o.K).toFixed(1):'腹径 '+o.D.toFixed(1))+' cm<br>口 '+o.rim.toFixed(1)+'　底 '+o.base.toFixed(1)
  +(o.F?'<br>棱 '+o.F+' 道 × '+o.FA.toFixed(3):'')+(o.SQ?'<br>方器 '+o.SQ[0]+' 边'+(o.SQ[1]<0.9?' · 扁':''):'');
 document.querySelectorAll('#list button').forEach((b,k)=>b.classList.toggle('on',k===i));}
const box=document.getElementById('list');
DATA.forEach((o,i)=>{const b=document.createElement('button');b.textContent=o.n;b.onclick=()=>pick(i);box.appendChild(b);});
cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,yaw,pitch};cv.classList.add('drag');cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',e=>{if(!drag)return;
 yaw=drag.yaw+(e.clientX-drag.x)*0.010;
 pitch=Math.max(-1.3,Math.min(1.3,drag.pitch+(e.clientY-drag.y)*0.006));});
addEventListener('pointerup',()=>{drag=null;cv.classList.remove('drag');});
cv.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(0.5,Math.min(2.6,zoom*(e.deltaY>0?0.92:1.08)));},{passive:false});
document.getElementById('spin').onchange=e=>{spin=e.target.checked;};
document.getElementById('nt').oninput=e=>{NT=+e.target.value;};
document.getElementById('ny').oninput=e=>{NY=+e.target.value;};
addEventListener('resize',resize);
resize();pick(0);requestAnimationFrame(loop);
const _q=new URLSearchParams(location.search);
if(_q.has('i'))pick(+_q.get('i'));
if(_q.has('yaw'))yaw=+_q.get('yaw');
if(_q.has('pitch'))pitch=+_q.get('pitch');
if(_q.has('still'))spin=false;
if(_q.has('nt'))NT=+_q.get('nt');
if(_q.has('ny'))NY=+_q.get('ny');
</script></body></html>"""

HTML = HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
out = D / '拓扑线图_可旋转.html'
out.write_text(HTML, encoding='utf-8')
print('out %s  %.2f MB' % (out.name, len(HTML.encode()) / 1e6))
