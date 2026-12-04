"""束の外で見つけて手で足す場面。pool_all.json と out_11 に入れる（何度実行してもよい）"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; P = R/'data/pool_all.json'; A = json.loads(P.read_text(encoding='utf-8')); O = R/'data/batches/out_11.jsonl'
kafu = next(h for h in A.values() if h['card'].endswith('/card51302.html')); nogami = next(h for h in A.values() if h['card'].endswith('/card4664.html'))
X = [('X00001', kafu, dict(type='season', quote='日短くなりて歸途燈火を見る。', time=None, fuzz=None, sky='getting_dark', place='千葉・船橋の海神', place_basis='前後の文', date='1946-10-09', date_basis='前後の文', season='日短く', weather='陰晴定まらず', note='海神で執筆した帰り道', date_fixed=None, time2=None, winter=True)),
 ('X00002', nogami, dict(type='bound', quote='五時と六時の間に日が出た。それが山の上に現はれる前に湖水の中へ突き出した小山の縁が一番に金色に光り出して', time='05:00', fuzz='以降', sky='sunrise', place=None, place_basis='不明', date='08-05', date_basis='前後の文', season=None, weather='山の上に出る日', note='五時から六時の間と幅で書く。富士五湖のどの湖かは未確認', date_fixed='1919-08-05', time2=None, winter=False))]
L = [l for l in O.read_text(encoding='utf-8').splitlines() if l.strip() and json.loads(l)['id'][0] != 'X']
for i, h, r in X: A[i] = dict(h, id=i, quote=r['quote']); L.append(json.dumps(dict(id=i, **r), ensure_ascii=False))
P.write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8'); O.write_text('\n'.join(L)+'\n', encoding='utf-8')
