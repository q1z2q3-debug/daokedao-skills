# -*- coding: utf-8 -*-
"""hulu_views.py · 葫芦瓶三视图（遵 playbook/orthographic-views）
三栏等分、长对正 / 高平齐 / 宽相等、粗实线轮廓、细实线带界、点画线轴线与七等分线。
名义为概念设定稿，不出公差、不出剖视。
"""
import sys, math, pathlib
sys.path.insert(0, 'scripts')
import numpy as np
import g6_gourd as G

H, D = G.H, 2 * G.R_REF
W_CM = G.W_CM
CX = 640          # 各视图中心 x（栏内）
SC = 8.90         # px / cm
BASE_Y = 700      # 底线
OUT = '葫芦_三视图.svg'

INK = '#2B2620'; THIN = '#6B6155'; AX = '#9A3B2E'; BLUE = '#2A5490'


def prof_pts(n=140):
    ys = np.linspace(0, H, n)
    return [(G.r_at(y), y) for y in ys]


def py(y):
    return BASE_Y - y * SC


def view_front(ox, label):
    o = [f'<g><text x="{ox}" y="100" font-size="13" letter-spacing="3" '
         f'fill="{INK}" text-anchor="middle">{label}</text>']
    o.append(f'<line x1="{ox}" y1="{py(0) + 8:.1f}" x2="{ox}" y2="{py(H) - 10:.1f}" '
             f'stroke="{AX}" stroke-width="0.8" stroke-dasharray="14 4 2 4"/>')
    for s in (-1, 1):
        pts = ' L'.join(f'{ox + s * r * SC:.1f},{py(y):.1f}' for r, y in prof_pts())
        o.append(f'<path d="M{pts}" fill="none" stroke="{INK}" stroke-width="2.1"/>')
    rb, rt = G.r_at(0), G.r_at(H)
    o.append(f'<line x1="{ox - rt * SC:.1f}" y1="{py(H):.1f}" x2="{ox + rt * SC:.1f}" '
             f'y2="{py(H):.1f}" stroke="{INK}" stroke-width="2.1"/>')
    o.append(f'<line x1="{ox - rb * SC:.1f}" y1="{py(0):.1f}" x2="{ox + rb * SC:.1f}" '
             f'y2="{py(0):.1f}" stroke="{INK}" stroke-width="2.1"/>')
    for y, nm in [(G.Y_FOOT, '足'), (G.Y_W0, '腰下'), (G.Y_W1, '腰上'),
                  (G.Y_S1, '上带止'), (G.Y_N1, '颈止')]:
        x0 = ox + G.r_at(y) * SC + 4
        o.append(f'<line x1="{x0:.1f}" y1="{py(y):.1f}" x2="{x0 + 34:.1f}" y2="{py(y):.1f}" '
                 f'stroke="{THIN}" stroke-width="0.7"/>')
        o.append(f'<circle cx="{x0:.1f}" cy="{py(y):.1f}" r="1.6" fill="{THIN}"/>')
        o.append(f'<text x="{x0 + 38:.1f}" y="{py(y) + 4:.1f}" font-size="10" fill="{THIN}">{nm} {y:.1f}</text>')
    o.append(f'<text x="{ox - 300}" y="{py(30):.1f}" font-size="11" fill="{BLUE}">H 60.0</text>')
    o.append(f'<line x1="{ox - 292}" y1="{py(0):.1f}" x2="{ox - 292}" y2="{py(H):.1f}" stroke="{BLUE}" '
             f'stroke-width="0.6" stroke-dasharray="3 3"/>')
    for yy in (0, H):
        o.append(f'<line x1="{ox - 296}" y1="{py(yy):.1f}" x2="{ox - 288}" y2="{py(yy):.1f}" stroke="{BLUE}" stroke-width="0.6"/>')
    o.append(f'<text x="{ox - 246}" y="{py(18.0) + 4:.1f}" font-size="11" fill="{BLUE}">腹 ⌀{2 * G.r_at(18.4):.1f}</text>')
    o.append(f'<text x="{ox - 246}" y="{py(36) + 4:.1f}" font-size="11" fill="{BLUE}">腰 ⌀{2 * G.r_at(36):.1f}</text>')
    o.append(f'<text x="{ox - 246}" y="{py(H) + 4:.1f}" font-size="11" fill="{BLUE}">口 ⌀{2 * G.r_at(H):.1f}</text>')
    o.append('</g>')
    return o


def view_top(ox, oy, label):
    """俯视：同心圆 + 七等分径向点画线（半径同为 SC，宽相等）"""
    o = [f'<g><text x="{ox}" y="100" font-size="13" letter-spacing="3" '
         f'fill="{INK}" text-anchor="middle">{label}</text>']
    cy = 396
    for r, w, dash in [(G.R_REF, 2.1, ''), (G.r_at(42), 0.8, '5 3'),
                       (G.r_at(36), 0.8, '5 3'), (G.r_at(H), 0.8, '5 3')]:
        o.append(f'<circle cx="{ox}" cy="{cy:.1f}" r="{r * SC:.1f}" fill="none" stroke="{INK if w > 1 else THIN}" '
                 f'stroke-width="{w}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')
    for k in range(7):
        a = -math.pi / 2 + k * 2 * math.pi / 7
        o.append(f'<line x1="{ox}" y1="{cy:.1f}" x2="{ox + G.R_REF * SC * math.cos(a):.1f}" '
                 f'y2="{cy + G.R_REF * SC * math.sin(a):.1f}" stroke="{AX}" stroke-width="0.7" '
                 f'stroke-dasharray="10 3 2 3"/>')
    o.append(f'<text x="{ox}" y="{cy + G.R_REF * SC + 22:.1f}" font-size="11" fill="{BLUE}" '
             f'text-anchor="middle">七等分 360°/7 = 51.43°</text>')
    o.append('</g>')
    return o


def main():
    Wpx, Hpx = 1600, 800
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wpx}" height="{Hpx}" viewBox="0 0 {Wpx} {Hpx}">',
         f'<rect width="{Wpx}" height="{Hpx}" fill="#F7F5EE"/>',
         f'<text x="30" y="40" font-size="19" letter-spacing="6" fill="{INK}">七 子 葫 芦 瓶 · 三 视 图</text>',
         f'<text x="30" y="62" font-size="11.5" fill="#7A7266">剖面由参考线描逐行实测（r/H 无量化），鼓度 下 1.12 / 上 0.94</text>',
         f'<line x1="30" y1="72" x2="{Wpx - 30}" y2="72" stroke="{BLUE}" stroke-width="1.4"/>']
    o += view_front(300, '正 視 圖  FRONT')
    o += view_front(780, '側 視 圖  SIDE（回转体，同形）')
    o += view_top(1230, 0, '俯 視 圖  TOP')
    # 三等关系
    o.append(f'<g stroke="{AX}" stroke-width="0.7" stroke-dasharray="8 4" opacity="0.75">'
             f'<line x1="300" y1="740" x2="780" y2="740"/></g>')
    o.append(f'<text x="540" y="734" font-size="10.5" fill="{AX}" text-anchor="middle">长对正 · 高平齐 · 宽相等</text>')
    o.append(f'<text x="30" y="{Hpx - 14}" font-size="10.5" fill="#8A8175">'
             f'概念设定稿 · 非工程图纸 · 不出公差与剖视 · 单文件零外链</text>')
    o.append('</svg>')
    pathlib.Path(OUT).write_text('\n'.join(o), encoding='utf-8')
    print(OUT, 'H %.1f  D %.1f  腰 %.1f  口 %.1f  底 %.1f' %
          (H, D, 2 * G.r_at(36), 2 * G.r_at(H), 2 * G.r_at(0)))


if __name__ == '__main__':
    main()
