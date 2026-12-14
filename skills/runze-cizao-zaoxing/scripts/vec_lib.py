"""vec_lib —— 从矢量化纹饰图里抽组件（通用第二步）
把 potrace 结果按连通域拆成：叶（中小闭合形）、开光（大窄高形）、藤（细长笔画骨架）
输出 json：叶轮廓（归一化单位高）、开光轮廓、藤骨架采样点
用法：python3 vec_lib.py vec/青花葫芦娃.png vec/青花葫芦娃.lib.json
"""
import sys, json
import numpy as np, cv2


def norm_contour(cnt, pts=64):
    c = cnt.reshape(-1, 2).astype(np.float64)
    m = c.mean(0)
    c = c - m
    # 按长边归一化到 1
    s = max(np.abs(c).max(), 1e-6)
    c = c / s
    # 等弧长重采样到 pts 点
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]
    t = np.linspace(0, d[-1], pts, endpoint=False)
    cc = np.vstack([c, c[:1]])
    out = np.c_[np.interp(t, d, cc[:, 0]), np.interp(t, d, cc[:, 1])]
    return out


def build(png, out):
    im = cv2.imread(png, 0)
    H, W = im.shape
    ink = (im < 128).astype(np.uint8)
    total = ink.sum()
    cnts, _ = cv2.findContours(ink, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    leaves, gourds, vines = [], [], []
    for c in cnts:
        a = cv2.contourArea(c)
        if a < total * 0.0004:
            continue
        x, y, w, h = cv2.boundingRect(c)
        peri = cv2.arcLength(c, True)
        ar = w / max(h, 1)
        solidity = a / max(w * h, 1)
        rec = {'a': a / total, 'ar': ar, 'sol': solidity, 'c': norm_contour(c).tolist()}
        if a / total > 0.030 and 0.30 < ar < 0.85 and solidity > 0.62:
            gourds.append(rec)                     # 葫芦开光：大、竖长、较实
        elif 0.0012 < a / total < 0.012 and 0.45 < ar < 2.4:
            leaves.append(rec)                     # 叶 / 小葫芦
        elif 0.0004 < a / total < 0.004 and (ar > 2.2 or ar < 0.45):
            vines.append(rec)                      # 细长笔画
    leaves.sort(key=lambda r: -r['a'])
    gourds.sort(key=lambda r: -r['a'])
    vines.sort(key=lambda r: -r['a'])
    # 叶去重：按 ar 分桶，每桶取面积最大的两个，保证形态多样
    buckets = {}
    for r in leaves:
        k = round(np.log2(r['ar']) * 2) / 2
        buckets.setdefault(k, []).append(r)
    pick = []
    for k in sorted(buckets):
        pick += buckets[k][:3]
    pick = pick[:16]
    json.dump({'leaves': pick, 'gourds': gourds[:4], 'vines': vines[:10],
               'src': png, 'wh': [W, H]}, open(out, 'w'))
    print('leaf %d (from %d)  gourd %d  vine %d  → %s' % (len(pick), len(leaves), len(gourds), len(vines), out))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
