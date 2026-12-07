# 一批十课：从注疏到上线

以礼记仓（`daokedao-liji`）为例；诗经、论语诸仓同法，改仓名与节号即可。

## 0　开工前复位

`/tmp` 常被清空，画具与脚本一律从技能取，不要依赖临时目录：

```bash
S=<skill>/runze-daokedao-yili-fig
python3 $S/scripts/figkit.py --demo /tmp/figdemo    # 先确认画具可用
```

## 1　取经注疏

主源：陕西师大《礼记正义》分卷页（`ssjdd.snnu.edu.cn/sbw/info/1034/<卷>.htm`）。取法：

```bash
curl -s -m 30 <url> -o /tmp/vol.htm
python3 - <<'PY'   # 剥 script/标签、&nbsp;→空格、压空行，再按 [疏] 切段
PY
```

- 卷五 `2142.htm` 首页题「卷五 曲礼下第二」，`split('[疏]')` 得 34 parts；part33 是版权行。
- 定位用**简体锚点**（「卷五 曲礼下第二」），勿用繁体检索（会假阴性）。
- 卷末未必换篇：曾据卷四末误断「曲礼下全篇收」，实为卷五仍是曲礼下。**每卷开工先读首页题名**。

## 2　写课

`book/LJ%03d-要字.md`，一课一节，十一节体例固定顺序：一解题／二经文（【经】繁体＋【注】＋【疏】摘句）／三字义与句读／四今译／五章旨／六礼义（四层，末层「与今日何干」）／七分寸与边界（五条「不可」）／八存疑（四至五条）／九跨典（三条）／十　双卡（两列表）／十一　图。

小标题用全角空格分隔（`## 十　双卡`），别写成 `## 十·双卡`。

十一节图段：

```html
<div class="ph">图一 · 待供 · lj182a</div>

<details class="prompt"><summary>图一提示词（供作者绘图用）</summary>

画……不写文字、不画人。赭色只用在……

</details>

{{fig:lj182b-bu-yan-chu|图二 · 断语 · lj182b}}
```

## 3　画图二

见 SKILL.md §3–§5。键名 `lj<课号>b-<要字拼音连字符>`，一张一课，命名即内容。

## 4　提示词档

```bash
python3 $S/scripts/emit_prompts.py --book book --glob 'LJ*.md' --nums 182-191 \
  --out 图一待供提示词-LJ182-LJ191.md --plan 曲礼下 --span '二·五十九 至 二·六十八'
grep -c '^## ' 图一待供提示词-LJ182-LJ191.md
```

## 5　升版与口径（四处同号）

1. `VERSION` → 新号（每批 +0.0.1，课数累加）。
2. `CHANGELOG.md` 置顶新条：成课清单、本批主线、注疏要点、图二返工明细、图一待供累计、站点已刊数。篇界若有订正，**明写订正**。
3. `README.md` 三处：抬头版次与课数、体例段的提示词档清单、进度段「已刊 N 课」与「下一篇」。
4. `CITATION.cff` 的 `version`。

## 6　构建与推送

```bash
python3 scripts/build_site.py          # 末行应为 built N ke; version x.y.z
git add -A && git commit -m "vX.Y.Z：<篇> <节段> N章（LJxxx–LJyyy）"
git push https://x-access-token:<token>@github.com/<owner>/daokedao-liji.git main
```

## 7　核线上

```bash
curl -s .../index.html | grep -o '已刊 <em>[0-9]*</em> 课\|v0\.1\.[0-9]*'
for n in ...; do code=$(curl -s -o /dev/null -w '%{http_code}' .../k/lj$n.html); done
for k in ...; do code=$(curl -s -o /dev/null -w '%{http_code}' .../assets/fig/$k.svg); done
```

Pages 首轮常返 503（CDN 未热），**用无参数直链重试**（带 `?v=` 更易 503）。重试至 200 即算通。

## 8　交付

`present_files` 分两组：本批十个 GitHub 单章页链接；本批十张 SVG 直链。另一组单交提示词档（本地 md 路径，会自动转 aka 链接）。不把图写成 markdown 图片链接。

## 9　常犯

- 攒批不推：每批落地即构建、升版、推送、回直链，不攒。
- 图一擅生图：只写提示词，作者供图。
- 通配符收漏课：凡按课号取值，一律用 `--nums` 区间。
- 旧口径不回改：篇界、课数订正后，README/CHANGELOG 必须同一轮改完。
