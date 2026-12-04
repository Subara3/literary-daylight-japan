"""判定結果（out_1〜34）をまとめる。引用は青空文庫の全文と直接照合し、重複は1件にする"""
import gzip, json, pathlib, re, collections
R = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8'))
rows = []
for i in range(1, 35):
    for l in (R/f'data/batches/out_{i}.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip(): rows.append(dict(json.loads(l), batch=i))
FIX = json.loads((R/'data/fix.json').read_text(encoding='utf-8'))
# 前後を広く読み直した結果（scripts/review_apply.py）。手で直した fix.json のほうを優先する
REV = json.loads((R/'data/review.json').read_text(encoding='utf-8')) if (R/'data/review.json').exists() else dict(set={}, drop={})
rows = [{**r, **REV['set'].get(r['id'], {}), **FIX['set'].get(r['id'], {})} for r in rows if r['id'] not in FIX['drop'] and r['id'] not in REV['drop']]
for r in rows:
    for k in ('date_fixed', 'time2'): r.setdefault(k, None)
    r.setdefault('winter', False)
bad = [r['id'] for r in rows if r['id'] not in P]; rows = [r for r in rows if r['id'] in P]
for r in rows:
    h = P[r['id']]; r.update(author=h['author'], title=h['title'], sub=h.get('sub', ''), card=h['card'], first=h.get('first', ''), kana=h['kana'], translated=h.get('kind') == 'T' or (r['note'] or '').startswith('翻訳'))
cards = collections.defaultdict(list)
for r in rows: cards[r['card']].append(r)
norm = lambda s: re.sub(r'\s', '', s)
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m.group(1) not in cards: continue
    t = norm(json.loads(l)['text'])
    for r in cards[m.group(1)]:
        k = t.find(norm(r['quote']))
        if k >= 0: r['pos'] = k; r['textlen'] = len(t)
ng = [r for r in rows if 'pos' not in r]
hira = lambda s: re.sub('[^ぁ-ん]', '', s).translate(str.maketrans('ゐゑをひふへほ', 'いえおいうえお')).translate(str.maketrans('っゃゅょ', 'つやゆよ'))
rank = {'clock': 0, 'bound': 1, 'dated': 2, 'monthly': 3, 'season': 4}
keep, dup = [], []
for r in sorted([r for r in rows if 'pos' in r], key=lambda r: (r['kana'] != '新字新仮名', rank.get(r['type'], 9), r['id'])):
    d = None
    for k in keep:
        if k['author'] != r['author']: continue
        near = k['card'] == r['card'] and abs(k['pos']-r['pos']) < 60 and k.get('time') == r.get('time')
        a, b = hira(k['quote']), hira(r['quote'])
        same = k['card'] != r['card'] and k.get('time') == r.get('time') and min(len(a), len(b)) >= 8 and any(a[j:j+12] in b for j in range(0, max(1, len(a)-11), 2))
        if near or same: d = k; break
    if d:
        dup.append((r['id'], d['id'])); d.setdefault('dup', []).append(r['id']); d['winter'] = d['winter'] or r['winter']
        for k in ('date_fixed', 'time2', 'date', 'place', 'season'): d[k] = d.get(k) or r.get(k)
    else: keep.append(r)
keep.sort(key=lambda r: r['id'])
(R/'data/scenes.json').write_text(json.dumps(keep, ensure_ascii=False, indent=1), encoding='utf-8')
C = collections.Counter
print('判定結果', len(rows), '候補に無いid', bad, '全文に引用が無い', [(r['id'], r['batch'], r['quote'][:40]) for r in ng])
print('重複', len(dup), dup[:40]); print('残り', len(keep), C(r['type'] for r in keep), '作品', len({r['card'] for r in keep}), '作家', len({r['author'] for r in keep}))
ck = [r for r in keep if r['type'] == 'clock']
print('clockのうち場所あり', sum(bool(r['place']) for r in ck), '月日まで', sum(bool(re.search(r'\d\d-\d\d$', r['date'] or '')) for r in ck), '年月日', sum(bool(re.fullmatch(r'\d{4}-\d\d-\d\d', r['date'] or '')) for r in ck), '季節の語', sum(bool(r['season']) for r in ck))
print(C(r['sky'] for r in ck)); print(C(r['place_basis'] for r in keep)); print(C(r['author'] for r in keep).most_common(12))
