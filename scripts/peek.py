"""候補の本文の前後を見る: python -X utf8 scripts/peek.py A00123 N00045 ... [--n 900]"""
import gzip, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
a = sys.argv[1:]; n = 700
if '--n' in a: i = a.index('--n'); n = int(a[i+1]); del a[i:i+2]
P = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); want = {}
for k in a: want.setdefault(P[k]['card'], []).append(k)
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    if not any(c in l for c in want): continue
    d = json.loads(l); t = d['text'].replace('\n', '')
    for k in want.get(d['meta']['図書カードURL'], []):
        q = P[k]['quote'].replace('\n', ''); i = t.find(q)
        if i < 0: i = t.find(q[10:40]) if len(q) > 25 else -1
        print(f"## {k} {P[k]['author']}『{P[k]['title']}』初出:{P[k].get('first','')[:60]}\n{t[max(0,i-n):i+len(q)+n] if i >= 0 else '見つからず'}\n")
