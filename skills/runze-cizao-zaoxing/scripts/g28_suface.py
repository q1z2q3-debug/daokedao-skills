# -*- coding: utf-8 -*-
"""g28 素面形制立体模型总览：按剖面直接渲染回转体（正交投影 + 法线光照），不贴纹饰。
用途：形制谱系的第一层证据 —— 只剩器形本身。
"""
import json
import ear_lib as E, lid_lib as LD, foot_lib as F, spout_lib as SP, glob, pathlib
import numpy as np, cv2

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


def load(name):
    p = D / (name + '_剖面.json')
    if not p.exists():
        p = D / (name.replace('瓶', '') + '_剖面.json')
    d = json.loads(p.read_text(encoding='utf-8'))
    a = np.array(d['pts'], float)
    return d, a[:, 0], a[:, 1]


# 有棱器：截面 r(θ)=r·(1+a·cos(nθ))。n 瓣数、a 相对瓣深。a<0.03 看不出来。
# 委角：方器四角向内凹。cv=角点凹进量/半径，cw=角两侧各占边长的比例
CORNER = {'委角方瓶': (0.155, 0.56), '委角长方炉': (0.135, 0.58), '委角方洗': (0.165, 0.56),
          '委角方盒': (0.145, 0.56), '委角方笔筒': (0.125, 0.54)}

SQUARE = {'委角方瓶': (4, 1.00), '委角长方炉': (4, 0.70), '委角方洗': (4, 1.00),
          '委角方盒': (4, 1.00), '委角方笔筒': (4, 1.00),
          '四方瓶': (4, 1.00), '六方瓶': (6, 1.00), '八方瓶': (8, 1.00),
          '方尊': (4, 1.00), '方罐': (4, 1.00), '扁方瓶': (4, 0.66)}
FLAT = {'扁瓶': 0.50, '抱月瓶': 0.40, '宝月瓶': 0.44, '扁壶': 0.44}
FLUTES = {'瓜棱瓶': (12, 0.055), '瓜棱壶': (12, 0.045), '菱花盘口瓶': (6, 0.050), '海棠瓶': (4, 0.075),
          '出戟尊': (4, 0.030), '棱纸槌瓶': (8, 0.050), '瓜棱罐': (14, 0.050),
          '棱腹瓶': (8, 0.045), '菊瓣瓶': (40, 0.026), '莲瓣瓶': (20, 0.034), '葵瓣口瓶': (8, 0.042), '莲瓣罐': (16, 0.040)}


def render(name, cw=430, ch=520, bg=(238, 234, 226), body=(226, 218, 200), ss=2, yaw=0.0, kz=1.0, corner=True):
    """正交投影渲染一台器，返回 BGR 图。ss=超采样倍数。"""
    d, ys, rs = load(name)
    if kz != 1.0:
        rs = rs * kz          # 侧视：厚度方向的轮廓就是 r*k
    H = float(ys.max()); Rm = float(rs.max())
    W_, Hh = cw * ss, ch * ss
    img = np.zeros((Hh, W_, 3), np.uint8); img[:] = bg
    # 画面缩放：留 12% 边
    pad = 0.13
    # 带盖器：盖坐在口上，画面高度必须按「器高 + 盖高 + 钮」算，否则盖顶出图被切
    _ld = LD.LID.get(name)
    _hext = 0.0
    if _ld:
        _ys = [p[0] for p in _ld['cp']]
        _hext = max(_ys)
        if _ld.get('knob'):
            _hext = max(_hext, _ld['knob'][0] + _ld['knob'][1])
    _hext += F.foot_heights(name)     # 足在器底之下，同样要算进画面高度
        # SP.heights 给的是附加体顶点的**绝对高度**；要减掉器高，才是"额外占用"。
    # 直接 max 会让 19.2cm 的流把 26cm 的壶塞进 46cm 画幅 → 壶整体缩掉一半
    _hext = max(_hext, max(0.0, SP.heights(name) - H))   # 流/柄要高出或低于本体，也要算进去
    # 横向：流的 out 会伸到 maxR 之外，画幅宽度必须按「腹半径 + 外伸」算，否则流被右边切掉
    _wsp = SP.SPOUT.get(name); _whd = SP.HANDLE.get(name)
    _wext = 0.0
    if _wsp:
        _wext = max(_wext, _wsp['out'] + _wsp['w2'] * 0.55)
    if _whd and _whd['kind'] != 'over':
        _wext = max(_wext, _whd['out'] + _whd['w'] * 0.55)
    sc = min((Hh * (1 - 2 * pad)) / (H + _hext), (W_ * (1 - 2 * pad)) / (2 * (Rm + _wext)))
    cx = W_ / 2.0
    # 器底在屏幕上要上移「足高」，否则足会顶到格子底边被切（pad 只保了器底以上的高度）
    y0 = Hh * (1 - pad) - F.foot_heights(name) * sc
    rp = np.gradient(rs, ys)                      # dr/dy
    # 剖面是分段直线，梯度在节点处跳变 → 逐行渲染会出现等距横条纹（伪影）
    for _ in range(3):
        rp = np.convolve(rp, np.array([0.25, 0.5, 0.25]), mode='same')
    L = np.array([-0.42, 0.52, 0.74]); L /= np.linalg.norm(L)
    V = np.array([0.0, 0.0, 1.0])
    Hv = L + V; Hv /= np.linalg.norm(Hv)

    X = (np.arange(W_) - cx) / sc                 # 屏幕 x → cm
    for syi in range(0, Hh):                      # 逐屏幕行反查器高，避免行间台阶
        y_i = (y0 - syi) / sc
        if y_i < ys[0] or y_i > ys[-1]:
            continue
        r_i = float(np.interp(y_i, ys, rs)); rpi = float(np.interp(y_i, ys, rp))
        yy0, yy1 = syi, syi + 1
        if r_i <= 1e-3:
            continue
        sq = SQUARE.get(name)
        if sq:
            # 方器：截面是正 n 边形（可扁）。θ 采样 → 前向映射 → 列深度缓冲，与有棱器同框架；
            # 区别只在 r(θ) 用多边形 r=w/cosψ，法线取「面法线」（整面恒定 → 正是方器的平光观感）
            ns, kk = sq
            # 方器必须整周采样并扣除 yaw：只采前半周、又不扣 yaw 的话，
            # 方器永远「一面正对」，棱线永不出现，看上去和圆器一模一样
            th = np.linspace(-np.pi, np.pi, max(3200, int(W_ * 3.4)))
            ang = th + yaw
            psi = (((ang + np.pi / ns) % (2 * np.pi / ns)) - np.pi / ns)
            rr = r_i / np.cos(psi)
            cn = CORNER.get(name) if corner else None
            if cn:
                # 角部向内凹成弧：面中不动，角点最深。p=0 面中，p=1 角点
                # 注意：绝不能写成 cv, cw = cn —— cw 是 render 的「画布宽」形参，
                # 一旦被覆成 0.55，末尾 cv2.resize(img,(cw,ch)) 直接崩
                cvk, cwk = cn
                p_ = np.abs(psi) / (np.pi / ns)
                t_ = np.clip((p_ - (1.0 - cwk)) / cwk, 0, 1)
            else:
                t_ = np.zeros_like(rr)
            if cn:
                rr = rr - cvk * r_i * (0.5 - 0.5 * np.cos(np.pi * t_))
            xc = rr * np.sin(ang); zc = kk * rr * np.cos(ang)
            cols = np.round(cx + xc * sc).astype(np.int64)
            ok = (cols >= 0) & (cols < W_)
            if not ok.any():
                continue
            cols, zc2, th2, rr2 = cols[ok], zc[ok], th[ok], rr[ok]
            t_ = t_[ok]                    # 角部凹陷量必须跟着 ok/order/keep 一起压缩，否则与 sh 长度不匹配
            order = np.lexsort((-zc2, cols))
            cols, zc2, th2, rr2 = cols[order], zc2[order], th2[order], rr2[order]
            t_ = t_[order]
            keep = np.ones(len(cols), bool); keep[1:] = cols[1:] != cols[:-1]
            cols, zc2, th2 = cols[keep], zc2[keep], th2[keep]
            t_ = t_[keep]
            fang = np.floor((th2 + np.pi / ns) / (2 * np.pi / ns)) * (2 * np.pi / ns)
            nv = np.stack([r_i * np.sin(fang), np.full_like(fang, -r_i * rpi * 0.42), r_i * np.cos(fang) / kk], 1)   # y 分量必须带 r 量纲，否则每行法线朝天、出横向亮带
            nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-9)
            lam = np.clip(nv @ L, 0, None) * (0.94 + 0.06 * np.cos(2 * th2))
            # 方器的棱：面内是平光，棱处必须有一条暗线，否则整面同色读作圆器
            psiK = ((th2 + yaw + np.pi / ns) % (2 * np.pi / ns)) - np.pi / ns
            ridge = np.abs(psiK) > (np.pi / ns) * 0.93
            lam = np.where(ridge, lam * 0.80, lam)
            spec = np.clip(nv @ Hv, 0, None) ** 8
            sh = 0.26 + 0.74 * lam + 0.22 * spec
            if cn is not None:
                # 角部凹弧的法线用「面法线」近似会退化成 0 → 一片死黑。
                # 委角的观感是「角变软、暗下去一档」，不是黑条：向 0.62 拉 55%
                tsh = t_ * (0.5 - 0.5 * np.cos(np.pi * t_))
                sh = sh + tsh * (0.62 - sh) * 0.55
            sh = np.clip(sh + 0.10 * np.clip((y_i / H - 0.55) / 0.45, 0, 1), 0, 1.35)
            cb = np.clip(np.array(body, float)[None, :] * sh[:, None], 0, 255).astype(np.uint8)
            for cc, cv_ in zip(cols, cb):
                img[syi, cc] = cv_
            continue
        nf, fa = FLUTES.get(name, (0, 0.0))
        if nf:
            # 真棱用「前向映射 + 列深度缓冲」：按 θ 采样 → 投到屏幕列 → 每列取最前的点。
            # 按 X 反解 θ 会在瓣谷处多解、边缘出重影；前向映射没有反解，天然无重影。
            th = np.linspace(-np.pi / 2, np.pi / 2, 1500)
            R = r_i * (1 + fa * np.cos(nf * th))
            Xc = R * np.sin(th); Zc = R * np.cos(th)     # 屏幕 x 用 sin、深度用 cos；反了只会画出右半
            cols = np.round(cx + Xc * sc).astype(np.int64)
            ok = (cols >= 0) & (cols < W_)
            if not ok.any():
                continue
            cols, Zc2, th2, R2, Xc2 = cols[ok], Zc[ok], th[ok], R[ok], Xc[ok]
            order = np.lexsort((-Zc2, cols))          # 同列取 z 最大（最靠前）
            cols, Zc2, th2, R2, Xc2 = cols[order], Zc2[order], th2[order], R2[order], Xc2[order]
            keep = np.ones(len(cols), bool); keep[1:] = cols[1:] != cols[:-1]
            cols, Zc2, th2, R2, Xc2 = cols[keep], Zc2[keep], th2[keep], R2[keep], Xc2[keep]
            nvec = np.stack([Xc2 / R2, np.full_like(Xc2, -rpi), Zc2 / R2], 1)
            nvec /= np.maximum(np.linalg.norm(nvec, axis=1, keepdims=True), 1e-9)
            lam = np.clip(nvec @ L, 0, None) * (0.72 + 0.28 * np.cos(nf * th2))
            spec = np.clip(nvec @ Hv, 0, None) ** 22 * (0.55 + 0.45 * np.cos(nf * th2))
            shade = 0.30 + 0.70 * lam + 0.55 * spec
            shade = np.clip(shade + 0.10 * np.clip((y_i / H - 0.55) / 0.45, 0, 1), 0, 1.35)
            colb = np.clip(np.array(body, float)[None, :] * shade[:, None], 0, 255).astype(np.uint8)
            for cc, cv_ in zip(cols, colb):          # 逐列写（列数 ≤ 屏宽，开销可控）
                img[syi, cc] = cv_
            continue
        else:
            kb = FLAT.get(name, 1.0)
            m = np.abs(X) <= r_i
            if not m.any():
                continue
            x = X[m]
            z = np.sqrt(np.maximum(r_i ** 2 - x ** 2, 0.0)) * kb
            # 椭圆截面法线：z 分量要除 k²，否则扁器会被照成圆的
            n = np.stack([x, np.full_like(x, -r_i * rpi), z / (kb * kb)], 1)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            lam = np.clip(n @ L, 0, None)
            spec = np.clip(n @ Hv, 0, None) ** 22
            mm = m
        # 边缘暗（轮廓) + 顶光
        shade = 0.30 + 0.70 * lam + 0.55 * spec
        top = 0.10 * np.clip((y_i / H - 0.55) / 0.45, 0, 1)   # 上端提亮
        shade = np.clip(shade + top, 0, 1.35)
        col = (np.array(body, float)[None, :] * shade[:, None])
        col = np.clip(col, 0, 255).astype(np.uint8)
        img[yy0:yy1, mm] = col
    # 口沿：椭圆开口（内壁暗）
    rtop = rs[-1]
    if rtop > 0:
        cy = y0 - H * sc
        kb = FLAT.get(name, 1.0)
        aa = rtop * sc; bb = max(rtop * 0.30 * sc * kb, 2)
        sqh = SQUARE.get(name)
        if sqh:
            # 方器口是方口：按 n 边形画口沿，不能用椭圆
            ns_, kk_ = sqh
            def _poly(rx, rz, dy=0.0):
                pts = []
                for m in range(ns_):
                    ang = m * 2 * np.pi / ns_ + np.pi / ns_   # 顶点落在对角方向，投影半宽才等于面半宽
                    pts.append([int(cx + rx * np.sin(ang)), int(round(cy + dy + rz * np.cos(ang)))])
                return np.array(pts, np.int32)
            # 方口沿：正视投影就是一条水平薄条，画多边形会往外撇成"帽檐"，直接矩形
            bbs = max(aa * 0.055, 1.6 * ss)
            x_l, x_r = int(round(cx - aa * 0.96)), int(round(cx + aa * 0.96))
            y_t, y_b = int(round(cy - bbs)), int(round(cy + bbs))
            cv2.rectangle(img, (x_l, y_t), (x_r, y_b), (200, 192, 174), -1)
            cv2.line(img, (x_l, y_t), (x_r, y_t), (240, 234, 218), max(1, ss))      # 上沿受光
            cv2.line(img, (x_l, y_b), (x_r, y_b), (128, 121, 108), max(1, ss))      # 下沿背光
            cv2.line(img, (x_l, y_t + max(1, ss)), (x_r, y_t + max(1, ss)), (150, 143, 129), max(1, ss))  # 内壁一道暗
        else:
            cv2.ellipse(img, (int(cx), int(round(cy))), (int(aa), int(bb)), 0, 0, 360, (150, 142, 128), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(cx), int(round(cy))), (int(aa), int(bb)), 0, 0, 180, (100, 94, 84), max(1, ss), cv2.LINE_AA)
            cv2.ellipse(img, (int(cx), int(round(cy + bb * 0.75))), (int(aa * 0.93), int(bb * 0.93)), 0, 0, 360, (168, 160, 146), -1, cv2.LINE_AA)
    # 底部投影
    rb = rs[np.argmin(np.abs(ys - ys[np.argmax(rs[:max(2, len(rs)//6)] > 0.6 * Rm)]))]
    sh = np.zeros((Hh, W_, 3), np.uint8)
    kbs = FLAT.get(name, 1.0)
    sqs = SQUARE.get(name)
    if sqs:
        # 方器的影子也是方的：顶点落在对角方向，与口沿同一套角位；
        # 用椭圆会在方器脚边留下一圈圆弧，读作「器是圆的」
        ns_, kk_ = sqs
        rx_ = Rm * sc * 0.92 * 1.02; rz_ = max(2.0, Rm * sc * 0.12 * kk_)
        pts_ = [[int(round(cx + rx_ * np.sin(t))), int(round(y0 + 4 * ss + rz_ * np.cos(t)))]
                for t in (np.arange(ns_) * 2 * np.pi / ns_ + np.pi / ns_)]
        cv2.fillPoly(sh, [np.array(pts_, np.int32)], (255, 255, 255), cv2.LINE_AA)
    else:
        cv2.ellipse(sh, (int(cx), int(y0 + 4 * ss)), (int(Rm * sc * 0.92), max(2, int(Rm * sc * 0.12 * kbs))),
                    0, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
    sh = cv2.GaussianBlur(sh, (0, 0), 6 * ss).astype(float) / 255.0
    # 阴影只许压暗：原来用 img*(1-a) + 120*a 的混合式，120 比器底暗部（~60）还亮，
    # 叠上去反而把暗部提亮 → 器底出现"浅色椭圆环"。改成纯乘，任何基底都只会更暗。
    img = np.clip(img.astype(float) * (1 - 0.30 * sh[..., :1]), 0, 255).astype(np.uint8)
    # 盖：坐在口上，压在口沿之上（顺序：器身 → 口沿 → 盖 → 耳）
    ld = LD.LID.get(name)
    if ld:
        LD.render_lid(img, cx, y0 - H * sc, sc, ss, ld)
    # 足：从器底往下走，画在底影之后（足踩在地上，压住影子）
    ft = F.FOOT.get(name)
    if ft:
        F.render_feet(img, cx, y0, sc, ss, ft, body)
    # 耳：附加体，屏幕空间补画（器身/口沿都已就位）
    er = E.EAR.get(name)
    if er:
        E.draw(img, name, cx, y0, sc, ss, ys, rs, er)
    # 流与柄：第四类附加体（锥管 + 环带），最后画 —— 它们从器身伸出去，压在最上层
    if SP.HANDLE.get(name):
        SP.render_handle(img, name, cx, y0, sc, ss, ys, rs, body)
    if SP.SPOUT.get(name):
        SP.render_spout(img, name, cx, y0, sc, ss, ys, rs, body)
    img = cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA)
    return img, d


def main():
    cols = 7; rows = (len(ORDER) + cols - 1) // cols
    cw, ch = 360, 440
    TW, TH = cols * cw, rows * (ch + 62) + 108
    canvas = np.zeros((TH, TW, 3), np.uint8); canvas[:] = (247, 245, 240)
    from PIL import Image, ImageDraw, ImageFont
    FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
    FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    import os
    FR = FR if os.path.exists(FR) else FB
    f_t = ImageFont.truetype(FB, 40); f_s = ImageFont.truetype(FR, 19)
    f_n = ImageFont.truetype(FB, 21); f_m = ImageFont.truetype(FR, 12)
    LABS = []
    _head = (f_t, f_s)
    for k, name in enumerate(ORDER):
        r, c = divmod(k, cols)
        img, d = render(name, cw, ch, yaw=(0.73 if name in SQUARE else 0.0))
        x0 = c * cw; y0 = 96 + r * (ch + 62)
        canvas[y0:y0 + ch, x0:x0 + cw] = img
        LABS.append((x0, y0, SHORT.get(name, name), d, name))
        # 竖分隔细线
        if c:
            cv2.line(canvas, (x0, y0 + 16), (x0, y0 + ch - 6), (232, 228, 218), 1)
        if r:
            cv2.line(canvas, (x0 + 20, y0 - 8), (x0 + cw - 20, y0 - 8), (234, 230, 221), 1)
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(pil)
    dr.text((30, 14), '素面形制 · 立体模型', font=f_t, fill=(48, 46, 42))
    dr.text((412, 34), 'Shape only — 82 forms · 12 fluted · 7 squared · 4 flat · 6 eared · 3 lidded · 3 footed · 7 spouted', font=f_s, fill=(120, 114, 104))
    dr.text((30, 64), '82 台器 · 40 回转 · 12 有棱 · 12 方（内含 5 委角） · 4 扁 · 6 带耳 · 3 带盖 · 3 多足 · 7 带流柄（附加体四类齐）', font=f_s, fill=(110, 104, 96))
    for x0, y0, lab, d, nm in LABS:
        dr.text((x0 + 26, y0 + ch + 12), lab, font=f_n, fill=(44, 42, 38))
        fl = FLUTES.get(nm)
        dr.text((x0 + 26, y0 + ch + 38), 'H%.1f  D%.1f  rim%.1f  base%.1f' % (d['H'], d['D'], d['rim'], d['base'])
                + ('  棱 %d×%.2f' % fl if fl else '')
                + ('  扁 k%.2f' % FLAT[nm] if nm in FLAT else '')
                + ('  %d 边%s' % (SQUARE[nm][0], '·扁' if SQUARE[nm][1] < 0.9 else '') if nm in SQUARE else ''),
                font=f_m, fill=(128, 122, 112))
    canvas = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    out = D / '素面形制立体_82台.png'
    cv2.imwrite(str(out), canvas)
    print('out', out, canvas.shape)


if __name__ == '__main__':
    main()
