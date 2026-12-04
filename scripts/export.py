"""公開用の試作：dist/ に CSV・Turtle・JSON-LD を書く。ライセンスは CC BY 4.0"""
import json, csv, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent; O = R/'dist'; O.mkdir(exist_ok=True)
BASE = 'https://subara3.github.io/literary-daylight-japan/'  # GitHub Pages
LIC = 'https://creativecommons.org/licenses/by/4.0/'
L = lambda n: json.loads((R/'data'/n).read_text(encoding='utf-8')); S, Y, W = L('result.json'), L('year_basis.json'), L('wikidata.json')
WK = L('works.json')
T = dict(clock='時刻と空', bound='前後関係', dated='日付と空', monthly='月と空', season='季節と空')
rows = []
for r in S:
    g = r['geo'] or {}; b = re.sub('-2$', '', r['id']);
    if b[0] == 'D' and r['date_fixed'] and not re.match(r'\d{4}', r['date']): Y[b] = ['本文', ''] if '960787' in r['card'] else ['推定', '']
    w = W.get(g.get('key')); yb = Y.get(b, ['', ''])
    if not yb[0] and re.match(r'\d{4}', r['date'] or ''): yb = ['本文', '']
    mr, ms = r.get('month_rise') or ['', ''], r.get('month_set') or ['', '']
    rows.append(dict(id=r['id'], kind=T[r['type']], author=r['author'], title=r['title'], subtitle=r['sub'], card=r['card'], translator='・'.join((WK.get(r['card']) or {}).get('translator') or []) or None, base_text=((lambda w: w and f"{w['source']}（{w['publisher']}）")(WK.get(r['card'])) or r['first']), input_by=(WK.get(r['card']) or {}).get('input'), proof_by=(WK.get(r['card']) or {}).get('proof'), translated=r['translated'], quote=r['quote'], sky=r['sky'], time=r['time'], time_word=r['fuzz'], date_text=r['date'], date=r['date_fixed'] or r['date'], year_basis=yb[0], place=r['place'], place_basis=r['place_basis'], lat=g.get('lat'), lon=g.get('lon'), radius_km=g.get('radius'), wikidata=w and 'http://www.wikidata.org/entity/'+w['q'], sunrise=r.get('calc_rise'), sunset=r.get('calc_set'), month_sunrise_min=mr[0], month_sunrise_max=mr[1], month_sunset_min=ms[0], month_sunset_max=ms[1], sun_altitude=r.get('alt'), winter=r['winter'], short_day=bool(r.get('short_day')), weak=r.get('weak'), season=r['season'], note=r['note']))
with open(O/'scenes.csv', 'w', encoding='utf-8-sig', newline='') as f:
    c = csv.DictWriter(f, list(rows[0])); c.writeheader(); c.writerows(rows)
def lit(v):
    if isinstance(v, bool): return str(v).lower()
    if isinstance(v, (int, float)): return f'"{v}"^^xsd:decimal'
    return json.dumps(str(v), ensure_ascii=False)
def date(v):
    for p, t in ((r'\d{4}-\d\d-\d\d', 'date'), (r'\d{4}-\d\d', 'gYearMonth'), (r'\d{4}', 'gYear')):
        if re.fullmatch(p, v): return f'"{v}"^^xsd:{t}'
    if re.fullmatch(r'\d\d-\d\d', v): return f'"--{v}"^^xsd:gMonthDay'
    if re.fullmatch(r'\d\d', v): return f'"--{v}"^^xsd:gMonth'
    return lit(v)
tm = lambda v: f'"{v}:00"^^xsd:time' if re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', v) else lit(v)
P = dict(kind=('sora:kind', lit), quote=('sora:quote', lambda v: lit(v)+'@ja'), sky=('sora:sky', lambda v: 'sora:sky-'+v), time=('sora:time', tm), time_word=('sora:timeWord', lit), date_text=('sora:dateInText', lit), date=('sora:date', date), year_basis=('sora:yearBasis', lit), place=('sora:placeText', lit), place_basis=('sora:placeBasis', lit), sunrise=('sora:sunrise', tm), sunset=('sora:sunset', tm), month_sunrise_min=('sora:monthSunriseMin', tm), month_sunrise_max=('sora:monthSunriseMax', tm), month_sunset_min=('sora:monthSunsetMin', tm), month_sunset_max=('sora:monthSunsetMax', tm), sun_altitude=('sora:sunAltitude', lit), winter=('sora:winter', lit), short_day=('sora:shortDay', lit), weak=('sora:weakReason', lit), season=('sora:seasonWord', lit), note=('sora:note', lit))
out = [f'@prefix sora: <{BASE}ns#> .\n@prefix s: <{BASE}scene/> .\n@prefix schema: <http://schema.org/> .\n@prefix dcterms: <http://purl.org/dc/terms/> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n']
SKY = dict(dark='暗い', dawn_begin='明け始め', getting_light='白む', light='明るい', sunrise='日の出', sun_up='日が出ている', sun_low='日が低い', sunset='日の入り', dusk='夕暮れ', getting_dark='暮れかかる')
for k in sorted({r['sky'] for r in S if r['sky']}): out.append(f'sora:sky-{k} rdfs:label "{SKY.get(k, k)}"@ja .')
out.append(f'<{BASE}> a schema:Dataset ; schema:name "あの日の空はどう沈むか"@ja ; schema:license <{LIC}> ; dcterms:license <{LIC}> ; dcterms:source <https://www.aozora.gr.jp/>, <https://lab.ndl.go.jp/dl/>, <https://huggingface.co/datasets/globis-university/aozorabunko-clean> .')
seen = set()
for x in rows:
    c = x['card']
    if c not in seen:
        seen.add(c); out.append(f'<{c}> a schema:Book ; schema:name {lit((x["title"]+" "+x["subtitle"]).strip())}@ja ; schema:author {lit(x["author"])}@ja ; sora:translated {lit(x["translated"])}'+''.join(f' ; {p} {lit(x[k])}@ja' for p, k in (('schema:translator', 'translator'), ('sora:baseText', 'base_text'), ('sora:inputBy', 'input_by'), ('sora:proofBy', 'proof_by')) if x[k])+' .')
    a = ['a sora:Scene', f'schema:isPartOf <{BASE}>', f'dcterms:isPartOf <{c}>'] + [f'{P[k][0]} {P[k][1](x[k])}' for k in P if x[k] not in (None, '', False)]
    if x['lat'] is not None:
        a += [f'geo:lat {lit(x["lat"])}', f'geo:long {lit(x["lon"])}', f'sora:radiusKm {lit(x["radius_km"])}']
        if x['wikidata']: a.append(f'schema:contentLocation <{x["wikidata"]}>')
    out.append(f's:{x["id"]} '+' ;\n  '.join(a)+' .')
(O/'scenes.ttl').write_text('\n'.join(out)+'\n', encoding='utf-8')
import rdflib
g = rdflib.Graph().parse(O/'scenes.ttl')
g.serialize(O/'scenes.jsonld', format='json-ld', encoding='utf-8', ensure_ascii=False, context=dict(sora=BASE+'ns#', schema='http://schema.org/', dcterms='http://purl.org/dc/terms/', geo='http://www.w3.org/2003/01/geo/wgs84_pos#', xsd='http://www.w3.org/2001/XMLSchema#', rdfs='http://www.w3.org/2000/01/rdf-schema#'))
print(len(rows), '行 作品', len(seen), '語', collections.Counter(x['year_basis'] or 'なし' for x in rows)); print('日付が型に合わない', [x['date'] for x in rows if x['date'] and date(x['date']) == lit(x['date'])][:20]); print('時刻が型に合わない', [(x['id'], x['time']) for x in rows if x['time'] and tm(x['time']) == lit(x['time'])][:20])

# 画面用：短い名前の列だけ
keep = ['id', 'kind', 'author', 'title', 'subtitle', 'card', 'translator', 'base_text', 'quote', 'sky', 'time', 'time_word', 'date', 'year_basis', 'place', 'lat', 'lon', 'wikidata', 'sunrise', 'sunset', 'month_sunrise_min', 'month_sunrise_max', 'month_sunset_min', 'month_sunset_max', 'sun_altitude', 'winter', 'weak', 'season']
src = (R/'scripts/compute.py').read_text(encoding='utf-8'); ns = {}; exec("import math, datetime as D, re\nfrom zoneinfo import ZoneInfo\n"+src[src.index('def alt('):src.index('\ndef fits(')], ns)
exec(re.search(r'^ALT = dict\(.*\)$', src, re.M).group(0), ns)
import datetime as D
from zoneinfo import ZoneInfo
def zoff(z, y, mo, d, lo):
    if z == 'Asia/Tokyo' and y < 1888: return lo/15  # 標準時の前は地方平均時
    return ZoneInfo(z).utcoffset(D.datetime(y, mo, d, 12)).total_seconds()/3600
def day(y, mo, d, la, lo, o):
    # 市民薄明の始まり（-6度）、日の出、日の入り（-0.833度）、市民薄明の終わり（分）
    A = [ns['alt'](y, mo, d, m, la, lo, o) for m in range(1440)]
    f = lambda h, up: next((m for m in range(1, 1440) if (A[m] > h) != (A[m-1] > h) and (A[m] > h) == up), None)
    return [f(-6, 1), f(-.833, 1), f(-.833, 0), f(-6, 0)]
TW = {}
for r in S:
    g = r.get('geo') or {}; m = re.fullmatch(r'(?:(\d{4})-)?(\d\d)-(\d\d)', r.get('date_fixed') or r.get('date') or '')
    if not (m and r.get('calc_rise') and g.get('zone')): continue
    y = int(m[1] or 2026); TW[r['id']] = day(y, int(m[2]), int(m[3]), g['lat'], g['lon'], zoff(g['zone'], y, int(m[2]), int(m[3]), g['lon']))
V = []
for x in rows:
    v = {k: x[k] for k in keep if x[k] not in (None, '', False)}
    if x['id'] in TW: v['day'] = TW[x['id']]
    V.append(v)
(O/'view.json').write_text(json.dumps(V, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('一日の帯', len(TW))
WS = (('根室', 43.33, 145.58, 'Asia/Tokyo'), ('札幌', 43.06, 141.35, 'Asia/Tokyo'), ('東京', 35.68, 139.75, 'Asia/Tokyo'), ('那覇', 26.21, 127.68, 'Asia/Tokyo'), ('ロンドン', 51.51, -0.13, 'Europe/London'), ('モスクワ', 55.75, 37.62, 'Europe/Moscow'))
def rs(la, lo, z='Asia/Tokyo'):
    o = []
    for n in range(0, 365, 7):
        d = D.date(2026, 1, 1)+D.timedelta(n); off = ZoneInfo(z).utcoffset(D.datetime(d.year, d.month, d.day, 12)).total_seconds()/3600; A = [ns['alt'](d.year, d.month, d.day, m, la, lo, off) > -.833 for m in range(1440)]; u = [m for m in range(1, 1440) if A[m] != A[m-1]]; o.append([n, u[0], u[-1]])
    return o
(O/'daylight.json').write_text(json.dumps({'根室': rs(43.33, 145.58), '札幌': rs(43.06, 141.35), '東京': rs(35.68, 139.75), '福岡': rs(33.59, 130.40), '那覇': rs(26.21, 127.68), 'モスクワ': rs(55.75, 37.62, 'Europe/Moscow'), 'ロンドン': rs(51.51, -0.13, 'Europe/London'), 'パリ': rs(48.86, 2.35, 'Europe/Paris'), 'ニューヨーク': rs(40.71, -74.0, 'America/New_York'), '冬至': {k: day(2026, 12, 22, a, o, zoff(z, 2026, 12, 22, o)) for k, a, o, z in WS}, 'alt': ns['ALT']}, ensure_ascii=False), encoding='utf-8')
import shutil; shutil.copy(R/'site/index.html', O/'index.html')
