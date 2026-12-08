#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dev.to 发布器（润泽说·道可道 系列）

  python3 devto_push.py --file a.md --title "标题" --tags history,philosophy \
      --series "五蕴讲人物" --canonical https://x/y.html [--publish] [--dry] [--force-new]

- front matter 提供 title/tags/series/canonical_url/description/cover_image，CLI 覆盖。
- 密钥取环境变量 DEVTO_KEY 或技能目录 .env（DEVTO_KEY=...）。
- 台账 ~/.runze/devto/ledger.json，同文件再推走 PUT 更新。
"""
import argparse, json, os, re, sys, urllib.request, urllib.error

BASE = "https://dev.to/api"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(SKILL_DIR, ".env")
LEDGER = os.path.expanduser("~/.runze/devto/ledger.json")


def key():
    k = os.environ.get("DEVTO_KEY")
    if k:
        return k.strip()
    if os.path.exists(ENV_PATH):
        for line in open(ENV_PATH, encoding="utf-8"):
            if line.strip().startswith("DEVTO_KEY="):
                return line.split("=", 1)[1].strip()
    sys.exit("缺少 DEVTO_KEY：写入 %s 或设环境变量" % ENV_PATH)


def api(method, path, payload=None):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("api-key", key())
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", "runze-devto-push/1.0")
    data = json.dumps(payload).encode() if payload is not None else None
    try:
        with urllib.request.urlopen(req, data=data, timeout=90) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode()[:800]}


def parse_front_matter(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    head, body = text[3:end], text[end + 4:].lstrip("\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


def clean_tags(s):
    out = []
    for t in re.split(r"[,\s]+", s or ""):
        t = re.sub(r"[^0-9a-z]", "", t.lower())
        if t and t not in out:
            out.append(t)
    return out[:4]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--title")
    ap.add_argument("--tags", default="")
    ap.add_argument("--series", default="")
    ap.add_argument("--canonical", default="")
    ap.add_argument("--description", default="")
    ap.add_argument("--cover", default="")
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force-new", action="store_true")
    a = ap.parse_args()

    text = open(a.file, encoding="utf-8").read()
    meta, body = parse_front_matter(text)
    title = a.title or meta.get("title", "")
    if not title:
        sys.exit("缺少标题")
    payload = {"article": {
        "title": title[:128],
        "body_markdown": body,
        "published": bool(a.publish),
        "tags": clean_tags(a.tags or meta.get("tags", "")),
    }}
    for k, v in (("series", a.series or meta.get("series", "")),
                 ("canonical_url", a.canonical or meta.get("canonical_url", "")),
                 ("description", a.description or meta.get("description", "")),
                 ("cover_image", a.cover or meta.get("cover_image", ""))):
        if v:
            payload["article"][k] = v

    if a.dry:
        print(json.dumps(payload, ensure_ascii=False, indent=2)[:3000])
        return

    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    led = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    rec = led.get(os.path.abspath(a.file))
    if rec and not a.force_new:
        st, res = api("PUT", "/articles/%s" % rec["id"], payload)
        print(("更新 %s %s" if st in (200, 201) else "更新失败 %s %s") % (st, res.get("url") or res))
        sys.exit(0 if st in (200, 201) else 1)
    st, res = api("POST", "/articles", payload)
    if st not in (200, 201):
        print("发布失败 %s %s" % (st, res))
        sys.exit(1)
    led[os.path.abspath(a.file)] = {"id": res.get("id"), "url": res.get("url"),
                                    "title": title, "published": bool(a.publish)}
    json.dump(led, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("新建 %s %s %s" % (res.get("id"), "已发表" if a.publish else "草稿", res.get("url")))


if __name__ == "__main__":
    main()
