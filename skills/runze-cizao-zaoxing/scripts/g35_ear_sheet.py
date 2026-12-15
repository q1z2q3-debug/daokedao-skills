# -*- coding: utf-8 -*-
"""耳六台对照：一台一图 + 基元类型标注。给"耳是否成立"单独一张判据图。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import g28_suface as G
import ear_lib as E

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
NAMES = ['贯耳瓶', '双耳瓶', '螭耳瓶', '象耳瓶', '铺首衔环瓶', '抱月瓶·双耳']
KIND = {'tube': '贯耳 · 竖管', 'scroll': 'S 耳 · 贝塞尔带', 'loop': '环耳 · 立环',
        'boss': '铺首 · 凸骨朵+活环'}


def main():
    cw, ch = 430, 520
    cols = 3
    rows = 2
    TW, TH = cols * cw + 40, 118 + rows * (ch + 78) + 30
    canvas = np.full((TH, TW, 3), (250, 248, 243), np.uint8)
    labs = []
    for i, n in enumerate(NAMES):
        r, c = divmod(i, cols)
        img, d = G.render(n, cw, ch)
        x0, y0 = 20 + c * cw, 118 + r * (ch + 78)
        canvas[y0:y0 + ch, x0:x0 + cw] = img
        labs.append((x0, y0, n, d))
        if c:
            cv2.line(canvas, (x0, y0 + 12), (x0, y0 + ch - 8), (234, 230, 221), 1)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(pil)
    f_t = ImageFont.truetype(FB, 38); f_s = ImageFont.truetype(FR, 18)
    f_n = ImageFont.truetype(FB, 24); f_m = ImageFont.truetype(FR, 15)
    dr.text((24, 14), '耳 · 六台', font=f_t, fill=(48, 46, 42))
    dr.text((230, 32), 'Four ear primitives — tube / loop / scroll / boss', font=f_s, fill=(120, 114, 104))
    dr.text((24, 62), '耳是第三维上的附加体，不进「截面×纵剖」；剖面只管本体，耳由 ear_lib 在屏幕空间补画（线框按 3D 折线投影）', font=f_s, fill=(112, 106, 98))
    for x0, y0, n, d in labs:
        er = E.EAR[n]
        dr.text((x0 + 8, y0 + ch + 10), n, font=f_n, fill=(44, 42, 38))
        dr.text((x0 + 8, y0 + ch + 42), KIND.get(er['kind'], er['kind'])
                + '   y %.1f–%.1f   w%.2f   out%.2f' % (er['y1'], er['y2'], er['w'], er['out']),
                font=f_m, fill=(132, 126, 116))
        dr.text((x0 + 8, y0 + ch + 60), 'H%.1f  D%.1f  rim%.1f  base%.1f' % (d['H'], d['D'], d['rim'], d['base']),
                font=f_m, fill=(160, 152, 140))
    out = D / '耳_六台.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
