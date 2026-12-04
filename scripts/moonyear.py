"""年を補った作品について、根拠を year_basis にまとめる→data/year_basis.json
順に：曜日が合う／副題か本文の近くに同じ年の語がある／満月・名月の日が補った年の月齢に合い、前後4年より合う／推定のまま"""
import json, gzip, re, math, datetime as D, pathlib, collections, importlib.util, sys
R = pathlib.Path(__file__).resolve().parent.parent; src = (R/'scripts/weekday.py').read_text(encoding='utf-8'); exec(src[src.index('kn = '):src.index('res = ')])
S = [r for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if not r['id'].endswith('-2')]; WD = json.loads((R/'data/weekday.json').read_text(encoding='utf-8'))
def age(d):  # 正午(日本時間)の月齢。平均朔望月＋主な周期項
    jd = d.toordinal()+1721424.5+3/24; k = round((jd-2451550.1)/29.530588861); best = 99
    for q in (k-1, k, k+1):
        T = q/1236.85; M = math.radians(2.5534+29.1053567*q); Mp = math.radians(201.5643+385.81693528*q); F = math.radians(160.7108+390.67050284*q)
        n = 2451550.09766+29.530588861*q+.00015437*T*T-.4072*math.sin(Mp)+.17241*math.sin(M)+.01608*math.sin(2*Mp)+.01039*math.sin(2*F)
        if 0 <= jd-n < best: best = jd-n
    return best
assert abs(age(D.date(2024, 1, 25))-14) < 1.2, age(D.date(2024, 1, 25))
X = [r for r in S if re.fullmatch(r'\d{4}-\d\d-\d\d', r['date_fixed'] or '') and not re.match(r'\d{4}', r['date'] or '')]; C = collections.defaultdict(list); [C[r['card']].append(r) for r in X]; B = {}
ERA = dict(明治=1867, 大正=1911, 昭和=1925)
def years(s):
    o = set()
    for e, n in re.findall('(明治|大正|昭和)([一二三四五六七八九十元]{1,4})年', s): o.add(ERA[e]+(1 if n == '元' else num(n)))
    for n in re.findall('(?:18|19)[0-9]{2}(?=年|）|・|-)', s): o.add(int(n))
    for n in re.findall('一[八九][〇一二三四五六七八九]{2}(?=年)', s): o.add(num(n))
    return o
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m[1] not in C: continue
    d0 = json.loads(l); t = re.sub(r'[ 　]', '', d0['text'])
    H = [(x.start(), num(x[1]), num(x[2])) for x in re.finditer('(?:^|\n)[^\n]{0,8}?([一二三四五六七八九十〇]{1,3})月([一二三四五六七八九十〇廿卅]{1,3})日', t)]
    L = []
    for x in re.finditer('満月|滿月|名月|明月|十五夜|まんまるい?月|まるい月|円い月|圓い月|良夜', t):
        h = [a for a in H if a[0] <= x.start()]
        if h and x.start()-h[-1][0] < 1500: L.append((x.start(), h[-1][1], h[-1][2]))
    tt = re.sub(r'\s', '', t); sc = len(t)/max(1, len(tt))
    for r in C[m[1]]:
        y = int(r['date_fixed'][:4]); w = WD.get(r['id'], {}); k = int(tt.find(re.sub(r'\s', '', r['quote']))*sc)
        if w.get('ok', 0) > w.get('ng', 0): B[r['id']] = ['曜日が合う', f"{w['ok']}か所"]; continue
        if y in years(r['sub']+r['title']): B[r['id']] = ['副題に年がある', '']; continue
        if y in years(t[max(0, k-5000):k+5000]) or y in years(t[:800]) or y in years(t[-800:]): B[r['id']] = ['本文の近くに同じ年の語がある', '']; continue
        sh = years(re.sub('[（(].*?[）)]', lambda z: z[0] if '年' not in z[0] else '', d0['meta'].get('初出') or '')) | {int(n) for n in re.findall('((?:18|19)[0-9]{2})(?=[（(])', d0['meta'].get('初出') or '')}
        if any(0 <= q-y <= 1 for q in sh): B[r['id']] = ['初出が同じ年か翌年', str(min(q for q in sh if 0 <= q-y <= 1))]; continue
        if y in years(t): B[r['id']] = ['作品の離れた所に同じ年の語がある', '']; continue
        P = {(a, b) for p, a, b in L if abs(p-k) < 90000}; sco = {}
        for Y in range(y-4, y+5):
            q = []
            for a, b in P:
                try: q.append(abs(age(D.date(Y, a, b))-14.5) <= 2.2)
                except ValueError: pass
            sco[Y] = (sum(q), len(q))
        s, n = sco[y]; o = max(v[0] for Y, v in sco.items() if Y != y)
        B[r['id']] = ['満月の日が合う', f'{n}日のうち{s}日。ほかの年は最大{o}日'] if n >= 5 and s/n >= .8 and s > o+1 else ['推定', f'満月 {s}/{n}、他の年最大{o}' if n else '']
B.update({k: v for k, v in json.loads((R/'data/year_basis_fix.json').read_text(encoding='utf-8')).items() if k in B})  # 手で確かめた根拠（旧暦の換算など）は機械の結果より優先
(R/'data/year_basis.json').write_text(json.dumps(B, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(B), collections.Counter(v[0] for v in B.values()))
T = collections.defaultdict(collections.Counter)
for r in [r for r in X if r['id'] in B]: T[(r['author'], r['title'][:12], r['sub'][:10], r['date_fixed'][:4])][' '.join(B[r['id']])] += 1
for k, v in sorted(T.items(), key=lambda x: -sum(x[1].values())):
    if any('推定' in a or '満月' in a for a in v): print(k, dict(v))
