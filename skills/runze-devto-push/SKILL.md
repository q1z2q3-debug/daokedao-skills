---
name: runze-devto-push
description: 把「润泽说 道可道」系列成品页（HTML 或 Markdown）发布到 dev.to，含 HTML→Markdown 转换、front matter 约定、台账去重与 PUT 更新、四标签上限、canonical 回链。用户说「发到 dev」「推 dev.to」「每写一篇发表一篇」「同步 dev.to」时使用。
---

# dev.to 发布（润泽说 道可道）

dev.to 是本系列对外长文分发的主站之一。此技能负责「一篇成品 → 一篇 dev.to 文章」的全流程，且**每写一篇即发一篇**（不攒批）。

## 一、凭据

密钥放技能目录 `.env`（权限 600，已 git 忽略）：

```
DEVTO_KEY=...        # dev.to → Settings → Extensions → DEV Community API Keys
GITHUB_TOKEN=...     # 取远端仓 HTML 源页时用（可选）
```

- 读数顺序：环境变量 `DEVTO_KEY` → 技能目录 `.env` → **加密凭据库**（首选，长期有效）。
- 凭据库：`~/.daokedao-vault/credentials.enc`（AES-256-CBC/PBKDF2，密钥 `~/.config/dkv/cred.key`，均 600）；取键 `bash ~/.daokedao-vault/cred devto`。
- 一步到位：`source scripts/devto_env.sh`，导出 `DEVTO_KEY` 后再跑 `devto_push.py`。
- **任何回复、日志、提交、回单里都不得出现密钥原文。**

账号：`q1z2q3debug`（显示名 RUNZEAI），主页 `https://dev.to/q1z2q3debug`；接口基址 `https://dev.to/api`，鉴权头 `api-key`。

> 环境注意：`.user_skills` 在一次会话中可能被重新挂载而清空。技能正式副本以 `skills-repo/skills/runze-devto-push/` 为准，改完立刻 commit+push，再同步一份到 `.user_skills`。

## 二、两条命令

### 1) HTML 成品页 → Markdown

```
python3 scripts/html2md.py --src <页面>.html --out <篇名>.md \
  --title "五蕴讲人物｜项羽：把「力」当作本体的人" \
  --tags chinese,history,philosophy,buddhism \
  --series "五蕴讲人物" \
  --canonical https://q1z2q3-debug.github.io/daokedao-ershisi/renwu-xiangyu.html
```

转换规则对应本系列页结构：`h1` 不进正文；`.sub` → 斜体副题；`.note/.ji/.z` → 引用块；`h2` 的 `span.k` 并入括号；`b/strong` → `**…**`；`.band` → `— × —` 分隔。

### 1b) 人物页 → 精致排版 Markdown（首选，含义理图）

```
python3 scripts/polish_person.py --src docs/renwu-xxx.html --out "<篇名>.md" \
  --title "五蕴讲人物｜某某：以X为身的人" \
  --fig ls15-23-yili --figcaption "图二 · 石与笔：存与评"
```

- 两套版式，`--style apple|ikea`，默认 `apple`：
  - **apple（苹果式）**：一句一段、去掉整屏加粗，节标题 `## 一 色　杯壁之一 · 感受`，全篇只留一个引用（〈问〉），断语作正文不加重，义理图紧跟「六 空」标题先出图，材料补记细目列表，页脚三行纯链接。安静、留白多，适合长文连读。
  - **ikea（宜家式）**：开篇「怎么读：三步」＋编号小标题 `## 02　色　·　杯底`，每条关键断语化为要点 bullet，像说明书，适合扫读。
- 义理图统一放「六 空」处（apple）或开篇（ikea），figcaption 去掉「图二 · 」前缀，只留图题。
- 图须先渲 PNG 并推 Pages：`cairosvg.svg2png(..., output_width=1520)`，存 `docs/fig/<key>.png`；**dev.to 不吃 SVG 外链，只吃 PNG/位图**。Pages 发布后先 `curl` 验 200，再发。
- 页脚链接要**独立成行、不与 `**` 相邻**，否则 dev.to 会把整段（含星号与全角空格）当成一个 URL 自动链接，读者点进去是 404。

### 2) 发布 / 更新

```
python3 scripts/devto_push.py --file <篇名>.md --publish     # 正式发表
python3 scripts/devto_push.py --file <篇名>.md               # 只建草稿
python3 scripts/devto_push.py --file <篇名>.md --dry         # 只看 payload
```

- 台账 `~/.runze/devto/ledger.json` 以**绝对路径**为键记 `id/url`；同文件再推即 `PUT /api/articles/{id}` 更新，不会重复建文。
- 需要重发成新文：`--force-new`。
- 改标题/标签不必新建，改 md 的 front matter 再推一次即可。

## 三、字段规矩

| 字段 | 规矩 |
|---|---|
| `title` | ≤128 字符。中文用「系列｜人：一句断语」，如「五蕴讲人物｜商鞅：把「行」立成法的人」 |
| `tags` | **最多 4 个**，小写英文，只留 `[0-9a-z]`；人物系列固定 `chinese,history,philosophy,buddhism` |
| `series` | 人物综述统一 `五蕴讲人物`；他系列另立，如 `道可道·左传` |
| `canonical_url` | **必填**：指回 GitHub Pages 原页，避免重复内容 |
| `description` | 可选，≤200 字，取页面「结论」句 |
| `cover_image` | 可选，须可外链 https；本系列页面无封面，留空 |
| `published` | 默认草稿；用户说「发表」才 `--publish` |

## 四、收尾必做

1. `GET /api/articles/me/published?per_page=N` 确认在列，记 `id` 与 `url`。
2. `curl -s -o /dev/null -w '%{http_code}'` 打一次正文页，须 200（新文首次偶 404，等 30–60 秒再测）。
3. 台账、回单只写数字 id 与公开 url，不写密钥。
4. 多篇时逐篇 POST，间隔 ≥1 秒；遇 429 等 60 秒重试，不并发。

## 五、常见坑

1. **标签超 4 个** → 422；中文标签会被清洗成空串，必须写英文。
2. 正文若以 `---` 开头，会被再次当 front matter 解析，标题丢失：正文不要以分隔线起头。
3. 全角空格 `　` 无害但会保留为字面字符；**不要**改四空格缩进（会变代码块）。
4. 表格可用但列宽不自适应；超过 4 列改列表。
5. `canonical_url` 指向的页须已发布且 200，否则读者点过去是 404。
6. 草稿（`published:false`）不在 `/articles/me/published`，要用 `/articles/me` 才看得到。
7. `PUT` 更新须重传全部字段，只传改动项会把 tags/canonical 清空。
8. slug 由 dev.to 生成，改标题不改 slug；对外链接以返回的 `url` 为准，不要自己拼。
9. 图片须 https 外链；本地路径无效，先上传取 URL。
10. 单次 Bash 调 curl 建文偶被外层超时截断（退出码 143），先查台账/远端是否已建，再重试，勿盲目重发。

## 六、取源仓

```
git clone -q --depth 1 -b main https://<token>@github.com/q1z2q3-debug/daokedao-ershisi.git /tmp/ershisi
```

**该仓默认分支是旧的 `master`（v0.1.0），必须 `-b main`** 才拿到现版（v0.2.7，13 篇人物综述：项羽、秦始皇、刘邦、吕后、汉文帝、张良、姜太公、楚庄王、孔子、骊姬、商鞅、苏秦、陈胜）。
