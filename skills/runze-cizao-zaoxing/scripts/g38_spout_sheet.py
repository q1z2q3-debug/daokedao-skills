# -*- coding: utf-8 -*-
"""耳六台对照：一台一图 + 基元类型标注。给"耳是否成立"单独一张判据图。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import g28_suface as G
import lid_lib as LD, foot_lib as F, spout_lib as SP

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
NAMES = ['瓜棱壶', '执壶', '注子', '提梁壶', '军持', '凤首壶', '鸡首壶']
NOTE = {'瓜棱壶': '短流 + C 柄 · 瓜棱 12 道', '执壶': '长流 + C 柄（唐式）',
        '注子': '细长流 + 扁柄', '提梁壶': 'over 提梁跨顶 · 无侧柄',
        '军持': '短直流 + 无柄（kendi）', '凤首壶': 'beak 鸟首流 + C 柄',
        '鸡首壶': 'beak 鸡首流 + 双泥条柄'}


def main():
    cw, ch = 430, 520
    cols = 4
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
    dr.text((24, 14), '流柄 · 七台', font=f_t, fill=(48, 46, 42))
    dr.text((220, 32), 'Spouts & handles — the fourth family: a tapered tube and a band, both leaving the wall', font=f_s, fill=(120, 114, 104))
    dr.text((24, 62), '流的根是斜切的锥管：接缝不在同一水平，宽度从根到梢收、根部还要再膨一下，否则读作"插了根管子"。柄是环带，两端各接一处', font=f_s, fill=(112, 106, 98))
    for x0, y0, n, d in labs:
        sp = SP.SPOUT.get(n); hd = SP.HANDLE.get(n)
        dr.text((x0 + 8, y0 + ch + 10), n, font=f_n, fill=(44, 42, 38))
        dr.text((x0 + 122, y0 + ch + 16), 'H%.1f D%.1f rim%.1f base%.1f' % (d['H'], d['D'], d['rim'], d['base']),
                font=f_m, fill=(150, 144, 134))
        ex = ''
        if sp:
            ex += '流 out%.1f Ø%.1f→%.1f' % (sp['out'], sp['w1'], sp['w2'])
        ex += ('　柄 %s w%.1f' % (hd['kind'], hd['w'])) if hd else '　无柄'
        dr.text((x0 + 8, y0 + ch + 38), NOTE.get(n, ''), font=f_m, fill=(126, 120, 110))
        dr.text((x0 + 8, y0 + ch + 56), ex, font=f_m, fill=(150, 144, 134))
    out = D / '流柄_七台.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
