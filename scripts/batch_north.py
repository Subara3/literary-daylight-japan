"""北の箇所を重複をまとめて4つに分ける（in_7〜in_10）。pool_all.json にも足す"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
H = json.loads((R/'data/north_raw.json').read_text(encoding='utf-8'))
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ')
seen, X = set(), []
for h in sorted(H, key=lambda h: h['kana'] != '新字新仮名'):
    k = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[12:34])
    if k in seen: continue
    seen.add(k); X.append(h)
X.sort(key=lambda h: (h['author'], h['title'], h['id']))
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); A.update({h['id']: h for h in X})
(R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
# 作品の途中で切らない
n = 4; tot = sum(len(h['quote'])+30 for h in X); B = [[] for _ in range(n)]; c = 0; i = 0; prev = None
for h in X:
    w = (h['author'], h['title'])
    if w != prev and c >= tot*(i+1)/n and i < n-1: i += 1
    B[i].append(h); c += len(h['quote'])+30; prev = w
for i, b in enumerate(B, 7):
    (R/f'data/batches/in_{i}.txt').write_text('\n'.join(f"{h['id']}\tH\t{h['author']}『{(h['title']+' '+h['sub']).strip()}』\t{h['quote']}".replace('\n', ' ') .replace('\r', '') for h in b), encoding='utf-8')
    print(i, len(b), '件', sum(len(h['quote']) for h in b), '字', b[0]['author'], '〜', b[-1]['author'])
