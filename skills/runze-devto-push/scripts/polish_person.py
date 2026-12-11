# -*- coding: utf-8 -*-
"""人物页 -> dev.to 精致排版 Markdown（含义理图 PNG 外链）"""
import re, sys, argparse, json, os

B = "https://q1z2q3-debug.github.io/daokedao-ershisi"

def clean(s):
    s = s.replace("<b>", "**").replace("</b>", "**").replace("<strong>", "**").replace("</strong>", "**")
    s = re.sub(r'<span class="k">(.*?)</span>', r'（\1）', s)
    s = re.sub(r'<span[^>]*>(.*?)</span>', r'\1', s)
    s = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return s.strip()

def build(src, figkey, title, figcaption, out):
    html = open(src, encoding="utf-8").read()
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

    md = []
    md.append("")
    md.append("> **「五蕴皆空」读法**｜依《心经》五蕴义理：色为杯底，受想行识合围为壁；缘聚则相显，缘散则相消，有相可用而无体可执。此模型为润泽说自建譬喻，非经论原有名相。")
    md.append("")
    md.append(f"*{note}*")
    md.append("")

    in_material = False
    for kind, raw in blocks:
        if kind == "h":
            t = raw[4:-5]
            k = re.search(r'<span class="k">(.*?)</span>', t)
            main = clean(re.sub(r'<span class="k">.*?</span>', '', t))
            head = main.replace("　", "　")
            if k:
                md.append(f"## {head} · {clean(k.group(1))}")
            else:
                md.append(f"## {head}")
            md.append("")
            if main.startswith("六　空"):
                md.append(f"![{figcaption}]({B}/fig/{figkey}.png)")
                md.append("")
                md.append(f"*{figcaption}　·　义理图（可放大看）*")
                md.append("")
            continue
        if kind == "band":
            if raw in ("材料补记",):
                in_material = True
                md.append("## 材料补记")
                md.append("")
            elif raw == "卷终":
                md.append("## 卷终记")
                md.append("")
            continue
        # paragraph
        cls = re.search(r'class="([^"]*)"', raw)
        p = re.sub(r'^<p[^>]*>|</p>$', '', raw)
        txt = clean(p)
        if not txt:
            continue
        if cls and "end" in cls.group(1):
            continue
        if cls and "note" in cls.group(1):
            # 材料域说明行，保留为斜体小字
            if "按体例" in txt:
                md.append(f"*{txt}*")
                md.append("")
            continue
        if txt.startswith("五蕴问："):
            rest = txt[len("五蕴问："):].strip().strip("*")
            md.append("> **五蕴问。**" + rest)
            md.append("")
            continue
        if re.match(r"^[一二三四五六七八九十]、", txt) and len(txt) < 60:
            pass
        if in_material and re.match(r"^(史|文|考)〔", txt.lstrip("*")):
            t0 = txt.replace("**", "")
            mm = re.match(r'^(史〔[^〕]*〕|文〔[^〕]*〕|考〔[^〕]*〕)(.*)', t0)
            md.append(("- **%s**%s" % (mm.group(1), mm.group(2))) if mm else ("- " + t0))
            md.append("")
            continue
        if p.strip().startswith("<b>") and p.strip().endswith("</b>"):
            md.append("> " + txt)
            md.append("")
            continue
        if txt.startswith(("十二字可括", "判语一句")):
            md.append("**" + txt.strip("*") + "**")
            md.append("")
            continue
        md.append(txt)
        md.append("")

    md.append("---")
    md.append("")
    md.append(f"原页（GitHub Pages）：{B}/{os.path.basename(src)}")
    md.append("")
    md.append(f"卷十五纲目：{B}/gangmu15.html")
    md.append("")
    md.append("系列仓库：https://github.com/q1z2q3-debug/daokedao-ershisi")
    md.append("")
    md.append("*《润泽说 道可道之读史》：读事依九向（体、事、文、笔、势、制、义、批、疑），读人依五蕴（色受想行识）。以九向读一章，以五蕴读一人；解读以企及大道为归，不以文本同频为足。*")
    md.append("")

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
    ap.add_argument("--figcaption", default="图二 · 义理图")
    a = ap.parse_args()
    build(a.src, a.fig, a.title, a.figcaption, a.out)
