---
name: runze-daokedao-yili-fig
description: 为「润泽说 道可道」系列（礼记、诗经、论语等）绘制图二·义理图——手写 760×540 纸墨五色 SVG，一图一义、断语压底；并做批量渲图总览目检、单张放大复核、图一待供提示词档汇编。适用于：给某一课配义理图、一批十课成批生产图二、旧图返工（标注压线、元素无归属、构图不达义）、把图接入站点、生成「图一待供提示词-LJxxx-LJyyy.md」。
license: 内部使用，与 daokedao-* 各仓同口径
---

# 道可道图二·义理图画具

一图讲一义：**上见题、中见形、底得断**。人只看图也能说出这一节在讲什么。

## 1　画具

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from figkit import Fig, P, INK, OCH, BR, LINE, LG
```

`Fig(title, key)` 构造即画好外框、标题、赭线。`key` 就是文件名（如 `lj191b-xi-sheng`），必须给，漏了 `save()` 报 AttributeError。

| 方法 | 用途 |
| --- | --- |
| `rect(x,y,w,h, stroke=, fill=, lw=, dash=)` | 框、牌、带。**位置参数只有 x,y,w,h，填色一律关键字** |
| `line(x1,y1,x2,y2, color=, lw=, dash=)` | 线、轴、括线、虚线 |
| `t(x,y,s, size=11, color=INK, anchor='middle', spacing=0)` | 文字。靠右排用 `'start'`，靠左排用 `'end'` |
| `dot / ring / arr / xmark` | 点、环、带箭头线、叉 |
| `path(d, ...)` | 自定义路径（弧、碗、任意轮廓） |
| `gap(x1,y1,x2,y2, half=8)` | 线上开断口（纸色覆盖，不必另算缺口坐标） |
| `concl("一句")` | y=444 虚线 + y=470 结论字，**一节只画一次** |
| `save(out_dir)` | 写 `<out_dir>/<key>.svg`，默认 `./assets/fig` |

先自检：`python3 <skill>/scripts/figkit.py --demo /tmp/figdemo`，出一张四带图，能读即画具就位。

## 2　版面（定死，勿改）

画幅 760×540；外框 `(10,16,740,508)` + 内细框 `(22,28,716,484)`；标题 y52 字距 3；赭线 y66，x230→530；正文区 **86–430**；结论虚线 y444（60→700）；结论字 y470 13px。任何元素不得越过 y430，不得压框线、赭线、标题。

五色：纸 `#F7F4EE`、墨 `#25211D`、赭 `#994433`、褐 `#7C6D5C`、浅线 `#DCD5C8`、淡墨 `#9A9186`。**赭色是唯一强调色，一图不超过三处**，只用于「这一节真正的转折」。

字号：标题 15、正文 11–13、二级标注 9–10（`LG`）。图内文字用注疏口语，不堆书名号。

## 3　工作流

1. **定义一句话**：从本课 md 的「六　礼义」提炼断语，写进 `concl()`。断语要能独立成立，不是章节标题的复述。
2. **选形**：先查 `references/idioms.md`（语汇表 + 已用构图索引 + 返工记录），**能复用不新造**；同一批内不重复同一形。
3. **画**：一处元素一个调用，别在一行塞三段路径。
4. **目检**：`render_check.py` 出总览，`Read`，逐张放大可疑处（§4）。
5. **接线**：md 写 `{{fig:<key>|图二 · <断语> · <key>}}`；跑站内 `scripts/build_site.py`；核线上页与 SVG 直链。

## 4　目检清单（每张必过）

- 标题不重影：`Fig(...)` 已出题，**不要再手写一次标题**。
- 文字不压框线、不断线、不出画外（靠右排忘改 anchor 是最常见成因）。
- 填色必关键字；位置参数错位会出灰块压字。
- 元素归属明确：点、牌、块必须在「它所属的框」内，不能落在框外无所属（同心框最易犯）。
- 同类等齐：牌高低不一、点大小不齐，一律改齐或按义递变。
- 断口语义唯一：断口表「不可」，不作装饰。
- 结论行与上部内容留白 ≥14px。
- **画不成就换形**。动物与器物轮廓在本系列最难成立（曾两稿把牛画成带柄的盆），改用可数的带、轴、框表达同一义。

## 5　批量（十章一批）

```bash
python3 <skill>/scripts/render_check.py --dir assets/fig \
  --keys lj182b-bu-yan-chu,lj183b-bu-xian-jian,... --out /tmp/yili-batch.png
python3 <skill>/scripts/render_check.py --dir assets/fig --keys lj191b-xi-sheng \
  --out /tmp/one.png --cols 1 --zoom 1140      # 单张 1140 宽复核
```

总览 2 列、每图 760×540，一次读十张；改完重渲重看，直到无一处压线。

## 6　图一提示词档

```bash
python3 <skill>/scripts/emit_prompts.py --book book --glob 'LJ*.md' --nums 182-191 \
  --out 图一待供提示词-LJ182-LJ191.md --plan 曲礼下 --span '二·五十九 至 二·六十八'
grep -c '^## ' 图一待供提示词-LJ182-LJ191.md    # 须等于课数
```

**用 `--nums` 区间，不要靠通配符边界**：`LJ18[2-9]*.md` 收不到 LJ190/191，已踩过。

图一为场景图，**只写提示词，不擅生图**；作者回图后归位、裁右下「元宝AI生成」水印（裁底边 64px），裁前存 `assets/fig-src/带水印/`，返修旧帧存 `assets/fig-src/旧帧/`。

## 7　参考

- `references/idioms.md`　视觉语汇、已用构图索引、返工台账（选形前读）。
- `references/pipeline.md`　一批十课从取注疏到上线核验的完整管线（版本号、README/CHANGELOG 口径、推送与 503 重取）。

## 8　不做

- 不生成位图、不做渐变投影、不加装饰花纹。
- 不把图二画成图标墙：一图只有一条主脉。
- 不为迁就内容改版面常量（画幅、y444 线、赭线位），改内容。
