"""more2_raw.json（広げた条件・翻訳T・季節S）を重複整理して分ける（in_20〜）。pool_all.json にも足す（id は L…）"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent; H = json.loads((R/'data/more2_raw.json').read_text(encoding='utf-8'))
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); seen, X = set(), []
for i, h in enumerate(H, 1): h['id'] = f'L{i:05}'
for h in sorted(H, key=lambda h: h['kana'] != '新字新仮名'):
    z = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[30:52])
    if z not in seen: seen.add(z); X.append(h)
X.sort(key=lambda h: (h['kind'] == 'T', h['author'], h['title'], h['pos']))
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); A = {k: v for k, v in A.items() if k[0] != 'L'}; A.update({h['id']: h for h in X})
(R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
n = round(len(X)/275); B = [X[len(X)*i//n:len(X)*(i+1)//n] for i in range(n)]
for i, b in enumerate(B, 20):
    (R/f'data/batches/in_{i}.txt').write_text('\n'.join(f"{h['id']}\t{h['kind']}\t{h['author']}『{(h['title']+' '+h['sub']).strip()}』\t[{h['head']}]\t{h['quote'].replace(chr(10), '')}".replace('\r', '') for h in b)+'\n', encoding='utf-8')
    print(i, len(b), '件', sum(h['kind'] == 'T' for h in b), '翻訳', b[0]['author'], '〜', b[-1]['author'])
