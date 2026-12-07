# -*- coding: utf-8 -*-
"""图二批量渲图 + 总览目检 + 单张放大。

    # 整批：渲 760 宽 PNG，拼 2×N 总览（每图 760×540，附 16px 间隔）
    python3 render_check.py --dir assets/fig --keys lj182b-bu-yan-chu,lj183b-bu-xian-jian --out /tmp/sheet.png

    # 只渲不拼（逐张目检用大图）
    python3 render_check.py --dir assets/fig --keys lj191b-xi-sheng --out /tmp/one.png --cols 1 --zoom 1140

    输出：总览 PNG 路径 + 每张 PNG 路径，供 Read 目检。
"""
import argparse
import os
import tempfile

import cairosvg
from PIL import Image


def render(svg_dir, keys, zoom=760, tmp=None):
    tmp = tmp or tempfile.mkdtemp(prefix="yilifig_")
    out = []
    for k in keys:
        src = os.path.join(svg_dir, k + ".svg")
        if not os.path.exists(src):
            raise SystemExit(f"缺图：{src}")
        dst = os.path.join(tmp, k + ".png")
        cairosvg.svg2png(url=src, write_to=dst, output_width=zoom)
        out.append(dst)
    return out, tmp


def sheet(pngs, out, cols=2, w=760, h=540, gap=16):
    rows = (len(pngs) + cols - 1) // cols
    canvas = Image.new("RGB", (w * cols + 30 * (cols - 1), (h + gap) * rows + gap), "white")
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h))
        canvas.paste(im, ((i % cols) * (w + 30), (i // cols) * (h + gap) + gap))
    canvas.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="SVG 目录，如 assets/fig")
    ap.add_argument("--keys", required=True, help="逗号分隔的键，不含 .svg")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--zoom", type=int, default=760)
    a = ap.parse_args()
    keys = [k.strip() for k in a.keys.split(",") if k.strip()]
    pngs, tmp = render(a.dir, keys, a.zoom, os.path.dirname(os.path.abspath(a.out)))
    if len(pngs) == 1:
        Image.open(pngs[0]).save(a.out)
        print(a.out)
        return
    print(sheet(pngs, a.out, a.cols))
    print("png:", " ".join(pngs))


if __name__ == "__main__":
    main()
