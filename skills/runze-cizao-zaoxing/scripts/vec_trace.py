"""vec_trace —— 位图纹饰 → 矢量（通用第一步）
任何参考图（线描 / 青花块面 / 照片）→ 分层二值 → potrace 曲线 → SVG → 无损放大 PNG
用法：python3 vec_trace.py in.png out.svg [--scale 4] [--thr auto|浮点] [--min 18]
输出同时在 out.png（默认 width 3072）
"""
import sys, argparse
import numpy as np, cv2, potrace, cairosvg


def trace(src, scale=4, thr=None, min_area=18, out_svg='out.svg', out_png='out.png', png_w=3072):
    im = cv2.imread(src)
    if im is None:
        raise SystemExit('cannot read %s' % src)
    h, w = im.shape[:2]
    big = cv2.resize(im, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (5, 5), 0)
    t = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0] if thr is None else float(thr)
    ink = (g < t).astype(np.uint8)
    if ink.mean() > 0.5:            # 极性自动：墨不应超过半幅
        ink = 1 - ink
    # 去小连通域（噪点 / JPEG 脏边）
    n, lab, stats, _ = cv2.connectedComponentsWithStats(ink, 8)
    keep = np.zeros_like(ink)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= min_area * scale * scale / 16:
            keep[lab == i] = 1
    ink = keep
    bmp = potrace.Bitmap(ink.astype(bool))
    path = bmp.trace(turdsize=max(2, 4 * scale // 4), alphamax=1.0, opticurve=True, opttolerance=0.2)

    d = []
    for curve in path.curves:
        p = curve.start_point
        d.append('M%.2f %.2f' % (p.x, p.y))
        for seg in curve.segments:
            if seg.is_corner:
                c = seg.c
                d.append('L%.2f %.2f L%.2f %.2f' % (c.x, c.y, seg.end_point.x, seg.end_point.y))
            else:
                d.append('C%.2f %.2f %.2f %.2f %.2f %.2f' % (
                    seg.c1.x, seg.c1.y, seg.c2.x, seg.c2.y, seg.end_point.x, seg.end_point.y))
        d.append('Z')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
           '<rect width="100%%" height="100%%" fill="#111"/>'
           '<path d="%s" fill="#fff" fill-rule="evenodd"/></svg>') % (
        big.shape[1], big.shape[0], big.shape[1], big.shape[0], ' '.join(d))
    open(out_svg, 'w', encoding='utf-8').write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out_png, output_width=png_w)
    print('curves %d  node %d  thr %.1f  → %s / %s' % (len(path.curves), sum(len(c.segments) for c in path.curves), t, out_svg, out_png))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('svg')
    ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--thr', default='auto')
    ap.add_argument('--min', type=int, default=18)
    ap.add_argument('--png', default=None)
    a = ap.parse_args()
    trace(a.src, a.scale, None if a.thr == 'auto' else a.thr, a.min,
          a.svg, a.png or a.svg.replace('.svg', '.png'))
