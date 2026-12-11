# -*- coding: utf-8 -*-
"""人物页 -> dev.to 排版 Markdown。两种版式：
   --style apple  苹果式极简：一句一段、少加粗、只留一处引用，图先导
   --style ikea   宜家式说明：编号小标题、要点清单、短句直给
"""
import re, argparse, os

B = "https://q1z2q3-debug.github.io/daokedao-ershisi"


def clean(s):
    s = s.replace("<b>", "**").replace("</b>", "**").replace("<strong>", "**").replace("</strong>", "**")
    s = re.sub(r'<span class="k">(.*?)</span>', r'（\1）', s)
    s = re.sub(r'<span[^>]*>(.*?)</span>', r'\1', s)
    s = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2', s)
    s = re.sub(r'<[^>]+>', '', s)
    return s.replace("&nbsp;", " ").replace("&amp;", "&").strip()


def split_sections(html):
    body = html.split("<body>")[1]
    h1 = clean(re.search(r"<h1>(.*?)</h1>", body).group(1))
    note = clean(re.search(r'<p class="note">(.*?)</p>', body).group(1))
    blocks = []
    for m in re.finditer(r'(<h2>.*?</h2>)|(<div class="band">(.*?)</div>)|(<p[^>]*>.*?</p>)', body, re.S):
        if m.group(1):
            blocks.append(("h", m.group(1)))
        elif m.group(2):
            blocks.append(("band", clean(m.group(3))))
        else:
            blocks.append(("p", m.group(4)))
    return h1, note, blocks


def parse_heading(raw):
    t = raw[4:-5]
    k = re.search(r'<span class="k">(.*?)</span>', t)
    main = clean(re.sub(r'<span class="k">.*?</span>', '', t)).replace("　", " ")
    return main.strip(), (clean(k.group(1)).strip() if k else "")


def paragraphs(blocks):
    """产出 (kind, payload)：('h', (main, sub)) / ('p', (text, is_bold_only, cls)) / ('band', name)"""
    out = []
    for kind, raw in blocks:
        if kind == "h":
            out.append(("h", parse_heading(raw)))
        elif kind == "band":
            out.append(("band", raw))
        else:
            cls = re.search(r'class="([^"]*)"', raw)
            cls = cls.group(1) if cls else ""
            inner = re.sub(r'^<p[^>]*>|</p>$', '', raw)
            txt = clean(inner)
            if not txt:
                continue
            bold_only = inner.strip().startswith("<b>") and inner.strip().endswith("</b>")
            out.append(("p", (txt, bold_only, cls)))
    return out


def apple(items, fig, figcap):
    md = []
    figline = [f"![{figcap}]({B}/fig/{fig}.png)", "", f"*{figcap}*", ""]
    in_mat = False
    first_img_done = False
    for kind, val in items:
        if kind == "band":
            if val == "材料补记":
                in_mat = True
                md += ["## 材料补记", ""]
            continue
        if kind == "h":
            main, sub = val
            if main.startswith("附"):
                continue
            sub2 = sub.replace("　", " · ")
            md += [f"## {main}" + (f"　{sub2}" if sub2 and "三才" not in main else ""), ""]
            if sub and "　" in sub:
                pass
            if main.startswith("六") and not first_img_done:
                md += figline
                first_img_done = True
            continue
        txt, bold_only, cls = val
        if "end" in cls:
            continue
        if "note" in cls:
            if "按体例" in txt:
                md += [f"*{txt}*", ""]
            continue
        if main_is_note := (txt.startswith("五蕴问：")):
            md += ["> **问。**" + txt[len("五蕴问："):].strip().strip("*"), ""]
            continue
        if in_mat and re.match(r"^(史|文|考)〔", txt.lstrip("*")):
            t0 = txt.replace("**", "")
            mm = re.match(r'^(史〔[^〕]*〕|文〔[^〕]*〕|考〔[^〕]*〕)(.*)', t0)
            md += [("- %s%s" % (mm.group(1), mm.group(2).strip())) if mm else ("- " + t0), ""]
            continue
        bare = txt.replace("**", "")
        if bare.startswith("依模型配属"):
            md += [f"*{bare}*", ""]
            continue
        if bold_only or bare.startswith(("此", "受之要", "想蕴之限", "行蕴之习", "识蕴之薄", "最深一处", "判语一句", "十二字")):
            md += [bare, ""]
            continue
        md += [bare, ""]
    if not first_img_done:
        md += figline
    return md


def ikea(items, fig, figcap):
    md = []
    md += ["**怎么读**：三步——① 先看〈问〉；② 逐瓣看色受想行识；③ 最后读〈是名〉与义理图。", ""]
    md += ["---", ""]
    md += [f"![{figcap}]({B}/fig/{fig}.png)", "", f"*{figcap}*", ""]
    in_mat = False
    n = 0
    for kind, val in items:
        if kind == "band":
            if val == "材料补记":
                in_mat = True
                md += ["## 材料补记", ""]
            continue
        if kind == "h":
            main, sub = val
            if main.startswith("附"):
                continue
            if main.startswith("材料"):
                continue
            n += 1
            core = re.sub(r'^[一二三四五六七八九十]+\s*', '', main)
            sub2 = sub.replace("　", " · ")
            md += [f"## {n:02d}　{core}" + (f"　·　{sub2}" if sub2 else ""), ""]
            continue
        txt, bold_only, cls = val
        if "end" in cls:
            continue
        if "note" in cls:
            if "按体例" in txt:
                md += [f"*{txt}*", ""]
            continue
        if txt.startswith("五蕴问："):
            md += ["> **这一问**", ">", "> " + txt[len("五蕴问："):].strip().strip("*"), ""]
            continue
        if in_mat and re.match(r"^(史|文|考)〔", txt.lstrip("*")):
            t0 = txt.replace("**", "")
            mm = re.match(r'^(史〔[^〕]*〕|文〔[^〕]*〕|考〔[^〕]*〕)(.*)', t0)
            md += [("- **%s**%s" % (mm.group(1), mm.group(2))) if mm else ("- " + t0), ""]
            continue
        bare = txt.replace("**", "")
        if bold_only or bare.startswith(("此", "受之要", "想蕴之限", "行蕴之习", "识蕴之薄", "最深一处", "判语一句")):

            md += ["- " + bare, ""]
        else:
            md += [bare, ""]
    return md


def build(src, figkey, title, figcaption, out, style="apple"):
    html = open(src, encoding="utf-8").read()
    h1, note, blocks = split_sections(html)
    items = paragraphs(blocks)
    body = apple(items, figkey, figcaption) if style == "apple" else ikea(items, figkey, figcaption)

    md = []
    md += ["> 色为杯底，受想行识合围为壁；缘聚则相显，缘散则相消，有相可用而无体可执。", ""]
    md += [f"*{note}*", ""]
    md += body
    md += ["---", ""]
    md += [f"原页：{B}/{os.path.basename(src)}", ""]
    md += [f"卷十五纲目：{B}/gangmu15.html", ""]
    md += ["系列仓库：https://github.com/q1z2q3-debug/daokedao-ershisi", ""]
    md += ["*读事依九向，读人依五蕴。解读以企及大道为归，不以文本同频为足。*", ""]

    fm = "\n".join([
        "---",
        f'title: "{title}"',
        'published: true',
        'tags: "chinese,history,philosophy,buddhism"',
        'series: "五蕴讲人物"',
        f'description: "{note[:180]}"',
        f'cover_image: "{B}/fig/{figkey}.png"',
        f'canonical_url: "{B}/{os.path.basename(src)}"',
        "---",
        "",
    ])
    open(out, "w", encoding="utf-8").write(fm + "\n".join(md))
    print("写出", out, len(fm + "\n".join(md)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--fig", required=True)
    ap.add_argument("--figcaption", default="义理图")
    ap.add_argument("--style", default="apple", choices=["apple", "ikea"])
    a = ap.parse_args()
    build(a.src, a.fig, a.title, a.figcaption, a.out, a.style)
