"""audit —— 纹饰复刻的量化审计（通用）
三项硬指标：
  1. 保真 F：矢量化重渲染 vs 原图的 IoU（衡量矢量化有没有丢形）
  2. 结构 S：从原图反解开光个数 / 相对位置 / 相对尺寸，与装配布局逐项对
  3. 密度 D：墨覆盖率（ink/total），原图 vs 展开带，比值越接近 1 越"满"
用法：
  python3 audit.py image <png>                         # 单图墨覆盖率 + 空腔（开光）结构
  python3 audit.py fidelity <原图> <矢量化重渲染>        # IoU
  python3 audit.py compare <原图> <展开带>              # 密度比
"""
import sys
import numpy as np, cv2


def ink_of(im, thr=None, blur=5):
    if im.ndim == 3:
        im = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    im = cv2.GaussianBlur(im, (blur, blur), 0)
    t = cv2.threshold(im, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0] if thr is None else thr
    ink = (im < t).astype(np.uint8)
    if ink.mean() > 0.5:
        ink = 1 - ink
    return ink


def cavities(ink, min_frac=0.002):
    """反解开光：从图外 flood 背景，剩下的白块＝被墨包住的空腔（开光内/娃身处）"""
    h, w = ink.shape
    free = (1 - ink).astype(np.uint8)
    ff = free.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if ff[seed[1], seed[0]]:
            cv2.floodFill(ff, mask, seed, 0)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(ff, 8)
    out = []
    for i in range(1, n):
        a = stats[i, cv2.CC_STAT_AREA] / (h * w)
        if a < min_frac:
            continue
        x, y, ww, hh = stats[i, cv2.CC_STAT_LEFT], stats[i, cv2.CC_STAT_TOP], \
            stats[i, cv2.CC_STAT_WIDTH], stats[i, cv2.CC_STAT_HEIGHT]
        out.append(dict(a=round(a, 4), cx=round(cent[i][0] / w, 3), cy=round(cent[i][1] / h, 3),
                        w=round(ww / w, 3), h=round(hh / h, 3), ar=round(ww / max(hh, 1), 2)))
    out.sort(key=lambda r: -r['a'])
    return out


def report(img_path):
    im = cv2.imread(img_path)
    ink = ink_of(im)
    cov = ink.mean()
    print('墨覆盖率 %.4f   尺寸 %s' % (cov, im.shape[:2]))
    cv = cavities(ink)
    print('空腔（疑似开光内部）%d 个，面积比 ≥%.3f：' % (len(cv), 0.002))
    for i, c in enumerate(cv[:12]):
        print('  #%d a=%.4f 中心(%.3f,%.3f) 相对宽高(%.3f×%.3f) 宽高比 %.2f'
              % (i + 1, c['a'], c['cx'], c['cy'], c['w'], c['h'], c['ar']))
    return cov, cv


def fidelity(a_path, b_path):
    a = ink_of(cv2.imread(a_path))
    b = cv2.imread(b_path, 0)
    b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    b = (b < 128).astype(np.uint8)
    if b.mean() > 0.5:
        b = 1 - b
    inter = (a & b).sum(); uni = (a | b).sum()
    print('IoU %.4f   原图墨 %.4f  矢量墨 %.4f' % (inter / max(uni, 1), a.mean(), b.mean()))
    return inter / max(uni, 1)


def compare(a_path, b_path):
    a = ink_of(cv2.imread(a_path))
    b = ink_of(cv2.imread(b_path))
    print('原图墨 %.4f   展开带墨 %.4f   密度比 %.2f' % (a.mean(), b.mean(), b.mean() / max(a.mean(), 1e-6)))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'image':
        report(sys.argv[2])
    elif cmd == 'fidelity':
        fidelity(sys.argv[2], sys.argv[3])
    elif cmd == 'compare':
        compare(sys.argv[2], sys.argv[3])
