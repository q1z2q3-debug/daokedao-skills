"""g16 七子葫芦瓶 · 矢量组件按器装配（下四上三）
与 v5 的根本差别：不再用"等弧长画布 + 回线性重采样"两套坐标打架，
而直接在**页面 UV 画布**（周向角度均匀、纵向按器轴高）上作画，
每个元素按当地 (ax, ay) 做各向异性补偿：
    ax = PX / k(y)                  横向：1cm 弧长 → 像素（k = r/R_REF）
    ay = PX / sqrt(1 + r'(y)^2)     纵向：1cm 母线 → 像素
于是画布上按 "R*ax, R*ay" 画的椭圆，上器后就是半径 R 的正圆。
叶形与开光轮廓取自 vec/ 下的矢量化组件库（用户原图 → potrace → 归一化轮廓）。
"""
import sys, math, json
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import numpy as np, cv2
import g6_gourd as G

H, W_CM, R_REF = G.H, G.W_CM, G.R_REF
r_at = G.r_at
TW = 4096
PX = TW / W_CM
TH = int(round(H * PX))
GROUND = (44, 38, 56); LINE = (92, 135, 203); PLAIN = (33, 67, 155)
dr = lambda y: (r_at(y + 0.04) - r_at(y - 0.04)) / 0.08
ax = lambda y: PX / (r_at(y) / R_REF)
ay = lambda y: PX * math.sqrt(1.0 + dr(y) ** 2)
X = lambda xa, y: xa / (2 * math.pi * r_at(y)) * TW      # 周向弧长 cm → px
YP = lambda y: y * PX                                    # 器高 cm → px（row 0 = 底）
TWO = 2 * math.pi

Y_FOOT, Y_W0, Y_W1, Y_S0, Y_S1, Y_N = 2.40, 34.40, 37.60, 38.20, 51.20, 57.60
LOW = dict(n=4, y=18.2, R=7.7)
HIGH = dict(n=3, y=44.3, R=6.3)
KIDS_LOW = ['大娃托石', '二娃远望', '三娃叉腰', '四娃捧火']
KIDS_HIGH = ['五娃捧水', '六娃隐行', '七娃抱芦']


def catmull(pts, n=16, closed=True):
    P = np.asarray(pts, float); m = len(P); out = []
    idx = range(m) if closed else range(m - 1)
    for i in idx:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i % m], P[(i + 1) % m], P[(i + 2) % m]
        for s in np.linspace(0, 1, n, endpoint=False):
            s2, s3 = s * s, s * s * s
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * s3))
    out.append(out[0])
    return np.array(out)


def gourd_unit():
    h = [(0, 1.00), (0.11, 0.975), (0.22, 0.90), (0.31, 0.78), (0.355, 0.62),
         (0.35, 0.47), (0.315, 0.33), (0.335, 0.20), (0.40, 0.11),
         (0.40, 0.03), (0.58, -0.10), (0.70, -0.27), (0.755, -0.46),
         (0.715, -0.64), (0.60, -0.80), (0.40, -0.93), (0.0, -0.99)]
    u = h + [(-x, y) for x, y in reversed(h[1:-1])]
    return catmull(u, 16)


GU = gourd_unit()


def draw_gourd(img, cx, ycm, R, thick=0.30, scale=1.0, color=LINE):
    """逐点各向异性：每个点按它自己所在的器高补偿，肩部不再被扯长"""
    pts = []
    for ux, uy in GU:
        yy = min(max(ycm + (-uy) * R * scale, 0.15), H - 0.15)
        pts.append((cx + ux * R * scale * ax(yy), YP(yy)))
    P = np.round(np.array(pts)).astype(np.int32)
    cv2.polylines(img, [P], True, color, max(1, int(round(thick * PX))), cv2.LINE_AA)
    return P


def kid_mask(name):
    im = cv2.imread('motifs/%s.png' % name, cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    if im.shape[2] == 4:
        m = (im[:, :, 3] > 60) & (cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2GRAY) < 130)
    else:
        m = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 130
    ys_, xs_ = np.where(m)
    if not len(ys_):
        return None
    return m[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1].astype(np.uint8)


def paste_kid(img, mk, cx, cy, rw, rh):
    h, w = mk.shape
    s = min(rw * 1.88 / w, rh * 1.96 / h)
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    m = cv2.resize(mk, (nw, nh), interpolation=cv2.INTER_AREA)[::-1]
    x0, y0 = int(round(cx - nw / 2)), int(round(cy - nh / 2))
    Hh, Ww = img.shape[:2]
    xa, xb = max(0, x0), min(Ww, x0 + nw); ya, yb = max(0, y0), min(Hh, y0 + nh)
    if xb <= xa or yb <= ya:
        return
    sub = m[ya - y0:yb - y0, xa - x0:xb - x0] > 0
    img[ya:yb, xa:xb][sub] = LINE


def load_lib():
    try:
        d = json.load(open('vec/青花葫芦娃.lib.json'))
        return [np.array(r['c'], float) for r in d['leaves']][:16]
    except Exception:
        return []


def leaf_at(img, lib, cx, cy, y, s_cm, ang, thick=0.24, wrap=True):
    """贴一片从原图矢量化得到的叶（标准形：最长边归一到 1）"""
    if not lib:
        return
    c = lib[np.random.randint(len(lib))]
    sx, sy = s_cm * ax(y), s_cm * ay(y)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    p = np.c_[c[:, 0] * sx, c[:, 1] * sy]
    p = np.c_[p[:, 0] * ca - p[:, 1] * sa, p[:, 0] * sa + p[:, 1] * ca] + np.array([cx, cy])
    for dx in ((-TW, 0, TW) if wrap else (0,)):
        cv2.polylines(img, [np.round(p + [dx, 0]).astype(np.int32)], True, LINE,
                      max(1, int(round(thick * PX))), cv2.LINE_AA)


def main():
    rng = np.random.RandomState(7)
    img = np.full((TH, TW, 3), GROUND, np.uint8)
    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_N)):] = PLAIN

    # 弦纹 / 带界
    for y, w in ((1.20, 0.26), (Y_FOOT, 0.50), (Y_W0, 0.28), (Y_W1, 0.28),
                 (Y_S0 - 0.6, 0.22), (Y_S1 + 0.6, 0.22), (Y_N, 0.40), (58.60, 0.40)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * PX)), cv2.LINE_AA)

    # 腰联珠：周向等分
    for i in range(28):
        cx = (i + 0.5) / 28 * TW
        cy = int(YP((Y_W0 + Y_W1) / 2))
        r = int(0.40 * ax((Y_W0 + Y_W1) / 2) * 0.5)
        cv2.circle(img, (int(cx), cy), max(2, r), LINE, max(1, int(0.14 * PX)), cv2.LINE_AA)

    # 颈波折
    n = 18; ya, yz = YP(54.6), YP(55.4)
    pts = [(i / (n * 2) * TW, ya if i % 2 == 0 else yz) for i in range(n * 2 + 1)]
    cv2.polylines(img, [np.round(pts).astype(np.int32)], False, LINE, max(1, int(0.28 * PX)), cv2.LINE_AA)

    # ---- 开光 ----
    occl = np.zeros((TH, TW), np.uint8)
    jobs = []
    for cfg, kids in ((LOW, KIDS_LOW), (HIGH, KIDS_HIGH)):
        n_ = cfg['n']
        for i in range(n_):
            ph = (0.5 if n_ == 4 else 0.0)
            cx = ((i + 0.5 + ph) / n_) % 1.0 * TW
            yy = cfg['y'] + ((0.9 if i % 2 else -0.9) if n_ == 4 else 0.0)
            jobs.append((cx, YP(yy), cfg['R'], yy, kids[i]))
    for cx, cy, R, yy, _ in jobs:
        p = draw_gourd(img, cx, yy, R, 0.30, 1.000)
        draw_gourd(img, cx, yy, R, 0.16, 1.075)
        cv2.fillPoly(occl, [np.round(p).astype(np.int32)], 1)
        # 环向复制到左右边界外，保证接缝连续
        for dx in (-TW, TW):
            pts = np.round(np.array(p) + [dx, 0]).astype(np.int32)
            cv2.polylines(img, [pts], True, LINE, max(1, int(0.30 * PX)), cv2.LINE_AA)
            cv2.fillPoly(occl, [pts], 1)

    # ---- 七娃 ----
    for cx, cy, R, yy, name in jobs:
        mk = kid_mask(name)
        if mk is None:
            continue
        for dx in (0, -TW, TW):
            paste_kid(img, mk, cx + dx, cy + R * ay(yy) * 0.05, R * ax(yy) * 0.94, R * ay(yy))

    # ---- 缠枝：藤走开光之间的通道蛇行，叶成对挂藤 ----
    lib = load_lib()

    def blocked(x, y):
        xi = int(np.clip(x, 0, TW - 1)); yi = int(np.clip(YP(y), 0, TH - 1))
        return occl[yi, xi] > 0

    def hang(P, step=8, pair=True, sc=1.0):
        """沿一条藤挂叶：法向左右成对，兼出卷须"""
        m = len(P)
        for i in range(0, m, step):
            p = P[i]; q = P[min(m - 1, i + 2)]
            yy = p[1] / PX
            if not (Y_FOOT + 0.4 < yy < Y_N - 0.4) or blocked(p[0], yy):
                continue
            ang = math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
            for sgn, k in ((1, 1.0), (-1, 0.70)) if pair else ((1, 1.0),):
                leaf_at(img, lib, p[0], p[1], yy, (0.86 * k + 0.24 * rng.rand()) * sc,
                        ang + sgn * 62 + rng.uniform(-10, 10))
            if i % (step * 3) == 0:
                th0 = math.radians(ang + 90)
                cc = []
                for u in np.linspace(0, 2.0, 22):
                    rr = (0.09 + 0.13 * u) * PX
                    cc.append((p[0] + rr * math.cos(th0 + u * 2.6),
                               p[1] + rr * math.sin(th0 + u * 2.6)))
                cv2.polylines(img, [np.round(np.array(cc)).astype(np.int32)], False, LINE,
                              max(1, int(0.17 * PX)), cv2.LINE_AA)

    def seam_vine(x0, y0, y1, amp=1.35, per=7.0, thick=0.22, sc=1.0):
        """竖直缝里的 S 藤：绕开两侧开光上下穿行"""
        pts = []
        for y in np.linspace(y0, y1, 150):
            x = x0 + amp * ax(y) * math.sin(2 * math.pi * (y - y0) / per)
            pts.append((x, YP(y)))
        for dx in (-TW, 0, TW):
            cv2.polylines(img, [np.round(np.array(pts) + [dx, 0]).astype(np.int32)], False, LINE,
                          max(1, int(thick * PX)), cv2.LINE_AA)
        hang(pts, 10, True, sc)

    def band_vine(yc, amp, per, x0=0.0, thick=0.20, sc=0.9):
        """窄带里的横藤：随器形轻微起伏"""
        pts = []
        for i in range(240):
            xx = i / 240 * TW
            y = yc + amp * math.sin(2 * math.pi * (i / 240) * (TW / (per * PX)) + x0)
            pts.append((xx, YP(y)))
        cv2.polylines(img, [np.round(np.array(pts)).astype(np.int32)], False, LINE,
                      max(1, int(thick * PX)), cv2.LINE_AA)
        hang(pts, 16, True, sc)

    # 下肚：4 条缝藤（低温交替相位）+ 上下窄带横藤
    n_ = LOW['n']
    for i in range(n_):
        xm = ((i + 0.5 + 0.5 / n_) / n_) % 1.0 * TW     # 相邻开光之间的角度中点
        seam_vine(xm, 3.4, 34.2, 1.30, 7.4, 0.22, 1.0)
        seam_vine((xm + TW / (2 * n_)) % TW, 5.0, 33.0, 0.85, 9.0, 0.15, 0.72)
    band_vine(5.4, 0.9, 26.0, 0.0, 0.18, 0.8)
    band_vine(32.2, 0.8, 22.0, 0.9, 0.18, 0.8)
    # 上肚：3 条缝藤
    n2 = HIGH['n']
    for i in range(n2):
        xm = ((i + 0.5 + 0.5 / n2) / n2) % 1.0 * TW
        seam_vine(xm, 38.8, 50.6, 1.05, 6.4, 0.20, 0.92)

    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_N)):] = PLAIN
    for y, w in ((Y_FOOT, 0.50), (Y_N, 0.40)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * PX)), cv2.LINE_AA)

    cv2.imwrite('纹饰_组件_展开带.png', img)
    pot = np.full((4096, 4096, 3), GROUND, np.uint8)
    pot[:TH] = img
    cv2.imwrite('纹饰_组件_贴图POT.png', pot)
    print('组件装配 %s  PX %.2f  TH %d' % (img.shape, PX, TH))


if __name__ == '__main__':
    main()
