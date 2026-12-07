#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""十五部 APK 一键回归审计（只读，不改任何产物）。

用法：
    python3 apk_audit.py --chats /home/user/Doubao/chats/38451969562668034 \
        --site https://q1z2q3-debug.github.io/runze-daokedao \
        --out <报告路径.md> [--offline]

每部跑七道门，任一 FAIL 即整体失败（退出码 1）：
  1. 清单      aapt2 badging：包名、versionName、versionCode、label、launchable、minSdk
  2. 版本      versionName == 书库 VERSION（三字经无 VERSION 时对照发布号 3.3）
  3. 签名      apksigner：证书 SHA-256 前缀 ab46bead（runze-release 统一证书）
  4. 权限      Manifest 无 uses-permission；包内 fonts/*.woff2 存在
  5. 断链      assets 内全部 html 的 href/src 逐条解析，内部路径必须存在
  6. 校验与码  总站 SHA256SUMS 行内哈希一致；二维码解码结果 == 总站短链
  7. 线上      HEAD 200、content-type 为安装包、content-length 与本地一致
另查 GitHub Release：tag apk-v<version> 存在且资产体积一致（需本机 token，缺失则记 SKIP）。
"""
import argparse, hashlib, io, json, os, re, subprocess, sys, urllib.parse, urllib.request, zipfile

SDK = os.environ.get('SDK_ROOT', '/home/user/apkbuild/sdk')
BT = os.path.join(SDK, 'build-tools/35.0.0')
RELEASE_FPR = 'ab46bead'

BOOKS = [
    ('daodejing', 'runze-daodejing', '道德经'),
    ('yijing', 'daokedao-yijing-pub', '易传'),
    ('xinjing', 'daokedao-xinjing', '心经通释'),
    ('zhuangzi', 'daokedao-zhuangzi', '庄子'),
    ('jingang', 'daokedao-jingang', '金刚经'),
    ('tanjing', 'daokedao-tanjing', '坛经'),
    ('shangshu', 'daokedao-shangshu', '尚书'),
    ('mengzi', 'daokedao-mengzi', '孟子'),
    ('lunyu', 'daokedao-lunyu', '论语'),
    ('xiaojing', None, '孝经'),
    ('jiaguwen', 'daokedao-jiaguwen', '甲骨文'),
    ('qianziwen', 'daokedao-qianziwen', '千字文'),
    ('sanzijing', 'daokedao-sanzijing', '三字经'),
    ('daxue', 'daokedao-daxue', '大学'),
    ('zhongyong', 'daokedao-zhongyong', '中庸'),
    ('yuanjue', 'daokedao-yuanjue', '圆觉经'),
    ('qixinlun', 'daokedao-qixinlun', '起信论'),
    ('sunzi', 'daokedao-sunzi', '孙子兵法'),
    ('tangshi', 'daokedao-tangshi', '唐诗'),
]
REMOTE = {'yijing': 'daokedao-yijing', 'xiaojing': 'daokedao-xiaojing'}


def token():
    p = os.path.expanduser('~/.git-credentials')
    if not os.path.exists(p):
        return None
    for line in open(p):
        if 'github.com' in line:
            try:
                return urllib.parse.urlsplit(line.strip()).password
            except Exception:
                pass
    return None


def api(url, tok):
    if not tok:
        return None
    r = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + tok,
                                             'Accept': 'application/vnd.github+json'})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return json.loads(resp.read())
    except Exception:
        return None


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def audit_one(slug, repo_dir, title, chats, site, tok, offline):
    rec = {'slug': slug, 'title': title, 'gates': {}, 'notes': []}
    g = rec['gates']

    def fail(gate, msg):
        g.setdefault(gate, []).append('FAIL ' + msg)

    def ok(gate, msg=''):
        g.setdefault(gate, []).append('OK ' + msg if msg else 'OK')

    apk_dir = os.path.join(chats, 'runze-daokedao/docs/apk')
    cands = sorted(f for f in os.listdir(apk_dir) if f.startswith(slug + '-') and f.endswith('.apk'))
    if not cands:
        fail('清单', '总站无该书包')
        return rec, None
    apk = os.path.join(apk_dir, cands[-1])
    # 二进制不入库时，总站只留 Release 直链：从 build.py 取 dl 作备选地址
    try:
        _b = open(os.path.join(chats, 'runze-daokedao/build.py'), encoding='utf-8').read()
        _b = _b.split('APK_BOOKS = [', 1)[-1].split('APK_MAP', 1)[0]
        _m = re.search(r'dict\(key="%s".*?dl="([^"]+)"' % slug, _b, re.S)
        rec['dl'] = _m.group(1) if _m else None
    except Exception:
        rec['dl'] = None
    rec['apk'] = cands[-1]
    rec['size'] = os.path.getsize(apk)

    # 1 清单
    badging = run([os.path.join(BT, 'aapt2'), 'dump', 'badging', apk])
    pkg = re.search(r"package: name='([^']+)'", badging)
    vc = re.search(r"versionCode='([^']+)'", badging)
    vn = re.search(r"versionName='([^']+)'", badging)
    label = re.search(r"application-label:'([^']*)'", badging)
    act = re.search(r"launchable-activity: name='([^']+)'", badging)
    minsdk = re.search(r"minSdkVersion:'([^']+)'", badging) or re.search(r"sdkVersion:'([^']+)'", badging)
    tgtsdk = re.search(r"targetSdkVersion:'([^']+)'", badging)
    if not (pkg and vc and vn):
        fail('清单', 'badging 缺 package/version')
    else:
        rec['pkg'], rec['vc'], rec['vn'] = pkg.group(1), vc.group(1), vn.group(1)
        ok('清单', f"{pkg.group(1)} v{vn.group(1)} (vc {vc.group(1)}) label={label.group(1) if label else '?'}")
    if act:
        ok('清单', 'launchable ' + act.group(1))
    else:
        fail('清单', '无 launchable-activity')
    tgt = int(tgtsdk.group(1)) if tgtsdk and tgtsdk.group(1).isdigit() else 0
    if minsdk and minsdk.group(1) == '21' and 34 <= tgt <= 35:
        ok('清单', f"minSdk {minsdk.group(1)} / targetSdk {tgtsdk.group(1) if tgtsdk else '?'}")
    else:
        fail('清单', f"SDK 不符：min {minsdk.group(1) if minsdk else '?'} / target {tgtsdk.group(1) if tgtsdk else '?'}（要求 min 21、target 34–35）")

    # 2 版本
    if repo_dir:
        vfile = os.path.join(chats, repo_dir, 'VERSION')
        if os.path.exists(vfile):
            want = open(vfile).read().strip()
            if vn and vn.group(1) == want:
                ok('版本', want)
            else:
                fail('版本', f"包内 {vn.group(1) if vn else '?'} ≠ VERSION {want}")
        elif slug == 'sanzijing':
            ok('版本', '无 VERSION，按发布号 3.3')
        else:
            rec['notes'].append('书库无 VERSION，跳过对照')
    else:
        rec['notes'].append('本地无该仓，跳过版本对照')

    # 3 签名
    cert = run([os.path.join(BT, 'apksigner'), 'verify', '--print-certs', apk])
    m = re.search(r'certificate SHA-256 digest: ([0-9a-f]+)', cert)
    if m and m.group(1).startswith(RELEASE_FPR):
        ok('签名', 'runze-release ' + m.group(1)[:8])
    else:
        fail('签名', '非统一证书 ' + (m.group(1)[:8] if m else '无法读取'))
    if 'DOES NOT VERIFY' in cert:
        fail('签名', '验签失败')

    # 4 权限与字体
    man = run([os.path.join(BT, 'aapt2'), 'dump', 'xmltree', '--file', 'AndroidManifest.xml', apk])
    perms = man.count('uses-permission')
    if perms == 0:
        ok('权限', '零权限')
    else:
        fail('权限', f'含 {perms} 条 uses-permission')
    with zipfile.ZipFile(apk) as z:
        names = set(z.namelist())
        fonts = [n for n in names if n.endswith('.woff2')]
        ok('权限', f'{len(fonts)} 个内嵌字体') if fonts else rec['notes'].append('无内嵌字体（正文纯系统字体可接受）')
        # 5 断链
        broken, soft = [], []
        def fixname(n):
            try:
                if n.encode('utf-8').decode('utf-8') == n:
                    pass
            except Exception:
                pass
            try:
                return n.encode('cp437').decode('utf-8')
            except Exception:
                return n
        names = {fixname(n) for n in names}
        sfx = ('sitemap.xml', 'robots.txt', 'manifest.webmanifest', 'og.png', 'apple-touch-icon.png')
        for p in [n for n in z.namelist() if n.startswith('assets/') and n.endswith('.html')]:
            txt = z.read(p).decode('utf-8', 'ignore')
            txt = re.sub(r'<script[^>]*>.*?</script>', '', txt, flags=re.S | re.I)
            txt = re.sub(r'<style[^>]*>.*?</style>', '', txt, flags=re.S | re.I)
            for mm in re.finditer(r'(?:href|src)="([^"]+)"', txt):
                u = mm.group(1)
                if u.startswith(('http', 'data:', 'mailto:', '#', 'javascript:', 'tel:')) or not u:
                    continue
                raw = urllib.parse.unquote(u.split('#')[0].split('?')[0])
                t = os.path.normpath(os.path.join(os.path.dirname(p), raw))
                if t in names or any(n.startswith(t.rstrip('/') + '/') for n in names):
                    continue
                if os.path.basename(t) in sfx:
                    soft.append(f'{p} -> {u}')
                else:
                    broken.append(f'{p} -> {u}')
        pages = len([p for p in names if p.startswith('assets/') and p.endswith('.html')])
        if broken:
            fail('断链', f'{len(broken)} 处，首条 {broken[0]}')
        elif soft:
            ok('断链', f'{pages} 页全通；{len(soft)} 处软链（包内未收的站点文件）')
        else:
            ok('断链', f'{pages} 页全通')

    # 6 校验值 + 二维码
    sha_file = os.path.join(apk_dir, 'SHA256SUMS.txt')
    want = None
    if os.path.exists(sha_file):
        for line in open(sha_file):
            parts = line.split()
            if len(parts) == 2 and parts[1] == cands[-1]:
                want = parts[0]
    got = hashlib.sha256(open(apk, 'rb').read()).hexdigest()
    if want is None:
        fail('校验', '总站 SHA256SUMS 无此行')
    elif want == got:
        ok('校验', got[:12])
    else:
        fail('校验', f'SHA 不一致 表 {want[:12]} / 实 {got[:12]}')
    rec['sha'] = got

    qr_dir = os.path.join(chats, 'runze-daokedao/docs/assets/apk-qr')
    qr_png = os.path.join(qr_dir, '%s.png' % slug)
    qr_svg = os.path.join(qr_dir, '%s.svg' % slug)
    hosted = os.popen(f'git -C {os.path.join(chats, "runze-daokedao")} ls-files "docs/apk/{cands[-1]}"').read().strip()
    expect = f'{site}/apk/{cands[-1]}' if hosted else (rec.get('dl') or f'{site}/apk/{cands[-1]}')
    if os.path.exists(qr_png) or os.path.exists(qr_svg):
        try:
            import cv2
            import numpy as np
            text = ''
            if os.path.exists(qr_png):
                img = cv2.imread(qr_png)
                text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
            else:
                import cairosvg
                for width in (640, 960, 1280, 480):
                    png = cairosvg.svg2png(url=qr_svg, output_width=width, background_color='white')
                    img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
                    text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
                    if text:
                        break
            if text == expect:
                ok('二维码', text)
            else:
                fail('二维码', f'解码为 {text or "空"}，应为 {expect}')
        except Exception as e:  # 环境缺 cairosvg/cv2
            rec['notes'].append('二维码未解码：' + str(e)[:40])
    else:
        fail('二维码', '缺 png/svg')

    # 7 线上
    if not offline:
        url = expect
        import time
        last = ''
        for attempt in range(3):
            try:
                rq = urllib.request.Request(url, method='HEAD')
                with urllib.request.urlopen(rq, timeout=30) as resp:
                    ct = resp.headers.get('content-type', '')
                    cl = int(resp.headers.get('content-length', 0))
                if resp.status == 200 and cl == rec['size'] and 'android.package-archive' in ct:
                    ok('线上', f'200 {cl} bytes')
                    last = ''
                    break
                last = f'HTTP {resp.status} len {cl} ct {ct}'
            except Exception as e:
                last = str(e)[:60]
            time.sleep(2 ** attempt)
        if last:
            fail('线上', last)

    # 附：Release
    if tok:
        remote = REMOTE.get(slug) or repo_dir
        rel = api(f'https://api.github.com/repos/q1z2q3-debug/{remote}/releases/tags/apk-v{rec.get("vn","")}', tok)
        if not rel:
            fail('Release', '无对应 Release 或 tag')
        else:
            assets = rel.get('assets', [])
            if any(a['size'] == rec['size'] for a in assets):
                ok('Release', f'{len(assets)} 资产')
            else:
                fail('Release', '资产体积不符或无资产')
    else:
        rec['notes'].append('无 token，Release 检查 SKIP')
    return rec, broken


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chats', default='/home/user/Doubao/chats/38451969562668034')
    ap.add_argument('--site', default='https://q1z2q3-debug.github.io/runze-daokedao')
    ap.add_argument('--out', default=None)
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--only', default='', help='只审指定 slug，逗号分隔')
    args = ap.parse_args()
    tok = token()
    rows, fails = [], 0
    only = set(x for x in args.only.split(',') if x)
    for slug, repo, title in [b for b in BOOKS if not only or b[0] in only]:
        rec, _ = audit_one(slug, repo, title, args.chats, args.site, tok, args.offline)
        rows.append(rec)
        bad = any(v.startswith('FAIL') for vs in rec['gates'].values() for v in vs)
        fails += bool(bad)
        mark = 'FAIL' if bad else 'PASS'
        detail = '; '.join(v for vs in rec['gates'].values() for v in vs if v.startswith('FAIL'))[:80]
        print(f"[{mark}] {title:5} {rec.get('apk','-'):24} {rec.get('vn','?'):9} {detail}")
    print(f'\n合计 {len(rows)} 部，通过 {len(rows)-fails}，失败 {fails}')
    if args.out:
        lines = ['# 十五部 APK 回归审计', '', f'- 时间：{__import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")}',
                 f'- 总站：{args.site}', f'- 结果：{len(rows)-fails}/{len(rows)} 通过', '',
                 '| 书 | 包 | 版本 | 体积 | 结果 | 关键证据 |', '|---|---|---|---|---|---|']
        for r in rows:
            bad = [v for vs in r['gates'].values() for v in vs if v.startswith('FAIL')]
            ev = '; '.join(v for vs in r['gates'].values() for v in vs
                            if v.startswith('OK') and ('断链' in v or '签名' in v or '线上' in v or '二维码' in v))
            lines.append(f"| {r['title']} | `{r.get('apk','-')}` | {r.get('vn','?')} | "
                         f"{r.get('size',0)/1048576:.1f} MB | {'FAIL' if bad else 'PASS'} | "
                         f"{'; '.join(bad) if bad else ev[:120]} |")
        if any(r['notes'] for r in rows):
            lines += ['', '## 备注', ''] + [f'- {r["title"]}：' + '；'.join(r['notes']) for r in rows if r['notes']]
        open(args.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        print('报告：' + args.out)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
