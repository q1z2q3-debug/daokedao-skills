# -*- coding: utf-8 -*-
"""从各课 md 抽出图一提示词，汇编成「图一待供提示词-LJNNN-LJMMM.md」。

推荐用法（用课号区间过滤，不要靠通配符边界——`LJ18[2-9]*` 收不到 LJ190/191）：
    python3 emit_prompts.py --book book --glob 'LJ*.md' --nums 182-191 \
        --out 图一待供提示词-LJ182-LJ191.md --plan 曲礼下 --span '二·五十九 至 二·六十八'

约定：每课 md 内有 `<div class="ph">图一 · 待供 · ljNNNa</div>`（编号）与
`<details class="prompt"><summary>…</summary> 正文 </details>`（提示词）。
产物首行 `# 图一待供提示词 · LJ182–LJ191`，每则标题 `## LJNNN　·　第…课　要字`。
校验：`grep -c '^## '` 应等于课数。
"""
import argparse
import glob
import os
import re


HEAD = """# 图一待供提示词 · {rng}

《礼记》{where}，{n}课。以下{n}则，供作者出图；出图后按编号 `ljNNNa` 入 `assets/fig-src/`（源稿）与 `assets/fig/`（显示用），助手负责归位与裁右下「元宝AI生成」水印。
"""


def one(fn):
    s = open(fn, encoding="utf-8").read()
    num = re.search(r"LJ(\d{3})", os.path.basename(fn)).group(1)
    m = re.search(r"^#\s*(第.+?课)[　\s]+(.+)$", s, re.M)
    title = m.group(1) + "　" + m.group(2).strip() if m else "(无标题)"
    k = re.search(r"图一 · 待供 · (lj\d{3}a)", s)
    key = k.group(1) if k else f"lj{num}a"
    p = re.search(r'<details class="prompt"><summary>.*?</summary>\s*(.+?)\s*</details>', s, re.S)
    body = p.group(1).strip() if p else "（此课正文缺 details.prompt，须补）"
    return num, title, body, key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default="book")
    ap.add_argument("--glob", nargs="+", default=["LJ*.md"])
    ap.add_argument("--nums", default="", help="课号区间，如 182-191；空则不过滤")
    ap.add_argument("--range", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan", default="曲礼下")
    ap.add_argument("--span", default="")
    a = ap.parse_args()

    files = []
    for g in a.glob:
        files += glob.glob(os.path.join(a.book, g))
    if a.nums:
        lo, _, hi = a.nums.partition("-")
        lo, hi = int(lo), int(hi or lo)
        files = [f for f in files if lo <= int(re.search(r"LJ(\d{3})", f).group(1)) <= hi]
    files = sorted(set(files))
    if not files:
        raise SystemExit("未匹配到 md：检查 --book 与 --glob（通配须加引号）")

    n0 = int(re.search(r"LJ(\d{3})", files[0]).group(1))
    n1 = int(re.search(r"LJ(\d{3})", files[-1]).group(1))
    rng = a.range or f"LJ{n0:03d}-LJ{n1:03d}"
    where = (a.plan + " " + a.span).strip()
    out = [HEAD.format(rng=rng, where=where or a.plan, n=len(files))]
    for fn in files:
        num, title, body, key = one(fn)
        out.append(f"\n## LJ{num}　·　{title}\n\n{body}\n")
    open(a.out, "w", encoding="utf-8").write("\n".join(out))
    print(f"{a.out}：{len(files)} 则（{rng}）")


if __name__ == "__main__":
    main()
