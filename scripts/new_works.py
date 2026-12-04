"""あとから足した作品（data/raw/aozora_new.jsonl.gz）から候補を拾い、判定用に分ける（in_35〜）。pool_all.json にも足す（id は R…）。拾い方は pickup.py"""
import gzip, json, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
from pickup import pick
out, C = [], collections.Counter()
for l in gzip.open(R/'data/raw/aozora_new.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l)
    for h in pick(d['text'], d['meta']): C[h['kind']] += 1; out.append(h)
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); seen, X = set(), []
for i, h in enumerate(out, 1): h['id'] = f'R{i:05}'
for h in sorted(out, key=lambda h: h['kana'] != '新字新仮名'):
    z = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[30:52])
    if z not in seen: seen.add(z); X.append(h)
X.sort(key=lambda h: (h['kind'] == 'T', h['author'], h['title'], h['pos']))
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); A = {k: v for k, v in A.items() if k[0] != 'R'}
A.update({h['id']: {k: v for k, v in h.items() if k != 'wide'} for h in X}); (R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
n = max(1, round(len(X)/165)); B = [X[len(X)*i//n:len(X)*(i+1)//n] for i in range(n)]
for i, b in enumerate(B, 35):
    (R/f'data/batches/in_{i}.txt').write_text('\n'.join(f"{h['id']}\t{h['kind']}\t{h['author']}『{(h['title']+' '+h['sub']).strip()[:60]}』初出:{h['first'][:40]}\t[{h['head']}]\t{h['wide'].replace(chr(10), '／')}".replace('\r', '') for h in b)+'\n', encoding='utf-8')
    print(i, len(b), '件', sum(h['kind'] == 'T' for h in b), '翻訳', b[0]['author'], '〜', b[-1]['author'])
print(len(out), '→', len(X), dict(C), '作品', len({h['card'] for h in X}))
