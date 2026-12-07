---
name: runze-daokedao-apk
description: "润泽说 道可道系列书库的安卓安装包（APK）打包与发布：把已上线的 docs 站点打成零权限、断网可读的 WebView 阅读器（内嵌宋体子集、课页内嵌插图），走本地 aapt2/d8/apksigner 手工链或 GitHub Actions 出包，并按口径挂书库 docs/dl 与总站 apk/。用户提到「做 APK」「安卓安装包」「打个包发我」「APK 图标换新」「上架下载」时使用。"
---

# 润泽说 · 道可道系列 · 安卓安装包（APK）

把一个**已上线的书库站点**打成一个零权限、断网可读的安卓阅读器：WebView 宿主 + 全站离线资产 + 内嵌宋体。技能只管「打包与发布」，不管写书与排版（那是 `runze-daokedao-book`）。

## 何时用

用户提到：道可道某部「做 APK」「安卓安装包」「打个 apk」「装到手机上看」「上架下载」「APK 图标换新」。命中任一即进入本流程。

先确认三件事，缺一不打包：
1. 书库路径（如 `<chats>/…/daokedao-lunyu`）与 `VERSION` 当前值；
2. 站点 `docs/` 是否已可离线读（课页插图是否已是内嵌 `data:image/webp`/`base64`）；
3. 图标资源（`res/mipmap-*` 四档 + `mipmap-anydpi-v26/ic_launcher.xml` + 前景层 + `values/colors.xml`）。

## 三步

**一、备工具链（一次）**

```bash
bash scripts/bootstrap_sdk.sh      # → /home/user/apkbuild/{sdk,jdk17}
```

**二、建工程 + 灌资产**

```bash
cd <书库>
mkdir -p dist/apk-<slug>/app/src/main/{java/com/runze/daokedao<slug>,res,assets}
cp -r <skill>/templates/gradle <skill>/templates/gradle* <skill>/templates/gradlew* dist/apk-<slug>/
cp <skill>/templates/{AndroidManifest.xml,build.gradle,settings.gradle,gradle.properties} dist/apk-<slug>/
cp <skill>/templates/apk.yml <书库>/.github/workflows/apk.yml
cp <skill>/templates/MainActivity.java dist/apk-<slug>/app/src/main/java/com/runze/daokedao<slug>/
cp -r <图标包>/res dist/apk-<slug>/app/src/main/res          # 图标原样搬入，不做二次抠图
cp <skill>/scripts/build_apk_assets.py <书库>/scripts/
cp <skill>/scripts/build_apk.sh dist/apk-<slug>/
cp <skill>/templates/apk-config.example.json dist/apk-<slug>/apk-config.json
```

改 `apk-config.json` 六处：`slug`、`out`、`package`、`app_name`、`version_code`、`version_name`，以及 `site_prefixes`（本站绝对地址前缀，通常三条：带斜杠 https、不带斜杠 https、根绝对 `/daokedao-<slug>/`）与 `copy_dirs`（课页目录名）。

**三、出包**

```bash
python3 scripts/build_apk_assets.py <slug>
cd dist/apk-<slug> && ./build_apk.sh
```

产物落 `dist/<out>-v<name>.apk`。手工链不拉 gradle，约 1 分钟；CI 走 `apk.yml`（需 `gradlew`，模板已带）。

**正式签名（必用，别用 debug 包交付）**：`build_apk.sh` 默认用 `.debug.keystore` 签，审计「签名」门必 FAIL。对齐系列统一证书，用 `build/aligned.apk` 重签：

```bash
apksigner sign --ks /home/user/keys/runze-release.keystore --ks-key-alias runze \
  --ks-pass pass:$(cat /home/user/keys/runze-release.pass) --key-pass pass:$(cat /home/user/keys/runze-release.pass) \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out dist/<out>-v<name>.apk dist/apk-<slug>/build/aligned.apk
```

签完证书即 `ab46bead…`（`apksigner verify --print-certs` 可核），重签后体积会略增（v1 块），**SHA 必变**——书库 `docs/dl`、总站 `docs/apk`（本地副本，不入库）、总站 `SHA256SUMS`、Release 资产（先 DELETE asset 再同名重传）四处都要按新哈希/新体积更新。

## 五条验收（缺一不算完成）

1. **清单**：`aapt2 dump badging` 见 `package=…`、`versionCode`、`application-label`、`launchable-activity`，`minSdkVersion 21`、`targetSdkVersion 35`。
2. **签名**：`apksigner verify -v` 三项全 true（v1/v2/v3）；`zipalign -c -v 4` 通过。
3. **断链**：解包 `assets/*`，遍历每页 `href/src`，内部路径逐条 `os.path.exists`，结果必须 **0**。
4. **字体**：`assets/fonts/*.woff2` 存在；用 Chromium 打开 `file://…/index.html`，`document.fonts` 里两档 `loaded`，截图确认是宋体不是黑体。
5. **体积/权限**：`unzip -l | grep -c assets/ke` 等于课数；`AndroidManifest` 无 `<uses-permission>`。

## 发布三挂

- **书库**：`cp dist/<out>-v<name>.apk docs/dl/<out>-v<name>.apk`；`cd docs/dl && sha256sum *.apk > SHA256SUMS.txt`；首页按钮下加下载块，块用 `<!-- apk-dl:start --> / <!-- apk-dl:end -->` 包住（灌资产时会自动剥除，包内不留死链）。若首页由生成器出，**改模板**，别只改产物。
- **总站**（`runze-daokedao`）：按 `docs/APK-PUBLISHING.md` 收口——APK 进 `docs/apk/<slug>-<ver>.apk`、`build.py` 加 `APK_BOOKS` 条目、`segno` 出二维码（编码总站短链、`error=h`、`crispEdges`）、重算 `SHA256SUMS.txt`、`python3 build.py` 重建。书名未入册的（如《论语》尚未进总站书目）先入册，再挂包，不虚设入口。
- **私库**：把本工程的 `apk-config.json`、`build_apk_assets.py`、`build.sh` 与配置差异回灌 `runze-core-vault/projects/<书>/`，并在 `catalog/links.md` 记新直链。

- `AndroidManifest.xml` 必须落 `app/src/main/`；放工程根时 `build_apk.sh` 报 `can't read app/src/main/AndroidManifest.xml`。
- 首页下载块进生成器：在站点生成器里加 `apk_block(ver)`（包不存在返回空串），并把两条 `apk-dl` 标记写进 `apk-config.json` 的 `strip_blocks`，否则重灌资产会把死链带进包。
- `apk_audit.py` 的 `BOOKS` 是硬编码清单：新书未入册则 audit 报「合计 0 部」；先补 `('<slug>', '<repo>', '<书名>')` 再审。它读的是 `{chats}/<repo>/VERSION` 与 `{chats}/runze-daokedao/docs/apk/`，`--chats` 需传一个扁平目录（各仓软链进去即可）。

## 硬规矩

- 资产**不进库**（`dist/apk-*/app/src/main/assets/` 一律 gitignore，脚本可重跑）；`.debug.keystore` 与 `*.idsig` 也不进库。
- APK 本身与 `docs/dl/` 进库，跟书同版：`versionCode = 主×1000+次`（0.16.42 → 16042），`versionName = VERSION`。
- 升版要**六处同号**：`VERSION`、`CHANGELOG` 首条、`README`、`app/build.gradle`、`build.sh`（或 `apk-config.json`）、`apk.yml` 与下载块文件名/体积。
- 站点生成器若对「保留发布态」的课页不再重出，升版只影响首页/卷首 → 重出后跑 `scripts/verify.py`，必须 OK。
- 只搬用户给过的图；**不擅自重新生图、不二次抠图**、不改纸墨色值（`#F7F4EE`）。

## 坑（都真踩过）

- `aapt2 link` 必须有 `package` 属性，而 gradle 8 的 `namespace` 又不能同时留 `package`：源 Manifest 不写 `package`，`build.sh` 里 `sed` 生成临时件。
- JDK 17 的 `javac` 拒绝 `-bootclasspath` 配 `-target 11`（报 `--boot-class-path not allowed with target 11`），只用 `-classpath android.jar`。
- `/tmp` 会被回收：工具链放 `/home/user/apkbuild`，别放 `/tmp/apkbuild`。
- `sdkmanager` 要求 JDK 17；`HTTP_PROXY` 为空字符串时会 `MalformedURLException: no protocol`。本技能直接 curl 官方 zip，绕开 sdkmanager。
- 站点里的**根绝对**链接 `/daokedao-xxx/…`（图标、manifest）和 ke 页裸 `index.html` 回链在 `file://` 下必断，要按页深补 `../`。
- `@font-face` 家族名直接写成页面 CSS 里已有的 `"Noto Serif SC"`，就不必改 500 多页 CSS。
- debug 签名换机重装会冲突；正式 release 签名未定，交付时要说明。

## 发布前门禁：一键回归审计

出包并挂总站之后，**必须**跑一次全量审计；`15/15 PASS` 才允许对外说"已发布"。

```bash
python3 scripts/apk_audit.py --chats <chats 目录> --site <总站仓目录> --out <报告.md>
# 只看本地包，不联网：加 --offline
```

退出码 0 = 全过，1 = 有 FAIL。七门：清单 / 签名（须 `runze-release`，证书 SHA-256 `AB46BEAD…`）/ 权限与字体 / 断链 / 校验与二维码（解码须等于总站短链）/ 线上 200 且长度相符 / Release 资产。

**误报与真问题分账**（脚本已内置，别再手工绕）：
- 二维码：`cairosvg` 必须 `background_color='white'`，否则透明底解不出；单尺度解不出就换 640/960/1280/480 重试。
- zip 内文件名非 UTF-8：`n.encode('cp437').decode('utf-8')` 复原后再判断链。
- `<script>`/`<style>` 里的模板串不是链接，扫链前先剥掉。
- 包内不收的 `sitemap.xml`、`robots.txt`、`manifest.webmanifest`、`og.png`、`apple-touch-icon.png` 记为软链，不判 FAIL。
- Pages 504/503 是瞬时，HEAD 退避重试三次再下结论。

**踩过的真问题**：孝经曾用异证书（`99dd6b2e`）出包，重签才过；庄子包内留有 `../downloads/` 死链 33 处，根因是 `build_apk_assets.py` 的 `strip_hrefs` 正则只认 `<a href="X">纯文本</a>`，带属性/嵌套即漏——已改为 `<a[^>]*href="X"[^>]*>.*?</a>`，重出后清零。
