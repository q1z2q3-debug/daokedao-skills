"""g16 七子葫芦瓶 · 矢量组件按器装配（下四上三）
与 v5 的根本差别：不再用"等弧长画布 + 回线性重采样"两套坐标打架，
而直接在**页面 UV 画布**（周向角度均匀、纵向按器轴高）上作画，
每个元素按当地 (ax, ay) 做各向异性补偿：
    ax = PX / k(y)                  横向：1cm 弧长 → 像素（k = r/R_REF）
    ay = PX / sqrt(1 + r'(y)^2)     纵向：1cm 母线 → 像素
于是画布上按 "R*ax, R*ay" 画的椭圆，上器后就是半径 R 的正圆。
叶形与开光轮廓取自 vec/ 下的矢量化组件库（用户原图 → potrace → 归一化轮廓）。
"""
import sys, math, json, os
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import numpy as np, cv2
import g6_gourd as G

H, W_CM, R_REF = G.H, G.W_CM, G.R_REF
r_at = G.r_at
TW = 4096
PX = TW / W_CM
TH = int(round(H * PX))
GROUND = (44, 38, 56); LINE = (92, 135, 203); PLAIN = (33, 67, 155)
LWK = float(os.environ.get('LWK', '1.0'))     # 线宽倍率
LNK = float(os.environ.get('LNK', '1.0'))     # 叶密度倍率
SVK = int(os.environ.get('SVK', '2'))         # 每缝藤条数
FILL = int(os.environ.get('FILL', '1'))        # 叶是否成面（1=填，0=只描线）
LSK = float(os.environ.get('LSK', '1.0'))     # 叶尺寸倍率
FILLC = (54, 80, 120)                         # 叶面：LINE 的七成，仍透出底
dr = lambda y: (r_at(y + 0.04) - r_at(y - 0.04)) / 0.08
ax = lambda y: PX / (r_at(y) / R_REF)
ay = lambda y: PX * math.sqrt(1.0 + dr(y) ** 2)
X = lambda xa, y: xa / (2 * math.pi * r_at(y)) * TW      # 周向弧长 cm → px
YP = lambda y: y * PX                                    # 器高 cm → px（row 0 = 底）
TWO = 2 * math.pi

Y_FOOT, Y_W0, Y_W1, Y_S0, Y_S1, Y_N = 2.40, 34.40, 37.60, 38.20, 51.20, 57.60
LOW = dict(n=4, y=18.4, R=6.2)
HIGH = dict(n=3, y=44.4, R=5.2)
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


CLU = []
GU = gourd_unit()


def draw_gourd(img, cx, ycm, R, thick=0.30, scale=1.0, color=LINE):
    """逐点各向异性：每个点按它自己所在的器高补偿，肩部不再被扯长"""
    pts = []
    for ux, uy in GU:
        yy = min(max(ycm + (-uy) * R * scale, 0.15), H - 0.15)
        pts.append((cx + ux * R * scale * ax(yy), YP(yy)))
    P = np.round(np.array(pts)).astype(np.int32)
    cv2.polylines(img, [P], True, color, max(1, int(round(thick * LWK * PX))), cv2.LINE_AA)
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


def load_clusters():
    """真形裂叶簇（leaf_lib2.py 产出）。缺则回退参数化叶。"""
    try:
        d = json.load(open('vec/叶簇真形.lib.json'))
        return [{'c': np.array(r['c'], float),
                 'h': [np.array(x, float) for x in r.get('holes', [])],
                 'w': r['area']} for r in d['clusters'] if r['id'] in (181, 72)]
    except Exception:
        return []


def load_lib():
    try:
        d = json.load(open('vec/青花葫芦娃.lib.json'))
        return [np.array(r['c'], float) for r in d['leaves']][:16]
    except Exception:
        return []


def leaf_pts(cx, cy, sx, sy, ang):
    """掌状裂叶（干净形）：五裂 + 中脉 + 两侧脉。单位高 2，向下展开"""
    base = np.array([[0.00, -0.10], [0.14, -0.02], [0.30, 0.02], [0.40, 0.18],
                     [0.56, 0.22], [0.50, 0.40], [0.36, 0.40], [0.30, 0.58],
                     [0.18, 0.52], [0.09, 0.72], [0.00, 0.86],
                     [-0.09, 0.72], [-0.18, 0.52], [-0.30, 0.58], [-0.36, 0.40],
                     [-0.50, 0.40], [-0.56, 0.22], [-0.40, 0.18], [-0.30, 0.02],
                     [-0.14, -0.02]])
    P = catmull([(x * sx * 1.62, y * sy) for x, y in base], 14)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    Q = np.c_[P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca] + np.array([cx, cy])
    # 叶脉：中脉 + 两斜脉
    v = []
    for tip, ln in (((0, 0.86), 1.0), ((-0.34, 0.30), 0.95), ((0.34, 0.30), 0.95)):
        e = np.array([tip[0] * sx * ln, tip[1] * sy * ln])
        s0 = np.array([0.0, -0.04 * sy])
        e = np.array([e[0] * ca - e[1] * sa, e[0] * sa + e[1] * ca]) + np.array([cx, cy])
        s0 = np.array([s0[0] * ca - s0[1] * sa, s0[0] * sa + s0[1] * ca]) + np.array([cx, cy])
        v.append((s0, e))
    return Q, v


def cluster_at(img, tm, cx, cy, y, s_cm, ang, thick=0.18, wrap=True):
    """真形裂叶簇上器。模板：(质心归零, 长边=1, y 与图像同向)。
    上器用 y 取正——簇各向同性，朝向全由 ang 决定；这里的不变量是
    「画布 y 增大 = 器身向上」，与模板 y 增大方向一致，故不翻。
    (人物 / 开光另走 flip，见 paste_kid 的 [::-1]。)"""
    s = s_cm
    sx, sy = s * ax(y), s * ay(y)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    for dx in ((-TW, 0, TW) if wrap else (0,)):
        def mp(P):
            q = np.c_[P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca]
            return np.round(np.c_[q[:, 0] * sx + cx + dx, q[:, 1] * sy + cy]).astype(np.int32)
        q = mp(tm['c'])
        if FILL:
            cv2.fillPoly(img, [q], FILLC, cv2.LINE_AA)
        for hp in tm['h']:
            cv2.fillPoly(img, [mp(hp)], GROUND, cv2.LINE_AA)
        cv2.polylines(img, [q], True, LINE, max(1, int(round(thick * LWK * PX))), cv2.LINE_AA)
        for hp in tm['h']:
            cv2.polylines(img, [mp(hp)], True, LINE, max(1, int(round(thick * 0.7 * LWK * PX))), cv2.LINE_AA)


def leaf_at(img, lib, cx, cy, y, s_cm, ang, thick=0.22, wrap=True):
    if CLU:
        cluster_at(img, CLU[int(abs(cx*7919+cy*104729))%len(CLU)], cx, cy, y, s_cm, ang, thick, wrap)
        return
    sx, sy = s_cm * ax(y) * 0.78, s_cm * ay(y)
    Q, veins = leaf_pts(cx, cy, sx, sy, ang)
    for dx in ((-TW, 0, TW) if wrap else (0,)):
        q = np.round(Q + [dx, 0]).astype(np.int32)
        if FILL:
            cv2.fillPoly(img, [q], FILLC, cv2.LINE_AA)
        cv2.polylines(img, [q], True, LINE, max(1, int(round(thick * LWK * PX))), cv2.LINE_AA)
        if FILL:
            for s0, e in veins:
                cv2.line(img, (int(s0[0] + dx), int(s0[1])), (int(e[0] + dx), int(e[1])),
                         LINE, max(1, int(0.10 * LWK * PX)), cv2.LINE_AA)


def main():
    global CLU
    CLU = load_clusters()
    print('簇库 %d' % len(CLU))
    rng = np.random.RandomState(7)
    img = np.full((TH, TW, 3), GROUND, np.uint8)
    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_N)):] = PLAIN

    # 弦纹 / 带界
    for y, w in ((1.20, 0.26), (Y_FOOT, 0.50), (Y_W0, 0.28), (Y_W1, 0.28),
                 (Y_S0 - 0.6, 0.22), (Y_S1 + 0.6, 0.22), (Y_N, 0.40), (58.60, 0.40)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * LWK * PX)), cv2.LINE_AA)

    # 腰联珠：周向等分
    for i in range(28):
        cx = (i + 0.5) / 28 * TW
        cy = int(YP((Y_W0 + Y_W1) / 2))
        r = int(0.40 * ax((Y_W0 + Y_W1) / 2) * 0.5)
        cv2.circle(img, (int(cx), cy), max(2, r), LINE, max(1, int(0.14 * LWK * PX)), cv2.LINE_AA)

    # 颈波折
    n = 18; ya, yz = YP(54.6), YP(55.4)
    pts = [(i / (n * 2) * TW, ya if i % 2 == 0 else yz) for i in range(n * 2 + 1)]
    cv2.polylines(img, [np.round(pts).astype(np.int32)], False, LINE, max(1, int(0.28 * LWK * PX)), cv2.LINE_AA)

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

    placed = []

    def _curv(A, B, C):
        """三点圆曲率 1/cm（像素坐标输入）。共线返回 0。"""
        A = np.asarray(A, float); B = np.asarray(B, float); C = np.asarray(C, float)
        a = np.linalg.norm(B - C) / PX; b = np.linalg.norm(A - C) / PX; c = np.linalg.norm(A - B) / PX
        if a * b * c <= 1e-12:
            return 0.0
        s = 0.5 * (a + b + c)
        ar = max(s * (s - a) * (s - b) * (s - c), 0.0) ** 0.5
        return 4.0 * ar / (a * b * c)

    def _room(cx, cy, rr):
        for px, py, pr in placed:
            if math.hypot(cx - px, cy - py) < 0.80 * (rr + pr):
                return False
        return True

    def _cluster(cx, cy, yy, s_cm, ang):
        rr = 0.5 * s_cm * PX
        if blocked(cx, yy):
            return False
        for dx, dy in ((rr, 0), (-rr, 0), (0, rr), (0, -rr),
                       (rr * .72, rr * .72), (-rr * .72, rr * .72),
                       (rr * .72, -rr * .72), (-rr * .72, -rr * .72)):
            if blocked(cx + dx, yy + dy / PX):
                return False
        if not _room(cx, cy, rr):
            return False
        leaf_at(img, lib, cx, cy, yy, s_cm, ang)
        placed.append((cx, cy, rr))
        return True

    def hang(P, step=None, pair=False, sc=1.0, phase=0.0):
        """缠枝叶簇：周向疏密调制 + 节点间隙填空 + 全局重叠门限。
        密带叶大、疏带叶小；塞不下（与已放置簇过近）就留白——疏密由此生成，而非均匀撒点。"""
        if step is None:
            step = max(16, int(5.2 * PX / max(LNK, 0.5)))
        m = len(P)
        if m < 4:
            return

        def dens(x):
            return 0.5 + 0.5 * math.sin(2 * math.pi * x * 3.0 / TW + phase)

        i = 0
        cnt = 0
        while i < m - 3:
            p = P[i]; q = P[min(m - 1, i + 3)]
            yy = p[1] / PX
            dm = dens(p[0])
            st = max(10, int(step * (1.42 - 0.78 * dm)))
            if Y_FOOT + 0.4 < yy < Y_N - 0.4 and not blocked(p[0], yy):
                ang = math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
                sgn = 1 if cnt % 2 == 0 else -1
                cil = (1.12 + 0.55 * rng.rand()) * PX
                big = (2.30 + 1.15 * rng.rand()) * (0.78 + 0.52 * dm) * sc * LSK * (1.88 if CLU else 1.0)
                tiers = ((1.00, +1, 1.00), (0.62, -1, 0.60)) if CLU else \
                        ((1.00, +1, 1.00), (0.62, -1, 0.55), (1.50, +1, 0.46))
                for ds, sg, sz in tiers:
                    a2 = ang + sg * sgn * 55 + rng.uniform(-36, 36)
                    base = np.array([p[0], p[1]]) + cil * ds * np.array(
                        [math.cos(math.radians(ang + sg * sgn * 90)),
                         -math.sin(math.radians(ang + sg * sgn * 90))])
                    _cluster(base[0], base[1], yy, big * sz, a2)
                # 节点间隙填空：贴藤小簇，朝向与主簇错开
                j = min(m - 1, i + max(8, st // 2))
                pm = P[j]; ym = pm[1] / PX
                qq = P[min(m - 1, j + 3)]
                if Y_FOOT + 0.5 < ym < Y_N - 0.5 and not blocked(pm[0], ym) and rng.rand() < 0.72:
                    an = math.degrees(math.atan2(-(qq[1] - pm[1]), qq[0] - pm[0]))
                    ss = big * (0.46 + 0.24 * rng.rand())
                    # 偏移取簇半径的 0.55 倍（叶柄端贴藤），并受局部曲率半径限制：
                    # 曲率大处藤拐得急，常数偏移会让簇飞离藤线（v10 遗留缺陷）
                    kappa = _curv(P[max(0, j - 10)], pm, P[min(m - 1, j + 10)])
                    rho = 1e9 if kappa < 1e-9 else 1.0 / kappa
                    d_cm = min(0.55 * ss, max(0.16, 0.30 * rho))
                    off = (d_cm * PX) * np.array([math.cos(math.radians(an - sgn * 90)),
                                                  -math.sin(math.radians(an - sgn * 90))])
                    nb = pm + off
                    # 现实校验：偏移后到这条藤的最近距离不应远大于偏移量，否则视为脱藤，弃
                    dist = float(np.min(np.linalg.norm(P - nb, axis=1))) / PX
                    if dist < 1.8 * d_cm + 0.35:
                        _cluster(nb[0], nb[1], ym, ss, an + sgn * 100 + rng.uniform(-26, 26))
                if cnt % 2 == 0:
                    th0 = math.radians(ang + sgn * 90)
                    cc = []
                    for u in np.linspace(0, 2.0, 20):
                        rr = (0.08 + 0.12 * u) * PX
                        cc.append((p[0] + rr * math.cos(th0 + u * 2.6),
                                   p[1] + rr * math.sin(th0 + u * 2.6)))
                    cv2.polylines(img, [np.round(np.array(cc)).astype(np.int32)], False, LINE,
                                  max(1, int(0.16 * LWK * PX)), cv2.LINE_AA)
                cnt += 1
            i += st

    def seam_vine(x0, y0, y1, amp=1.35, per=7.0, thick=0.22, sc=1.0):
        """竖直缝里的 S 藤：绕开两侧开光上下穿行"""
        pts = []
        for y in np.linspace(y0, y1, 150):
            x = x0 + amp * ax(y) * math.sin(2 * math.pi * (y - y0) / per)
            pts.append((x, YP(y)))
        for dx in (-TW, 0, TW):
            cv2.polylines(img, [np.round(np.array(pts) + [dx, 0]).astype(np.int32)], False, LINE,
                          max(1, int(thick * PX)), cv2.LINE_AA)
        hang(pts, sc=sc, phase=1.9)

    def route(y0, amp=1.2, per=34.0, thick=0.24, sc=1.0, clear=1.0):
        """横向绕器的主藤：遇开光上下绕行，绕完平滑回位"""
        xs = np.arange(0, TW + 24, 4)
        ys = []
        for x in xs:
            xm = x % TW
            y = y0 + amp * math.sin(2 * math.pi * xm / (per * PX))
            if blocked(xm, y):
                hit = None
                for d in np.arange(0.6 * clear, 12.0, 0.35):
                    if not blocked(xm, y + d) and not blocked(xm, y + d + 0.8):
                        hit = y + d; break
                    if not blocked(xm, y - d) and not blocked(xm, y - d - 0.8):
                        hit = y - d; break
                if hit is None:
                    ys.append(np.nan); continue
                y = hit
            ys.append(y)
        ys = np.array(ys, float)
        idx = np.arange(len(ys)); good = ~np.isnan(ys)
        if good.sum() < 10:
            print('route y0=%.1f 无可行路径' % y0); return None
        ys = np.interp(idx, idx[good], ys[good])
        k = np.ones(41) / 41
        ext = np.r_[ys[-40:], ys, ys[:40]]
        ys2 = np.convolve(ext, k, 'same')[40:-40]
        P = np.c_[xs, ys2 * PX]
        cv2.polylines(img, [np.round(P).astype(np.int32)], False, LINE,
                      max(1, int(thick * LWK * PX)), cv2.LINE_AA)
        hang(P, sc=sc, phase=(y0 * 0.62) - 6.283 * int(y0 * 0.62 / 6.283))
        print('route y0=%.1f  y范围 %.1f–%.1f' % (y0, ys.min(), ys.max()))
        return P

    def band_vine(yc, amp, per, x0=0.0, thick=0.20, sc=0.9):
        """窄带里的横藤：随器形轻微起伏"""
        pts = []
        for i in range(240):
            xx = i / 240 * TW
            y = yc + amp * math.sin(2 * math.pi * (i / 240) * (TW / (per * PX)) + x0)
            pts.append((xx, YP(y)))
        cv2.polylines(img, [np.round(np.array(pts)).astype(np.int32)], False, LINE,
                      max(1, int(thick * PX)), cv2.LINE_AA)
        hang(pts, sc=sc, phase=3.10)

    # 下肚：主藤横向绕器两条（遇开光绕行）+ 缝藤辅助
    n_ = LOW['n']
    route(11.4, amp=1.15, per=30.0, thick=0.25, sc=1.0)
    route(18.4, amp=1.35, per=19.0, thick=0.24, sc=0.95, clear=0.95)
    route(25.6, amp=1.15, per=30.0, thick=0.25, sc=1.0)
    for i in range(n_):
        xm = ((i + 0.5 + 0.5 / n_) / n_) % 1.0 * TW     # 相邻开光之间的角度中点
        seam_vine(xm, 3.4, 34.2, 1.30, 7.4, 0.20, 0.80)
        if SVK >= 3:
            seam_vine((xm + TW / (3 * n_)) % TW, 4.2, 33.6, 1.05, 11.0, 0.13, 0.55)
    band_vine(5.0, 0.7, 26.0, 0.0, 0.16, 0.7)
    band_vine(32.6, 0.7, 22.0, 0.9, 0.16, 0.7)
    # 上肚：一条主藤 + 缝藤
    n2 = HIGH['n']
    route(44.6, amp=0.85, per=22.0, thick=0.20, sc=0.80)
    for i in range(n2):
        xm = ((i + 0.5 + 0.5 / n2) / n2) % 1.0 * TW
        seam_vine(xm, 38.8, 50.6, 0.95, 6.4, 0.16, 0.62)

    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_N)):] = PLAIN
    for y, w in ((Y_FOOT, 0.50), (Y_N, 0.40)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * LWK * PX)), cv2.LINE_AA)

    # 开光置顶层：纹饰画完后把开光区域整体重置，再重画轮廓与娃
    img[occl > 0] = GROUND
    for cx, cy, R, yy, name in jobs:
        draw_gourd(img, cx, yy, R, 0.30 * LWK, 1.000)
        draw_gourd(img, cx, yy, R, 0.16 * LWK, 1.075)
        for dx in (0, -TW, TW):
            p0 = np.c_[GU[:, 0] * R * ax(yy) + cx + dx, -GU[:, 1] * R * ay(yy) + cy]
            pass
    for cx, cy, R, yy, name in jobs:
        mk = kid_mask(name)
        if mk is None:
            continue
        for dx in (0, -TW, TW):
            paste_kid(img, mk, cx + dx, cy + R * ay(yy) * 0.05, R * ax(yy) * 0.94, R * ay(yy))

    cv2.imwrite('纹饰_组件_展开带.png', img)
    pot = np.full((4096, 4096, 3), GROUND, np.uint8)
    pot[:TH] = img
    cv2.imwrite('纹饰_组件_贴图POT.png', pot)
    print('组件装配 %s  PX %.2f  TH %d' % (img.shape, PX, TH))


if __name__ == '__main__':
    main()
