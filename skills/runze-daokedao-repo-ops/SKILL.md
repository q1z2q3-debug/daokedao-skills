---
name: runze-daokedao-repo-ops
description: "润泽说 道可道系列书库的仓库治理与瘦身：GitHub 仓被 APK／jpg／旧样张撑到 GB 级后，按「备份门槛→止血→清史→许可→元数据→门面」六步把库压回百兆级，且 Release 附件与页面一律不丢。含 git filter-repo 两遍配方、jpg→WebP 参数、二进制冷存与 SHA256SUMS.coldstore、Release 同 tag 重建、CC BY-NC-SA＋MIT 双许可、VERSION/DESCRIPTION 单源与 sync_catalog 书目同步、清史引发的 APK 卡片 404 修复、QR 重出。用户提到「仓库太大／clone 太慢／超过 1G／清历史／瘦身／filter-repo／图转 webp／补 LICENSE／元数据漂移／书目对不上」时使用。"
---

# 润泽说 · 道可道系列 · 仓库治理与瘦身

把被二进制撑爆的书库压回百兆级，**同时保证**：Release 附件一枚不丢、Pages 页面逐字节不变、正文与版式零回归。管「仓库与许可」，不管写书、排版、出包（分别见 `runze-daokedao-book`、`runze-daokedao-apk`）。

## 何时用

「仓库 1.1G 了」「clone 太慢／超了软限」「把历史里的 APK 清掉」「jpg 转 webp」「补 LICENSE」「README 版本号对不上 ALL-BOOKS」。

## 六步（顺序不可乱）

**第 0 步 · 备份门槛（不过不许动史）**

```bash
mkdir -p /home/user/Doubao/backups/<日期>/pre-P2
cd <书库>
git bundle create /home/user/Doubao/backups/<日期>/pre-P2/<库名>.bundle --all --tags
git bundle verify /home/user/Doubao/backups/<日期>/pre-P2/<库名>.bundle   # 必须 PASS
git rev-parse HEAD > .../<库名>-HEAD.txt ; git tag -l > .../<库名>-tags.txt
tar czf .../<库名>-worktree.tgz --exclude=.git .
```

把 `verify` 结果、HEAD、tag 清单记进 `MANIFEST.md`；任何 filter-repo 之前都要能指着这份说「已备份且校验通过」。

**第 1 步 · 止血（零风险，先做）**

- `docs/dl/` 不再放 `.apk`，只留 `install-*.txt` 与 `SHA256SUMS.txt`；下载直链改指 Release 资产。
- `.gitattributes`：`*.apk binary`、`*.jpg binary`、`*.webp binary`。
- `.gitignore`：`apk/versions/*.apk`、`docs/dl/*.apk`、`dist/apk-*/app/src/main/assets/`、`*.tar`、`*_shots/`。
- `_archive/`、旧样张、单文件大 HTML 移出主库：另建归档仓（或整包压成 Release 附件），主库删目录、留 `ARCHIVE.md` 写去向与还原命令。
- 规程写进书库 SPEC／README：**安装包只走 Release；图一律 WebP；主库单文件 HTML 不得含 base64 大图。**

**第 2 步 · 清史（每库独立，失败即停该库）**

1. 先 WebP 化，再删图，否则链接全断：

```python
from PIL import Image
im = Image.open(p).convert('RGB')
im.save(p+'.webp', 'WEBP', quality=82, method=6)   # 保尺寸；q82/method6 是实测甜点
```

<b>同步改引用</b>：`docs/*.html`、`app/assets/app.html`、生成器模板里的 `.jpg`→`.webp`，`app/assets/imgs` 同名替换。抽 3 张放大目检无色带。
三字经实测：402 张 169.41 MB → 83.25 MB（**49.1%**）。四舍五入到 60–80% 是宣传语，实际按图质浮动。

2. 二进制冷存：`apk/`、`docs/dl/*.apk`、`_archive/` 拷到 `coldstore/<库名>/`，生成 `SHA256SUMS.coldstore.txt`，逐条复核数量＝文件数。

3. `filter-repo` 剔除：`apk/ _archive/ *.apk *.jpg`。
4. **看残余，别急着收工**：三字经第一遍后 `.git` 仍 322 M，因为历史里每次提交都存一份整站 HTML 快照（`docs/*.html` 累计 1202.7 MB 未压缩）。生成物不值得留史 → 第二遍只清生成页历史（锚定 `docs/` 直接子级 HTML、根级合览、`app/`），**显式保护** `tools/base/` 手写源与全部 `.webp`。第二遍后 98 M，>1 M blob 仅 5 个。
5. 当前站点文件先 `cp -a` 到临时备份，改写后**字节级回填**（三字经 675 文件、论语 1692、尚书 135、金刚 47、六祖 8，sha256 全对）；不靠重建生成物，避免版式漂移。
6. 强推：`git push --force origin main` ＋ `--force --tags`。

**第 3 步 · Release 与页面复核（清史后必做）**

- Release 绑定 tag，tag 对象变了可能失联：先 `curl` 拿该 tag 全部资产 name+size+sha，重建 Release 后再核 sha；**附件一枚不删**。三字经 26 个 Release：0 重建、0 丢失。
- Pages 逐页 `curl` 取 `content-length` 与本地逐字节比对；首轮 503 是部署中，退避重试。
- 回归：`verify.py` / `text_check.py` / `layout_check.py` / `build_book --check` 全绿，数值记报告。

**第 4 步 · 许可（法律面补齐）**

- 正文沿用 `LICENSE`（CC BY-NC-SA 4.0 全文，不改）。
- 新增根级 `LICENSE-CODE`（**MIT**），署名「乔忠（润泽）／Runze」，覆盖 `tools/`、`scripts/`、`app/` 构建代码——代码用 NC 会把人挡在门外，这是最易被复用的部分。
- README 许可节合并为双轨说明，写清「哪部分是哪一许可」。
- 缺许可的库（曾见《史记》）补 CC BY-NC-SA 4.0，并在 README 写出处与免责。

**第 5 步 · 元数据单源（消灭版本漂移）**

- 每库落 `VERSION`（纯文本，如 `4.24`，取 CHANGELOG 首个 `## vX.Y` 而非「正文 v3.x」）与 `DESCRIPTION`（≤30 字一句）。
- 总站加 `tools/sync_catalog.py`：抓各库 `VERSION`+`DESCRIPTION`，生成 `ALL-BOOKS.md` 并替换 README 标记块；**幂等**（连跑两次 md5 一致）、缺项记 `—` 不编造、异常非零退出。
- 本机无仓的书（庄子、孟子、甲骨文、千字文等）不进表，待接入后重跑自动补；不手写。

**第 6 步 · 门面（样品库）**

- 选结构最易读的一库当样品（《道德经》八十一章优于二百零一课）。
- README 写成「30 秒读懂」：这是什么书／怎么排／少儿与成人各一屏／离线 APK 与网页各一条直链／许可一句话。
- 图 `loading="lazy"` + `decoding="async"`，首屏文字优先；APK 仍全量离线，两路分工写进 README。
- 投递稿（如 HelloGitHub）只备不投：一句话定位、三张图、体积与许可、两条路径。

## 验收线（每库逐项实测，不估算）

| 项 | 线 |
|---|---|
| `.git` | 常规 ≤150 M；三字经 1.3 G→98 M、总站 831 M→6.3 M、道德经 214 M→70 M |
| 工作树 | ≤300 M（三字经 2.0 G→114 M） |
| Release | 附件数不变、sha 全中 |
| Pages | 200 且 `content-length` 与本地同字节 |
| 回归 | verify／text／layout／--check 全绿，正文数值不变 |

## 坑（都真踩过）

- **清史把 APK 卡片打成 404**：总站 19 张卡原指 Pages 上的 `docs/apk/*.apk`，冷存后全断。修法：卡片改挂兄弟仓 Release 直链（先 API 核实 tag 下 name+size，再 `curl -IL` 看 302→200）；**仓在而 Releases 无附件**的（诗经、春秋）降级到 Releases 列表页，绝不臆造直链；改完 `grep '/apk/*.apk'` 须为 0。
- **QR 图仍编码旧路径**：文本链接改了，二维码没重出，扫码还是死链；用 `scripts/make_apk_qr.py` 统一重出，`qr_check.py` 19/19 PASS。
- **只剥第一遍就宣布达标**：残余常来自「生成物历史」（整站 HTML 快照），要第二遍定向清；两遍都要保护手写源与 webp。
- **filter-repo 后工作树被改**：它默认重写工作区，务必先 `cp -a` 站点文件、事后 sha256 回填核对。
- **易经 154 M 超线**：残留是历史里的 Android SDK 工具链 jar（104 个，最大 48.4 M）与书内 PDF，不属既定剥离路径——**不擅自扩围**，报告里如实标注待裁定。
- **`--force-with-lease` 不适用于 filter-repo 后的标签**：tag 已重写，直接 `--force --tags`。
- **Pages 只跟 main:/docs**：清史时别把 `docs/` 移出，否则站点空。
- 强推后所有人的旧 clone 作废，须通知重克隆；报告里写清这一句。

## 回滚

`backups/<日期>/pre-P2/<库名>.bundle` ＋ `pre-rewrite-HEAD.bundle`；回滚＝`git clone <bundle>` 后强推回 main，或直接以 bundle 为唯一真源重建。冷存目录保留原二进制，可按 `SHA256SUMS.coldstore.txt` 复原任一版安装包。
