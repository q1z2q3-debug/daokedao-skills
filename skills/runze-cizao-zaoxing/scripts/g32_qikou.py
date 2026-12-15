# -*- coding: utf-8 -*-
"""g32 器型谱系 · 缺口图：已收 32 台 vs 待补，按「新增所需代价」三色分组"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fT = ImageFont.truetype(FB, 52)
fS = ImageFont.truetype(FR, 22)
fG = ImageFont.truetype(FB, 28)
fN = ImageFont.truetype(FR, 25)
fM = ImageFont.truetype(FR, 19)
fK = ImageFont.truetype(FB, 22)

# (组名, 代价, 代价说明, 器名串)
G = [
    ('圆器 · 剖面即可', 'G', '零成本',
     '将军罐、壮罐、灯笼瓶、盘口瓶、洗口瓶、直颈瓶、长颈瓶、牛头尊、鱼篓尊、石榴尊、琵琶尊、双陆尊、甘露瓶、藏草瓶、无挡尊、莱菔尊、萝卜瓶'),
    ('棱器 · 细密瓣', 'G', '零成本',
     '菊瓣瓶、莲瓣瓶、葵瓣口瓶、棱花口盘、瓜棱壶　（现最大 14 瓣，16/24/32 瓣未做）'),
    ('罐类 · 口小肩宽', 'Y', '需新判据',
     '荷叶盖罐、蟋蟀罐、粥罐、盖罐、双系罐、四系罐　（肩口比判据，剖面生成器不改）'),
    ('碗盘类 · 口径＞高', 'Y', '需改缩放',
     '墩式碗、折腰碗、斗笠碗、高足碗、折沿盘、菱花口盘、碟　（缩放按高定，口沿内壁只画了外轮廓）'),
    ('扁器 · 截面 k＜1', 'Y', '加一个参数',
     '扁瓶、抱月瓶、宝月瓶、扁壶　（方器已有 k=0.66，圆器分支没有）'),
    ('方器 · 委角', 'Y', '需改截面',
     '委角方瓶、长方炉、方洗、方盒、方笔筒　（转角倒圆，不是正 n 边形）'),
    ('带盖', 'O', '需第二回转体',
     '盖盒、盖碗、荷叶盖罐　（盖是独立回转体 + 子母口）'),
    ('带耳', 'O', '附加体破回转',
     '贯耳瓶、象耳瓶、螭耳瓶、双耳衔环瓶、凤耳瓶、双系罐'),
    ('带足', 'O', '径向分叉',
     '三足炉、双耳炉、四足方炉、高足杯　（高足碗可归剖面，三足/四足不行）'),
    ('流与柄 · 壶', 'O', '附加体',
     '执壶、僧帽壶、多穆壶、鸡头壶、提梁壶、卤壶、方壶'),
    ('多节', 'O', '分段装配',
     '烛台、转心瓶、多联瓶　（转心还有内外套）'),
    ('半面', 'O', '截面半圆',
     '壁瓶　（贴墙，只有半个回转体）'),
    ('仿生', 'O', '非轴对称',
     '双鱼瓶、鸡首壶、羊形尊、人俑'),
    ('其余大类', 'O', '另起分支',
     '筒式炉、匜、枕、盆、花盆　（筒式炉可归剖面，其余属另一族）'),
]
COL = {'G': (74, 116, 78), 'Y': (176, 132, 40), 'O': (154, 74, 52)}
BG = (250, 248, 243)

W = 1580
LX, TX, GAP = 64, 470, 52


def wrap(txt, font, maxw):
    lines, cur = [], ''
    for ch in txt:
        if font.getlength(cur + ch) > maxw:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


bodies = [wrap(g[3], fN, W - TX - 60) for g in G]
h = 236
rowh = []
for b in bodies:
    rh = max(96, 44 + len(b) * 40)
    rowh.append(rh)
    h += rh
h += 96

canvas = np.full((h, W, 3), BG, np.uint8)
img = Image.fromarray(canvas)
d = ImageDraw.Draw(img)

d.text((LX, 46), '器型谱系 · 缺口图', font=fT, fill=(44, 42, 38))
_c = {k: 0 for k in 'GYO'}
for g in G:
    _c[g[1]] += len(g[3].split('、'))
_tot = sum(_c.values())
d.text((LX, 112), '已收 32 台（圆 19 · 棱 7 · 方 6）　待补 %d 台：零成本 %d · 扩参 %d · 新分支 %d'
       % (_tot, _c['G'], _c['Y'], _c['O']), font=fS, fill=(112, 106, 96))
d.text((LX, 150), '三色 = 新增一台的代价：绿只加一条剖面，黄要动判据或截面，橙要新增一整个拓扑分支', font=fS, fill=(140, 134, 124))

# 图例
lx = W - 420
for k, lab in [('G', '零成本'), ('Y', '扩参'), ('O', '新分支')]:
    d.rectangle([lx, 52, lx + 16, 68], fill=COL[k])
    d.text((lx + 24, 47), lab, font=fM, fill=(90, 86, 78))
    lx += 120

y = 206
for i, (gn, ck, cost, items) in enumerate(G):
    rh = rowh[i]
    d.rectangle([LX, y, LX + 14, y + rh - 14], fill=COL[ck])
    d.text((LX + 34, y + 2), gn, font=fG, fill=(44, 42, 38))
    d.text((LX + 34, y + 44), cost, font=fK, fill=COL[ck])
    d.text((LX + 34 + fK.getlength(cost) + 12, y + 46), '· ' + str(len(items.split('、'))) + ' 台', font=fM, fill=(150, 144, 134))
    yy = y + 4
    for ln in bodies[i]:
        d.text((TX, yy), ln, font=fN, fill=(62, 58, 52))
        yy += 40
    if i:
        d.line([LX, y - 12, W - LX, y - 12], fill=(232, 228, 218), width=1)
    y += rh

d.text((LX, h - 66), '注：只数主器名，不含括号内的变体，故略少于实际器名数。三色是「新增一台的工程代价」，不是器的价值。' +
       '绿色那批今天就能批量出剖面；橙色那批各要一条新分支，才谈得上「器形—纹饰」的同构。', font=fM, fill=(140, 134, 124))

img.save('/home/user/Doubao/chats/38459349869194242/器型谱系_缺口图.png')
print('out', img.size)
