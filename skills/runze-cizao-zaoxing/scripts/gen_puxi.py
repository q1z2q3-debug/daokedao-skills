import json, pathlib
D=[ # 名, k, b, cap, 架构, 编码, 编号, 备注
('天球',1.948,0.732,10,'单带+肩腰双辅','+1+1+1·0·0·0·0·+1·+1',18602,'n7 开光9.15×14.77'),
('葫芦',2.093,0.861,11,'双带（待接）','+1+1+1·0·0·0·−1·+1·+1',17873,'腰35.8/8.73 接缝7.50'),
('梅瓶',1.646,0.595,8,'三段式','+0+0+1·0·0·0·0·0·+1',16411,'云肩+七开光+莲瓣'),
('观音',1.571,0.756,8,'三段式','+0+1+1·0·0·0·0·0·+1',16414,'ymax0.70H 云肩+莲瓣'),
('橄榄',1.571,0.685,8,'单带','+0+0+1·0·0·0·0·0·+1',16411,'对称腹鼓居中'),
('玉壶春',1.676,0.530,8,'长颈器','+0−1+1·0·0·0·0·0·+1',16408,'垂腹 颈10.5cm 蕉叶+弦纹'),
('蒜头',1.571,0.452,8,'长颈器','+0−1+1·0·0·0·0·0·+1',16408,'颈16.1cm 弦纹+蕉叶'),
('棒槌',1.047,0.685,5,'宽肩筒腹','−1+0+0·0·−1·0·0·−1·+1',14133,'盘口 折肩 直筒'),
('胆瓶',1.052,0.422,5,'长颈器','−1−1+0·0·−1·0·0·−1·+1',14130,'颈57% 蕉叶只占4.8cm'),
]
W,H=1760,1200
def X(k): return 230+(k-0.95)/1.30*840
def Y(b): return 900-(b-0.38)/0.52*690
COL={'单带+肩腰双辅':'#B4552D','双带（待接）':'#8E2F4A','三段式':'#2F4F6B','单带':'#4A6B2F','长颈器':'#7A5C1E','宽肩筒腹':'#3A3A6B'}
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
'<rect width="100%" height="100%" fill="#F7F3EA"/>',
f'<text x="60" y="72" font-size="40" font-family="Songti SC,STSong,serif" fill="#2A2420" letter-spacing="4">经典器型 · 九维编码谱系</text>',
f'<text x="60" y="112" font-size="19" font-family="Songti SC,STSong,serif" fill="#7A6E60">横轴 天元 m1 展弦 k=2πR/H　纵轴 天元 m2 带高比 b=(y_neck−y_foot)/H　点径 = m3 开光容量 cap　3⁹=19683 号位</text>']
# 分区
s.append(f'<rect x="{X(0.95)}" y="{Y(0.90)}" width="{X(1.25)-X(0.95)}" height="{Y(0.38)-Y(0.90)}" fill="#3A3A6B" opacity="0.05"/>')
s.append(f'<rect x="{X(0.95)}" y="{Y(0.55)}" width="{W-40-X(0.95)}" height="{Y(0.38)-Y(0.55)}" fill="#7A5C1E" opacity="0.05"/>')
s.append(f'<rect x="{X(0.95)}" y="{Y(0.90)}" width="{W-40-X(0.95)}" height="{Y(0.70)-Y(0.90)}" fill="#2F4F6B" opacity="0.05"/>')
# 网格与刻度
for k in (1.0,1.25,1.5,1.75,2.0):
    s.append(f'<line x1="{X(k)}" y1="{Y(0.90)}" x2="{X(k)}" y2="{Y(0.38)}" stroke="#C9BFAC" stroke-width="1" stroke-dasharray="3 6"/>')
    s.append(f'<text x="{X(k)}" y="{Y(0.38)+30}" font-size="17" text-anchor="middle" fill="#8A7C6A" font-family="Georgia,serif">{k}</text>')
for b in (0.40,0.55,0.70,0.85):
    s.append(f'<line x1="{X(0.95)}" y1="{Y(b)}" x2="{W-40}" y2="{Y(b)}" stroke="#C9BFAC" stroke-width="1" stroke-dasharray="3 6"/>')
    s.append(f'<text x="{X(0.95)-16}" y="{Y(b)+6}" font-size="17" text-anchor="end" fill="#8A7C6A" font-family="Georgia,serif">{b:.2f}</text>')
s.append(f'<text x="{X(1.02)}" y="{Y(0.885)}" font-size="17" fill="#555" font-family="Songti SC,serif">k&lt;1.25　瘦高 f=−1</text>')
s.append(f'<text x="{X(1.30)}" y="{Y(0.53)-8}" font-size="17" fill="#555" font-family="Songti SC,serif">b&lt;0.55　薄带 f=−1</text>')
s.append(f'<text x="{X(1.60)}" y="{Y(0.885)}" font-size="17" fill="#555" font-family="Songti SC,serif">b≥0.70　厚带 f=+1 → 三段式</text>')
# 点
off={'玉壶春':(96,10),'蒜头':(-96,6),'胆瓶':(0,-54),'棒槌':(-78,12),'观音':(100,-4),'橄榄':(-104,8),'梅瓶':(100,-6),'天球':(104,-6),'葫芦':(96,-30)}
for n,k,b,c,arch,code,idx,note in D:
    x,y=X(k),Y(b); r=9+(c-5)*1.7
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{COL[arch]}" opacity="0.88"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{r+6}" fill="none" stroke="{COL[arch]}" stroke-width="1" opacity="0.4"/>')
    dx,dy=off.get(n,(0,-40))
    s.append(f'<text x="{x+dx}" y="{y+dy}" font-size="24" text-anchor="middle" font-family="Songti SC,STSong,serif" fill="#2A2420">{n}</text>')
    s.append(f'<text x="{x+dx}" y="{y+dy+22}" font-size="14" text-anchor="middle" font-family="Georgia,serif" fill="#7A6E60">#{idx} cap{c}</text>')
# 图例
lgx,lgy=1120,636
s.append(f'<text x="{lgx}" y="{lgy-24}" font-size="19" font-family="Songti SC,serif" fill="#2A2420">装配架构</text>')
for i,(a,c) in enumerate(COL.items()):
    s.append(f'<rect x="{lgx}" y="{lgy+i*32}" width="16" height="16" rx="3" fill="{c}" opacity="0.88"/>')
    s.append(f'<text x="{lgx+26}" y="{lgy+i*32+14}" font-size="17" font-family="Songti SC,serif" fill="#3C342C">{a}</text>')
# 表
ty=224
s.append(f'<text x="1120" y="{ty}" font-size="18" font-family="Songti SC,serif" fill="#2A2420">九维编码　m1 m2 m3 · m4 m5 m6 · m7 m8 m9</text>')
s.append(f'<line x1="1120" y1="{ty+6}" x2="1720" y2="{ty+6}" stroke="#C9BFAC"/>')
for i,(n,k,b,c,arch,code,idx,note) in enumerate(D):
    yy=ty+34+i*29
    s.append(f'<text x="1120" y="{yy}" font-size="16" font-family="Songti SC,STSong,serif" fill="#2A2420">{n}</text>')
    s.append(f'<text x="1182" y="{yy}" font-size="14" font-family="Georgia,serif" fill="{COL[arch]}">{code}</text>')
    s.append(f'<text x="1400" y="{yy}" font-size="14" font-family="Georgia,serif" fill="#8A7C6A">#{idx}</text>')
    s.append(f'<text x="1470" y="{yy}" font-size="14" font-family="Songti SC,serif" fill="#6B6155">{note}</text>')
s.append('</svg>')
pathlib.Path('九器谱系.svg').write_text('\n'.join(s),encoding='utf-8')
html='<html><body style="margin:0">'+'\n'.join(s)+'</body></html>'
pathlib.Path('/tmp/px.html').write_text(html,encoding='utf-8')
print('ok')
