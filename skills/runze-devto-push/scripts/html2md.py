#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""「润泽说·道可道」HTML 成品页 → dev.to 用 Markdown

  python3 html2md.py --src page.html --out a.md --title "系列｜人：断语" \
      --tags chinese,history,philosophy,buddhism --series "五蕴讲人物" \
      --canonical https://q1z2q3-debug.github.io/daokedao-ershisi/renwu-xiangyu.html

对应页面结构：h1 不进正文；.sub 斜体副题；.note/.ji/.z 引用块；.band 分隔；
h2 的 span.k 并入括号；b/strong 加粗。
"""
import argparse, re
from bs4 import BeautifulSoup


def inline(node):
    out = []
    for c in node.children:
        name = getattr(c, "name", None)
        if name in ("b", "strong"):
            out.append("**%s**" % c.get_text(" ", strip=True))
        elif name in ("i", "em"):
            out.append("*%s*" % c.get_text(" ", strip=True))
        elif name == "a":
            out.append(c.get_text(" ", strip=True))
        elif name == "br":
            out.append("\n")
        elif name is None:
            out.append(str(c))
        else:
            out.append(inline(c))
    s = "".join(out)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def main():
    ap = argparse.ArgumentParser()
    for k in ("src", "out", "title"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--tags", default="")
    ap.add_argument("--series", default="")
    ap.add_argument("--canonical", default="")
    ap.add_argument("--description", default="")
    a = ap.parse_args()

    soup = BeautifulSoup(open(a.src, encoding="utf-8").read(), "html.parser")
    for t in soup(["script", "style", "nav"]):
        t.decompose()
    lines = []
    sub = soup.select_one(".sub")
    if sub:
        lines += ["*%s*" % sub.get_text(" ", strip=True), ""]

    body = soup.select_one(".wrap") or soup.body
    for el in body.find_all(["h1", "h2", "div", "p"]):
        cls = el.get("class") or []
        if el.name == "h1" or cls in (["top"], ["sub"], ["rule"], ["end"]):
            continue
        if el.name == "h2":
            k = el.select_one(".k")
            txt = el.get_text(" ", strip=True)
            main_txt = txt.replace(k.get_text(" ", strip=True), "").strip() if k else txt
            head = "## %s" % re.sub(r"\s+", " ", main_txt)
            if k:
                head += "（%s）" % k.get_text(" ", strip=True)
            lines += ["", head, ""]
            continue
        if el.name == "div":
            if "band" in cls:
                txt = el.get_text(" ", strip=True)
                if txt:
                    lines += ["", "— %s —" % txt, ""]
            continue
        txt = inline(el)
        if not txt:
            continue
        if "note" in cls or "ji" in cls or "z" in cls:
            lines += ["> %s" % txt, ""]
        elif "y" in cls:
            lines += ["**%s**" % txt, ""]
        else:
            lines += [txt, ""]

    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    fm = ["---", 'title: "%s"' % a.title]
    for k, v in (("tags", a.tags), ("series", a.series),
                 ("canonical_url", a.canonical), ("description", a.description)):
        if v:
            fm.append('%s: "%s"' % (k, v.replace('"', "”")))
    fm.append("---")
    open(a.out, "w", encoding="utf-8").write("\n".join(fm) + "\n\n" + text)
    print("写出 %s %d 字" % (a.out, len(text)))


if __name__ == "__main__":
    main()
