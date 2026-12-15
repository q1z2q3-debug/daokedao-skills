# -*- coding: utf-8 -*-
"""g30 拓扑线图：只画经纬线（wireframe），不填色。
经线 = 母线绕轴一圈（24 条），纬线 = 水平切片（36 圈）。
按段中点深度排序后逐段绘制 → 远淡近深，旋转时有前后感。
圆器 / 有棱器 / 方器共用同一套点函数 pt(θ, y)。
"""
import json, pathlib
import numpy as np, cv2
import ear_lib as E, lid_lib as LD, foot_lib as F, spout_lib as SP
from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path('/home/user/Doubao/chats/38459349869194242')
ORDER = [
         '天球', '葫芦', '梅瓶', '玉壶春瓶', '花觚', '蒜头瓶', '瓜棱瓶', '菱花盘口瓶', '海棠瓶', '出戟尊', '棱纸槌瓶', '瓜棱罐', '棱腹瓶', '菊瓣瓶', '莲瓣瓶', '葵瓣口瓶', '莲瓣罐', '苹果尊', '太白尊', '橄榄瓶', '观音瓶', '凤尾尊', '弦纹瓶', '纸槌瓶', '棒槌瓶', '油锤瓶', '鸡腿瓶', '胆瓶', '笔筒', '大缸', '将军罐', '壮罐', '灯笼瓶', '盘口瓶', '洗口瓶', '直颈瓶', '长颈瓶', '牛头尊', '鱼篓尊', '石榴尊', '琵琶尊', '双陆尊', '甘露瓶', '藏草瓶', '无挡尊', '莱菔尊', '萝卜瓶', '扁瓶', '抱月瓶', '宝月瓶', '扁壶', '四方瓶', '六方瓶', '八方瓶', '方尊', '方罐', '扁方瓶',
         '贯耳瓶', '双耳瓶', '螭耳瓶', '象耳瓶', '铺首衔环瓶', '抱月瓶·双耳',
         '将军罐·带盖', '壮罐·带盖', '甘露瓶·带盖',
         '三足炉', '四足方炉', '三足冲耳炉', '高足杯',
         '瓜棱壶', '执壶', '注子', '提梁壶', '军持', '凤首壶', '鸡首壶',
         '委角方瓶', '委角长方炉', '委角方洗', '委角方盒', '委角方笔筒']
SHORT = {'天球': '天球瓶', '瓜棱瓶': '瓜棱瓶', '葫芦': '葫芦瓶', '苹果尊': '苹果尊', '太白尊': '太白尊',
         '梅瓶': '梅瓶', '橄榄瓶': '橄榄瓶', '观音瓶': '观音瓶', '凤尾尊': '凤尾尊', '弦纹瓶': '弦纹瓶',
         '纸槌瓶': '纸槌瓶', '棒槌瓶': '棒槌瓶', '油锤瓶': '油锤瓶', '鸡腿瓶': '鸡腿瓶', '胆瓶': '胆瓶',
         '玉壶春瓶': '玉壶春', '蒜头瓶': '蒜头瓶', '花觚': '花觚', '笔筒': '笔筒', '大缸': '大缸',
         '菱花盘口瓶': '菱花盘口', '海棠瓶': '海棠瓶', '出戟尊': '出戟尊',
         '棱纸槌瓶': '棱纸槌', '瓜棱罐': '瓜棱罐', '棱腹瓶': '棱腹瓶',
         '四方瓶': '四方瓶', '六方瓶': '六方瓶', '八方瓶': '八方瓶',
         '方尊': '方尊', '方罐': '方罐', '扁方瓶': '扁方瓶'}
FLAT = {'扁瓶': 0.50, '抱月瓶': 0.40, '宝月瓶': 0.44, '扁壶': 0.44}
FLUTE = {'瓜棱瓶': (12, 0.055), '瓜棱壶': (12, 0.045), '菱花盘口瓶': (6, 0.050), '海棠瓶': (4, 0.075),
         '出戟尊': (4, 0.030), '棱纸槌瓶': (8, 0.050), '瓜棱罐': (14, 0.050), '棱腹瓶': (8, 0.045), '菊瓣瓶': (40, 0.026), '莲瓣瓶': (20, 0.034), '葵瓣口瓶': (8, 0.042), '莲瓣罐': (16, 0.040)}
CORNER = {'委角方瓶': (0.155, 0.56), '委角长方炉': (0.135, 0.58), '委角方洗': (0.165, 0.56),
          '委角方盒': (0.145, 0.56), '委角方笔筒': (0.125, 0.54)}
SQUARE = {'委角方瓶': (4, 1.00), '委角长方炉': (4, 0.70), '委角方洗': (4, 1.00),
          '委角方盒': (4, 1.00), '委角方笔筒': (4, 1.00),
          '四方瓶': (4, 1.00), '六方瓶': (6, 1.00), '八方瓶': (8, 1.00),
          '方尊': (4, 1.00), '方罐': (4, 1.00), '扁方瓶': (4, 0.66)}

INK = np.array([44, 40, 35], float)      # 近处线（深）
PALE = np.array([196, 190, 178], float)  # 远处线（淡）


def load(name):
    p = D / (name + '_剖面.json')
    if not p.exists():
        p = D / (name.replace('瓶', '') + '_剖面.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    a = np.array(d['pts'], float)
    return d, a[:, 0], a[:, 1]


def wire(name, cw=360, ch=440, yaw=0.30, pitch=-0.16, ntheta=16, ny=22, nseg=64):
    d, ys, rs = load(name)
    H = float(ys.max()); Rm = float(rs.max())
    if FLAT.get(name, 1.0) < 0.9:      # 扁器：正视看不出进深，必须斜到 55° 才见厚薄
        yaw = 0.96
    sq = SQUARE.get(name); fl = FLUTE.get(name)
    # 经线必须落在棱脊/顶点上，否则棱被平均掉看不出
    if sq:
        ntheta = min(32, max(12, sq[0] * 4))
    elif fl:
        nf = fl[0]
        ntheta = min(48, nf if nf > 24 else (nf * 2 if nf >= 8 else nf * 4))
    # 纬线 θ 采样必须够密，否则棱脊被采成锯齿毛刺；但要有上限，40 瓣×10 会把器画成全黑
    nseg = max(nseg, min(300, fl[0] * 8)) if fl else (max(nseg, min(300, sq[0] * 12)) if sq else nseg)

    def r_at(y):
        return float(np.interp(y, ys, rs))

    def pt(th, y):
        r = r_at(y)
        if sq:
            ns, kk = sq
            tw = 2 * np.pi / ns
            psi = ((th + np.pi / ns) % tw + tw) % tw - np.pi / ns
            rr = r / max(np.cos(psi), 1e-6)
            cn = CORNER.get(name)          # 委角：角部往内凹，剖面上看不出来
            if cn:
                p_ = abs(psi) / (np.pi / ns)
                t_ = float(np.clip((p_ - (1 - cn[1])) / cn[1], 0, 1))
                rr -= cn[0] * r * (0.5 - 0.5 * np.cos(np.pi * t_))
            return rr * np.sin(th), y, kk * rr * np.cos(th)
        if fl:
            nf, fa = fl
            R = r * (1 + fa * np.cos(nf * th))
            return R * np.sin(th), y, R * np.cos(th)
        return r * np.sin(th), y, r * np.cos(th) * FLAT.get(name, 1.0)

    S = 2  # 超采样
    W_, Hh = cw * S, ch * S
    img = np.full((Hh, W_, 3), (247, 245, 240), np.uint8)
    pad = 0.13
    _ld = LD.LID.get(name)
    _hext = 0.0
    if _ld:
        _hext = max(p[0] for p in _ld['cp'])
        if _ld.get('knob'):
            _hext = max(_hext, _ld['knob'][0] + _ld['knob'][1])
    _hext += F.foot_heights(name)
        # SP.heights 给的是附加体顶点的**绝对高度**；要减掉器高，才是"额外占用"。
    # 直接 max 会让 19.2cm 的流把 26cm 的壶塞进 46cm 画幅 → 壶整体缩掉一半
    _hext = max(_hext, max(0.0, SP.heights(name) - H))
    _wsp = SP.SPOUT.get(name); _whd = SP.HANDLE.get(name)
    _wext = 0.0
    if _wsp:
        _wext = max(_wext, _wsp['out'] + _wsp['w2'] * 0.6)
    if _whd and _whd['kind'] != 'over':
        _wext = max(_wext, _whd['out'] + _whd['w'] * 0.6)
    sc = min(Hh * (1 - 2 * pad) / (H + _hext), W_ * (1 - 2 * pad) / (2 * (Rm + _wext)))
    cx = W_ / 2.0; y0 = Hh * (1 - pad) - F.foot_heights(name) * sc
    cy = y0 - H * sc / 2.0
    ca, sa = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)

    def proj(x, y, z):
        x1 = x * ca + z * sa
        z1 = -x * sa + z * ca
        y2 = (y - H / 2) * cp - z1 * sp
        z2 = (y - H / 2) * sp + z1 * cp
        return cx + x1 * sc, cy - y2 * sc, z2

    segs = []
    # 经线
    ths = np.linspace(0, 2 * np.pi, ntheta, endpoint=False)
    yv = np.linspace(0, H, nseg)
    nper = 1
    if sq: nper = max(1, ntheta // sq[0])
    elif fl: nper = max(1, ntheta // fl[0])
    for ia, th in enumerate(ths):
        ridge = (nper > 1 and ia % nper == 0)   # 落在棱脊/顶点上的经线 → 结构线
        P = [proj(*pt(th, y)) for y in yv]
        for k in range(len(P) - 1):
            segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], ridge, False))
    # 纬线
    thv = np.linspace(0, 2 * np.pi, nseg, endpoint=True)
    for y in np.linspace(0.004 * H, H * 0.996, ny):
        P = [proj(*pt(th, y)) for th in thv]
        for k in range(len(P) - 1):
            segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], False, False))
    # 耳：附加体，按 3D 折线投影进来（ridge=True 加深，耳是结构线不是装饰线）
    er = E.EAR.get(name)
    if er:
        for poly in E.wire_polys(name, ys, rs, er):
            P = [proj(*p3) for p3 in poly]
            for k in range(len(P) - 1):
                segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], True, True))
    _ft = F.FOOT.get(name)
    if _ft:
        for poly in F.wire_polys(name, ys, rs, _ft):
            P = [proj(*p3) for p3 in poly]
            for k in range(len(P) - 1):
                segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], False, False))
    if _ld:
        for poly in LD.wire_polys(name, ys, rs, _ld):
            P = [proj(*p3) for p3 in poly]
            for k in range(len(P) - 1):
                segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], True, False))
    if SP.SPOUT.get(name) or SP.HANDLE.get(name):
        for poly in SP.wire_polys(name, ys, rs):
            P = [proj(*p3) for p3 in poly]
            for k in range(len(P) - 1):
                segs.append(((P[k][2] + P[k + 1][2]) / 2, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1], True, True))
    segs.sort(key=lambda s: s[0])
    zmin, zmax = segs[0][0], segs[-1][0]
    zr = max(zmax - zmin, 1e-6)
    for zc, x1, y1_, x2, y2_, ridge, is_ear in segs:
        t = (zc - zmin) / zr
        # 耳是附加体、且贴在 z≈0 的中性深度上，纯按深度着色会淡到看不见 → 给底 0.34
        t = min(1.0, (t ** 2.0) + (0.42 if ridge else 0.0) + (0.34 if is_ear else 0.0))
        col = tuple(int(PALE[i] + (INK[i] - PALE[i]) * t) for i in range(3))
        cv2.line(img, (int(round(x1)), int(round(y1_))), (int(round(x2)), int(round(y2_))), col,
                 S + 1, cv2.LINE_AA)
    # 附加体（耳/盖/足/流/柄）再重描一遍：它们常落在器身轮廓之内，会被几十条纬线淹没。
    # 只加重"版"、不改线宽比例 —— 加宽会让小图上糊成实块。
    for zc, x1, y1_, x2, y2_, ridge, is_ear in segs:
        if not is_ear:
            continue
        cv2.line(img, (int(round(x1)), int(round(y1_))), (int(round(x2)), int(round(y2_))), INK,
                 max(2, S), cv2.LINE_AA)
    img = cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA)
    return img, d


def main():
    cols = 7; rows = (len(ORDER) + cols - 1) // cols
    cw, ch = 360, 440
    TW, TH = cols * cw, rows * (ch + 52) + 112
    canvas = np.full((TH, TW, 3), (250, 248, 243), np.uint8)
    labs = []
    for k, name in enumerate(ORDER):
        r, c = divmod(k, cols)
        img, d = wire(name, cw, ch)
        x0 = c * cw; y0 = 104 + r * (ch + 52)
        canvas[y0:y0 + ch, x0:x0 + cw] = img
        labs.append((x0, y0, SHORT.get(name, name), d, name))
        if c:
            cv2.line(canvas, (x0, y0 + 14), (x0, y0 + ch - 8), (236, 232, 222), 1)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    dr = ImageDraw.Draw(pil)
    FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
    FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    f_t = ImageFont.truetype(FB, 40); f_s = ImageFont.truetype(FR, 19)
    f_n = ImageFont.truetype(FB, 21); f_m = ImageFont.truetype(FR, 12)
    dr.text((30, 14), '拓扑线图 · 70 台（6 带耳 · 3 带盖 · 3 多足）', font=f_t, fill=(48, 46, 42))
    dr.text((360, 32), 'Topology wireframe — meridians × parallels, depth-sorted', font=f_s, fill=(120, 114, 104))
    dr.text((30, 64), '24 条经线 × 34 圈纬线 · 按段中心深度排序 → 远淡近深 · 无填充、无贴图', font=f_s, fill=(110, 104, 96))
    for x0, y0, lab, d, nm in labs:
        dr.text((x0 + 22, y0 + ch + 8), lab, font=f_n, fill=(44, 42, 38))
        tag = ('  棱 %d×%.2f' % FLUTE[nm] if nm in FLUTE else '') + \
              ('  方 %d 边%s' % (SQUARE[nm][0], '·扁' if SQUARE[nm][1] < 0.9 else '') if nm in SQUARE else '')
        dr.text((x0 + 22, y0 + ch + 34), 'H%.1f  D%.1f%s' % (d['H'], d['D'], tag), font=f_m, fill=(128, 122, 112))
    canvas = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    out = D / '拓扑线图_82台.png'
    cv2.imwrite(str(out), canvas)
    print('out', out, canvas.shape)


if __name__ == '__main__':
    main()
