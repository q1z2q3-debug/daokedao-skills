#!/usr/bin/env python3
"""Generate deterministic SVGs for the cup and channel models."""

from __future__ import annotations

import argparse
from pathlib import Path

from sancai_svg import (
    cup_oblique_svg,
    cup_svg,
    fusion_svg,
    pipe_svg,
    pipe_three_view_svg,
    pipe_wall_series_svg,
    teacup_svg,
    three_view_svg,
)

ROOT = Path(__file__).resolve().parent
DEFAULT_DIR = ROOT / "examples"


PREVIEW = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>三才五蕴 · 杯与管（三视图与壁厚）</title>
<style>
  body { margin: 0; padding: 28px 18px 40px; background: #f7f3ea; color: #26231f;
         font-family: "Noto Serif CJK SC", "Songti SC", serif; }
  main { max-width: 1180px; margin: 0 auto; }
  .eyebrow { font: 12px/1.4 "Noto Sans CJK SC", "PingFang SC", sans-serif;
             letter-spacing: .14em; color: #8a5a3f; }
  h1 { margin: 8px 0 8px; font-size: 32px; line-height: 1.3; }
  .lede { max-width: 900px; margin: 0 0 22px; font-size: 16px; line-height: 1.9; color: #5f584e; }
  .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; align-items: start; }
  figure { min-width: 0; margin: 0; background: #fffdf8;
           border: 1px solid #ddd3c2; border-radius: 14px; padding: 12px; }
  figure.wide { grid-column: 1 / -1; }
  img { width: 100%; height: auto; display: block; border-radius: 8px; }
  figcaption { margin-top: 8px; font-size: 13px; line-height: 1.7; color: #5f584e; }
  @media (max-width: 960px) { .grid { grid-template-columns: 1fr; } }
  .note { margin-top: 18px; padding: 12px 14px; background: #efe8db;
          border-left: 3px solid #3f6f6a; font-size: 13px; line-height: 1.8; color: #4f4a42; }
</style>
</head>
<body>
<main>
  <div class="eyebrow">三才五蕴 · 模型配图</div>
  <h1>杯四瓣，管五瓣：平面、立体、三视图与壁厚</h1>
  <p class="lede">平面版保留；斜视版看杯口、内壁与杯底；陶瓷顶视把碗的五瓣改成茶杯的四瓣。管三视图用主视、俯视、左视交代五瓣与薄壁；管壁序列从薄到厚，直到实心。都不是同心层，也不是沿管长的五段（五断）；杯子是杯子，管道是管道，不合成一器。</p>
  <div class="grid">
    <figure>
      <img src="cup-four-petals.svg" alt="杯四瓣壁示意">
      <figcaption>杯：四瓣竖切。缺任何一瓣，侧壁出现缺口，不能装水。</figcaption>
    </figure>
    <figure>
      <img src="cup-four-petals-oblique.svg" alt="杯四瓣壁斜视示意">
      <figcaption>斜视：看得见杯口、内壁与杯底；四瓣仍是竖切通体。</figcaption>
    </figure>
    <figure>
      <img src="pipe-five-petals.svg" alt="管五瓣壁示意">
      <figcaption>管：五瓣沿管长纵分。缺任何一瓣，沿全长出现缺口，水从缺口漏。</figcaption>
    </figure>
    <figure class="wide">
      <img src="cup-pipe-3d.svg" alt="杯与管同框立体示意">
      <figcaption>同框：杯是杯的立体，管是管的立体；同用五蕴，不合成一器。</figcaption>
    </figure>
    <figure class="wide">
      <img src="teacup-wuyun.svg" alt="陶瓷顶视茶杯">
      <figcaption>陶瓷顶视茶杯：色为底，受想行识四瓣；杯柄让它不再读成碗。</figcaption>
    </figure>
    <figure class="wide">
      <img src="cup-three-views.svg" alt="杯体三视图">
      <figcaption>杯三视图：主视图、俯视图、左视图；被遮的瓣只注明，不硬画成四块侧板。</figcaption>
    </figure>
    <figure class="wide">
      <img src="pipe-three-views.svg" alt="管体三视图">
      <figcaption>管三视图：3D 五色包覆，薄壁五瓣；五瓣全见在 A 向端面，中央“空”无色留白。</figcaption>
    </figure>
    <figure class="wide">
      <img src="pipe-wall-series.svg" alt="管壁由薄到厚至实心">
      <figcaption>管壁序列：五瓣不变，壁渐厚、空渐小；实心则空尽不通，不再成管。</figcaption>
    </figure>
  </div>
  <p class="note">注意：平面版与斜视版同时保留；杯的色是底，管的色也是壁的一瓣；五瓣是周向分瓣，不是同心五层，也不是长度上的五段（五断）。</p>
</main>
</body>
</html>
"""


def write(path: Path, content: str, force: bool = False) -> None:
    if path.exists() and not force:
        raise SystemExit(f"exists: {path} (use --force to overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shape", choices=(
        "cup",
        "cup-oblique",
        "teacup",
        "three-view",
        "pipe",
        "pipe-three",
        "pipe-wall",
        "fusion",
        "both",
    ), default="both")
    parser.add_argument("--out", type=Path, default=None, help="output file or directory")
    parser.add_argument("--missing", type=int, default=0, help="missing petal index (0-based)")
    parser.add_argument("--cup-missing", type=int, default=None, help="cup missing index 0..3")
    parser.add_argument("--pipe-missing", type=int, default=None, help="pipe missing index 0..4")
    parser.add_argument("--no-preview", action="store_true", help="skip preview.html for --shape both")
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args()

    cup_index = args.cup_missing if args.cup_missing is not None else args.missing
    pipe_index = args.pipe_missing if args.pipe_missing is not None else args.missing

    if args.shape == "cup":
        out = args.out or (DEFAULT_DIR / "cup-four-petals.svg")
        write(out, cup_svg(cup_index), args.force)
        return

    if args.shape == "cup-oblique":
        out = args.out or (DEFAULT_DIR / "cup-four-petals-oblique.svg")
        write(out, cup_oblique_svg(), args.force)
        return

    if args.shape == "teacup":
        out = args.out or (DEFAULT_DIR / "teacup-wuyun.svg")
        write(out, teacup_svg(), args.force)
        return

    if args.shape == "three-view":
        out = args.out or (DEFAULT_DIR / "cup-three-views.svg")
        write(out, three_view_svg(), args.force)
        return

    if args.shape == "pipe":
        out = args.out or (DEFAULT_DIR / "pipe-five-petals.svg")
        write(out, pipe_svg(pipe_index), args.force)
        return

    if args.shape == "pipe-three":
        out = args.out or (DEFAULT_DIR / "pipe-three-views.svg")
        write(out, pipe_three_view_svg(), args.force)
        return

    if args.shape == "pipe-wall":
        out = args.out or (DEFAULT_DIR / "pipe-wall-series.svg")
        write(out, pipe_wall_series_svg(), args.force)
        return

    if args.shape == "fusion":
        out = args.out or (DEFAULT_DIR / "cup-pipe-3d.svg")
        write(out, fusion_svg(), args.force)
        return

    outdir = args.out or DEFAULT_DIR
    if outdir.suffix.lower() == ".svg":
        raise SystemExit("--shape both expects a directory, not a .svg file")
    write(outdir / "cup-four-petals.svg", cup_svg(cup_index), args.force)
    write(outdir / "cup-four-petals-oblique.svg", cup_oblique_svg(), args.force)
    write(outdir / "teacup-wuyun.svg", teacup_svg(), args.force)
    write(outdir / "cup-three-views.svg", three_view_svg(), args.force)
    write(outdir / "pipe-five-petals.svg", pipe_svg(pipe_index), args.force)
    write(outdir / "pipe-three-views.svg", pipe_three_view_svg(), args.force)
    write(outdir / "pipe-wall-series.svg", pipe_wall_series_svg(), args.force)
    write(outdir / "cup-pipe-3d.svg", fusion_svg(), args.force)
    if not args.no_preview:
        write(outdir / "preview.html", PREVIEW, args.force)


if __name__ == "__main__":
    main()
