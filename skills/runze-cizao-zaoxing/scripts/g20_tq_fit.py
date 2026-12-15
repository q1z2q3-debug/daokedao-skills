"""g20 天球瓶 · 单球七开光（七子）按器装配
与 g16（葫芦·下四上三）的差别：
  · 单球、无腰 → 开光不是两带，而是赤道一圈 7 等分
  · 开光轮廓用竖椭圆团花（青花天球常见），不用葫芦形
  · 缠枝只有三条横藤（下腹两条、上肩一条）+ 7 条缝藤，靠球面张力撑满
坐标口径与 g16 完全一致：页面 UV 画布，逐点 ax/ay 各向异性补偿。
"""
import sys, math, json, os
sys.path.insert(0, '/home/user/Doubao/chats/38459349869194242/scripts')
import numpy as np, cv2

G = json.load(open(os.environ.get('PROF', '天球_剖面.json')))
H, D, RIM, BASE = G['H'], G['D'], G['rim'], G['base']
PTS = G['pts']
HCM = H
RM = max(r for y, r in PTS)

def r_at(y):
    y = min(max(y, 0.0), H)
    for i in range(1, len(PTS)):
        if PTS[i][0] >= y:
            a, b = PTS[i - 1], PTS[i]
            t = (y - a[0]) / max(b[0] - a[0], 1e-6)
            return a[1] + (b[1] - a[1]) * t
    return PTS[-1][1]

W_CM = 2 * math.pi * RM
TW = 4096
PX = TW / W_CM
TH = int(round(H * PX))
if os.environ.get('PAL') == 'blue':
    # 青花：奶白地 · 靛蓝花（BGR）
    GROUND = (232, 226, 212); LINE = (128, 66, 26); PLAIN = (206, 190, 168)
    FILLC = (196, 152, 96)
else:
    GROUND = (44, 38, 56); LINE = (92, 135, 203); PLAIN = (33, 67, 155)
    FILLC = (74, 104, 146)
LWK = float(os.environ.get('LWK', '1.15'))
LNK = float(os.environ.get('LNK', '1.7'))
SVK = int(os.environ.get('SVK', '3'))
FILL = int(os.environ.get('FILL', '1'))
LSK = float(os.environ.get('LSK', '0.85'))

dr = lambda y: (r_at(y + 0.04) - r_at(y - 0.04)) / 0.08
ax = lambda y: PX / (max(r_at(y), 0.4) / RM)
ay = lambda y: PX * math.sqrt(1.0 + dr(y) ** 2)
YP = lambda y: y * PX
TWO = 2 * math.pi

# ---- 纹饰自适配配置（ADAPT=xxx.json，由 motif_adapt.py 求解）----
AD = None
if os.environ.get('ADAPT'):
    AD = json.load(open(os.environ['ADAPT']))
_B = (AD or {}).get('bands', {})
_A = (AD or {}).get('params', {})

# 带界（cm）：有配置按配置，无配置走天球手调值
Y_FOOT = _B.get('foot', 3.00)
Y_SH0 = _B.get('sh0', 33.0)
Y_SH1 = _B.get('sh1', 41.5)
Y_NECK = _B.get('neck', 42.2)
Y_RIM = _B.get('rim', 48.2)
OVAL = dict(n=int(_A.get('n', 7)), y=_A.get('ymax', 22.0),
            rx=_A.get('rx', 5.35), ry=_A.get('ry', 8.10))
STAGGER = _A.get('stagger', 0.75)
if AD:
    LNK = float(_A.get('LNK', LNK))
    LSK = float(_A.get('LSK', LSK))
    print('适配 %s  编码 %s  n=%d 开光 %.2f×%.2f LNK=%.2f LSK=%.2f' %
          (os.environ['ADAPT'], AD.get('code_str', '—'), OVAL['n'],
           OVAL['rx'] * 2, OVAL['ry'] * 2, LNK, LSK))
KIDS = ['大娃托石', '二娃远望', '三娃叉腰', '四娃捧火', '五娃捧水', '六娃隐行', '七娃抱芦']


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
    ys, xs = np.nonzero(mk)
    if len(ys) == 0:
        return
    mk = mk[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = mk.shape
    s = min(rw * 2.10 / w, rh * 2.30 / h)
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
    try:
        d = json.load(open('vec/叶簇真形.lib.json'))
        return [{'c': np.array(r['c'], float),
                 'h': [np.array(x, float) for x in r.get('holes', [])],
                 'w': r['area']} for r in d['clusters'] if r['id'] in (181, 72)]
    except Exception:
        return []


CLU = []


def cluster_at(img, tm, cx, cy, y, s_cm, ang, thick=0.18, wrap=True):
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


def leaf_at(img, cx, cy, y, s_cm, ang, thick=0.27, wrap=True):
    if CLU:
        cluster_at(img, CLU[int(abs(cx * 7919 + cy * 104729)) % len(CLU)], cx, cy, y, s_cm, ang, thick, wrap)


def draw_oval(img, cx, ycm, rx, ry, thick=0.30, scale=1.0, color=LINE):
    """竖椭圆团花：逐点按该点器高补偿，球面不扯形"""
    pts = []
    for t in np.linspace(0, TWO, 150, endpoint=False):
        yy = min(max(ycm + ry * scale * math.sin(t), 0.2), H - 0.2)
        pts.append((cx + rx * scale * math.cos(t) * ax(yy), YP(yy)))
    P = np.round(np.array(pts)).astype(np.int32)
    cv2.polylines(img, [P], True, color, max(1, int(round(thick * LWK * PX))), cv2.LINE_AA)
    return P


def main():
    global CLU
    CLU = load_clusters()
    rng = np.random.RandomState(11)
    print('簇库 %d  H %.1f D %.2f W_CM %.2f PX %.2f TH %d' % (len(CLU), H, D, W_CM, PX, TH))

    img = np.full((TH, TW, 3), GROUND, np.uint8)
    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_NECK)):] = PLAIN

    # 弦纹 / 带界
    for y, w in ((1.10, 0.24), (Y_FOOT, 0.46), (Y_FOOT + 0.55, 0.20),
                 (Y_SH0 - 0.5, 0.22), (Y_SH1, 0.30), (Y_NECK, 0.42),
                 (Y_RIM, 0.40), (Y_RIM + 1.2, 0.22)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * LWK * PX)), cv2.LINE_AA)

    # 颈：波折（n=16，只占颈中段 2 cm，不铺满）
    if any(e.get('kind') == 'jiaoye' for e in _A.get('extras', [])):
        pass  # 颈纹由蕉叶辅带接管
    else:
        n = 16; ya, yz = YP(Y_NECK + 2.2), YP(Y_NECK + 3.0)
        pts = [(i / (n * 2) * TW, ya if i % 2 == 0 else yz) for i in range(n * 2 + 1)]
        cv2.polylines(img, [np.round(pts).astype(np.int32)], False, LINE, max(1, int(0.26 * LWK * PX)), cv2.LINE_AA)
        # 颈联珠
        for i in range(24):
            cx = (i + 0.5) / 24 * TW
            cv2.circle(img, (int(cx), int(YP(Y_NECK + 4.6))), max(2, int(0.32 * ax(Y_NECK + 4.6) * 0.5)),
                       LINE, max(1, int(0.13 * LWK * PX)), cv2.LINE_AA)

    if os.environ.get('MODE') == 'sutai':
        cv2.imwrite(os.environ.get('BAND_OUT','天球_素胎带.png'), img)
        pot = np.full((4096, 4096, 3), GROUND, np.uint8)
        pot[:TH] = img
        cv2.imwrite(os.environ.get('POT_OUT','天球_素胎POT.png'), pot)
        print('素胎 %s' % (img.shape,))
        return

    # ---- 七开光（赤道一圈等分）----
    occl = np.zeros((TH, TW), np.uint8)
    jobs = []
    for i in range(OVAL['n']):
        cx = ((i + 0.5 + 0.5 / OVAL['n']) / OVAL['n']) % 1.0 * TW
        yy = OVAL['y'] + (STAGGER if i % 2 else -STAGGER)
        jobs.append((cx, YP(yy), yy, KIDS[i]))
    for cx, cy, yy, _ in jobs:
        p = draw_oval(img, cx, yy, OVAL['rx'], OVAL['ry'], 0.30, 1.000)
        draw_oval(img, cx, yy, OVAL['rx'], OVAL['ry'], 0.15, 1.070)
        cv2.fillPoly(occl, [p], 1)
        for dx in (-TW, TW):
            pts_ = np.round(np.array(p) + [dx, 0]).astype(np.int32)
            cv2.polylines(img, [pts_], True, LINE, max(1, int(0.30 * PX)), cv2.LINE_AA)
            cv2.fillPoly(occl, [pts_], 1)
    for cx, cy, yy, name in jobs:
        mk = kid_mask(name)
        if mk is None:
            continue
        for dx in (0, -TW, TW):
            paste_kid(img, mk, cx + dx, cy,
                      OVAL['rx'] * ax(yy) * 0.94, OVAL['ry'] * ay(yy) * 0.96)

    # ---- 缠枝 ----
    def blocked(x, y):
        xi = int(np.clip(x, 0, TW - 1)); yi = int(np.clip(YP(y), 0, TH - 1))
        return occl[yi, xi] > 0

    placed = []

    def _curv(A, B, C):
        A = np.asarray(A, float); B = np.asarray(B, float); C = np.asarray(C, float)
        a = np.linalg.norm(B - C) / PX; b = np.linalg.norm(A - C) / PX; c = np.linalg.norm(A - B) / PX
        if a * b * c <= 1e-12:
            return 0.0
        s = 0.5 * (a + b + c)
        ar = max(s * (s - a) * (s - b) * (s - c), 0.0) ** 0.5
        return 4.0 * ar / (a * b * c)

    def _room(cx, cy, rr):
        for px, py, pr in placed:
            if math.hypot(cx - px, cy - py) < 0.95 * (rr + pr):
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
        leaf_at(img, cx, cy, yy, s_cm, ang)
        placed.append((cx, cy, rr))
        return True

    def hang(P, step=None, sc=1.0, phase=0.0):
        if step is None:
            step = max(16, int(5.2 * PX / max(LNK, 0.5)))
        m = len(P)
        if m < 4:
            return

        def dens(x):
            return 0.5 + 0.5 * math.sin(TWO * x * 2.4 / TW + phase)

        i = 0; cnt = 0
        while i < m - 3:
            p = P[i]; q = P[min(m - 1, i + 3)]
            yy = p[1] / PX
            dm = dens(p[0])
            st = max(10, int(step * (1.42 - 0.78 * dm)))
            if Y_FOOT + 1.3 < yy < Y_SH1 + 0.4 and not blocked(p[0], yy):
                ang = math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
                sgn = 1 if cnt % 2 == 0 else -1
                cil = (1.12 + 0.55 * rng.rand()) * PX
                big = (2.30 + 1.15 * rng.rand()) * (0.78 + 0.52 * dm) * sc * LSK * (1.88 if CLU else 1.0)
                for ds, sg, sz in ((1.00, +1, 1.00), (0.62, -1, 0.60)):
                    a2 = ang + sg * sgn * 55 + rng.uniform(-36, 36)
                    base = np.array([p[0], p[1]]) + cil * ds * np.array(
                        [math.cos(math.radians(ang + sg * sgn * 90)),
                         -math.sin(math.radians(ang + sg * sgn * 90))])
                    _cluster(base[0], base[1], yy, big * sz, a2)
                j = min(m - 1, i + max(8, st // 2))
                pm = P[j]; ym = pm[1] / PX
                qq = P[min(m - 1, j + 3)]
                if Y_FOOT + 1.4 < ym < Y_SH1 + 0.3 and not blocked(pm[0], ym) and rng.rand() < 0.72:
                    an = math.degrees(math.atan2(-(qq[1] - pm[1]), qq[0] - pm[0]))
                    ss = big * (0.46 + 0.24 * rng.rand())
                    kappa = _curv(P[max(0, j - 10)], pm, P[min(m - 1, j + 10)])
                    rho = 1e9 if kappa < 1e-9 else 1.0 / kappa
                    d_cm = min(0.55 * ss, max(0.16, 0.30 * rho))
                    off = (d_cm * PX) * np.array([math.cos(math.radians(an - sgn * 90)),
                                                  -math.sin(math.radians(an - sgn * 90))])
                    nb = pm + off
                    if float(np.min(np.linalg.norm(P - nb, axis=1))) / PX < 1.8 * d_cm + 0.35:
                        _cluster(nb[0], nb[1], ym, ss, an + sgn * 100 + rng.uniform(-26, 26))
                if cnt % 2 == 0:
                    th0 = math.radians(ang + sgn * 90)
                    cc = []
                    for u in np.linspace(0, 2.0, 20):
                        rr = (0.08 + 0.12 * u) * PX
                        cc.append((p[0] + rr * math.cos(th0 + u * 2.6), p[1] + rr * math.sin(th0 + u * 2.6)))
                    cv2.polylines(img, [np.round(np.array(cc)).astype(np.int32)], False, LINE,
                                  max(1, int(0.16 * LWK * PX)), cv2.LINE_AA)
                cnt += 1
            i += st

    def seam_vine(x0, y0, y1, amp=1.35, per=7.0, thick=0.22, sc=1.0):
        pts = []
        for y in np.linspace(y0, y1, 150):
            x = x0 + amp * ax(y) * math.sin(TWO * (y - y0) / per)
            pts.append((x, YP(y)))
        for dx in (-TW, 0, TW):
            cv2.polylines(img, [np.round(np.array(pts) + [dx, 0]).astype(np.int32)], False, LINE,
                          max(1, int(thick * PX)), cv2.LINE_AA)
        hang(pts, sc=sc, phase=1.9)

    def route(y0, amp=1.2, per=34.0, thick=0.24, sc=1.0, clear=1.0):
        xs = np.arange(0, TW + 24, 4)
        ys = []
        for x in xs:
            xm = x % TW
            y = y0 + amp * math.sin(TWO * xm / (per * PX))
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
            print('route y0=%.1f 无路' % y0); return None
        ys = np.interp(idx, idx[good], ys[good])
        k = np.ones(41) / 41
        ext = np.r_[ys[-40:], ys, ys[:40]]
        ys2 = np.convolve(ext, k, 'same')[40:-40]
        P = np.c_[xs, ys2 * PX]
        cv2.polylines(img, [np.round(P).astype(np.int32)], False, LINE,
                      max(1, int(thick * LWK * PX)), cv2.LINE_AA)
        hang(P, sc=sc, phase=(y0 * 0.62) % TWO)
        print('route y0=%.1f  y %.1f–%.1f' % (y0, ys.min(), ys.max()))
        return P

    # 单球：下腹两条横藤 + 上肩一条 + 赤道七条缝藤
    if AD:
        for v in _A.get('vines', []):
            route(v['y'], amp=v['amp'], per=v['per'], thick=v['thick'],
                  sc=v['sc'], clear=v.get('clear', 1.0))
    else:
        route(9.0, amp=1.10, per=28.0, thick=0.34, sc=1.00)
        route(15.0, amp=1.25, per=20.0, thick=0.23, sc=0.95, clear=0.95)
        route(30.0, amp=1.20, per=22.0, thick=0.23, sc=0.95, clear=0.95)
        route(36.4, amp=0.90, per=26.0, thick=0.30, sc=0.85)
    _S = _A.get('seam', dict(y0=5.4, y1=40.2, amp=1.28, per=7.2, thick=0.30, sc=0.82))
    for i in range(OVAL['n']):
        xm = ((i + 0.5 + 0.5 / OVAL['n']) / OVAL['n']) % 1.0 * TW
        seam_vine(xm, _S['y0'], _S['y1'], _S['amp'], _S['per'], _S['thick'], _S['sc'])
        if SVK >= 2 and _A.get('seam2_scale', 0.55) > 0:
            seam_vine((xm + TW / (2 * OVAL['n'])) % TW, _S['y0'] + 0.6, _S['y1'] - 0.6,
                      _S['amp'] * 0.78, _S['per'] * 1.58, _S['thick'] * 0.57,
                      _A.get('seam2_scale', 0.55))

    # 开光置顶层
    img[occl > 0] = GROUND
    for cx, cy, yy, name in jobs:
        draw_oval(img, cx, yy, OVAL['rx'], OVAL['ry'], 0.30 * LWK, 1.000)
        draw_oval(img, cx, yy, OVAL['rx'], OVAL['ry'], 0.15 * LWK, 1.070)
    for cx, cy, yy, name in jobs:
        mk = kid_mask(name)
        if mk is None:
            continue
        for dx in (0, -TW, TW):
            paste_kid(img, mk, cx + dx, cy,
                      OVAL['rx'] * ax(yy) * 0.94, OVAL['ry'] * ay(yy) * 0.96)

    img[:int(YP(Y_FOOT))] = PLAIN
    img[int(YP(Y_NECK)):] = PLAIN
    for y, w in ((Y_FOOT, 0.46), (Y_FOOT + 0.55, 0.20), (Y_NECK, 0.42), (Y_RIM, 0.40)):
        cv2.line(img, (0, int(YP(y))), (TW - 1, int(YP(y))), LINE, max(1, int(w * LWK * PX)), cv2.LINE_AA)
    # ---- 辅带（extras）：由九维「ymax 在上部」判据给出，肩云肩 + 胫莲瓣 ----
    for e in _A.get('extras', []):
        kd, y0, y1, en = e['kind'], e['y0'], e['y1'], e.get('n', 20)
        _r0, _r1 = sorted((int(YP(min(H, y1 + 0.70))), int(YP(y0))))
        if _r1 > _r0:
            img[_r0:_r1] = GROUND  # 辅带底随主带底色，不用 PLAIN（素地色会把颈染成亮橙）
        for yy in (y0, y1):
            cv2.line(img, (0, int(YP(yy))), (TW - 1, int(YP(yy))), LINE,
                     max(1, int(0.30 * LWK * PX)), cv2.LINE_AA)
        _w = TW / en
        for i in range(en):
            cx = (i + 0.5) * _w
            if kd == 'lianban':
                for s_, th_ in ((1.00, 0.26), (0.60, 0.15)):
                    Lp = []
                    for tt in np.linspace(0, 1, 20):
                        yy = y1 - (y1 - y0) * tt
                        half = _w * 0.47 * s_ * (1 - tt ** 0.85)
                        Lp.append((cx - half, YP(yy)))
                    Rp = [(cx + half, YP(yy)) for half, yy in
                          ((_w * 0.47 * s_ * (1 - u ** 0.85), y1 - (y1 - y0) * u) for u in np.linspace(0, 1, 20))]
                    cv2.polylines(img, [np.array(Lp + Rp[::-1], np.int32)], True, LINE,
                                  max(1, int(th_ * LWK * PX)), cv2.LINE_AA)
                cv2.line(img, (int(cx), int(YP(y1))), (int(cx), int(YP(y1 - (y1 - y0) * 0.92))),
                         LINE, max(1, int(0.13 * LWK * PX)), cv2.LINE_AA)
            elif kd == 'jiaoye':  # 蕉叶：叶基在下（宽）、叶尖朝上（收）
                for s_, th_ in ((1.00, 0.26), (0.55, 0.14)):
                    Lp = [(cx - _w * 0.50 * s_ * (1 - u) ** 0.75, YP(y0 + (y1 - y0) * u))
                          for u in np.linspace(0, 1, 24)]
                    Rp = [(cx + _w * 0.50 * s_ * (1 - u) ** 0.75, YP(y0 + (y1 - y0) * u))
                          for u in np.linspace(0, 1, 24)]
                    cv2.polylines(img, [np.array(Lp + Rp[::-1], np.int32)], True, LINE,
                                  max(1, int(th_ * LWK * PX)), cv2.LINE_AA)
                cv2.line(img, (int(cx), int(YP(y0))), (int(cx), int(YP(y1 - (y1 - y0) * 0.07))),
                         LINE, max(1, int(0.12 * LWK * PX)), cv2.LINE_AA)
            elif kd == 'xianwen':  # 弦纹：一组平行细线（整幅，循环外画）
                pass
            else:  # yunjian 云肩如意头
                P1 = [(cx - _w * 0.46 + u * _w * 0.92,
                       YP(y1 - (y1 - y0) * 0.5 * (1 - math.cos(TWO * u))))
                      for u in np.linspace(0, 1, 41)]
                cv2.polylines(img, [np.array(P1, np.int32)], False, LINE,
                              max(1, int(0.28 * LWK * PX)), cv2.LINE_AA)
                P2 = [(cx - _w * 0.30 + u * _w * 0.60,
                       YP(y1 - (y1 - y0) * 0.22 - (y1 - y0) * 0.50 * (1 - math.cos(TWO * u))))
                      for u in np.linspace(0, 1, 41)]
                cv2.polylines(img, [np.array(P2, np.int32)], False, LINE,
                              max(1, int(0.15 * LWK * PX)), cv2.LINE_AA)
                for sx in (-1, 1):
                    cv2.circle(img, (int(cx + sx * _w * 0.40), int(YP(y1 - 0.32))),
                               max(3, int(_w * 0.085)), LINE,
                               max(1, int(0.15 * LWK * PX)), cv2.LINE_AA)

    for e in _A.get('extras', []):
        if e['kind'] == 'xianwen':
            for j in range(max(1, e.get('n', 5))):
                yy = e['y0'] + (e['y1'] - e['y0']) * (j + 0.5) / max(1, e.get('n', 5))
                cv2.line(img, (0, int(YP(yy))), (TW - 1, int(YP(yy))), LINE,
                         max(1, int(0.17 * LWK * PX)), cv2.LINE_AA)

    # 颈纹必须在素地重置之后重画，否则被整片抹掉
    if any(e.get('kind') == 'jiaoye' for e in _A.get('extras', [])):
        pass  # 颈纹由蕉叶辅带接管
    else:
        n = 16; ya, yz = YP(Y_NECK + 2.2), YP(Y_NECK + 3.0)
        _pts = [(i / (n * 2) * TW, ya if i % 2 == 0 else yz) for i in range(n * 2 + 1)]
        cv2.polylines(img, [np.round(_pts).astype(np.int32)], False, LINE, max(1, int(0.30 * LWK * PX)), cv2.LINE_AA)
        for i in range(24):
            cx = (i + 0.5) / 24 * TW
            cv2.circle(img, (int(cx), int(YP(Y_NECK + 4.6))), max(2, int(0.34 * ax(Y_NECK + 4.6) * 0.5)),
                       LINE, max(1, int(0.15 * LWK * PX)), cv2.LINE_AA)
    # 足墙双弦之间加短线立墙感
    for i in range(36):
        cx = (i + 0.5) / 36 * TW
        cv2.line(img, (int(cx), int(YP(Y_FOOT + 0.15))), (int(cx), int(YP(Y_FOOT + 0.42))), LINE,
                 max(1, int(0.12 * LWK * PX)), cv2.LINE_AA)

    cv2.imwrite(os.environ.get('BAND_OUT','天球_展开带.png'), img)
    pot = np.full((4096, 4096, 3), GROUND, np.uint8)
    pot[:TH] = img
    cv2.imwrite(os.environ.get('POT_OUT','天球_贴图POT.png'), pot)
    print('装配 %s  PX %.2f  TH %d  VSC %.5f' % (img.shape, PX, TH, TH / 4096.0))


if __name__ == '__main__':
    main()
