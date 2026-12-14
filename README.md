# 润泽说 道可道 · 技能与插件集

东方经典数字化出版与器物造形的工作台。14 个技能，一套插件清单，随书库一起演进。

- 书库总站：https://q1z2q3-debug.github.io/runze-daokedao/
- 礼记：https://q1z2q3-debug.github.io/daokedao-liji/
- 宋诗：https://q1z2q3-debug.github.io/daokedao-songshi/

## 装

把整个目录放进技能根（如 `~/.doubao/agent_mode/workspace/.user_skills/`），或只拷需要的子目录：

```bash
git clone https://github.com/q1z2q3-debug/daokedao-skills.git
cp -r daokedao-skills/skills/* ~/.doubao/agent_mode/workspace/.user_skills/
```

`plugin.json` 是插件清单（名称、版本、技能索引），`marketplace.json` 是单插件市场条目，
供支持插件市场的客户端直接挂载。

## 技能

| 技能 | 一句话 |
|---|---|
| `runze-daokedao-yili-fig` | 图二·义理图：760×540 纸墨五色 SVG，一图一义、断语压底 |
| `runze-daokedao-book` | 成书与配图：封面、扉页、譬喻图、单文件 HTML 阅读版、Pages 推送 |
| `runze-shijing-figure` | 诗经白描配图与「图＋朗读＋引句」篇目短片 |
| `runze-scene-paint` | 分层代码作画：Pillow 出 1328×1776 竖幅配图，可复现不依赖外链 |
| `runze-daokedao-apk` | 书库 APK 打包与发布（零权限 WebView 阅读器） |
| `runze-daokedao-repo-ops` | 仓库治理与瘦身六步 |
| `runze-chunqiu-pace` | 春秋系列推进节拍器 |
| `daokedao-poem-audio` | 蒙学诗吟诵／跟读音轨流水线 |
| `sancai-wuyun-3d` | 三才五蕴可旋转三维模型页 |
| `sancai-wuyun-diagrams` | 三才五蕴杯／管模型 SVG |
| `btcu-cognitive-layer` | BTCU 认知网关（复用判准、冲突转人工） |
| `runze-devto-push` | dev.to 发布（HTML→MD、台账去重、四标签上限） |
| `runze-vizbit-canvas` | vizbit 画布编排（一镜一节点、三定母句、历史回溯） |
| `runze-cizao-zaoxing` | 新造器：实测剖面取形锚、鼓度判饱满、母本按齿轮比零压缩、细处按周长预缩、满铺带断处立界、四态上器与三视图 |

## 两条画线

- **白描**（`yili-fig`／`shijing-figure`）：一根墨线，赭标其一，用于义理图与故事图；判准是「一图一义」。
- **分层代码作画**（`scene-paint`）：色、光、氛围，用于整幅配图；判准是「三定」——定人、定地、定时。

白描负责说清，分层作画负责动人；同一部书里各安其位。

## 许可

CC BY-NC-SA 4.0。
