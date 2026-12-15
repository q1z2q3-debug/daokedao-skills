# -*- coding: utf-8 -*-
"""g34 扁器三视图：正视 / 侧视 / 俯视
扁器的进深在正视与线框里都看不出来（投影宽度只由 x 半径定），
所以按工程图给三视图：正视（宽）、侧视（厚 = r·k，直接复用 g28）、俯视（椭圆 + 口沿 + 足圈）。
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import g28_suface as G
import g33_bowl as B

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FLAT = {'扁瓶': 0.50, '抱月瓶': 0.40, '宝月瓶': 0.44, '扁壶': 0.44}
NAMES = list(FLAT.keys())


def top_view(name, W=340, H=300, ss=2):
    """俯视：直接用 g33 的画家算法渲染（真正从上往下看），不再手绘椭圆。"""
    k = FLAT[name]
    d, ys, rs = G.load(name)
    img, _ = B.render(name, W, H, ss=ss, yaw=0.0, pitch=1.46, kk=k,
                      src=(dict(H=float(ys.max()), rim=d['rim'], base=d['base']), ys, rs))
    return img


def _old_top_view(name, W=340, H=300, ss=2):
    k = FLAT[name]
    d, ys, rs = G.load(name)
    a = float(rs.max())            # 宽半轴
    c = a * k                      # 厚半轴
    W2, H2 = W * ss, H * ss
    img = np.full((H2, W2, 3), (247, 245, 240), np.uint8)
    sc = min(W2 * 0.80 / (2 * a), H2 * 0.80 / (2 * c))
    cx, cy = W2 / 2, H2 / 2
    A, C = a * sc, c * sc
    # 体：椭圆，带一点左上高光（同心椭圆叠加）
    for i in range(30, 0, -1):
        t = i / 30.0
        # 外缘压暗、偏左上留亮 → 才有体积，不然是块饼
        col = np.array([236, 229, 212], float) * (1.14 - 0.34 * (1 - t) ** 2.2)
        cv2.ellipse(img, (int(cx - A * 0.10 * (1 - t)), int(cy - C * 0.10 * (1 - t))),
                    (max(1, int(A * t)), max(1, int(C * t))), 0, 0, 360,
                    tuple(int(min(255, v)) for v in col[::-1]), -1, cv2.LINE_AA)
    # 口沿（顶端 r_rim）
    rr = float(rs[-1]) * sc
    cv2.ellipse(img, (int(cx), int(cy)), (max(2, int(rr)), max(2, int(rr * k))), 0, 0, 360,
                (150, 142, 128), -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy)), (max(1, int(rr * 0.72)), max(1, int(rr * 0.72 * k))), 0, 0, 360,
                (112, 106, 96), -1, cv2.LINE_AA)
    # 外轮廓
    cv2.ellipse(img, (int(cx), int(cy)), (int(A), int(C)), 0, 0, 360, (120, 114, 104), max(1, ss), cv2.LINE_AA)
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)


TOPs = []


def main():
    cw, ch = 340, 430
    vw, vh = 340, 300
    BW = 3 * cw                      # 每台占三格宽
    BH = ch + 34 + vh + 34           # 正视/侧视 + 俯视
    cols = 2
    rows = (len(NAMES) + cols - 1) // cols
    TW, TH = 60 + cols * BW + 30, 118 + rows * BH + 30
    canvas = np.full((TH, TW, 3), (250, 248, 243), np.uint8)
    for i, n in enumerate(NAMES):
        r, c = divmod(i, cols)
        x = 60 + c * BW
        y = 118 + r * BH
        f, d = G.render(n, cw, ch)
        s, _ = G.render(n, cw, ch, kz=FLAT[n])
        t = top_view(n, vw, vh)
        canvas[y:y + ch, x:x + cw] = f
        canvas[y:y + ch, x + cw:x + 2 * cw] = s
        canvas[y + ch + 34:y + ch + 34 + vh, x + cw:x + 2 * cw] = t
        TOPs.append((x, y, n, d))
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(pil)
    f_t = ImageFont.truetype(FB, 38); f_s = ImageFont.truetype(FR, 18)
    f_n = ImageFont.truetype(FB, 24); f_m = ImageFont.truetype(FR, 16)
    dr.text((28, 16), '扁器 · 三视图', font=f_t, fill=(48, 46, 42))
    dr.text((330, 34), 'Flat forms — front (width) · side (thickness = r·k) · top', font=f_s, fill=(120, 114, 104))
    dr.text((28, 66), '扁器的进深在正视里必然看不见（投影宽度只由 x 半径定），必须单独给侧视与俯视', font=f_s, fill=(110, 104, 96))
    for x, y, n, d in TOPs:
        k = FLAT[n]
        dr.text((x + 6, y - 30), n, font=f_n, fill=(44, 42, 38))
        dr.text((x + 6 + 88, y - 26), '宽 %.1f · 厚 %.1f · k %.2f' % (d['D'], d['D'] * k, k),
                font=f_m, fill=(140, 130, 116))
        dr.text((x + cw // 2 - 26, y + ch + 6), '正 视', font=f_m, fill=(126, 120, 110))
        dr.text((x + cw + cw // 2 - 26, y + ch + 6), '侧 视', font=f_m, fill=(126, 120, 110))
        dr.text((x + cw + cw // 2 - 26, y + ch + 34 + vh + 4), '俯 视', font=f_m, fill=(126, 120, 110))
    out = D / '扁器_三视图.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
