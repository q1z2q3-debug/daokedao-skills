#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g40_corner_sheet.py —— 委角方器五台对照图：上排直角、下排委角

委角在剖面上是隐形的（(y,r) 完全相同），只活在截面 r(θ) 与角部光影里。
故对照只能靠同器同视点、只切 corner 一个开关。
"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from PIL import Image, ImageDraw, ImageFont
import g28_suface as g

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
SET = ['委角方瓶', '委角长方炉', '委角方洗', '委角方盒', '委角方笔筒']
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

CW, CH = 396, 470
TOP = 118
cols = 5; rows = 2
W, Hh = CW * cols, TOP + CH * rows + 20
sheet = Image.new('RGB', (W, Hh), (243, 240, 234))
dr = ImageDraw.Draw(sheet)
f_t = ImageFont.truetype(FB, 34); f_s = ImageFont.truetype(FR, 17)
f_b = ImageFont.truetype(FR, 13); font_b = f_b; f_n = ImageFont.truetype(FB, 20)

dr.text((26, 18), '委角方器 · 五台', font=f_t, fill=(44, 40, 34))
dr.text((286, 36), '上排直角 / 下排委角——剖面完全相同，只差截面 r(θ) 在角部凹进多少', font=f_s, fill=(118, 112, 102))
dr.text((26, 66), '委角不是剖面特征：剖面上直角的 (y,r) 与委角一字不差。它只活在两处——截面角部的凹陷，以及因此变软的角部明暗交界', font=f_s, fill=(112, 106, 98))
dr.text((26, 92), 'cv = 角点凹进量/半径　cw = 角两侧各占边长的比例', font=font_b, fill=(150, 142, 130))

for q, n in enumerate(SET):
    for r, corner in ((0, False), (1, True)):
        img, _d = g.render(n, yaw=math.radians(42), corner=corner)
        import cv2
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).resize((CW - 14, CH - 46), Image.LANCZOS)
        x = q * CW + 7; y = TOP + r * CH + 4
        sheet.paste(im, (x, y))
        lbl = '直角' if not corner else '委角'
        cl = (150, 142, 130) if not corner else (86, 78, 64)
        dr.text((x + 8, y + CH - 42), '%s · %s' % (n, lbl), font=f_n, fill=cl)
        if corner:
            cv, cw = g.CORNER[n]
            dr.text((x + 8, y + CH - 18), 'cv %.3f　cw %.2f　%d 边' % (cv, cw, g.SQUARE[n][0]),
                    font=f_b, fill=(150, 142, 130))

out = D / '委角方器_五台.png'
sheet.save(out)
print('out', out.name, sheet.size)
