"""抜き取り確認：日付か場所を前後の文から決めた L の場面を無作為に選び、本文の前を見る。引数 件数 種"""
import json, random, gzip, re, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; n, seed = int(sys.argv[1]), int(sys.argv[2])
S = [r for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if r['id'][0] == 'L' and '-' not in r['id'] and r['type'] != 'season' and (r['date_basis'] == '前後の文' or r['place_basis'] == '前後の文')]
print('対象', len(S)); random.seed(seed); X = random.sample(S, n); X += [r for r in S if r['id'] in ('L00876', 'L00851')]; C = {}
for r in X: C.setdefault(r['card'], []).append(r)
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m[1] not in C: continue
    t = re.sub(r'\s', '', json.loads(l)['text'])
    for r in C[m[1]]:
        k = t.find(re.sub(r'\s', '', r['quote'])); a = max(0, k-2500); w = t[a:k]
        print('##', r['id'], r['author'], r['title'], '|', r['place'], r['place_basis'], '|', r['date'], r['date_fixed'], '|', r['time'], '|', r['note'][:80]); print('   直前', t[max(0, k-170):k+90])
        print('   日付', [w[max(0, x.start()-6):x.end()+6] for x in re.finditer('[一二三四五六七八九十0-9]+月(?:[一二三四五六七八九十0-9]+日)?|彼岸|元日|元旦', w)][-5:])
        if r['place']: key = re.split('[ ・、（）(]', r['place']); print('   地名', {x: t.count(x) for x in key if x})
