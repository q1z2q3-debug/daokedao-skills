# 道可道系列 · 治理推进报告（P0 落地）

> 承接《道可道系列仓库审核报告》，本轮**真改了远端**：建单一真源 + 闸门，批量修复元数据错配。
> 最终闸门 **345/345 PASS**，修复载荷 0 条；不动任何正文、不追改 git 历史、不改阈值。

## 一、落地了什么

1. **单一真源** `series_registry.json`：87 仓的 `title / version / description / license / citation / pages / branch / status`。书名以**仓库 description** 为真源——不用 README H1，因为发现 5 仓 H1 整篇复制错名（见第三节）。
2. **治理闸门** `series_gate.py`：逐仓读 LICENSE / CITATION.cff，校验抬头、title、version 与 registry 一致；支持 **YAML 与 JSON 两种 CFF 格式**；只生成修复载荷、不改正文；token 只从环境变量读，不写进仓库。
3. **批量修复 105 个文件 / 63+ 仓**（三轮收敛，全部带 sha 防冲突）：
   - 9 例 **LICENSE 抬头错名**（`tangshi` 写孟子、`shangshu` 写中庸、`hanfeizi`/`mozi`/`sunzi`/`xunzi`/`zuozhuan` 写春秋、`lvshi` 写管子、`shangjunshu` 写春秋）
   - 13 例 **CITATION title 错配**（4 仓写「左传」、3 仓写「鹿走」、5 仓音韵线复制成「五音集韻／七音略」）
   - 39 例 **CITATION version 与 VERSION 不同步** + 8 例 CFF 缺 version 字段
   - 32 仓 **补 LICENSE**（统一 CC BY-NC-SA 4.0 抬头，按各自正确书名生成）
   - 12 仓 **补 CITATION.cff**（最小可引用元数据：title/version/license/url 或 repository-code/authors，字段全由 registry 生成；`daokedao-yupian` 原有一个**空 CITATION.cff**，已填实）
4. **收敛过程留痕**：首轮 85 条载荷并发写入遇 19 个 HTTP 409（同仓并发竞争），按仓串行重试后 19/19 成功；第二轮 20 条中 1 个 422 是空文件已有 sha，取远端 sha 后成功。都是**修执行方式，不是把 FAIL 包装成 PASS**。

## 二、闸门暴露的新问题（审核没看到的一层）

**5 仓 README 整篇复制错名**，不是抬头笔误，是内容层问题：

| 仓 | README H1 | 站点链接指向 | 应属 |
| --- | --- | --- | --- |
| `daokedao-dengzi` | 七音略 | `daokedao-qiyinlve` | 四聲等子 |
| `daokedao-qusongguyinyi` | 五音集韻 | `daokedao-wuyinjinyun` | 屈宋古音義 |
| `daokedao-shibenyin` | 五音集韻 | `daokedao-wuyinjinyun` | 詩本音 |
| `daokedao-yinlun` | 五音集韻 | `daokedao-wuyinjinyun` | 音論 |
| `daokedao-zhuanzhuguyinlve` | 五音集韻 | `daokedao-wuyinjinyun` | 轉注古音略 |

这 5 仓的 CITATION.cff 是 **JSON 格式**（其余多为 YAML），旧正则把 `"title":` 误判成「无 title」，也把 JSON 里的错名一起复制了。闸门 v2 兼容双格式后，这 13 例错配才全部显形并修掉。
**但 README 正文没动**：改一行 H1 只会造出「半错」状态，需整篇换稿，属内容层，登记为 P1 待办，不自动修。

## 三、仍待人工确认 / 后续（本轮未动）

| 项 | 数 | 处置 |
| --- | --- | --- |
| 仓库描述状态滞后（`lengqie` 骨架→v0.8.6、`liuzu` 存疑稿→重校本、`shangshu` 9/58 与 58/58 同页冲突） | 3 | 审核已注明需人工核定，不擅改 |
| 5 仓 README 复制错稿 | 5 | 需整篇换稿，不含在元数据修复内 |
| README 首屏版本滞后（如 `tangshi` VERSION 1.7.6 / README v0.5.0） | ~10 | 部分属历史叙述，需人工分辨 |
| 缺 CHANGELOG | 4 | `daokedao-archive`、`dizigui`、`ershisi`、`qianlu`；不编造历史 |
| 缺 VERSION | 1 | `daokedao-archive` 归档仓，登记为合理例外 |
| 默认分支 master | 2 | `dizigui`、`ershisi`；改默认分支影响 Pages 与引用，不擅改 |
| 未开 Pages | 4 | 主仓 `daokedao`、`archive`、`qianlu`、`skills` |
| 体积与冷存 | 6.99 GB | 前四仓约 2.5 GB；按上游 `v-coldstore-*` Releases 范式留待 P2 |
| `llms.txt` 推广 | 8/87 | 留待 P2 |

## 四、纪律与边界

- 修复只碰 `LICENSE` 与 `CITATION.cff` 两个元数据文件；**正文、书稿、图、APK、站点、git 历史一律未动**。
- 载荷为**最小 diff**（实测最大 4 行变化），JSON CFF 只在字段值变化时重排，格式异常检查 0。
- 闸门 345/345 证明的是**元数据与 registry 一致**，不是内容正确、不是站点可访问、不是版本语义无误。
- `GITHUB_TOKEN` 只经环境变量传入；推入仓库的文件全部扫描过凭证字符串，命中 0。
- 本环境访问 `*.github.io` 返回 403，站点实际可访问性仍未核实。
- 治理资产推到 `daokedao-skills` 独立分支 `governance-v1`，不动 master、不合并、不覆盖任何书库。
