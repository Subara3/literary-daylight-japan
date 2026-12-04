"""more_raw.json のうち D1・D2・F を掃除して8つに分ける（in_12〜19）。S は S だけで後から（引数 S で in_20〜）。pool_all.json にも足す（id は M…）"""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent; ONLY_S = 'S' in sys.argv[1:]
H = json.loads((R/'data/more_raw.json').read_text(encoding='utf-8'))
for i, h in enumerate(H, 1): h['id'] = f'M{i:05}'
ASA = re.compile('朝日(?:新聞|ビル|座|週刊|グラフ|の記者|へ|カフェ|』|」|、|会館|ニュース|年鑑|賞|講堂|町|川|紙上|の[^光影輝さ])')
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); seen, X = set(), []
for h in sorted(H, key=lambda h: h['kana'] != '新字新仮名'):
    if (h['kind'] == 'S') != ONLY_S: continue
    q = h['quote']; k = 150 if h['pos'] >= 150 else h['pos']
    if h['word'].startswith('朝日') and ASA.match(q[k:k+12]): continue
    if h['kind'] == 'F' and re.search('[子丑寅卯辰巳午未申酉戌亥]の?刻|[五六七八九四]つ(?:半|過|前|の鐘)|銭形|捕物', q+h['title']): continue
    z = (h['author'], re.sub('[^ぁ-ん]', '', q).translate(fold)[30:52])
    if z in seen: continue
    seen.add(z); X.append(h)
X.sort(key=lambda h: (h['author'], h['title'], h['pos']))
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); A = {k: v for k, v in A.items() if not (k[0] == 'M' and (v['kind'] == 'S') == ONLY_S)}; A.update({h['id']: h for h in X})
(R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
n, st = (5, 20) if ONLY_S else (8, 12); tot = len(X); B = [[] for _ in range(n)]; i = 0; prev = None
for j, h in enumerate(X):
    if j >= tot*(i+1)/n and i < n-1 : i += 1
    B[i].append(h)
for i, b in enumerate(B, st):
    (R/f'data/batches/in_{i}.txt').write_text('\n'.join(f"{h['id']}\t{h['kind']}\t{h['author']}『{(h['title']+' '+h['sub']).strip()}』\t[{h['head']}]\t{h['quote'].replace(chr(10), '')}".replace('\r', '') for h in b), encoding='utf-8')
    print(i, len(b), '件', sum(len(h['quote']) for h in b), '字', b[0]['author'], '〜', b[-1]['author'])
