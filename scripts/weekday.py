"""年を補った日付（date_fixed に年、date に年なし）と、引用の前後の見出しの曜日が合うかを見る→data/weekday.json"""
import json, gzip, re, datetime as D, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent; S = [r for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if not r['id'].endswith('-2') and r['id'][0] != 'D']  # 国会図書館の本（D…）は書誌から年を入れているので対象外
X = [r for r in S if re.fullmatch(r'\d{4}-\d\d-\d\d', r['date_fixed'] or '') and not re.match(r'\d{4}', r['date'] or '')]
C = collections.defaultdict(list); [C[r['card']].append(r) for r in X]; W = '月火水木金土日'
kn = {c: i for i, c in enumerate('〇一二三四五六七八九')}
def num(s):
    s = s.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    if s.isdigit(): return int(s)
    s = s.replace('廿', '二十').replace('卅', '三十')
    if '十' in s: a, b = s.split('十', 1); return (kn.get(a, 1) if a else 1)*10+(kn.get(b, 0) if b else 0)
    return int(''.join(str(kn[c]) for c in s)) if all(c in kn for c in s) else -1
res = {}
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m[1] not in C: continue
    t = re.sub(r'\s', '', json.loads(l)['text'])
    H = [(x.start(), num(x[1]) if x[1] else None, num(x[2]), x[3]) for x in re.finditer('(?:([一二三四五六七八九十〇廿卅0-9０-９]{1,3})月)?([一二三四五六七八九十〇廿卅0-9０-９]{1,3})日[、　 ]?[（(]?([月火水木金土日])(?:曜日?|[）)])', t)]
    Y = [(x.start(), x[0]) for x in re.finditer('(?:明治|大正|昭和)[一二三四五六七八九十元]{1,4}年|(?:18|19)[0-9]{2}年|一[八九][〇一二三四五六七八九]{2}年', t)]
    for r in C[m[1]]:
        d = D.date.fromisoformat(r['date_fixed']); k = t.find(re.sub(r'\s', '', r['quote'])); ok = ng = 0
        for p, mo, da, w in H:
            if abs(p-k) > 40000 or (mo not in (None, d.month)): continue
            if mo is None and abs(p-k) > 3000: continue
            try: ok, ng = (ok+1, ng) if W[D.date(d.year, d.month, da).weekday()] == w else (ok, ng+1)
            except ValueError: pass
        res[r['id']] = dict(ok=ok, ng=ng, years=[y for p, y in Y if abs(p-k) < 4000][:4])
(R/'data/weekday.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
g = lambda v: '曜日が合う' if v['ok'] and not v['ng'] else '曜日が合わない' if v['ng'] and not v['ok'] else '混在' if v['ok'] else '曜日なし・年の語あり' if v['years'] else '手がかりなし'
print('年を補った場面', len(X), collections.Counter(g(res[r['id']]) for r in X))
T = collections.defaultdict(list)
for r in X: T[(r['author'], r['title'][:14], r['sub'][:12], r['date_fixed'][:4])].append(g(res[r['id']]))
for k, v in sorted(T.items(), key=lambda x: -len(x[1])): print(k, dict(collections.Counter(v)), [res[r['id']]['years'][:2] for r in X if (r['author'], r['title'][:14], r['sub'][:12], r['date_fixed'][:4]) == k][0])
