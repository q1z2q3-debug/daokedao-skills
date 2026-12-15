#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""g39_obstruct_fit.py —— 附加体占位 → 开光避让（九维的盲区补丁）

问题：m3 开光容量 cap = 2πR/(0.19H) 把器壁当**整圈均匀**的。带流、带柄、
带耳的器上，开光会被附加体压住——图好看不了，也不成立。

做法：附加体是器形的物理事实，属天元。故在 metrics 之后加一道「独占角窗」：
  器壁在 θ 方向的某段弧、某段高，被流/柄/耳占住 → 该段不可布开光。
  再把 2π 切成若干可用间隙，按长度比例分配开光个数，间隙内均匀落位。
  cap 由「名义容量」降为「有效容量 cap_eff」。

输出：柱面展开图（θ 横轴、y 纵轴）
  红虚线 = 名义均匀排布（不避让）
  蓝实线 = 避让后排布
  灰斜纹 = 附加体独占窗
"""
import json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import spout_lib, ear_lib
import g28_suface as gs        # 只为取 CORNER/SQUARE 的单一来源，不重复抄字典

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
TWO = 2 * math.pi
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

SET = ['瓜棱壶', '执壶', '注子', '提梁壶', '军持', '凤首壶', '鸡首壶',
       '贯耳瓶', '双耳瓶', '象耳瓶', '铺首衔环瓶', '三足冲耳炉',
       '委角方瓶', '委角长方炉', '委角方洗', '委角方盒', '委角方笔筒']

# 耳成对，基角 ±90°（前后）；铺首亦成对
EAR_PAIR = True


def load(n):
    p = D / (n + '_剖面.json')
    if not p.exists():
        p = D / (n.replace('瓶', '') + '_剖面.json')
    return json.loads(p.read_text(encoding='utf-8'))


def prof_fns(d):
    pts = sorted((float(a), float(b)) for a, b in d['pts'])
    ys = [p[0] for p in pts]; rs = [p[1] for p in pts]

    def r_at(y):
        if y <= ys[0]: return rs[0]
        if y >= ys[-1]: return rs[-1]
        for i in range(1, len(ys)):
            if ys[i] >= y:
                t = (y - ys[i - 1]) / max(1e-9, ys[i] - ys[i - 1])
                return rs[i - 1] + t * (rs[i] - rs[i - 1])
        return rs[-1]
    return r_at, ys, rs


def obstructions(n):
    """→ [(标签, θc, Δθ, y0, y1)]  Δθ 为整角宽（含两侧 margin）"""
    out = []
    sp = spout_lib.SPOUT.get(n)
    hd = spout_lib.HANDLE.get(n)
    ea = ear_lib.EAR.get(n)
    d = load(n); r_at, _, _ = prof_fns(d); H = float(d['H'])

    if sp:
        yc = 0.5 * (sp['y1'] + sp['y2'])
        half = math.atan((sp['w1'] * 0.5) / max(r_at(yc), 0.5)) + math.radians(4)
        out.append(('流', sp['th'], 2 * half, sp['y1'] - sp['w1'] * 0.5, sp['y2'] + sp['w2'] * 0.5))
    if hd:
        if hd.get('kind') == 'over':
            # 提梁跨顶：只占口沿上方，不压器壁带
            out.append(('提梁', hd['th'], math.radians(16), H, H))
        else:
            yc = 0.5 * (hd['y1'] + hd['y2'])
            half = math.atan((hd['w'] * 0.5) / max(r_at(yc), 0.5)) + math.radians(4)
            out.append(('柄', hd['th'], 2 * half, hd['y1'] - hd['w'] * 0.5, hd['y2'] + hd['w'] * 0.5))
    cn = gs.CORNER.get(n)
    if cn:
        # 委角四角的凹弧也是占位：凹面曲率大，开光跨上去会被拉断。
        # 角点方位 θ = π/ns + k·2π/ns，窗宽 = 角两侧占比 × 半面角。
        ns = gs.SQUARE[n][0]
        cwk = cn[1]
        half = cwk * (math.pi / ns) * 0.92
        yb0, yb1 = band_span(d)
        for k in range(ns):
            out.append(('委角', math.pi / ns + k * 2 * math.pi / ns, 2 * half, yb0, yb1))
    if ea:
        yc = 0.5 * (ea['y1'] + ea['y2'])
        half = math.atan((ea['w'] * 0.5) / max(r_at(yc), 0.5)) + math.radians(4)
        for th in ((math.pi / 2, 3 * math.pi / 2) if EAR_PAIR else (math.pi / 2,)):
            out.append(('耳', th, 2 * half, ea['y1'], ea['y2']))
    return out


def band_span(d):
    """开光主带：足上界 → 颈根"""
    r_at, ys, rs = prof_fns(d); H = float(d['H'])
    r0 = r_at(0.0)
    y_foot = next((y for y, r in sorted(zip(ys, rs)) if r >= 1.08 * r0), 0.02 * H)
    rim = float(d.get('rim', 2 * r_at(H) * 0.98)) / 2.0
    y_neck = H * 0.84
    for y, r in sorted(zip(ys, rs), reverse=True):
        if r > 2.2 * rim:
            y_neck = y; break
    return y_foot, y_neck


def gaps_from(obs, y0, y1):
    """把 2π 切成可用间隙（只计入与 [y0,y1] 纵向重叠的障碍）"""
    blocks = [(o[1] - o[2] / 2, o[1] + o[2] / 2, o[0])
              for o in obs if not (o[4] <= y0 or o[3] >= y1)]
    if not blocks:
        return [(0.0, TWO, '')], TWO
    merged = []
    for a, b, t in sorted(blocks):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
            merged[-1][2] = merged[-1][2] + '/' + t if t not in merged[-1][2] else merged[-1][2]
        else:
            merged.append([a, b, t])
    # 跨 0 接缝
    if len(merged) > 1 and merged[0][0] <= 0 and merged[-1][1] >= TWO:
        pass
    if merged[0][0] < 0:
        tail = merged.pop(0)
        merged.append([tail[0] + TWO, tail[1] + TWO, tail[2]])
    g = []
    for i in range(len(merged)):
        a = merged[i][1]
        b = merged[(i + 1) % len(merged)][0] if i + 1 < len(merged) else merged[0][0] + TWO
        if b - a > 1e-6:
            g.append((a, b, merged[i][2]))
    return g, sum(b - a for a, b, _ in g)


def allocate(n_target, gaps, half_ang):
    """按间隙长度比例分配开光数，每个间隙内均匀，端部留半个开光"""
    # 不在间隙两端预先扣半宽——那等于白扔 2 个开光的宽度。
    # 只要求每个中心距端点 ≥ half_ang，即 L/(2n) ≥ half → n ≤ L/(2·half)
    usable = [(a, b) for a, b, _ in gaps if b - a >= 2 * half_ang]
    if not usable:
        return [], 0
    ut = sum(b - a for a, b in usable)
    raw = [(b - a) / ut * n_target for a, b in usable]
    cnt = [int(math.floor(x)) for x in raw]
    rest = n_target - sum(cnt)
    order = sorted(range(len(raw)), key=lambda i: raw[i] - cnt[i], reverse=True)
    for i in order:
        if rest <= 0: break
        cnt[i] += 1; rest -= 1
    # 放不下的间隙削减
    for i, (a, b) in enumerate(usable):
        cap_i = max(0, int(math.floor((b - a) / (2 * half_ang))))
        cnt[i] = min(cnt[i], cap_i)
    # 削掉的额度再回填给还有余量的间隙
    deficit = n_target - sum(cnt)
    if deficit > 0:
        for i in sorted(range(len(usable)), key=lambda i: usable[i][1] - usable[i][0], reverse=True):
            room = max(0, int(math.floor((usable[i][1] - usable[i][0]) / (2 * half_ang))) - cnt[i])
            add = min(room, deficit)
            cnt[i] += add; deficit -= add
            if deficit <= 0: break
    cen = []
    for (a, b), k in zip(usable, cnt):
        if k <= 0: continue
        for j in range(k):
            cen.append(a + (b - a) * (j + 0.5) / k)
    return sorted(cen), sum(cnt)


def cell(n):
    d = load(n); r_at, _, _ = prof_fns(d)
    H = float(d['H']); R = float(d['D']) / 2.0
    y0, y1 = band_span(d)
    obs = obstructions(n)
    gaps, avail = gaps_from(obs, y0, y1)
    cap_nom = max(1, int(math.floor(TWO * R / (0.19 * H))))
    n_target = min(7, cap_nom)
    half_ang = 0.70 * math.pi / max(n_target, 1)     # 与 m4/m7 同一口径
    cen, n_ok = allocate(n_target, gaps, half_ang)
    # 名义均匀排布里，有几个开光会撞上占位窗（= 不做避让的代价）
    nom = [TWO * i / n_target + math.pi / n_target for i in range(n_target)]
    clash = []
    for tc in nom:
        hit = False
        for lab, th, dw, oy0, oy1 in obs:
            if oy1 <= y0 or oy0 >= y1:
                continue
            dd = abs((tc - th + math.pi) % TWO - math.pi)
            if dd < half_ang * 0.92 + dw / 2:
                hit = True
        clash.append(hit)
    return dict(n=n, d=d, r_at=r_at, H=H, R=R, y0=y0, y1=y1, obs=obs,
                gaps=gaps, avail=avail, cap_nom=cap_nom, n_target=n_target,
                cen=cen, n_ok=n_ok, half=half_ang, nom=nom, clash=clash)


def self_draw(dr, xa, xb, c, H, lab, oy0, oy1, PY, f_b):
    yt, yb2 = PY(min(oy1, H)), PY(max(oy0, 0))
    if yb2 <= yt + 1: return
    dr.rectangle([xa, yt, xb, yb2], fill=(150, 128, 118, 58), outline=(146, 108, 94), width=1)
    yy = yt
    while yy < yb2:
        dr.line([xa, yy, xb, yy + 6], fill=(150, 118, 104, 60), width=1)
        yy += 6
    dr.text(((xa + xb) / 2 - 7, yt - 14), lab, font=f_b, fill=(132, 92, 78))


def render(c, cw, ch):
    H, R = c['H'], c['R']
    im = Image.new('RGB', (cw, ch), (247, 245, 240))
    dr = ImageDraw.Draw(im, 'RGBA')
    f_n = ImageFont.truetype(FB, 22); f_m = ImageFont.truetype(FR, 14)
    f_b = ImageFont.truetype(FR, 12)

    px0, px1 = 26, cw - 26
    py0, py1 = 46, ch - 96
    PX = lambda th: px0 + (th % TWO) / TWO * (px1 - px0)
    PY = lambda y: py1 - y / H * (py1 - py0)

    dr.text((24, 12), c['n'], font=f_n, fill=(46, 42, 36))

    # 器壁底：按高度分带取明暗（展开后柱面朝前的部分略亮）
    for i in range(60):
        ya = H * i / 60; yb = H * (i + 1) / 60
        rr = c['r_at'](0.5 * (ya + yb)) / R
        sh = 226 + int(10 * min(rr, 1.0))
        dr.rectangle([px0, PY(yb), px1, PY(ya)], fill=(sh, sh - 7, sh - 20, 255))

    # 主带
    dr.rectangle([px0, PY(c['y1']), px1, PY(c['y0'])], outline=(196, 186, 170), width=1)
    for yy, lab in ((c['y1'], '颈根'), (c['y0'], '足上')):
        dr.line([px0, PY(yy), px1, PY(yy)], fill=(190, 180, 164), width=1)
        dr.text((px1 - 30, PY(yy) - 15), lab, font=f_b, fill=(168, 158, 144))

    # 独占窗
    for lab, th, dw, oy0, oy1 in c['obs']:
        a, b = th - dw / 2, th + dw / 2
        # 跨 0 接缝的窗要拆两段画，否则 PX 折回后 xb<xa
        segs = [(a, b)]
        if a < 0: segs = [(a + TWO, TWO), (0.0, b)]
        elif b > TWO: segs = [(a, TWO), (0.0, b - TWO)]
        for sa, sb in segs:
            xa, xb = PX(sa), PX(sb)
            if xb <= xa + 1: continue
            self_draw(dr, xa, xb, c, H, lab, oy0, oy1, PY, f_b)


    # 名义均匀排布（红虚线）
    if c['avail'] < TWO - 0.01:
        for i in range(c['n_target']):
            tc = TWO * i / c['n_target'] + TWO / (2 * c['n_target'])
            # 横轴单位是弧度，纵轴是厘米——不能把 cm 乘到横向
            sx0 = (px1 - px0) / TWO
            rx = c['half'] * sx0
            ry = 0.42 * (c['y1'] - c['y0']) * (py1 - py0) / H
            xc = PX(tc); yc = 0.5 * (PY(c['y0']) + PY(c['y1']))
            dr.ellipse([xc - rx, yc - ry, xc + rx, yc + ry],
                       outline=(186, 92, 78, 230), width=(3 if c['clash'][i] else 1))
            if c['clash'][i]:
                dr.line([xc - rx * .62, yc - ry * .55, xc + rx * .62, yc + ry * .55],
                        fill=(186, 66, 52, 235), width=3)
                dr.line([xc + rx * .62, yc - ry * .55, xc - rx * .62, yc + ry * .55],
                        fill=(186, 66, 52, 235), width=3)

    # 避让排布（蓝实线）
    sx = (px1 - px0) / TWO; sy = (py1 - py0) / H
    rx = c['half'] * sx * 0.88
    ry = 0.40 * (c['y1'] - c['y0']) * sy
    yc = 0.5 * (PY(c['y0']) + PY(c['y1']))
    for k, tc in enumerate(c['cen']):
        xc = PX(tc)
        dr.ellipse([xc - rx, yc - ry, xc + rx, yc + ry],
                   fill=(232, 234, 240, 255), outline=(60, 78, 118), width=2)
        dr.text((xc - 4, yc - 8), str(k + 1), font=f_b, fill=(52, 66, 100))

    # 数据
    yy = ch - 88
    dr.text((24, yy), '名义容量 cap %d　有效 %.1f　可用弧 %.0f°　避让落 %d'
            % (c['cap_nom'], c['avail'] / TWO * c['cap_nom'], math.degrees(c['avail']), c['n_ok']),
            font=f_m, fill=(96, 88, 76))
    dr.text((24, yy + 22), '独占窗 %s' % ('、'.join('%s %.0f°' % (lab, math.degrees(dw))
                                            for lab, th, dw, _, _ in c['obs']) or '无'),
            font=f_b, fill=(140, 130, 118))
    ncl = sum(c['clash'])
    dr.text((24, yy + 42), '红虚线=名义均匀（打叉者被压 %d 个）　蓝实线=避让落 %d 个' % (ncl, c['n_ok']),
            font=f_b, fill=(150, 142, 130))
    return im


def main():
    cells = [cell(n) for n in SET]
    cols = 4; rows = math.ceil(len(cells) / cols)
    cw, ch = 470, 560
    TOP = 92
    W, Hh = cw * cols, TOP + ch * rows + 16
    sheet = Image.new('RGB', (W, Hh), (243, 240, 234))
    dr = ImageDraw.Draw(sheet)
    f_t = ImageFont.truetype(FB, 34); f_s = ImageFont.truetype(FR, 17)
    dr.text((26, 18), '附加体占位 · 开光避让（含委角）', font=f_t, fill=(44, 40, 34))
    dr.text((338, 34), 'Obstruction windows → 开光自己让开：cap 从「整圈均匀」降为「按可用弧分配」',
            font=f_s, fill=(118, 112, 102))
    dr.text((26, 62), '流、柄、耳是器形的物理事实，属天元。占住的那段弧不可布开光——'
                     '否则开光被压、纹饰断在接缝上', font=f_s, fill=(112, 106, 98))

    for i, c in enumerate(cells):
        r, q = divmod(i, cols)
        im = render(c, cw - 16, ch - 16)
        sheet.paste(im, (q * cw + 8, TOP + r * ch + 4))

    out = D / '附加体避让_十七台.png'
    sheet.save(out)
    print('out', out.name, sheet.size)

    tot_nom = sum(c['cap_nom'] for c in cells)
    tot_eff = sum(c['avail'] / TWO * c['cap_nom'] for c in cells)
    print('名义合计 %.0f → 有效合计 %.1f（降 %.0f%%）' % (tot_nom, tot_eff, (1 - tot_eff / tot_nom) * 100))
    for c in cells:
        print('  %-6s cap %d 可用 %.0f° 落 %d/%d' % (c['n'], c['cap_nom'],
              math.degrees(c['avail']), c['n_ok'], c['n_target']))


if __name__ == '__main__':
    main()
