"""使った作品の底本・入力者・校正者・翻訳者→data/works.json（翻訳者だけ図書カードから。1.5秒おき）"""
import json, gzip, re, pathlib, urllib.request, time, html
R = pathlib.Path(__file__).resolve().parent.parent; S = json.loads((R/'data/result.json').read_text(encoding='utf-8'))
C = {r['card'] for r in S}; T = {r['card'] for r in S if r['translated']}; W = {}
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if m and m[1] in C:
        M = json.loads(l)['meta']; W[m[1]] = dict(person=M['人物ID'], source=M['底本名1'], publisher=M['底本出版社名1'], input=M['入力者'], proof=M['校正者'], copyright=M['作品著作権フラグ'], translator=None)
OLD = json.loads((R/'data/works.json').read_text(encoding='utf-8')) if (R/'data/works.json').exists() else {}
for c in sorted(T):
    if (OLD.get(c) or {}).get('translator'): W[c]['translator'] = OLD[c]['translator']; continue  # 前に引いたものは引き直さない
    time.sleep(1.5); t = urllib.request.urlopen(urllib.request.Request(c, headers={'User-Agent': 'literary-daylight-dataset/0.1 (research script)'}), timeout=40).read().decode('utf-8', 'replace')
    W[c]['translator'] = [re.sub(r'\s', '', html.unescape(re.sub('<[^>]+>', '', x))) for x in re.findall(r'翻訳者</td></tr>.*?作家名：</td>\s*<td[^>]*>(.*?)</td>', t, re.S)]
    print(c, W[c]['translator'])
(R/'data/works.json').write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(W), '翻訳者なし', [c for c in T if not W[c]['translator']])
