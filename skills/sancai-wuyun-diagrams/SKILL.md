---
name: sancai-wuyun-diagrams
description: 生成、校对或修改“三才五蕴”的杯模型与通道模型 SVG。杯模型为色底加受想行识四瓣竖壁，有平面俯视、斜俯视、陶瓷顶视与三视图四版；管模型为色受想行识五瓣纵壁、横放，有三视图和“薄壁到实心”的壁厚序列；两图可同框并置，但不合成一器。支持指定缺瓣并显示漏水/漏压。用于用户要画杯/管几何示意、五蕴配图、缺瓣漏水图、斜视杯、陶瓷茶杯、杯/管三视图、管壁薄厚图、杯管同框图，或要把这套图批量生成为 SVG/配图插件时。
---

# 杯与管 SVG

## 先读几何

生成前完整读取 `references/geometry.md`。那里是几何契约；不要只凭本文件的摘要画图。

## 快速生成

```bash
python3 scripts/generate.py --shape both --out assets/examples --force
python3 scripts/generate.py --shape cup-oblique --out assets/examples/cup-four-petals-oblique.svg --force
python3 scripts/generate.py --shape teacup --out assets/examples/teacup-wuyun.svg --force
python3 scripts/generate.py --shape three-view --out assets/examples/cup-three-views.svg --force
python3 scripts/generate.py --shape pipe-three --out assets/examples/pipe-three-views.svg --force
python3 scripts/generate.py --shape pipe-wall --out assets/examples/pipe-wall-series.svg --force
python3 scripts/generate.py --shape fusion --out assets/examples/cup-pipe-3d.svg --force
python3 scripts/generate.py --shape cup --missing 2 --out cup.svg --force
python3 scripts/generate.py --shape pipe --missing 0 --out pipe.svg --force
```

- `--shape both` 输出平面杯、斜视杯、陶瓷茶杯、杯三视图、管图、管三视图、管壁序列、同框图和 `preview.html`。
- `--shape cup-oblique` 只输出斜视杯：杯口、内壁、杯底可见；四瓣不变。
- `--shape teacup` 只输出陶瓷顶视茶杯：色在中央为底，受想行识四瓣，带杯柄。
- `--shape three-view` 只输出杯体三视图：主视图、俯视图、左视图，带投影线。
- `--shape pipe-three` 只输出管三视图：主视、俯视、A 向端面；薄壁，端面五瓣。
- `--shape pipe-wall` 只输出管壁序列：薄壁、中壁、厚壁、实心。
- `--shape fusion` 只输出同框图：斜视杯、横管，各自立体，不合成一器。
- `--missing` 省略时为 0；`--cup-missing` / `--pipe-missing` 可分别指定。
- 输出目录不存在会自动创建；默认不覆盖，需要时加 `--force`。

## 参数

| 形状 | 缺瓣索引 | 顺序 |
|---|---|---|
| 杯 | 0–3 | 0 识、1 受、2 想、3 行 |
| 管 | 0–4 | 0 色、1 受、2 想、3 行、4 识 |

杯的色是底，不参与四瓣计数；管的色是壁的一瓣，管没有单独的底。

## 硬约束

1. 杯：色为底；受想行识为四瓣竖壁，每瓣 90°，竖切通体。缺一瓣，侧壁整条缺口，水漏。
2. 管：色受想行识为五瓣纵壁，每瓣 72°，沿管长通体；管横放，没有单独的底。缺一瓣，沿全长缺口，水漏/失压。
3. 不画同心五层；不画横向条带；不把管沿长度切成五段。
4. “不是五断”按“不是沿管长切五段、不是同心五层”实现；如果用户改口为“不是五处断口”，停下来确认，不自行改几何。
5. 画闭合导管，不画半开槽；否则“缺一瓣即漏/不成管”不成立。
6. 同框图只并置两张立体，不把杯和管合成一个器件；不做物理连接带。
7. 斜视杯只改视角，不改四瓣几何：杯口画椭圆，杯壁从口沿前弧起；平面杯保留，不覆盖。
8. 陶瓷茶杯是四瓣，不是碗的五瓣；色在中央为底，杯柄只作识别符。
9. 杯三视图按第一角投影：主视图、俯视图、左视图；主视图和左视图只画可见半边，被遮瓣用文字注明，不能硬画成四块侧板。
10. 管三视图的主视/俯视是 3D 五色包覆，不是平色板；五瓣全貌放 A 向端面。端面壁薄，中央“空”无色留白，不填暗色。
11. 管壁序列只改壁厚：薄 15%、中 35%、厚 57%、实心 100%；五瓣始终各 72°。实心没有中心孔，标“空尽，不通；不成管”。
12. 图是示意，不用于工程测量；不要把“缺一瓣”画成小孔。

## 输出

- 平面杯：`cup-four-petals.svg`（保留，不覆盖）
- 斜视杯：`cup-four-petals-oblique.svg`
- 陶瓷茶杯：`teacup-wuyun.svg`
- 三视图：`cup-three-views.svg`
- 管：`pipe-five-petals.svg`
- 管三视图：`pipe-three-views.svg`
- 管壁序列：`pipe-wall-series.svg`
- 同框：`cup-pipe-3d.svg`
- 预览：`preview.html`

需要配图交付时，优先给 SVG；需要位图时再从 SVG 渲染 PNG，不要反向重画。

## 自检

1. 同框图出现“杯是杯”“两种立体”“同框”；不画物理连接带。
2. 平面杯恰好 4 个 `class="petal"`，其中 1 个 `missing`；斜视杯恰好 4 个 `class="petal"`，无缺瓣。
3. 管图恰好 5 个 `class="petal"`，其中 1 个 `missing`。
4. 杯图有“色（底）”，管图有“色亦一瓣”。
5. 陶瓷茶杯恰好 4 个 `class="petal"`，有“五蕴皆空”“杯柄”，且“色”在中央。
6. 不含 `<script>`；索引越界应报错。
7. 杯三视图恰好 4 个 `class="petal"`、6 段可见壁；含“主视图”“俯视图”“左视图”“后壁受被遮”“右壁想被遮”。
8. 管三视图恰好 5 个 `class="petal"`，有“主视图”“俯视图”“左视图”“薄壁”“色亦一瓣”。
9. 管壁序列恰好 20 个 `class="petal"`，有“薄壁”“中壁”“厚壁”“实心”“空尽”“不成管”。
10. 运行 `python3 -m unittest discover -s tests -v`（仓库含 tests 时）或检查 `assets/examples/` 的成品。
