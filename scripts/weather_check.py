"""本文の天気と、その日の気象台の降水の記録を突き合わせる→data/weather_check.json
本文の天気を「降る（雨・雪）」「晴れ」「そのほか（曇り・霧・地形の語など）」に分け、観測の降水（なし／1mm未満／1mm以上）と並べる
1mm以上を降水のあった日とするのは、気象庁の降水日数の数え方と同じ。気象台が30kmより遠い場面は突き合わせない
観測は一日の合計なので、場面の時刻に降っていたかどうかまではわからない"""
import json, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((R/'data/result.json').read_text(encoding='utf-8')); W = json.loads((R/'data/weather.json').read_text(encoding='utf-8'))
def book(t):
    if not t: return None
    if re.search('雨|雪|霙|みぞれ|時雨|しぐれ|夕立|霰|あられ', t) and not re.search('雨雲|雪雲|雪晴|残雪|積雪|雪渓|雪原|雪の(?:山|上|原|中)|雪山|雪明|雪あかり|雪景|雪国', t): return '降る'
    if re.search('晴|快晴|日本晴|上天気|好天|星|月夜|月明', t) and not re.search('曇|霧|靄|霞', t): return '晴れ'
    return None
obs = lambda o: None if o['precip'] is None else 'なし' if o['precip_raw'] == '--' else '1mm未満' if o['precip'] < 1 else '1mm以上'
T = collections.Counter(); out = {}; seen = set()
for r in S:
    o = W.get(r['id']); b = book(r.get('weather')); k = re.sub('-2$', '', r['id'])
    if not o or not b or k in seen or obs(o) is None or o['km'] > 30: continue
    seen.add(k); v = obs(o); ok = (v != 'なし') if b == '降る' else (v != '1mm以上'); T[(b, v)] += 1
    out[k] = dict(book=b, obs=v, match=ok)
(R/'data/weather_check.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
for b in ('降る', '晴れ'): print(b, {v: T[(b, v)] for v in ('なし', '1mm未満', '1mm以上')})
n = len(out); m = sum(x['match'] for x in out.values()); print('突き合わせた場面', n, '合う', m, f'{m/n*100:.0f}%' if n else '')
for k, x in out.items():
    if not x['match']:
        r = next(r for r in S if r['id'] == k); o = W[k]; print(k, r['author'], r['title'][:12], r.get('date_fixed') or r['date'], r['place'][:10], '本文:', r['weather'], '| 観測:', o['station'], o['km'], 'km', o['precip_raw'], '|', r['quote'][:50])
