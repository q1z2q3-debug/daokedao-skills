# -*- coding: utf-8 -*-
"""耳六台对照：一台一图 + 基元类型标注。给"耳是否成立"单独一张判据图。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import g28_suface as G
import lid_lib as LD, foot_lib as F

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
NAMES = ['三足炉', '四足方炉', '三足冲耳炉', '高足杯']
NOTE = {'三足炉': 'ruyi 乳足 ×3 · 锥形收底', '四足方炉': 'column 柱足 ×4（方器四角）',
        '三足冲耳炉': 'hoof 蹄足 ×3 + 立耳 ×2', '高足杯': '轴心足：柄+盘，写在母线里'}


def main():
    cw, ch = 430, 520
    cols = 4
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
    dr.text((24, 14), '足 · 四台', font=f_t, fill=(48, 46, 42))
    dr.text((220, 32), 'Feet — the third appendage family: reaching down, lifting the body', font=f_s, fill=(120, 114, 104))
    dr.text((24, 62), '足心必须落在器底的投影范围内，否则足顶与器底之间露背景，读作"悬空"。轴心足（高足杯）不必做成附加体，母线自己就能表达', font=f_s, fill=(112, 106, 98))
    for x0, y0, n, d in labs:
        ft = F.FOOT.get(n)
        dr.text((x0 + 8, y0 + ch + 10), n, font=f_n, fill=(44, 42, 38))
        extra = (('足高 %.2f 足径 %.2f 足距 %.2f n%d' % (ft['h'], ft['r'] * 2, ft['ring'], ft['n']))
                 if ft else '无附加体（轴心足）')
        dr.text((x0 + 8, y0 + ch + 42), NOTE.get(n, '') + '   ' + extra, font=f_m, fill=(132, 126, 116))
        dr.text((x0 + 8, y0 + ch + 60), '本体 H%.1f  D%.1f  rim%.1f  base%.1f' % (d['H'], d['D'], d['rim'], d['base']),
                font=f_m, fill=(160, 152, 140))
    out = D / '足_四台.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
