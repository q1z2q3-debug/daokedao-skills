"""从原图抠「裂叶簇」真形模板（含内孔）。

源图分辨率下单片叶互相重叠、切不出来；能干净切出的是「裂叶簇」——
一簇 5–6 片裂叶 + 卷须根部，正是原图的成片语言。
判据：面积比 0.0008–0.014、solidity < 0.58、周长复杂度 > 2.2 —— 用形状而非大小筛。
产出 vec/叶簇真形.lib.json：外轮廓 + 内孔，质心归零、长边归一 1。
"""
import json
import os
import sys

import cv2
import numpy as np

SRC = sys.argv[1] if len(sys.argv) > 1 else \
    '/home/user/.doubao/agent_mode/workspace/.sessions/38459349869194242/attachments/attachment_1797255647_0'
S = 6
KEEP = [181, 72, 77, 251]      # 眼检：四块均带清晰裂缘（181 为主，六裂叶簇）


def resample(P, n=72):
    P = np.asarray(P, float)
    if len(P) < 3:
        return np.zeros((n, 2))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if d[-1] <= 1e-9:
        return np.zeros((n, 2))
    t = np.linspace(0, d[-1], n, endpoint=False)
    return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]


def main():
    g = cv2.imread(SRC)
    g = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY)
    big = cv2.resize(g, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (5, 5), 0)
    _, b = cv2.threshold(big, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    n, lab, st, cen = cv2.connectedComponentsWithStats(b, 8)
    tot = float(b.size)

    out = []
    for i in KEEP:
        x, y, w, h, _ = st[i]
        m = (lab[y:y + h, x:x + w] == i).astype(np.uint8) * 255
        cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        outer = max(cs, key=cv2.contourArea)
        holes = [c for k, c in enumerate(cs)
                 if hi[0][k][3] != -1 and cv2.contourArea(c) > 0.02 * cv2.contourArea(outer)]
        ox, oy = outer.reshape(-1, 2).mean(0)
        o = cv2.approxPolyDP(outer, 0.0032 * cv2.arcLength(outer, True), True)
        o = (o.reshape(-1, 2) - [ox, oy]).astype(float)
        L = max(np.ptp(o[:, 0]), np.ptp(o[:, 1]))
        o /= L
        hs = []
        for c in holes:
            hh = cv2.approxPolyDP(c, 0.004 * cv2.arcLength(c, True), True)
            hs.append(np.round(resample((hh.reshape(-1, 2) - [ox, oy]) / L), 4).tolist())
        out.append({'id': int(i), 'ar': round(w / h, 3), 'area': round(float(st[i, 4] / tot), 5),
                    'c': np.round(resample(o), 4).tolist(), 'holes': hs})

    os.makedirs('vec', exist_ok=True)
    json.dump({'src': os.path.basename(SRC), 'unit': '裂叶簇，长边归一 1，质心在原点',
               'clusters': out}, open('vec/叶簇真形.lib.json', 'w'), ensure_ascii=False)

    print('簇 %d' % len(out))
    for r, i in zip(out, KEEP):
        print('  id%-4d ar%.2f area%.4f 孔%d 点%d' % (r['id'], r['ar'], r['area'], len(r['holes']), len(r['c'])))

    for r in out:
        t = np.zeros((220, 220, 3), np.uint8)
        q = np.round(np.array(r['c']) * 190 + [110, 110]).astype(np.int32)
        cv2.fillPoly(t, [q], (110, 80, 50))
        cv2.polylines(t, [q], True, (255, 255, 255), 1)
        for hp in r['holes']:
            hq = np.round(np.array(hp) * 190 + [110, 110]).astype(np.int32)
            cv2.fillPoly(t, [hq], (20, 20, 20))
            cv2.polylines(t, [hq], True, (200, 200, 255), 1)
        cv2.putText(t, 'id%d h%d' % (r['id'], len(r['holes'])), (5, 16), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1)
        cv2.imwrite('/tmp/clu_%d.png' % r['id'], t)
    print('复核: /tmp/clu_<id>.png')


main()
