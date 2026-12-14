# -*- coding: utf-8 -*-
"""道可道系列 · 治理闸门 v2（唯一真源 = series_registry.json）

  python series_gate.py --payload   # 只读校验 + 生成 fix_payloads.json（不写远端）

纪律：
- 只校验/生成元数据修复载荷；不改正文、不改版本语义、不追改 git 历史
- registry.title 以仓库 description 为真源（README H1 有 5 仓整篇复制错名，不得当真源）
- CITATION.cff 兼容 YAML 与 JSON 两种格式（音韵线通行 JSON，旧正则会误判「无 title」）
- CITATION.version 以 registry.version（源自各仓 VERSION）为真源
- README 首屏版本、README 复制错名、仓库描述状态只报不自动修（叙述性内容，需换稿/人工确认）
- archive 仓缺 VERSION / CHANGELOG / LICENSE 属合理例外，登记不判红
"""
import json, os, sys, re, base64, time
import urllib.request, urllib.error

TOKEN = os.environ.get('GITHUB_TOKEN', '')
if not TOKEN:
    raise SystemExit('需设置环境变量 GITHUB_TOKEN（只读校验用，不写入仓库）')
H = {'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json',
     'User-Agent': 'daokedao-series-gate'}
API = 'https://api.github.com/repos/q1z2q3-debug/'
HERE = os.path.dirname(os.path.abspath(__file__))
REG = json.load(open(os.path.join(HERE, 'series_registry.json')))

def get(u):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=50) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(1)
        except Exception:
            time.sleep(1)
    return None

def read(path):
    d = get(API + path)
    if d and 'content' in d:
        try: return base64.b64decode(d['content']).decode('utf-8', 'ignore'), d['sha']
        except Exception: pass
    return None, None

def core(title):
    if not title: return ''
    s = re.sub(r'^润泽说\s*道可道之', '', title)
    return re.split(r'[·：:（(—\s]', s)[0].strip()

LICENSE_TPL = """{title}
Copyright (c) 2026 润泽

正文（导读、今译、章旨、义理、时代之问、跨典、存疑、双卡、图说）采用
Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International
(CC BY-NC-SA 4.0) 许可：https://creativecommons.org/licenses/by-nc-sa/4.0/

代码、脚本与构建工具另见 LICENSE-CODE（若本仓存在）。
原文典籍与历代注疏不在此许可范围；引用与校勘出处见各卷 README 与 CITATION.cff。
"""

def citation_fix(text, rec):
    """同步 title/version；JSON 与 YAML 两种格式分别处理，其余字段一字不动"""
    t, v = rec['title'], rec['version']
    s = text.strip()
    if s.startswith('{'):
        try:
            d = json.loads(s)
            ch = False
            if 'title' in d and d['title'] != t: d['title'] = t; ch = True
            if v and 'version' in d and str(d['version']) != v: d['version'] = v; ch = True
            if v and 'version' not in d: d['version'] = v; ch = True
            return json.dumps(d, ensure_ascii=False, indent=2) + '\n' if ch else text
        except Exception:
            pass
    lines = text.split('\n')
    if v and not any(re.match(r'^version:', q) for q in lines):
        for i, q in enumerate(lines):
            if re.match(r'^title:', q):
                lines.insert(i + 1, 'version: "' + v + '"'); break
    out = []
    for ln in lines:
        mt = re.match(r'^title:\s*"?(.+?)"?\s*$', ln)
        if mt and mt.group(1).strip() != t:
            q = '"' if '"' in ln else ''
            out.append('title: ' + q + t + q); continue
        mv = re.match(r'^version:\s*"?([^"\s]+)"?\s*$', ln)
        if v and mv and mv.group(1).strip() != v:
            q = '"' if '"' in ln else ''
            out.append('version: ' + q + v + q); continue
        out.append(ln)
    return '\n'.join(out)

def citation_read(text):
    s = (text or '').strip()
    if s.startswith('{'):
        try:
            d = json.loads(s); return str(d.get('title') or ''), str(d.get('version') or '')
        except Exception: return '', ''
    m = re.search(r'^title:\s*"?(.+?)"?\s*$', text or '', re.M)
    v = re.search(r'^version:\s*"?([^"\s]+)"?', text or '', re.M)
    return (m.group(1) if m else ''), (v.group(1) if v else '')

def license_fix(text, rec):
    lines = text.split('\n')
    for i, ln in enumerate(lines[:6]):
        if ('道可道之' in ln or '润泽说' in ln or ln.startswith('道可道')) and \
           'Copyright' not in ln and 'CC ' not in ln and 'creativecommons' not in ln:
            lines[i] = rec['title']
            return '\n'.join(lines)
    return text

def audit(rec):
    n = rec['repo']; out = dict(repo=n, checks=[], fixes=[], reports={})
    L, lsha = read(n + '/contents/LICENSE')
    C, csha = read(n + '/contents/CITATION.cff')
    # 1) LICENSE
    if not L:
        if rec['status'] == 'archive':
            out['checks'].append(dict(name='license_present', ok=True, note='archive 例外'))
        else:
            out['checks'].append(dict(name='license_present', ok=False, note='缺 LICENSE'))
            out['fixes'].append(dict(repo=n, path='LICENSE', sha=None,
                                     content=LICENSE_TPL.format(title=rec['title']),
                                     reason='补统一 CC BY-NC-SA 4.0 抬头'))
    else:
        out['checks'].append(dict(name='license_present', ok=True))
        c = core(rec['title']); head = '\n'.join(L.split('\n')[:4])
        wrong = ('道可道之' in head) and c and (c not in head)
        out['checks'].append(dict(name='license_title', ok=not wrong,
                                  note=head[:70].replace('\n',' ')))
        if wrong:
            out['fixes'].append(dict(repo=n, path='LICENSE', sha=lsha,
                                     content=license_fix(L, rec), reason='修抬头错名'))
    # 2) CITATION
    if C:
        ct, cv = citation_read(C)
        want = core(rec['title']); cc = core(ct)
        ok_t = bool(ct) and bool(want) and (cc == want or want in ct or cc in rec['title'])
        ok_v = (cv == rec['version']) if rec['version'] else True
        out['checks'].append(dict(name='citation_title', ok=ok_t, note='%s → %s' % (ct, rec['title'])))
        out['checks'].append(dict(name='citation_version', ok=ok_v, note='%s → %s' % (cv, rec['version'])))
        if not (ok_t and ok_v):
            out['fixes'].append(dict(repo=n, path='CITATION.cff', sha=csha,
                                     content=citation_fix(C, rec), reason='同步 title/version'))
    elif rec['status'] != 'archive':
        out['checks'].append(dict(name='citation_present', ok=False, note='缺 CITATION.cff'))
        url = ('https://q1z2q3-debug.github.io/' + n + '/') if rec['pages'] else \
              ('https://github.com/q1z2q3-debug/' + n)
        key = 'url' if rec['pages'] else 'repository-code'
        cff = ('cff-version: 1.2.0\n'
               'message: "若引用本编，请注明书名与站点。"\n'
               'title: "' + rec['title'] + '"\n'
               + ('version: "' + rec['version'] + '"\n' if rec['version'] else '')
               + 'license: CC-BY-NC-SA-4.0\n'
               + key + ': ' + url + '\n'
               'authors:\n  - family-names: "乔忠"\n    name: "润泽"\n')
        out['fixes'].append(dict(repo=n, path='CITATION.cff', sha=None,
                                 content=cff, reason='补最小可引用元数据（字段由 registry 生成）'))
    # 3) 只报不修
    out['reports'] = dict(description=rec['description'][:110], branch=rec['branch'],
                          pages=rec['pages'], version=rec['version'],
                          readme_h1_conflict=rec.get('title_conflict', False))
    return out

def main():
    results = []
    for i, rec in enumerate(REG):
        results.append(audit(rec))
        if (i+1) % 20 == 0: print('...', i+1, '/', len(REG), flush=True)
    n_chk = sum(len(r['checks']) for r in results)
    n_ok = sum(1 for r in results for c in r['checks'] if c['ok'])
    rep = dict(title='道可道系列治理闸门报告 v2', registry='series_registry.json',
               repos=len(REG), checks=n_chk, passed=n_ok, failed=n_chk-n_ok,
               fix_count=sum(len(r['fixes']) for r in results), results=results)
    json.dump(rep, open(os.path.join(HERE,'gate_report.json'),'w'), ensure_ascii=False, indent=1)
    fixes = [dict(**f) for r in results for f in r['fixes']]
    json.dump(fixes, open(os.path.join(HERE,'fix_payloads.json'),'w'), ensure_ascii=False, indent=1)
    types = {}
    for r in results:
        for c in r['checks']:
            if not c['ok']: types[c['name']] = types.get(c['name'],0)+1
    print('闸门: %d/%d PASS · 修复载荷 %d 条' % (n_ok, n_chk, len(fixes)))
    print('FAIL 分布', types)
    return rep

if __name__ == '__main__': main()
