# -*- coding: utf-8 -*-
"""g33 碗盘类渲染器：俯视 + 内壁
与 g28 的根本差别：碗盘口径大于高，正视只能看到一道薄边，必须俯视才成器；
俯视就必须画内腔（内壁 + 碗心 + 口沿环），否则是实心饼。
画法：母线×θ 细分四边形 → 内外表面一起按深度排序 → 画家算法 fillPoly。
凸回转体 + 画家算法 = 遮挡天然正确，不需要 z-buffer。
"""
import json, pathlib
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

T = 0.50        # 壁厚 cm
FLOOR = 0.9     # 碗心厚度（内底高度）

# 外壁剖面（底 → 口），r 为半径
V = {
 '墩式碗': dict(H=9.0, rim=15.0, base=6.4, cp=[
    (0,3.20),(0.6,3.10),(1.2,3.10),(2.0,3.30),(3.5,4.40),(5.0,5.80),
    (6.5,7.00),(7.5,7.40),(8.3,7.50),(9.0,7.50)]),
 '折腰碗': dict(H=7.0, rim=17.0, base=6.8, cp=[
    (0,3.40),(0.5,3.30),(1.0,3.30),(1.8,3.60),(2.8,4.60),(3.4,5.40),
    (3.7,5.50),(4.0,5.20),(4.4,5.80),(5.2,6.80),(6.0,7.70),(6.6,8.30),(7.0,8.50)]),
 '斗笠碗': dict(H=8.0, rim=20.0, base=5.6, cp=[
    (0,2.80),(0.5,2.75),(1.0,2.75),(1.6,3.20),(2.6,5.00),(3.6,7.00),
    (4.6,8.40),(5.6,9.40),(6.6,9.90),(7.4,10.00),(8.0,10.00)]),
 '高足碗': dict(H=13.0, rim=13.6, base=4.6, cp=[
    (0,2.30),(0.6,2.25),(1.2,2.25),(2.0,2.40),(3.0,2.60),(4.0,2.90),
    (5.0,3.10),(5.6,3.30),(6.2,4.20),(7.0,5.60),(7.8,6.40),(8.8,6.90),
    (10.0,7.00),(11.0,7.00),(12.0,6.90),(13.0,6.80)]),
 '折沿盘': dict(H=4.5, rim=22.0, base=11.0, cp=[
    (0,5.50),(0.5,5.40),(1.0,5.40),(1.5,5.80),(2.0,6.40),(2.6,7.20),
    (3.1,8.00),(3.4,8.60),(3.55,9.60),(3.70,10.60),(3.80,11.00)]),
 '菱花口盘': dict(H=4.0, rim=24.0, base=12.0, cp=[
    (0,6.00),(0.5,5.90),(1.0,5.90),(1.5,6.30),(2.1,7.20),(2.7,8.20),
    (3.2,9.20),(3.6,10.20),(3.85,11.00),(4.0,12.00)]),
 '碟': dict(H=2.6, rim=12.0, base=6.0, cp=[
    (0,3.00),(0.3,2.95),(0.7,2.95),(1.1,3.30),(1.5,4.20),(1.9,5.00),
    (2.2,5.60),(2.5,5.90),(2.6,6.00)]),
}
FLUTE = {'菱花口盘': (10, 0.030)}   # 菱花口：盘缘起 10 瓣


def profile(name):
    d = V[name]
    cp = d['cp']
    y = np.array([p[0] for p in cp], float); r = np.array([p[1] for p in cp], float)
    ys = np.linspace(0, d['H'], 121)
    rs = PchipInterpolator(y, r)(ys)
    rs[0] = cp[0][1]; rs[-1] = cp[-1][1]
    return d, ys, rs


def render(name, W=520, H=420, ss=2, yaw=0.22, pitch=0.34, light=(0.42, 0.80, 0.42),
           kk=1.0, src=None):
    d, ys, rs = src if src is not None else profile(name)
    Ht = d['H']; Rm = float(rs.max())
    fl = FLUTE.get(name)

    W2, H2 = W * ss, H * ss
    img = np.full((H2, W2, 3), (247, 245, 240), np.uint8)

    # —— 相机：正交 + pitch 俯视 ——
    pad = 0.10
    ca, sa = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    # 俯视时投影高度 = H·cos(pitch) + 口径·sin(pitch)，按这个定缩放，否则高足碗会被裁
    hproj = Ht * cp + 2 * Rm * sp
    wproj = 2 * Rm
    sc = min(H2 * (1 - 2 * pad) / hproj, W2 * (1 - 2 * pad) / (wproj * 1.06)) * 0.90
    cx = W2 / 2.0; cy = H2 / 2.0 + (hproj * sc) * 0.04

    def proj(x, y, z):
        z = z * kk                       # 扁器：进深压 k（=椭圆截面）
        x1 = x * ca + z * sa
        z1 = -x * sa + z * ca
        Y = y * cp - z1 * sp
        Dp = y * sp + z1 * cp
        return cx + x1 * sc, cy - Y * sc, Dp

    L = np.array(light, float); L /= np.linalg.norm(L)
    BASE = np.array([236, 229, 212], float)

    def shade(n, amb=0.34):
        n = np.asarray(n, float); n /= (np.linalg.norm(n) + 1e-9)
        lam = amb + (1 - amb) * max(float(np.dot(n, L)), 0.0)
        lam = min(1.16, lam)
        c = BASE * lam
        # 一点点冷调，釉面才有瓷感
        return (int(min(255, c[2] * 0.99 + 6)), int(min(255, c[1])), int(min(255, c[0] * 0.985)))

    quads = []   # (depth, pts, color)

    def add_surf(ys_, rs_, flip=False, amb=0.34, nseg=64, nfl=0, smooth=0, fl_use=True):
        n_ = len(ys_)
        drv = np.gradient(rs_, ys_) if n_ > 2 else np.zeros(n_)
        if smooth:
            for _ in range(smooth):
                drv = np.convolve(drv, [0.25, 0.5, 0.25], mode='same')
        for i in range(n_ - 1):
            y0, y1 = ys_[i], ys_[i + 1]
            r0, r1 = rs_[i], rs_[i + 1]
            dr = float(np.clip(0.5 * (drv[i] + drv[i + 1]), -2.2, 2.2))
            for j in range(nseg):
                th0 = 2 * np.pi * j / nseg
                th1 = 2 * np.pi * (j + 1) / nseg
                tm = 0.5 * (th0 + th1)
                f0 = 1 + (nfl * 0 + 0)  # placeholder
                fu = fl if (fl and fl_use) else None
                mod0 = (1 + (fu[1] * np.cos(fu[0] * th0))) if fu else 1.0
                mod1 = (1 + (fu[1] * np.cos(fu[0] * th1))) if fu else 1.0
                modm = (1 + (fu[1] * np.cos(fu[0] * tm))) if fu else 1.0
                P = [proj(r0 * mod0 * np.sin(th0), y0, r0 * mod0 * np.cos(th0)),
                     proj(r1 * mod1 * np.sin(th0), y1, r1 * mod1 * np.cos(th0)),
                     proj(r1 * mod1 * np.sin(th1), y1, r1 * mod1 * np.cos(th1)),
                     proj(r0 * mod0 * np.sin(th1), y0, r0 * mod0 * np.cos(th1))]
                pts = np.array([[p[0], p[1]] for p in P], np.int32)
                if (pts[:, 0].max() - pts[:, 0].min() < 0.4 and
                        pts[:, 1].max() - pts[:, 1].min() < 0.4):
                    continue
                n = np.array([np.sin(tm), -dr, np.cos(tm) / max(kk, 1e-6)])
                if flip:
                    n = -n
                col = shade(n, amb)
                quads.append((float(np.mean([p[2] for p in P])), pts, col))

    # 外壁（含足），朝外
    add_surf(ys, rs, flip=False, amb=0.42, nseg=96, nfl=0, smooth=3)
    # 内壁：沿【法向】内移 T（不是沿径向减 T）
    # 径向减 T 在水平段（碗底、盘沿、碟）必然错：那里壁厚的法向是竖直的，
    # 减半径等于没减，内外表面投影几乎重合 → 画家算法排序抖动出黑斑。
    mask = ys >= FLOOR
    yi0 = ys[mask]
    drv = np.gradient(rs, ys)
    nrm = np.sqrt(1 + drv ** 2)
    ri = np.maximum(rs[mask] - T / nrm[mask], 0.28)
    yi = yi0 + T * drv[mask] / nrm[mask]
    add_surf(yi, ri, flip=True, amb=0.30, nseg=168, smooth=3, fl_use=True)
    # 口沿环面（内顶 → 外顶），朝上
    ytop = Ht
    r_out = rs[-1]; r_in = max(r_out - T, 0.30)
    ring = [(r_in, ytop - 0.02), (r_out, ytop), (r_out, ytop - 0.12), (r_in, ytop - 0.14)]
    yr = [p[1] for p in ring]; rr = [p[0] for p in ring]
    add_surf(np.array(yr), np.array(rr), flip=False, amb=0.78, nseg=168, fl_use=True)
    # 碗心（内底面圆盘），朝上
    for j in range(96):
        th0 = 2 * np.pi * j / 96; th1 = 2 * np.pi * (j + 1) / 96
        P = [proj(0, FLOOR, 0),
             proj(ri[0] * np.sin(th0), FLOOR, ri[0] * np.cos(th0)),
             proj(ri[0] * np.sin(th1), FLOOR, ri[0] * np.cos(th1))]
        pts = np.array([[p[0], p[1]] for p in P], np.int32)
        quads.append((float(np.mean([p[2] for p in P])), pts, shade((0, 1, 0), 0.50)))

    # 画家算法：远 → 近
    quads.sort(key=lambda q: q[0])
    for _, pts, col in quads:
        cv2.fillPoly(img, [pts], col, lineType=cv2.LINE_8)

    img = cv2.medianBlur(img, 3)          # 吃掉瓣谷处的孤立黑点（退化四边形的锯齿）
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    return img, d


def main():
    names = list(V.keys())
    cols = 4
    cw, ch = 560, 470
    rows = (len(names) + cols - 1) // cols
    TW, TH = cols * cw, rows * (ch + 62) + 120
    canvas = np.full((TH, TW, 3), (250, 248, 243), np.uint8)
    labs = []
    for k, n in enumerate(names):
        r, c = divmod(k, cols)
        img, d = render(n, cw, ch)
        x0, y0 = c * cw, 104 + r * (ch + 62)
        canvas[y0:y0 + ch, x0:x0 + cw] = img
        labs.append((x0, y0, n, d))
        if c:
            cv2.line(canvas, (x0, y0 + 20), (x0, y0 + ch - 10), (234, 230, 221), 1)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(pil)
    f_t = ImageFont.truetype(FB, 40); f_s = ImageFont.truetype(FR, 19)
    f_n = ImageFont.truetype(FB, 22); f_m = ImageFont.truetype(FR, 12)
    dr.text((30, 14), '碗盘类 · 俯视立体', font=f_t, fill=(48, 46, 42))
    dr.text((368, 34), 'Bowls & dishes — pitch 19° · inner wall + rim ring + well floor', font=f_s, fill=(120, 114, 104))
    dr.text((30, 64), '口径＞高的器，正视只剩一道薄边；俯视才见器，俯视就必须画内腔（内壁 0.45cm + 口沿环 + 碗心）', font=f_s, fill=(110, 104, 96))
    for x0, y0, n, d in labs:
        dr.text((x0 + 20, y0 + ch + 8), n, font=f_n, fill=(44, 42, 38))
        dr.text((x0 + 20, y0 + ch + 36), 'H %.1f  口径 %.1f  底 %.1f cm' % (d['H'], d['rim'], d['base']),
                font=f_m, fill=(126, 120, 110))
    out = D / '碗盘类_俯视.png'
    pil.save(out)
    print('out', out, pil.size)


if __name__ == '__main__':
    main()
