# -*- coding: utf-8 -*-
"""耳六台对照：一台一图 + 基元类型标注。给"耳是否成立"单独一张判据图。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import g28_suface as G
import lid_lib as LD

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
NAMES = ['将军罐·带盖', '壮罐·带盖', '甘露瓶·带盖']
NOTE = {'将军罐·带盖': '穹顶盖 · 短檐墙 · 宝珠钮', '壮罐·带盖': '覆钵盖 · 平贴口 · 小钮',
        '甘露瓶·带盖': '藏式塔盖 · 三级收分 · 顶宝珠'}


def main():
    cw, ch = 430, 520
    cols = 3
    rows = 1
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
    dr.text((24, 14), '盖 · 三台', font=f_t, fill=(48, 46, 42))
    dr.text((220, 32), 'Lids — the second appendage family: seated, not attached', font=f_s, fill=(120, 114, 104))
    dr.text((24, 62), '盖与耳的分界不在形状而在装配：盖比口大、压在口沿上、可取下来。所以必须画出檐外撇、檐下压影、盖底接缝三样', font=f_s, fill=(112, 106, 98))
    for x0, y0, n, d in labs:
        ld = LD.LID[n]
        cp = ld['cp']
        hh = cp[-1][0]
        r0 = cp[0][1]
        dr.text((x0 + 8, y0 + ch + 10), n, font=f_n, fill=(44, 42, 38))
        dr.text((x0 + 8, y0 + ch + 42), NOTE.get(n, '') + '   盖高 %.2f  檐径 %.2f' % (hh, r0 * 2),
                font=f_m, fill=(132, 126, 116))
        dr.text((x0 + 8, y0 + ch + 60), '本体 H%.1f  D%.1f  rim%.1f  base%.1f' % (d['H'], d['D'], d['rim'], d['base']),
                font=f_m, fill=(160, 152, 140))
    out = D / '盖_三台.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
