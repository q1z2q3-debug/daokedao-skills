## 1.0.20
- cizao-zaoxing：附件偏移的曲率约束与脱附校验入规范（d=min(0.55s, 0.30/κ)，脱附阈值 1.8d+0.35）；重叠门限 0.60→0.80。定稿 LNK 2.9 / 密度比 0.53。

## 1.0.19
- cizao-zaoxing：缠枝疏密节奏三招入规范（周向调制 / 间隙填空 / 全局重叠门限 0.60·(r1+r2)），开光留白改 8 向 rr 判定。附 LNK 密度实测拐点 2.4。

## 1.0.18
- cizao-zaoxing：新增真形叶簇提取（leaf_lib2.py）+ cluster_at 装配。判据由面积改形状（solidity<0.58、周长复杂度>2.2）——源图叶叶重叠、连成网，单片叶切不出，只能切裂叶簇；RETR_CCOMP 带内孔，勿填实。附方向铁律。

## 1.0.17
- cizao-zaoxing：新增「三·五 §6 两条硬律 + 开光置顶层」——密度不可跨语言直比（青花块面 42% vs 彩陶线面 25–28%）、开光面积占比须对齐参考图（约 28%）、开光置顶（纹饰落笔后再重置开光区重画，叶永不压人物）。同步 audit.py（墨覆盖/IoU/密度比）。

## 1.0.16　2026-12-14

- 新造器补「通用流水线：位图纹饰 → 矢量组件 → 按器装配」整节（SKILL.md 三·五）：
  potrace 矢量化前置（放大 3–4× / 高斯 / Otsu / 去小连通域 / 极性靠交换填充色）、
  组件库分类与归一化（面积比分档、宽高比 log2 分桶保形态多样）、
  **放弃等弧长画布双坐标**，改为页面 UV 画布逐点各向异性补偿 ax=PX/k、ay=PX·√(1+r′²)、
  缝藤+窄带横藤的缠枝布局与 x±TW 重复绘制。
- 脚本新增 `vec_trace.py`、`vec_lib.py`、`g16_vec_fit.py`。
- 贴图段补「POT 边长 P 与 VSC 必须同步」；复核加三条、死路加四条。

## 1.0.15　2026-12-14
- `runze-cizao-zaoxing` 补两条硬规：① **出图前先算 k、按 k 定母本比例**（阈值 5%→2%；正例 k=3.925 ↔ 母本 3.924 零压缩，反例 16:9 内压 9%）；② **细处按局部周长预缩** `k_local = r(y)/R_REF`（上肚 0.60、颈 0.22），否则纹样挤成细条、小葫芦成「8」字；颈波折不铺满带高。
- 案例推进至 v2：上肚补圆 +4.5%（鼓度 0.94→1.00）、容量 37.5 L、腹 ⌀40.0 / 上 ⌀24.0 / 腰 ⌀17.6 / 口 ⌀5.9。

## 1.0.14　2026-12-14
- 新增 `runze-cizao-zaoxing`：新造器（非复原）产线——参考图逐行取边得 r/H 剖面（去柄、无量纲）、**鼓度 s=2R/h_seg** 判饱满（<0.90 判瘦、≥0.95 饱满）、椭圆串残差 <2% 可重建；展开比 k=2πR/h 与母本宽高比对齐（差 >5% 必预缩）；AI 满铺带先搜周期，无周期改「断处立界」素柱双竖线（跨缝比 0.057 vs 硬挪缝 0.34～0.81）；细带 >6:1 交程序化；上器四条坑（y 向上、`y-H*0.5`、提线阈值、单件翻正）；四态＋三视图三等＋复核清单＋死路清单。附 `scripts/hulu_profile.py`（剖面实测）、`scripts/hulu_views.py`（三视图 SVG）。
- 案例：七子葫芦瓶（腹 ⌀39.9、腰 ⌀17.7、口 ⌀5.9、H 60；实测鼓度 下 1.12／上 0.94）。

## 1.0.13　2026-12-09
- 新增 `runze-vizbit-canvas`：vizbit 画布（智能画布 AIGC）编排技能——一镜一节点、「定人定地定时」三定提示词母句、生成历史回溯复现、成品落盘验收；画布 MCP 未就绪时的回退表（image-gen／video-gen／video-remix／tts），并在交付说明中标明来源。附 `references/prompt-recipes.md`：漫剧分镜镜表与营销图三件套两套配方、回溯三步、返工对照。
- 元数据补齐：`plugin.json` 收 `runze-devto-push`（1.0.12 漏收）与 `runze-vizbit-canvas`；`VERSION`／`plugin.json`／`marketplace.json` 与技能数（13）统一。

## 1.0.12　2026-12-08
- 新增 `runze-devto-push`：dev.to 发布（HTML→MD、台账去重、PUT 更新、四标签上限与坑）。

## 1.0.11　2026-12-07
- `runze-daokedao-apk`：补「正式签名」段（`/home/user/keys/runze-release.keystore`、alias `runze`，签后证书 ab46bead、体积与 SHA 必变、四处同步）；坑补 Manifest 须落 `app/src/main/`、首页下载块要进生成器 + `strip_blocks`、`apk_audit.py` 的 `BOOKS` 硬编码需补当册且 `--chats` 要扁平目录（各仓软链）。
- `runze-daokedao-yili-fig`：补收 `lj1h.py`、`lj1i.py`、`lj1j.py`（442–458 器物图谱与王制图谱引擎）。

## 1.0.8　2026-12-07

- runze-daokedao-yili-fig：收 `scripts/lj1g.py`（礼记图一第 33 批，课 430–441 图谱与人物并置）；
  `references/lj1.md` 追加「第 33 批补记」八条：altar 台面收分与竖直立面、plateau 出檐、台阶须落地、
  竹简密度、两框不可嵌套、点与引线衔接、仰面者与虚线长度。

## 1.0.7　2026-12-07

- runze-daokedao-yili-fig：收 `scripts/lj1f.py`（礼记图一第 32 批，课 418–429 图示型精描）；
  `references/lj1.md` 追加「第 32 批补记」八条：点列方向、位次连线、点阵悬空、环带四面、框内密竖线、密点阵勿抖动、末排线宽、右下朱印占位。

## v1.0.0　2026-12-07

- 建库，收 11 个技能。
- 新增插件清单 `plugin.json` 与市场条目 `marketplace.json`。
- 新增 `runze-scene-paint`：分层代码作画引擎（1328×1776，Pillow），含 030 复现脚本与画法准则。

## v1.0.1　2026-12-07

- `runze-daokedao-yili-fig` 增 `scripts/paint1.py`：白描稿「设色上纸」——纸底、纸纹、分区淡彩、四边压旧、右下朱印，出 1328 宽 JPG。
- `storykit.py` 回抄第 25/26 批画具：`hed/back/side/case_/footprint/coat/bowl`（含 `guan`、`coffin` 等已在库内）。
- 插件清单版本 1.0.1。

## v1.0.2　2026-12-07

- `runze-daokedao-yili-fig` 增 `scripts/lj1.py`：图一 Pillow 分层作画引擎（纸本直出，不经 SVG），含人物四姿与器物画具。
- 增 `references/lj1.md`：分层顺序、画具清单、三条铁律（衣袍填纸色／列距≥90／产物名须等于占位 key）。

## v1.0.3　2026-12-07

- 增 `runze-daokedao-yili-fig/scripts/lj1b.py`（第批分文件写法）与札记：社树叶为柔团、卧地者单立 `lying`、平铺器物须够大。

## v1.0.4　2026-12-07

- 增 `lj1c.py`（第 29 批）与札记：馒头坟、马、正坐、陶豆、官帽。

## v1.0.5　2026-12-07

- 增 `lj1d.py`（精描层：SS3、refine 洇墨/淡影/角压）与「纸本不填面」铁律。

## v1.0.6　2026-12-07

- 增 `lj1e.py`（第 31 批）与札记：门、帷、厩、犬、绖；矮墙与木料的三条防误读。
