---
name: runze-daokedao-book
description: "润泽说 道可道系列经典的成书与配图流程：为《坛经》《金刚经》《心经》《周易》《道德经》等通释稿做封面、扉页、譬喻图，构建单文件自包含 HTML 阅读版，并推送 GitHub Pages 与 doubao-html。用户提到「润泽说」「道可道」「〇〇通释」「成书」「封面扉页」「配图」「上线」「同系列同步」时使用。"
---

# 润泽说 道可道 · 成书流程

不是写作技能，是**排版与出版**技能：稿子已有，把它做成能读、能发的书。

## 先读规格

动任何版式之前，先读 `/home/user/Doubao/chats/38450693190946306/润泽说-系列书管线/SPEC.md`（纸墨色值、封面扉页规矩、配图规范、踩坑清单、义理口径）。规矩只在那里维护，本文件不复述细节。

**体积与许可**：单文件阅读版易把库撑大（三字经曾达 3.7 G）。配图一律 WebP（q82/method6），APK 不进库只走 Release，正文 CC BY-NC-SA 4.0 ＋ `scripts/` 与 `tools/` 走 MIT 双许可——配方见 `runze-daokedao-repo-ops`，出包见 `runze-daokedao-apk`。

共用排版件：`/home/user/Doubao/chats/38450693190946306/润泽说-系列书管线/daokedao_book.py`
—— `cover()` / `frontis()` / `fig_png()` / `fig_svg()`，附 `COVER_CSS` `COVER_MQ` `FIG_CSS`。
示例 SVG：同目录 `figures-svg-示例.svg`。

## 标准动作

1. **定位**：`git -C <书库>` 看状态；`book/*.md` 是唯一内容源，`scripts/build_html.py` + `_shell.html` 是管线。改产物 HTML 无效，下次 rebuild 会丢。
2. **取件**：`cp` 排版件进 `scripts/`，`import daokedao_book as kit`；旧 `.cover` CSS 整块换 `__KIT_CSS__`，移动端换 `__KIT_MQ__`。
3. **封面**：竖排书名 + 左右两列偈语（**右列先读**）+ 单字赭印 + 底本行。
4. **扉页**：写在 md 里，用 `<!-- FRONTIS -->…<!-- /FRONTIS -->` 包住；构建脚本摘出注入 `__FRONTIS__`，落在封面之后、目录之前。
5. **配图**：只画核心譬喻与示意，不绘神像祖师像，不用「杯里装水」。既有原型走 `fig_png` base64 内嵌；概念图**手写 SVG** 走 `fig_svg`，中文绝交生成模型。
6. **构建**：`python3 scripts/build_html.py` → `cp book/〇〇·阅读版.html docs/book.html`。
7. **自检**：`html` skill 的 `scripts/shot.py` 跑桌面＋移动；重点看封面竖排不压字、移动端底本行逐行、篇题层级、图不出框。
8. **升版**：VERSION / CHANGELOG / README / md front matter / 站点页脚 / 骨架页脚，六处同号。
9. **推送**：PAT 在 `/home/user/.git-credentials`（正则取第 2 组）；Pages `main:/docs` 约 60 秒生效，核验加 `?v=N` 绕缓存。

## 硬规矩

- 单文件自包含：CSS 内联、图片 base64 或内嵌 SVG、零外链、零脚本。
- 书名不带篇名：「润泽说 道可道之〇〇」；仓库名 `daokedao-<篇名>`。
- 被否定的稿子不销毁：另库另存，README 标「存疑」，正文不再引用。
- 义理服从作者定见：三才配位、空非杯内腔、幡阴风阳心太和、和／合之辨；不新造名相。
- 同系列版式要同步：改了规格就回灌在用的库，不做新旧混搭。

## 已知在用的库

坛经 `daokedao-tanjing`、金刚经 `daokedao-jingang`、六祖重校本 `daokedao-liuzu`、阴符经 `daokedao-yinfujing`（均已带封面扉页）。
心经、周易、道德经、庄子仍是旧版式，接入时按 SPEC 逐条替换。

## 图几何（踩过的坑）

手写坐标的 SVG 一定会错：相生弧与外圈节点错位、箭头互相指、中心圆压线。改用 Python 算几何再吐 SVG：

- 五点环形：`cx,cy=410,296`，`R=158`，节点 `-90+72k`；相生用相邻点外弧（控制点在 `R+46` 方向，同侧两端各缩进 14°）；相克用五角星直线，两端各缩进节点半径 4px，避开节点压线。
- 三角环形：三点等边，箭头沿边外弓 34px，标签落在弓外 66px，中心虚线圆注主句。
- 改完必须 `build_html.py` 重建再进浏览器看，SVG 文件改了不重建等于没改。

## 凭据

GitHub 令牌存加密仓，不写进任何文件、不嵌进 remote：

```
python3 ~/.config/runze/vault.py get github-token     # 取用
python3 ~/.config/runze/vault.py sync                 # 密文备份到私有库
```

git 已配 `credential.helper = git-credential-vault`，`git push` 自动取凭据；
remote 只写 `https://github.com/<owner>/<repo>.git`。详见 SPEC 第九节。
