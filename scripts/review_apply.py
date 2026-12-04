"""読み直しの結果（data/review/out_N.jsonl）を確かめて data/review.json にまとめる。
根拠（basis）が作品の本文にそのままあるものだけ通す。通らないものは一覧に出す"""
import gzip, json, pathlib, re, collections
R = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); rows = []; bad = []; second = []
for f in sorted((R/'data/review').glob('out_*.jsonl')):
    for n, l in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
        if not l.strip(): continue
        try:
            r = dict(json.loads(l), _f=f.name)
            if r['id'].endswith('-2'):  # 同じ引用の2つ目の時刻。もとの場面のほうで扱う
                if r.get('v') != 'ok': second.append((r['id'], r.get('v'), r.get('set'), r.get('note')))
                continue
            rows.append(r)
        except Exception as e: bad.append((f.name, n, str(e)[:60]))
SKY = 'sunrise sunset sun_low sun_up dawn_begin getting_light light getting_dark dusk dark'.split()
OK = dict(place=lambda v: v is None or isinstance(v, str), place_basis=lambda v: v in ('明記', '前後の文', '作品の舞台', '不明', None),
          date=lambda v: v is None or re.fullmatch(r'\d{4}-\d\d-\d\d|\d\d-\d\d|\d{4}-\d\d|\d\d|\d{4}', v), date_fixed=lambda v: v is None or re.fullmatch(r'\d{4}-\d\d-\d\d|\d{4}-\d\d', v),
          date_basis=lambda v: v in ('明記', '前後の文', None), season=lambda v: v is None or isinstance(v, str), weather=lambda v: v is None or isinstance(v, str),
          time=lambda v: v is None or re.fullmatch(r'[0-2]\d:[0-5]\d', v), fuzz=lambda v: v in ('ちょうど', '頃', '過ぎ', '前', '以降', '以前', None), sky=lambda v: v in SKY or v is None,
          type=lambda v: v in ('clock', 'bound', 'dated', 'monthly', 'season'), note=lambda v: isinstance(v, str), winter=lambda v: isinstance(v, bool), time2=lambda v: v is None or isinstance(v, dict))
cards = collections.defaultdict(list)
for r in rows:
    if r['id'] in P and r.get('v') == 'fix': cards[P[r['id']]['card']].append(r)
norm = lambda s: re.sub(r'[\s／【】]', '', s)
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m.group(1) not in cards: continue
    d = json.loads(l); t = norm(d['text'])+norm(' '.join(str(v) for v in d['meta'].values()))
    for r in cards[m.group(1)]: r['_miss'] = [b for b in r.get('basis') or [] if norm(b) not in t and norm(b)[:14] not in t]; r['_seen'] = True
out = dict(set={}, drop={}, basis={}, note={}); C = collections.Counter(); ng = []
for r in rows:
    C[r.get('v')] += 1
    if r['id'] not in P: ng.append((r['id'], 'idなし')); continue
    if r.get('v') == 'drop': out['drop'][r['id']] = r.get('note', '')
    if r.get('v') != 'fix': continue
    s = {k: v for k, v in (r.get('set') or {}).items()}
    why = [k for k, v in s.items() if k not in OK or not OK[k](v)]
    if why or not r.get('basis') or r.get('_miss') or not r.get('_seen'): ng.append((r['id'], '欄の値' if why else '根拠が本文に無い', why or r.get('_miss'), s)); C['通らない'] += 1; continue
    out['set'][r['id']] = s; out['basis'][r['id']] = r['basis']; out['note'][r['id']] = r.get('note', '')
(R/'data/review.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('行', len(rows), dict(C), '読めない行', bad)
print('欄ごと', collections.Counter(k for s in out['set'].values() for k in s).most_common())
print('2つ目の時刻の行', json.dumps(second, ensure_ascii=False))
for x in ng: print('NG', json.dumps(x, ensure_ascii=False)[:400])
