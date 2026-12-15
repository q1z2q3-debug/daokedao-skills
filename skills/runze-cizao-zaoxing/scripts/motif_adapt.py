#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
motif_adapt.py —— 纹饰的三元九维自适配器

把「纹饰要不要铺满、怎么变形」从手感变成可求解：
  器形剖面 → 天元三量（取，不可选）→ 九维编码 → 结构枚举 → 参数反解
  → 四条硬约束校验 → 出配置 JSON（供 g20/tianqiu_fit 消费）

九维与器物版 x1–x9 对齐工艺，不照搬金融口径：
  天元（取 · 器形强给）： m1 展弦 k ／ m2 带高比 b ／ m3 开光容量 cap
  地元（容 · 纹饰承载）： m4 带层数 L ／ m5 单元密度 ρ ／ m6 单元尺度 σ
  人元（纹 · 结构风格）： m7 开光形 ／ m8 藤式 ／ m9 母题占比 μ
三态 -1 / 0 / +1，共 3^9 = 19683 个编码；器形先锁 m1–m3，可行域按约束裁。

用法：
  python3 motif_adapt.py <剖面.json> [--out cfg.json] [--report] [--fit]

--fit 会真调 fitter 出图、量覆盖率、若越界回退一档重跑（最多 3 轮），是闭环。
"""
import json, math, os, sys, argparse

TWO = 2 * math.pi


# ---------- 器形 → 天元三量 ----------
def metrics(prof):
    H, D = float(prof['H']), float(prof['D'])
    R = D / 2.0
    pts = sorted((float(p[0]), float(p[1])) for p in prof['pts'])  # (y, r)
    ys = [p[0] for p in pts]; rs = [p[1] for p in pts]

    def r_at(y):
        # 线性插值
        if y <= ys[0]: return rs[0]
        if y >= ys[-1]: return rs[-1]
        for i in range(1, len(ys)):
            if ys[i] >= y:
                t = (y - ys[i - 1]) / max(1e-9, ys[i] - ys[i - 1])
                return rs[i - 1] + t * (rs[i] - rs[i - 1])
        return rs[-1]

    ymax = ys[rs.index(max(rs))]
    r0 = r_at(0.0)
    # 足上界：r 首次涨过 1.08 倍足半径
    y_foot = next((y for y, r in pts if r >= 1.08 * r0), 0.02 * H)
    # 颈根：从顶往下，r 首次涨过 1.6 倍口径半径
    rim = float(prof.get('rim', 2 * r_at(H) * 0.98)) / 2.0
    y_neck = H * 0.84
    for y, r in reversed(pts):
        if r > 2.2 * rim:
            y_neck = y; break
    y_sh1 = min(y_neck - 1.2, ymax + 0.86 * (y_neck - ymax))  # 主带顶：取到颈根附近，肩不空
    y_sh0 = ymax + 0.28 * (y_neck - ymax)

    # 有腰：0.50H–0.78H 存在局部极小，且明显窄于两侧
    waist = None
    lo, hi = int(0.50 * H), int(0.78 * H)
    seg = [(y, r) for y, r in pts if lo <= y <= hi]
    if len(seg) > 2:
        ym, rm = min(seg, key=lambda t: t[1])
        # 注意：这两行判的是「坐标 y 在腰上下」，别把半径当坐标
        low = [r for y, r in pts if y < ym]
        high = [r for y, r in pts if y > ym]
        r_below = max(low) if low else rm
        r_above = max(high) if high else rm
        if rm < 0.86 * min(r_below, r_above):
            waist = (ym, rm)

    k = TWO * R / H
    b = (y_neck - y_foot) / H
    cap = int(math.floor(TWO * R / (0.19 * H)))
    return dict(H=H, D=D, R=R, rim=2 * rim, base=2 * r0, ymax=ymax,
                y_foot=y_foot, y_sh0=y_sh0, y_sh1=y_sh1, y_neck=y_neck,
                k=k, b=b, cap=cap, waist=waist,
                circ=TWO * R, has_waist=waist is not None)


# ---------- 天元三量 → m1 m2 m3 三态 ----------
def tri_band(v, lo, hi):
    return -1 if v < lo else (0 if v < hi else 1)


def encode_tian(g):
    return dict(m1=tri_band(g['k'], 1.25, 1.75),
                m2=tri_band(g['b'], 0.55, 0.70),
                m3=-1 if g['cap'] <= 2 else (0 if g['cap'] <= 5 else 1))


# ---------- 九维 → 结构（地元/人元的可行解） ----------
def solve(g, m, n_motif=7):
    """给定器形量 g 与天元编码 m，枚举结构并反解参数。
    返回 (编码, 参数, 校验账本)。失败项记入账本，不静默。"""
    k, b, cap, R, H = g['k'], g['b'], g['cap'], g['R'], g['H']
    circ = g['circ']
    ledger = []

    # ---- m4 带层数：有腰 → 双带；无腰 → 赤道单带；容量 ≤2 → 单带竖条 ----
    if g['has_waist'] and cap >= 3:
        L, m4 = 2, 0
    elif cap <= 2:
        L, m4 = 1, -1
    else:
        L, m4 = 1, 0
    ledger.append(('m4 带层数', {2: '双带', 1: '单带'}[L],
                   '有腰=%s cap=%d' % (g['has_waist'], cap)))

    # ---- m7 开光形：有腰用母题形（葫芦）/ 无腰用竖椭圆 / 容量≤2 用圆 ----
    if cap <= 2:
        m7, shape = 1, 'circle'
    elif g['has_waist']:
        m7, shape = -1, 'gourd'
    else:
        m7, shape = 0, 'oval'
    ledger.append(('m7 开光形', shape, 'cap=%d 有腰=%s' % (cap, g['has_waist'])))

    # ---- 开光数 n：由母题数决定，容量只作上限校验（七子就是 7，不是塞满） ----
    n = max(1, min(n_motif, cap))
    # 每个开光半宽上限：n·2rx ≤ 0.70·circ
    rx_max = 0.70 * circ / (2 * n)
    # 目标开光宽高比：竖椭圆 0.62，圆 1.0
    ar = {'oval': 0.62, 'circle': 1.0, 'gourd': 0.72}[shape]
    rx = rx_max * (0.94 if shape == 'oval' else 0.86)   # 留一点缝隙呼吸
    ry = rx / ar if shape != 'circle' else rx
    # 纵向不能越过可布带
    band_h = (g['y_sh1'] - g['y_foot'])
    ry = min(ry, band_h * 0.46)
    ok_c1 = (n * 2 * rx) <= 0.70 * circ + 1e-9
    ledger.append(('C1 开光不越界', '通过' if ok_c1 else '**越界**',
                   'n=%d 母题数 → n·2rx=%.2f ≤ 0.70·2πR=%.2f' % (n, n * 2 * rx, 0.70 * circ)))

    # ---- m9 母题占比 μ：开光够竖才放得下人物 ----
    oval_ar = ry / max(rx, 1e-9)          # 开光高/半宽 的竖向冗余
    if oval_ar >= 1.35:
        m9, mu = 1, 0.62
    elif oval_ar >= 1.05:
        m9, mu = 0, 0.50
    else:
        m9, mu = -1, 0.35
    ok_c4 = 0.45 <= mu <= 0.75 or (m9 == -1)
    ledger.append(('C4 母题可辨', 'μ=%.2f%s' % (mu, '' if ok_c4 else ' **偏小**'),
                   '开光高/半宽=%.2f' % oval_ar))

    # ---- m8 藤式：宽器+宽带 → 网藤；窄器 → 只横向；标准 → 缝藤+横带 ----
    if k >= 1.7 and b >= 0.62:
        m8, vine = 1, 'net'
    elif k < 1.25 or cap <= 2:
        m8, vine = -1, 'band'
    else:
        m8, vine = 0, 'seam+band'
    ledger.append(('m8 藤式', vine, 'k=%.2f b=%.2f' % (k, b)))

    # ---- 藤道：按带层数与带宽分布横藤，缝藤按 n 数 ----
    vines = []
    if L == 1:
        y0, y1 = g['y_foot'], g['y_sh1']
        span = y1 - y0
        # 单带：在可布带内均匀铺，不让肩部空出来（肩最容易空）
        m = 6 if vine != 'band' else 5
        # 叶簇只向下垂：藤道必须够到带顶，否则肩部永远空出一截
        for i in range(m):
            yy = y0 + (0.045 + (1 - 0.075) * i / (m - 1)) * span
            near_equator = abs(yy - g['ymax']) < ry * 0.95
            vines.append(dict(y=round(yy, 2),
                              amp=round(0.85 + 0.4 * (1 - i / m), 2),
                              per=round(19 + 3 * (i % 3), 1),
                              thick=round(0.24 + 0.05 * max(0.0, k - 1.2), 2),
                              sc=round(0.82 + 0.22 * (0 if near_equator else 1), 2),
                              clear=0.95))
        if vine == 'net':
            vines.append(dict(y=round(y0 + 0.34 * span, 2), amp=0.6, per=32.0,
                              thick=0.20, sc=0.70, clear=1.0))
    else:
        # 双带：腰上下各一组（葫芦口径）
        w = g['waist'][0] if g['waist'] else 0.60 * H
        for yy, t_ in ((w * 0.36, 0.30), (w * 0.60, 0.26), (w * 0.88, 0.24),
                       (w + (H - w) * 0.30, 0.24), (w + (H - w) * 0.62, 0.22)):
            vines.append(dict(y=round(yy, 2), amp=1.1, per=22.0, thick=t_, sc=0.95, clear=0.95))

    seam_n = n
    seam = dict(y0=round(g['y_foot'] + 0.09 * (g['y_sh1'] - g['y_foot']), 2),
                y1=round(g['y_sh1'] - 0.05 * (g['y_sh1'] - g['y_foot']), 2),
                amp=round(1.1 + 0.25 * (k - 1.2), 2), per=7.2, thick=0.30, sc=0.82)
    seam2_scale = 0.55 if m8 >= 0 else 0.0

    # ---- m5 密度 / m6 尺度：由 k、覆盖率目标反解 ----
    # 目标线面覆盖 0.26（区间 0.22–0.30）
    target = 0.26
    # 叶簇面积随尺度平方走；密度线性
    sigma = 0.032 * (1.0 + 0.10 * (k - 1.5))          # cm/... 归一化后
    rho = 1.7 * (0.90 + 0.12 * (k - 1.5))             # 每单位藤长的簇数基准（= LNK）
    m5, m6 = 0, 0
    if rho >= 2.0: m5 = 1
    elif rho < 1.5: m5 = -1
    if sigma >= 0.036: m6 = 1
    elif sigma < 0.028: m6 = -1

    # C5 带内容纳开光：带高必须 >= 开光高 * 1.18（留藤道余量），不足则带顶不动、带底下移
    _bh = g['y_sh1'] - g['y_sh0']
    _need = 2 * ry * 1.18
    if _bh < _need:
        _sh0 = g['y_sh1'] - _need
        if _sh0 > g['y_foot'] + 0.6:
            g['y_sh0'] = _sh0
            ledger.append(('C5 带内容纳开光', '下扩', f'带高 {_bh:.2f}→{_need:.2f}cm（开光高 {2*ry:.2f}）'))
        else:
            ledger.append(('C5 带内容纳开光', '不足', f'器带仅 {g["y_sh1"]-g["y_foot"]:.2f}cm，容不下 {_need:.2f}cm 开光'))
    # 最宽在上部（ymax/H>=0.60）：腹下长收段另有纹饰，单带必然留下大段空白 → 架构应升 L=3 通体
    _note = None
    if g['ymax'] / H >= 0.60:
        _note = 'ymax 在上部（%.2fH）→ 腹下长收需辅纹带，L=3 通体，当前装配器仅单带' % (g['ymax'] / H)
        ledger.append(('m4 架构', '不足', _note))

    # 最宽在上部 → 三段式：肩云肩 + 腹主带 + 胫莲瓣（梅瓶类器型的工艺定式）
    extras = []
    if g['ymax'] / H >= 0.60:
        # 宽肩器的肩颈无硬分界，云肩至少给 3.2cm，否则压成一条线
        _yj1 = max(g['y_neck'] - 0.4, g['y_sh1'] + 3.2)
        extras = [dict(kind='yunjian', y0=round(g['y_sh1'], 2), y1=round(min(_yj1, H - 2.2), 2), n=8),
                  dict(kind='lianban', y0=round(g['y_foot'] + 0.10, 2), y1=round(g['y_foot'] + 2.50, 2), n=14)]
        _ex = [(e['y0'], e['y1']) for e in extras]
        vines = [v for v in vines if not any(a - 1.0 <= v['y'] <= b + 0.4 for a, b in _ex)]
    # 长颈器（颈占全高 >= 35%）：颈部必须另加辅纹，否则一整段留白
    if (H - g['y_neck']) / H >= 0.35:
        # 颈是渐缩锥，蕉叶只占颈根一段（4.8cm），再高就拉成竖线不成叶形
        extras = extras + [dict(kind='jiaoye', y0=round(g['y_neck'] + 0.5, 2),
                                y1=round(g['y_neck'] + 5.3, 2), n=12),
                           dict(kind='xianwen', y0=round(g['y_neck'] + 6.4, 2), y1=round(H - 3.0, 2), n=7)]
        ledger.append(('长颈辅纹', '加', '颈高 %.0f%% → 颈根蕉叶 + 颈上弦纹' % (100 * (H - g['y_neck']) / H)))

    params = dict(
        L=L, shape=shape, n=n, rx=round(rx, 3), ry=round(ry, 3), ymax=round(g['ymax'], 2),
        stagger=round(min(0.8, ry * 0.10), 2),
        vines=vines, seam=seam, seam2_scale=seam2_scale,
        LNK=round(rho, 2), LSK=round(sigma / 0.032, 2), mu=mu,
        bands=dict(foot=round(g['y_foot'], 2), sh0=round(g['y_sh0'], 2),
                   sh1=round(g['y_sh1'], 2), neck=round(g['y_neck'], 2),
                   rim=round(H - 0.03 * H, 2)),
        target_cover=target, note=_note, extras=extras,
    )
    code = dict(m1=None, m2=None, m3=None, m4=m4, m5=m5, m6=m6, m7=m7, m8=m8, m9=m9)
    return code, params, ledger


NAMES = {
    'm1': ('展弦 k', {-1: '窄（<1.25）', 0: '中（1.25–1.75）', 1: '宽（≥1.75）'}),
    'm2': ('带高比 b', {-1: '薄（<0.55）', 0: '中（0.55–0.70）', 1: '厚（≥0.70）'}),
    'm3': ('开光容量', {-1: '≤2', 0: '3–5', 1: '≥6'}),
    'm4': ('带层数', {-1: '单带竖条', 0: '双带 / 赤道单带', 1: '通体'}),
    'm5': ('单元密度', {-1: '疏', 0: '中', 1: '密'}),
    'm6': ('单元尺度', {-1: '小', 0: '中', 1: '大'}),
    'm7': ('开光形', {-1: '母题形', 0: '竖椭圆', 1: '圆'}),
    'm8': ('藤式', {-1: '横带藤', 0: '缝藤+横带', 1: '网藤'}),
    'm9': ('母题占比', {-1: '0.35', 0: '0.50', 1: '0.62'}),
}


def run(path, out=None, report=False):
    prof = json.load(open(path))
    g = metrics(prof)
    t = encode_tian(g)
    code, p, ledger = solve(g, t)
    code.update(t)
    full = dict(source=path, geom=g, code=code, params=p, ledger=ledger)
    s = ''.join('%+d' % code[k] for k in ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9'])
    full['code_str'] = s
    full['code_id'] = sum((code[k] + 1) * 3 ** i for i, k in enumerate(
        ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9']))
    if out:
        json.dump(full, open(out, 'w'), ensure_ascii=False, indent=1)
    if report:
        print('源 %s' % path)
        print('器形：H=%.2f D=%.2f R=%.2f k=%.3f b=%.3f cap=%d 有腰=%s 腰=%s'
              % (g['H'], g['D'], g['R'], g['k'], g['b'], g['cap'], g['has_waist'],
                 ('%.1f/%.2f' % g['waist']) if g['waist'] else '—'))
        print('编码：%s  （19683 中的第 %d 号）' % (s, full['code_id']))
        for i, k in enumerate(['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9']):
            nm, mp = NAMES[k]
            print('  %-2s %-6s %+d  %s' % (k, nm, code[k], mp[code[k]]))
        print('派生：n=%d 开光 %.2f×%.2f cm 错落±%.2f μ=%.2f 藤 %d 道 LNK=%.2f LSK=%.2f'
              % (p['n'], p['rx'] * 2, p['ry'] * 2, p['stagger'], p['mu'],
                 len(p['vines']), p['LNK'], p['LSK']))
        print('校验：')
        for a, b_, c in ledger:
            print('  %-14s %-16s %s' % (a, b_, c))
    return full


def fit(prof_path, fitter, n_motif=7, max_rounds=3):
    """闭环：解析解 → 真跑装配器 → 量覆盖率/接缝 → 越界回退一档 → 重跑。
    覆盖率区间 [0.22, 0.30]，接缝门限 8 灰阶（BGR 首末列平均绝对差）。"""
    import subprocess, tempfile, cv2, numpy as np
    cfg_path = tempfile.mktemp(suffix='.json')
    band = tempfile.mktemp(suffix='.png')
    log = []
    full = run(prof_path, cfg_path, False)
    for rnd in range(max_rounds):
        env = dict(os.environ, ADAPT=cfg_path, BAND_OUT=band,
                   POT_OUT=tempfile.mktemp(suffix='.png'), FILL='1')
        ROOT = os.path.dirname(os.path.dirname(os.path.abspath(fitter)))
        subprocess.run(['python3', fitter], env=env, cwd=ROOT,
                       capture_output=True)
        if not os.path.exists(band):
            log.append((rnd, '缺图', 0, 0)); break
        b = cv2.imread(band)
        _H = full['geom']['H']; _bd = full['params']['bands']
        _r0 = int(round(_bd['foot'] / _H * b.shape[0]))
        _r1 = int(round(_bd['sh1'] / _H * b.shape[0]))
        sub = b[_r0:_r1] if _r1 > _r0 else b
        B, C = sub[:, :, 0].astype(int), sub[:, :, 1].astype(int)
        cov = float(((B > 120) | (C > 100)).mean())   # 只在可布带内算，窄带器不算冤枉分
        seam = float(abs(b[:, 0].astype(int) - b[:, -1].astype(int)).mean())
        ok = 0.22 <= cov <= 0.30 and seam <= 8.0
        log.append((rnd, '通过' if ok else '越界', cov, seam))
        if ok:
            break
        # 越界回退：只动 LNK（密度），别动结构
        p = full['params']
        if cov > 0.30:
            p['LNK'] = round(p['LNK'] * 0.84, 2)
        elif cov < 0.22:
            p['LNK'] = round(p['LNK'] * 1.18, 2)
        if seam > 8.0:
            p['seam']['thick'] = round(p['seam']['thick'] * 0.9, 2)
        json.dump(full, open(cfg_path, 'w'), ensure_ascii=False, indent=1)
    full['fit_log'] = [dict(round=r, verdict=v, cover=round(c, 4), seam=round(s, 3))
                       for r, v, c, s in log]
    full['final'] = dict(cover=log[-1][2], seam=log[-1][3])
    return full


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('prof')
    ap.add_argument('--out')
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--fit', metavar='FITTER', help='闭环：调装配器出图并回退，例 scripts/g20_tq_fit.py')
    a = ap.parse_args()
    if a.fit:
        full = fit(a.prof, a.fit)
        if a.out:
            json.dump(full, open(a.out, 'w'), ensure_ascii=False, indent=1)
        p = full['params']
        print('闭环 %d 轮：' % len(full['fit_log']))
        for r in full['fit_log']:
            print('  第%d轮 %s  覆盖 %.4f  接缝 %.3f' % (r['round'], r['verdict'], r['cover'], r['seam']))
        print('终值 n=%d 开光 %.2f×%.2f LNK=%.2f 覆盖 %.4f 接缝 %.3f'
              % (p['n'], p['rx'] * 2, p['ry'] * 2, p['LNK'],
                 full['final']['cover'], full['final']['seam']))
    else:
        run(a.prof, a.out, True)
