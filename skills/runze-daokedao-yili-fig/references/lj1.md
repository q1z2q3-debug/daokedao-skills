# lj1 —— 礼记图一 Pillow 分层作画

引擎：`scripts/lj1.py`。稿面 760×400，2 倍超采样，缩 1328 宽出 JPG（约 24–48KB）。
分层顺序：纸底(245,238,222) → 纸纹 → 淡彩 `WASH` → 墨线（地/墙/器物/人形）→ 赭点(每课仅一处) → 压旧 10% → 朱印 64px。

画具（与白描同源，s 为缩放，y 为足底）：
`fig_front / fig_side / fig_back / kneel_side / bendfig / small_fig / bowl / case_ / cart / meat / gnd / arrow`

三条铁律：
1. **衣袍必须填纸色**（`fill=PAPER`），内部骨架线被遮，只露头、袖、足；不填则读成「方块套在杆上」。
2. **同列人物间距 ≥ 90**（稿面单位）。人高约 60–72，间距小即叠成一柱。
3. 线宽 `KW=1.35` 是 760 稿面的下界；再细则缩到 1328 后断续。

产物名必须是 `<key>.jpg`，即 `ljNNNa-tu1.jpg`——构建器 `story()` 查的是占位 key，查不到就回落 `book/story/*.html` 的白描。
