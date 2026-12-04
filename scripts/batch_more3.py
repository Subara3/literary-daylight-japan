"""more3_raw.json（新しい空の言葉）を重複整理して分ける（in_29〜）。pool_all.json にも足す（id は P…）。判定には前後約600字を渡す"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent; H = json.loads((R/'data/more3_raw.json').read_text(encoding='utf-8'))
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); seen, X = set(), []
for i, h in enumerate(H, 1): h['id'] = f'P{i:05}'
for h in sorted(H, key=lambda h: h['kana'] != '新字新仮名'):
    z = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[30:52])
    if z not in seen: seen.add(z); X.append(h)
X.sort(key=lambda h: (h['kind'] == 'T', h['author'], h['title'], h['pos']))
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); A = {k: v for k, v in A.items() if k[0] != 'P'}
A.update({h['id']: {k: v for k, v in h.items() if k != 'wide'} for h in X})
(R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
cut = lambda w: (lambda k: w[max(0, k-300):k+310])(w.index('【'))
n = 6; B = [X[len(X)*i//n:len(X)*(i+1)//n] for i in range(n)]
for i, b in enumerate(B, 29):
    (R/f'data/batches/in_{i}.txt').write_text('\n'.join(f"{h['id']}\t{h['kind']}\t{h['author']}『{(h['title']+' '+h['sub']).strip()[:60]}』初出:{h['first'][:40]}\t[{h['head']}]\t{cut(h['wide']).replace(chr(10), '／')}".replace('\r', '') for h in b)+'\n', encoding='utf-8')
    print(i, len(b), '件', sum(h['kind'] == 'T' for h in b), '翻訳', b[0]['author'], '〜', b[-1]['author'], (R/f'data/batches/in_{i}.txt').stat().st_size)
