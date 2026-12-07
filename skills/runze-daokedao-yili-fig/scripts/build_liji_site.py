# -*- coding: utf-8 -*-
"""构建《礼记》站点：book/*.md -> docs/k/*.html + docs/index.html"""
import os, re, json, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
DOCS = os.path.join(ROOT, "docs")
K = os.path.join(DOCS, "k")
SITE = "https://q1z2q3-debug.github.io/daokedao-liji"
TOTAL_PIAN = 49

CSS = """
:root{--paper:#F7F4EE;--ink:#25211D;--red:#994433;--brown:#7C6D5C;--line:#DCD5C8;}
*{box-sizing:border-box}
html,body{margin:0;background:var(--paper);color:var(--ink);overflow-x:hidden}
body{font-family:"Noto Serif SC","Songti SC","Source Han Serif SC",serif;font-size:17px;line-height:1.95;
 max-width:760px;margin:0 auto;padding:48px 28px 96px}
h1{font-size:28px;letter-spacing:3px;text-align:center;margin:6px 0 4px;font-weight:700}
h2{font-size:19px;margin:44px 0 12px;letter-spacing:2px;border-left:3px solid var(--red);padding-left:10px;font-weight:700}
p{margin:0 0 14px;text-align:justify}
blockquote{border-left:2px solid var(--line);margin:14px 0;padding:4px 0 4px 16px;color:#3B352F;font-size:15.5px}
blockquote p{letter-spacing:1.2px}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:15px}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left}
th{background:#FCFAF6}
figure{margin:26px 0;text-align:center}
figure img{width:100%;max-width:760px;border:1px solid var(--line);background:#F7F4EE}
figcaption{color:var(--brown);font-size:12.5px;letter-spacing:1px;margin-top:8px}
.s1box{border:1px solid var(--line);background:#FCFAF6;padding:8px 10px 4px}
.s1box svg{width:100%;height:auto;display:block}
.s1box img{width:100%;height:auto;display:block}
hr{border:none;border-top:1px solid var(--line);margin:36px 0}
.foot{color:var(--brown);font-size:12px;text-align:center;margin-top:60px;letter-spacing:1px}
a{color:var(--red);text-decoration:none}
.toc{columns:2;column-gap:28px;font-size:15px}
.toc p{margin:0 0 8px;text-align:left}
.ph{border:1px dashed var(--line);color:var(--brown);font-size:13px;text-align:center;padding:26px 12px;margin:18px 0;letter-spacing:1px}
details.prompt{border-left:2px solid var(--line);padding:8px 14px;margin:10px 0 20px;color:#4A453F;font-size:14px}
"""

SHELL = """<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<style>{css}</style></head><body>
{body}
<div class="foot">{foot_head}<br>{foot_extra}</div>
</body></html>
"""


def conv(md_text):
    def story(m):
        key, cap = m.group(1).strip(), m.group(2).strip()
        paint = os.path.join(ROOT, "assets", "fig1", key + ".jpg")
        if os.path.exists(paint):
            return ('<figure class="s1"><div class="s1box"><img src="../assets/fig1/%s.jpg" '
                    'alt="%s" loading="lazy"></div><figcaption>%s</figcaption></figure>'
                    % (key, cap, cap))
        p = os.path.join(BOOK, "story", key + ".html")
        if not os.path.exists(p):
            return '<div class="ph">图一 · 待绘 · %s</div>' % key
        inner = open(p, encoding="utf-8").read().strip()
        return ('<figure class="s1"><div class="s1box">%s</div>'
                '<figcaption>%s</figcaption></figure>' % (inner, cap))
    md_text = re.sub(r"\{\{story:([^|]+)\|([^}]+)\}\}", story, md_text)

    def fig(m):
        key, cap = m.group(1).strip(), m.group(2).strip()
        return ('<figure><img src="../assets/fig/%s.svg" alt="%s"><figcaption>%s</figcaption></figure>'
                % (key, cap, cap))
    md_text = re.sub(r"\{\{fig:([^|]+)\|([^}]+)\}\}", fig, md_text)
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "html", "--no-highlight"],
                       input=md_text, capture_output=True, text=True)
    return r.stdout


def main():
    os.makedirs(K, exist_ok=True)
    dst = os.path.join(DOCS, "assets", "fig")
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(ROOT, "assets", "fig"), dst)
    d1 = os.path.join(DOCS, "assets", "fig1")
    if os.path.isdir(d1):
        shutil.rmtree(d1)
    if os.path.isdir(os.path.join(ROOT, "assets", "fig1")):
        shutil.copytree(os.path.join(ROOT, "assets", "fig1"), d1)

    ver = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()
    files = sorted((f for f in os.listdir(BOOK) if re.match(r"LJ\d{3,4}-.+\.md$", f)),
                   key=lambda f: int(re.match(r"LJ(\d{3,4})", f).group(1)))
    entries = []
    for f in files:
        num = int(re.match(r"LJ(\d{3,4})", f).group(1))
        title = re.sub(r"^LJ\d{3,4}-", "", f)[:-3]
        raw = open(os.path.join(BOOK, f), encoding="utf-8").read()
        lines = raw.strip().split("\n")
        pian = ""
        l3 = lines[2] if len(lines) > 2 else ""
        if re.search(r"第\s*\d+\s*课", l3) and "·" in l3:
            pian = l3.strip().lstrip(">").split("·")[0].strip()
        key = "lj%d" % num
        page = SHELL.format(
            title="%s · 道可道之礼记" % title,
            desc="《礼记》%s · 第 %d 课：解题、经文、字义、今译、章旨、礼义、分寸、存疑、跨典与图。" % (pian, num),
            canonical="%s/k/%s.html" % (SITE, key), css=CSS, body=conv(raw),
            foot_head="润泽说　道可道之礼记　·　%s　·　v%s" % (pian or "礼记", ver),
            foot_extra='<a href="../index.html">全书目录</a>')
        open(os.path.join(K, key + ".html"), "w", encoding="utf-8").write(page)
        entries.append({"no": num, "key": key, "title": title, "pian": pian, "file": f})

    intro = os.path.join(BOOK, "前言.md")
    if os.path.exists(intro):
        page = SHELL.format(
            title="前言 · 道可道之礼记",
            desc="《礼记》总说：为何立此部、底本与注、读法四层、分篇与边界。",
            canonical="%s/intro.html" % SITE, css=CSS,
            body=conv(open(intro, encoding="utf-8").read()),
            foot_head="润泽说　道可道之礼记　·　前言　·　v%s" % ver,
            foot_extra='<a href="index.html">全书目录</a>')
        open(os.path.join(DOCS, "intro.html"), "w", encoding="utf-8").write(page)

    if entries:
        body = ('<h1>道可道之礼记</h1>'
                '<div style="text-align:center;color:#7C6D5C;font-size:13px;letter-spacing:1.5px">'
                '润泽说　·　四十九篇　·　v%s</div>'
                '<p style="text-align:center;font-size:14px"><a href="intro.html">前言</a>　·　'
                '<a href="mulu.html">四十九篇总目</a>　·　<a href="daihu.html">图一待补</a>　·　'
                '已刊 <em>%d</em> 课　·　四十九篇全帙已毕</p><hr><div class="toc">' % (ver, len(entries)))
        for e in entries:
            body += '<p><a href="k/%s.html">第%03d课　%s</a></p>' % (e["key"], e["no"], e["title"])
        body += "</div>"
        open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(
            SHELL.format(title="道可道之礼记", desc="《礼记》四十九篇逐节通释，曲礼上起。",
                         canonical=SITE + "/", css=CSS, body=body,
                         foot_head="润泽说　道可道之礼记　·　v%s" % ver, foot_extra=""))

    # 图一待补清单（以 md 中「待供/留空」标记为据）
    pend = []
    for e in entries:
        raw = open(os.path.join(BOOK, e["file"]), encoding="utf-8").read()
        if '<div class="ph">图一' in raw or "留空待供图" in raw:
            m = re.search(r"图一提示词[^\n]*</summary>\s*\n\s*\n?(.{0,60})", raw, re.S)
            tip = (m.group(1).strip().replace("\n", " ") if m else "")
            pend.append((e, tip))
    if pend:
        rows = []
        for e, tip in pend:
            rows.append('<tr><td style="width:64px"><a href="k/%s.html">第%d课</a></td>'
                        '<td style="width:80px">%s</td>'
                        '<td>%s…</td></tr>' % (e["key"], e["no"], e["pian"] or "—", tip))
        body = ('<h1>图一待补清单</h1>'
                '<div style="text-align:center;color:#7C6D5C;font-size:13px;letter-spacing:1.5px">'
                '共 %d 课　·　v%s</div>' % (len(pend), ver)
                + '<p style="font-size:14px;color:#7C6D5C">全帙 2642 课中，图二（义理图）已全备；'
                  '图一（故事图）此 %d 课仍为「待供」，课页内均留提示词原文，可按批补绘。'
                  '依课号排列，建议每批 40 课。</p><hr>' % len(pend)
                + '<table><tr><th>课次</th><th>篇</th><th>图一提示词（首句）</th></tr>'
                + "".join(rows) + "</table>")
        open(os.path.join(DOCS, "daihu.html"), "w", encoding="utf-8").write(
            SHELL.format(title="图一待补清单 · 道可道之礼记",
                         desc="《礼记》图一故事图待补清单与提示词。",
                         canonical=SITE + "/daihu.html", css=CSS, body=body,
                         foot_head="润泽说　道可道之礼记　·　图一待补　·　v%s" % ver,
                         foot_extra='<a href="index.html">全书课次</a>'))
        print("pending fig1:", len(pend))
    else:
        body = ('<h1>图一待补清单</h1>'
                '<div style="text-align:center;color:#7C6D5C;font-size:13px;letter-spacing:1.5px">'
                '全部落齐　·　v%s</div>' % ver
                + '<p style="font-size:14px;color:#7C6D5C">全帙 2642 课的图一（故事图）已全部上线，'
                  '无待补之课。图二（义理图）亦已全备，计 2642 课 × 2642 幅图二 × 2642 幅图一。</p>'
                  '<hr><p>自 v0.1.69 起图一改用站内 HTML 故事图；自 v0.1.360（第 26 批）起改为纸本设色，'
                  'v0.1.364（第 30 批）起入精描（三倍超采样、洇墨、淡影）。046–057 六幅早年白描样张存疑，'
                  '已撤出正文另存 <code>book/_draft/tu1-v1/</code>，2026-12-07 于 v0.1.369 以纸本重绘归位。</p>'
                  + '<p><a href="mulu.html">四十九篇总目</a>　·　<a href="index.html">全书课次</a></p>')
        open(os.path.join(DOCS, "daihu.html"), "w", encoding="utf-8").write(
            SHELL.format(title="图一待补清单 · 道可道之礼记",
                         desc="《礼记》图一故事图已全部备齐。",
                         canonical=SITE + "/daihu.html", css=CSS, body=body,
                         foot_head="润泽说　道可道之礼记　·　图一已全备　·　v%s" % ver,
                         foot_extra='<a href="index.html">全书课次</a>'))
        print("pending fig1: 0 (全备)")

    # 四十九篇总目（按课号块归篇，篇序＝课号序，符合《礼记》篇第）
    seen = {}
    for e in entries:
        seen.setdefault(e["pian"] or "未标篇", []).append(e)
    rows = []
    for i, (pn, es) in enumerate(seen.items(), 1):
        runs = []
        cur = [es[0]]
        for e in es[1:]:
            if e["no"] == cur[-1]["no"] + 1:
                cur.append(e)
            else:
                runs.append(cur)
                cur = [e]
        runs.append(cur)
        span = "、".join("第%d–%d课" % (r[0]["no"], r[-1]["no"]) if len(r) > 1
                        else "第%d课" % r[0]["no"] for r in runs)
        ln = sum(len(r) for r in runs)
        rows.append('<tr><td style="width:44px;text-align:center">%d</td>'
                    '<td style="width:120px"><a href="k/%s.html">%s</a></td>'
                    '<td style="text-align:right;width:56px">%d</td>'
                    '<td>%s</td></tr>'
                    % (i, runs[0][0]["key"], pn, ln, span))
    body = ('<h1>道可道之礼记</h1>'
            '<div style="text-align:center;color:#7C6D5C;font-size:13px;letter-spacing:1.5px">'
            '四十九篇总目　·　%d 课　·　v%s</div>' % (len(entries), ver)
            + '<p style="text-align:center;font-size:14px"><a href="index.html">全书课次</a>　·　'
              '<a href="intro.html">前言</a></p>'
            + '<p style="font-size:14px;color:#7C6D5C">依《礼记正义》篇第为序；课号自曲礼上一路至丧服四制。'
              '第 2492 课为《问丧》补课，附于服问之后，故《问丧》得两段。</p><hr>'
            + '<table><tr><th>篇序</th><th>篇名</th><th>课数</th><th>课号</th></tr>'
            + "".join(rows) + "</table>")
    open(os.path.join(DOCS, "mulu.html"), "w", encoding="utf-8").write(
        SHELL.format(title="四十九篇总目 · 道可道之礼记",
                     desc="《礼记》四十九篇总目：篇序、篇名、课数与课号区间。",
                     canonical=SITE + "/mulu.html", css=CSS, body=body,
                     foot_head="润泽说　道可道之礼记　·　四十九篇总目　·　v%s" % ver,
                     foot_extra='<a href="index.html">全书课次</a>'))

    json.dump({"version": ver, "total_pian": TOTAL_PIAN, "count": len(entries),
               "chapters": entries},
              open(os.path.join(BOOK, "chapters.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("built", len(entries), "ke; version", ver)


if __name__ == "__main__":
    main()
