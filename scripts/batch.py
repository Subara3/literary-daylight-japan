"""候補をまとめて6つの判定用ファイルに分ける"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
J = lambda n: json.loads((R/f'data/{n}.json').read_text(encoding='utf-8'))
P = J('pool_P'); ptxt = [re.sub(r'\s', '', h['quote']) for h in P]
for h in J('selected'):
    if not any(re.sub(r'\s', '', h['quote'])[30:60] in p for p in ptxt):
        P.append(dict(h, id=f"S{h['id']:05}", sub='', time='', word=''))
rows = []
for g, X in (('P', P), ('Q', J('pool_Q')), ('N', J('pool_N'))):
    for h in X:
        q = h['quote']
        pos = [q.find(h[k]) for k in ('time', 'word') if h.get(k) and h[k] in q]
        if pos and len(q) > 260: a = max(0, min(pos)-90); q = q[a:max(pos)+110]
        rows.append(dict(id=h['id'], g=g, author=h['author'], title=(h['title']+' '+h.get('sub', '')).strip(), q=q.replace('\n', ' ')))
allrows = {h['id']: h for X in (P, J('pool_Q'), J('pool_N')) for h in X}
(R/'data/pool_all.json').write_text(json.dumps(allrows, ensure_ascii=False), encoding='utf-8')
(R/'data/batches').mkdir(exist_ok=True); n = 6; rows.sort(key=lambda r: (r['author'], r['title'], r['id'])); L = len(rows)
for i in range(n):
    b = rows[L*i//n:L*(i+1)//n]
    (R/f'data/batches/in_{i+1}.txt').write_text('\n'.join(f"{r['id']}\t{r['g']}\t{r['author']}『{r['title']}』\t{r['q']}" for r in b), encoding='utf-8')
    print(i+1, len(b), sum(len(r['q']) for r in b), b[0]['author'], '〜', b[-1]['author'])
