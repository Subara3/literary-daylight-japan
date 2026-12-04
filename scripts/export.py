"""公開用：dist/ に CSV・Turtle・JSON-LD、語彙（ns）、場面と作家のページ、画面用のJSONを書く。ライセンスは CC BY 4.0"""
import json, csv, re, pathlib, collections, html, shutil, urllib.parse, datetime as D
from zoneinfo import ZoneInfo
R = pathlib.Path(__file__).resolve().parent.parent; O = R/'dist'; O.mkdir(exist_ok=True)
BASE = 'https://subara3.github.io/literary-daylight-japan/'  # GitHub Pages
LIC = 'https://creativecommons.org/licenses/by/4.0/'; NAME = 'あの日の空はどう沈んだか'
L = lambda n: json.loads((R/'data'/n).read_text(encoding='utf-8'))
S, Y, W, WK, AU, WL, MM = L('result.json'), L('year_basis.json'), L('wikidata.json'), L('works.json'), L('authors.json'), L('work_links.json'), L('mismatch.json')
WX = L('weather.json') if (R/'data/weather.json').exists() else {}; WC = L('weather_check.json') if (R/'data/weather_check.json').exists() else {}  # その日の気象台の観測（scripts/weather.py）
wxt = lambda o: 'なし' if o['precip_raw'] == '--' else f"{o['precip']}mm" if o['precip'] is not None else None
T = dict(clock='時刻と空', bound='前後関係', dated='日付と空', monthly='月と空', season='季節と空')
SKY = dict(dark='暗い', dawn_begin='明け始め', getting_light='白む', light='明るい', sunrise='日の出', sun_up='日が出ている', sun_low='日が低い', sunset='日の入り', dusk='夕暮れ', getting_dark='暮れかかる')
SKYDEF = dict(dark='市民薄明より暗い空（太陽が地平線の下6度より低い）', dawn_begin='天文薄明の始まりから市民薄明の始まりまで（-18度から-6度）', getting_light='航海薄明の始まりから日の出まで（-12度から0度）', light='市民薄明より明るい空（-6度より高い）', sunrise='太陽の上のふちが地平線に出るとき（太陽の中心が-0.833度）', sun_up='日の出より上', sun_low='地平線から15度まで', sunset='太陽の上のふちが地平線に沈むとき（太陽の中心が-0.833度）', dusk='日の入りから航海薄明の終わりまで（0度から-12度）', getting_dark='日の入り前の6度から航海薄明の終わりまで（6度から-12度）')
# 計算の式と空の言葉の幅は compute.py と同じものを使う
src = (R/'scripts/compute.py').read_text(encoding='utf-8'); ns = {}
exec("import math, datetime as D, re\nfrom zoneinfo import ZoneInfo\n"+src[src.index('DEF = '):src.index('# 本文に無い年')]+src[src.index('def alt('):src.index('\ndef fits(')], ns)
alt, off, ALT = ns['alt'], ns['off'], ns['ALT']
def akey(r):
    m = re.search(r'cards/(\d+)/', r['card']); return 'a'+m[1] if m else next(k for k, v in AU.items() if v['name'] == r['author'])
WD = 'http://www.wikidata.org/entity/'
HU = 'http://datetime.hutime.org/calendar/'
def hut(r):
    # 年月日のそろう日付を HuTime の暦LODのURIにする。1582年10月15日より前は先発グレゴリオ暦（2.1）
    d = r['date_fixed'] or r['date'] or ''
    return (HU+('101.1' if d >= '1582-10-15' else '2.1')+'/date/'+d) if re.fullmatch(r'\d{4}-\d\d-\d\d', d) else None
rows = []
for r in S:
    g = r['geo'] or {}; b = re.sub('-2$', '', r['id'])
    if b[0] == 'D' and r['date_fixed'] and not re.match(r'\d{4}', r['date'] or ''): Y[b] = ['本文', ''] if '960787' in r['card'] else ['推定', '']
    w = W.get(g.get('key')); yb = Y.get(b, ['', '']); k = WK.get(r['card']) or {}; a = AU[akey(r)]; mm = MM.get(r['id'], ['', ''])
    if not yb[0] and re.match(r'\d{4}', r['date'] or ''): yb = ['本文', '']
    mr, ms = r.get('month_rise') or ['', ''], r.get('month_set') or ['', '']
    rows.append(dict(id=r['id'], kind=T[r['type']], author=r['author'], author_id=akey(r), author_wikidata=a['wikidata'] and WD+a['wikidata'], author_ndl=a['ndl'] and 'http://id.ndl.go.jp/auth/ndlna/'+a['ndl'], title=r['title'], subtitle=r['sub'], card=r['card'], work_wikidata=WL.get(r['card']),
        translator='・'.join(k.get('translator') or []) or None, base_text=(k and f"{k['source']}（{k['publisher']}）") or r['first'], input_by=k.get('input'), proof_by=k.get('proof'), translated=r['translated'],
        quote=r['quote'], sky=r['sky'], time=r['time'], time_word=r['fuzz'], date_text=r['date'], date=r['date_fixed'] or r['date'], year_basis=yb[0], calendar_note=r.get('calendar_note'), lunar_date=r.get('lunar_date'), hutime=hut(r), place=r['place'], place_basis=r['place_basis'],
        lat=g.get('lat'), lon=g.get('lon'), radius_km=g.get('radius'), wikidata=w and WD+w['q'], sunrise=r.get('calc_rise'), sunset=r.get('calc_set'),
        month_sunrise_min=mr[0], month_sunrise_max=mr[1], month_sunset_min=ms[0], month_sunset_max=ms[1], sun_altitude=r.get('alt'), verdict=r.get('verdict'), mismatch=mm[0], mismatch_note=mm[1],
        winter=r['winter'], short_day=bool(r.get('short_day')), weak=r.get('weak'), season=r['season'], note=r['note'], weather_text=r.get('weather'),
        **(lambda o: dict(obs_station=o.get('station'), obs_km=o.get('km'), precipitation=o.get('precip'), precipitation_text=o and wxt(o), temp_max=o.get('tmax'), temp_min=o.get('tmin'), snow_depth=o.get('snowdepth'), obs_source=o.get('url')))(WX.get(r['id']) or {}), weather_match=(WC.get(r['id']) or {}).get('match'), weather_class=(WC.get(r['id']) or {}).get('book'), obs_class=(WC.get(r['id']) or {}).get('obs')))
with open(O/'scenes.csv', 'w', encoding='utf-8-sig', newline='') as f:
    c = csv.DictWriter(f, list(rows[0])); c.writeheader(); c.writerows(rows)

# ---- RDF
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
ja = lambda v: lit(v)+'@ja'
# 列, 述語, 値の書き方, 名前, 説明, 値の型
PR = [('kind', 'sora:kind', lit, '種類', '場面の種類。時刻と空、日付と空、月と空、季節と空、前後関係のどれか', 'xsd:string'),
 ('quote', 'sora:quote', ja, '引用', '本文からの引用', 'rdf:langString'),
 ('sky', 'sora:sky', lambda v: 'sora:sky-'+v, '空の言葉', '引用に書かれた空の明るさ', 'sora:Sky'),
 ('time', 'sora:time', tm, '時刻', '本文に書かれた時刻。その土地の時計の時刻', 'xsd:time'),
 ('time_word', 'sora:timeWord', lit, '時刻の語', '「頃」「過ぎ」「前」など、時刻に付いた語', 'xsd:string'),
 ('date_text', 'sora:dateInText', lit, '本文の日付', '本文から読める月日', 'xsd:string'),
 ('date', 'sora:date', date, '日付', '年を補った日付。補えない場面は本文の日付のまま。年月日、年月、月日、月のどれか。旧暦の日付は今の暦に直してある', None),
 ('year_basis', 'sora:yearBasis', lit, '年の根拠', '年が本文にあるか、推定か', 'xsd:string'),
 ('calendar_note', 'sora:calendarNote', lit, '暦の注', '本文が旧暦の日付のとき、もとの日付と直し方', 'xsd:string'),
 ('lunar_date', 'sora:lunarDate', lit, '旧暦の日付', '本文のもとの日付（旧暦）', 'xsd:string'),
 ('place', 'sora:placeText', lit, '場所', '場所の名前', 'xsd:string'),
 ('place_basis', 'sora:placeBasis', lit, '場所の根拠', '場所が本文に明記されているか、前後の文から読んだか', 'xsd:string'),
 ('sunrise', 'sora:sunrise', tm, '計算した日の出', 'その日その場所で、太陽の上のふちが地平線に出る時刻', 'xsd:time'),
 ('sunset', 'sora:sunset', tm, '計算した日の入り', 'その日その場所で、太陽の上のふちが地平線に沈む時刻', 'xsd:time'),
 ('month_sunrise_min', 'sora:monthSunriseMin', tm, 'その月の日の出（早い）', '月だけわかる場面に付ける、その月の日の出の幅の早いほう', 'xsd:time'),
 ('month_sunrise_max', 'sora:monthSunriseMax', tm, 'その月の日の出（遅い）', 'その月の日の出の幅の遅いほう', 'xsd:time'),
 ('month_sunset_min', 'sora:monthSunsetMin', tm, 'その月の日の入り（早い）', 'その月の日の入りの幅の早いほう', 'xsd:time'),
 ('month_sunset_max', 'sora:monthSunsetMax', tm, 'その月の日の入り（遅い）', 'その月の日の入りの幅の遅いほう', 'xsd:time'),
 ('sun_altitude', 'sora:sunAltitude', lit, '太陽の高さ', '書かれた時刻の太陽の中心の高さ（度）。地平線が0で、沈んでいるときは負の数', 'xsd:decimal'),
 ('verdict', 'sora:verdict', lit, '計算との照合', '空の言葉の高さの幅と、計算した太陽の高さを比べた結果', 'xsd:string'),
 ('mismatch', 'sora:mismatchReason', lit, '合わない理由', '計算と合わない場面を読んで分けた理由。地形、天気、言葉の幅、時刻のまるめ、時間がたっている、作者の想像、わからない のどれか。読んだ者の判断', 'xsd:string'),
 ('mismatch_note', 'sora:mismatchNote', lit, '合わない理由の注', '理由の補足', 'xsd:string'),
 ('winter', 'sora:winter', lit, '冬', '冬の場面', 'xsd:boolean'),
 ('short_day', 'sora:shortDay', lit, '日の短さ', '日の短さを書いた場面', 'xsd:boolean'),
 ('weak', 'sora:weakReason', lit, '弱い点', '照合に使いにくい理由', 'xsd:string'),
 ('season', 'sora:seasonWord', lit, '季節の語', '本文の季節の語', 'xsd:string'),
 ('note', 'sora:note', lit, '注', '読んだときの注', 'xsd:string')]
PR2 = [('sora:weatherText', '本文の天気', '本文に書かれた天気', 'sora:Scene', 'xsd:string'), ('sora:obsStation', '気象台', 'その日の観測を引いた気象台の名前。場面の場所にいちばん近く、その日の観測がある気象台（60kmまで）', 'sora:Scene', 'rdf:langString'), ('sora:obsDistanceKm', '気象台までの距離', '場面の場所から気象台までの距離（km）', 'sora:Scene', 'xsd:decimal'), ('sora:precipitation', 'その日の降水量', '気象台で観測した、その日の降水量（mm）。降水なしは0', 'sora:Scene', 'xsd:decimal'), ('sora:precipitationText', 'その日の降水', '「なし」か、降水量', 'sora:Scene', 'rdf:langString'), ('sora:tempMax', 'その日の最高気温', '気象台で観測した、その日の最高気温（度）', 'sora:Scene', 'xsd:decimal'), ('sora:tempMin', 'その日の最低気温', '気象台で観測した、その日の最低気温（度）', 'sora:Scene', 'xsd:decimal'), ('sora:snowDepth', 'その日の積雪', '気象台で観測した、その日の最深積雪（cm）', 'sora:Scene', 'xsd:decimal'), ('sora:weatherAgrees', '天気が合う', '本文の天気（降る・晴れ）と、気象台のその日の降水の記録が合うかどうか。降ると書かれた日は降水の記録があれば合う、晴れと書かれた日は降水が1mm未満なら合う。気象台が30kmより遠い場面は付けない', 'sora:Scene', 'xsd:boolean'), ('sora:obsSource', '観測の出典', '気象庁「過去の気象データ検索」の、その月のページ', 'sora:Scene', 'rdfs:Resource'), ('sora:radiusKm', '場所の広さ', '緯度経度のまわりの、場所の広がり（km）', 'sora:Scene', 'xsd:decimal'), ('sora:translated', '翻訳', '翻訳作品かどうか', 'schema:Book', 'xsd:boolean'), ('sora:baseText', '底本', '青空文庫の底本', 'schema:Book', 'rdf:langString'), ('sora:inputBy', '入力', '青空文庫の入力者', 'schema:Book', 'rdf:langString'), ('sora:proofBy', '校正', '青空文庫の校正者', 'schema:Book', 'rdf:langString'),
 ('sora:altitudeMin', '高さの幅（下）', '照合に使う太陽の高さの幅の下の端（度）。定義の区切りに2度の余裕を足した値', 'sora:Sky', 'xsd:decimal'), ('sora:altitudeMax', '高さの幅（上）', '照合に使う太陽の高さの幅の上の端（度）', 'sora:Sky', 'xsd:decimal')]
PFX = f'@prefix sora: <{BASE}ns#> .\n@prefix s: <{BASE}scene/> .\n@prefix p: <{BASE}person/> .\n@prefix schema: <http://schema.org/> .\n@prefix dcterms: <http://purl.org/dc/terms/> .\n@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n@prefix owl: <http://www.w3.org/2002/07/owl#> .\n@prefix skos: <http://www.w3.org/2004/02/skos/core#> .\n@prefix void: <http://rdfs.org/ns/void#> .\n@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n'
skyttl = [f'sora:sky-{k} a sora:Sky, skos:Concept ; rdfs:label "{SKY[k]}"@ja ; skos:prefLabel "{SKY[k]}"@ja ; skos:definition "{SKYDEF[k]}"@ja ; sora:altitudeMin {lit(ALT[k][0])} ; sora:altitudeMax {lit(ALT[k][1])} ; rdfs:isDefinedBy <{BASE}ns> .' for k in SKY]
# 語彙
V = [PFX, f'<{BASE}ns> a owl:Ontology ; rdfs:label "「{NAME}」の語彙"@ja ; dcterms:license <{LIC}> .',
     f'sora:Scene a rdfs:Class ; rdfs:label "場面"@ja ; rdfs:comment "本文の引用ひとつと、その時刻・空の言葉・場所・日付、太陽の計算をまとめたもの"@ja ; rdfs:isDefinedBy <{BASE}ns> .',
     f'sora:Sky a rdfs:Class ; rdfs:label "空の言葉"@ja ; rdfs:comment "空の明るさを10に分けたもの。それぞれに太陽の高さの幅を持つ"@ja ; rdfs:isDefinedBy <{BASE}ns> .']
for k, p, f, lb, cm, rg in PR: V.append(f'{p} a rdf:Property ; rdfs:label "{lb}"@ja ; rdfs:comment "{cm}"@ja ; rdfs:domain sora:Scene'+(f' ; rdfs:range {rg}' if rg else '')+f' ; rdfs:isDefinedBy <{BASE}ns> .')
for p, lb, cm, dm, rg in PR2: V.append(f'{p} a rdf:Property ; rdfs:label "{lb}"@ja ; rdfs:comment "{cm}"@ja ; rdfs:domain {dm} ; rdfs:range {rg} ; rdfs:isDefinedBy <{BASE}ns> .')
(O/'ns.ttl').write_text('\n'.join(V+skyttl)+'\n', encoding='utf-8')
# 場面・作品・作家
def person(k):
    a = AU[k]; same = [f'<{u}>' for u in (a['wikidata'] and WD+a['wikidata'], a['ndl'] and 'http://id.ndl.go.jp/auth/ndlna/'+a['ndl'], a['viaf'] and 'http://viaf.org/viaf/'+a['viaf']) if u]
    return f'p:{k} a schema:Person ; schema:name {ja(a["name"])}'+(f' ; schema:url <{a["aozora"]}>' if a['aozora'] else '')+(' ; schema:sameAs '+', '.join(same) if same else '')+' .'
def book(x):
    return f'<{x["card"]}> a schema:Book ; schema:name {ja((x["title"]+" "+(x["subtitle"] or "")).strip())} ; schema:author p:{x["author_id"]} ; sora:translated {lit(x["translated"])}'+''.join(f' ; {p} {ja(x[k])}' for p, k in (('schema:translator', 'translator'), ('sora:baseText', 'base_text'), ('sora:inputBy', 'input_by'), ('sora:proofBy', 'proof_by')) if x[k])+(f' ; schema:sameAs <{x["work_wikidata"]}>' if x['work_wikidata'] else '')+' .'
def scene(x):
    a = ['a sora:Scene', f'schema:isPartOf <{BASE}>', f'dcterms:isPartOf <{x["card"]}>'] + [f'{p} {f(x[k])}' for k, p, f, *_ in PR if x[k] not in (None, '', False)]
    if x['lat'] is not None:
        a += [f'geo:lat {lit(x["lat"])}', f'geo:long {lit(x["lon"])}', f'sora:radiusKm {lit(x["radius_km"])}']
        if x['wikidata']: a.append(f'schema:contentLocation <{x["wikidata"]}>')
    if x['obs_station']: a += [f'sora:obsStation {ja(x["obs_station"])}', f'sora:obsDistanceKm {lit(x["obs_km"])}', f'sora:obsSource <{x["obs_source"]}>']+[f'{q} {lit(x[k])}' for q, k in (('sora:precipitation', 'precipitation'), ('sora:tempMax', 'temp_max'), ('sora:tempMin', 'temp_min'), ('sora:snowDepth', 'snow_depth')) if x[k] is not None]+([f'sora:precipitationText {ja(x["precipitation_text"])}'] if x['precipitation_text'] else [])+([f'sora:weatherAgrees {lit(x["weather_match"])}'] if x['weather_match'] is not None else [])
    tp = [x['hutime']]+([HU+'1001.1/date/'+urllib.parse.quote(x['lunar_date'])] if x['lunar_date'] else [])
    if x['hutime']: a.append('dcterms:temporal '+', '.join(f'<{u}>' for u in tp))
    return f's:{x["id"]} '+' ;\n  '.join(a)+' .'
body, seen, seenp = [], set(), set()
for x in rows:
    if x['author_id'] not in seenp: seenp.add(x['author_id']); body.append(person(x['author_id']))
    if x['card'] not in seen: seen.add(x['card']); body.append(book(x))
    body.append(scene(x))
cnt = lambda f: sum(1 for x in rows if f(x)); today = D.date.today().isoformat()
link = lambda n, target, pred, k: f'<{BASE}#{n}> a void:Linkset ; void:subjectsTarget <{BASE}> ; void:objectsTarget <{target}> ; void:linkPredicate {pred} ; void:triples {k} .'
head = [PFX, f'<{BASE}> a schema:Dataset, void:Dataset ; schema:name "{NAME}"@ja ; dcterms:title "{NAME}"@ja ; dcterms:description "日本の小説・随筆・日記に書かれた時刻と空の明るさを、その日その場所の太陽の位置の計算と並べたデータ"@ja ; schema:license <{LIC}> ; dcterms:license <{LIC}> ; dcterms:modified "{today}"^^xsd:date ; dcterms:source <https://www.aozora.gr.jp/>, <https://lab.ndl.go.jp/dl/>, <https://huggingface.co/datasets/globis-university/aozorabunko-clean> ; void:dataDump <{BASE}scenes.ttl>, <{BASE}scenes.jsonld> ; void:vocabulary <{BASE}ns#> ; void:uriSpace "{BASE}scene/" ; void:exampleResource s:A00061 ; void:entities {len(rows)} .',
        link('places-wikidata', 'https://www.wikidata.org/', 'schema:contentLocation', cnt(lambda x: x['wikidata'])),
        link('persons-wikidata', 'https://www.wikidata.org/', 'schema:sameAs', sum(1 for k in seenp if AU[k]['wikidata'])), link('persons-ndl', 'https://id.ndl.go.jp/auth/ndla', 'schema:sameAs', sum(1 for k in seenp if AU[k]['ndl'])), link('persons-viaf', 'http://viaf.org/', 'schema:sameAs', sum(1 for k in seenp if AU[k]['viaf'])),
        link('dates-hutime', 'http://datetime.hutime.org/', 'dcterms:temporal', cnt(lambda x: x['hutime'])),
        link('works-wikidata', 'https://www.wikidata.org/', 'schema:sameAs', len({x['card'] for x in rows if x['work_wikidata']}))]
(O/'scenes.ttl').write_text('\n'.join(head+skyttl+body)+'\n', encoding='utf-8')
import rdflib
g = rdflib.Graph().parse(O/'scenes.ttl')
g.serialize(O/'scenes.jsonld', format='json-ld', encoding='utf-8', ensure_ascii=False, context=dict(sora=BASE+'ns#', schema='http://schema.org/', dcterms='http://purl.org/dc/terms/', geo='http://www.w3.org/2003/01/geo/wgs84_pos#', xsd='http://www.w3.org/2001/XMLSchema#', rdfs='http://www.w3.org/2000/01/rdf-schema#', skos='http://www.w3.org/2004/02/skos/core#', void='http://rdfs.org/ns/void#'))
print(len(rows), '行 作品', len(seen), '作家', len(seenp), 'トリプル', len(g), collections.Counter(x['year_basis'] or 'なし' for x in rows)); print('日付が型に合わない', [x['date'] for x in rows if x['date'] and date(x['date']) == lit(x['date'])][:20]); print('時刻が型に合わない', [(x['id'], x['time']) for x in rows if x['time'] and tm(x['time']) == lit(x['time'])][:20])

# ---- 画面用
def day(y, mo, d, la, lo, o):
    # 市民薄明の始まり（-6度）、日の出、日の入り（-0.833度）、市民薄明の終わり（分）
    A = [alt(y, mo, d, m, la, lo, o) for m in range(1440)]
    f = lambda h, up: next((m for m in range(1, 1440) if (A[m] > h) != (A[m-1] > h) and (A[m] > h) == up), None)
    return [f(-6, 1), f(-.833, 1), f(-.833, 0), f(-6, 0)]
TW = {}
for r in S:
    g = r.get('geo') or {}; m = re.fullmatch(r'(?:(\d{4})-)?(\d\d)-(\d\d)', r.get('date_fixed') or r.get('date') or '')
    if not (m and r.get('calc_rise') and g.get('zone')): continue
    y = int(m[1] or r.get('year_inferred') or 1930); ns['NOYEAR'] = not (m[1] or r.get('year_inferred')); TW[r['id']] = day(y, int(m[2]), int(m[3]), g['lat'], g['lon'], off(g['zone'], y, int(m[2]), int(m[3]), g['lon']))
keep = ['id', 'kind', 'author', 'author_id', 'title', 'subtitle', 'card', 'translator', 'base_text', 'quote', 'sky', 'time', 'time_word', 'date', 'year_basis', 'place', 'lat', 'lon', 'wikidata', 'sunrise', 'sunset', 'month_sunrise_min', 'month_sunrise_max', 'month_sunset_min', 'month_sunset_max', 'sun_altitude', 'verdict', 'mismatch', 'mismatch_note', 'winter', 'weak', 'season']
Vw = []
for x in rows:
    v = {k: x[k] for k in keep if x[k] not in (None, '', False)}
    if x['id'] in TW: v['day'] = TW[x['id']]
    if x['obs_station']: v['obs'] = [x['obs_station'], x['obs_km'], x['precipitation_text'], x['temp_max'], x['temp_min'], x['snow_depth']]
    if x['weather_text']: v['weather'] = x['weather_text']
    if x['weather_match'] is not None: v['wxc'] = [x['weather_class'], x['obs_class'], x['weather_match']]
    Vw.append(v)
(O/'view.json').write_text(json.dumps(Vw, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('一日の帯', len(TW))
ns['NOYEAR'] = False
WS = (('根室', 43.33, 145.58, 'Asia/Tokyo'), ('札幌', 43.06, 141.35, 'Asia/Tokyo'), ('東京', 35.68, 139.75, 'Asia/Tokyo'), ('那覇', 26.21, 127.68, 'Asia/Tokyo'), ('ロンドン', 51.51, -0.13, 'Europe/London'), ('モスクワ', 55.75, 37.62, 'Europe/Moscow'))
def rs(la, lo, z='Asia/Tokyo'):
    o = []
    for n in range(0, 365, 7):
        d = D.date(2026, 1, 1)+D.timedelta(n); A = [alt(d.year, d.month, d.day, m, la, lo, off(z, d.year, d.month, d.day)) > -.833 for m in range(1440)]; u = [m for m in range(1, 1440) if A[m] != A[m-1]]; o.append([n, u[0], u[-1]])
    return o
# 調べる道具に出す場所：場面に出てくる、標準時のわかる場所（多い順）
PC = collections.Counter(); PG = {}
for r in S:
    g = r.get('geo') or {}
    if g.get('zone') and g['zone'] != 'LMT': PC[g['key']] += 1; PG[g['key']] = [g['key'], g['lat'], g['lon'], g['zone']]
PL = [PG[k] for k, _ in PC.most_common()]
for k, la, lo, z in WS+(('福岡', 33.59, 130.40, 'Asia/Tokyo'),):
    if k not in PG: PL.append([k, la, lo, z])
(O/'daylight.json').write_text(json.dumps({'根室': rs(43.33, 145.58), '札幌': rs(43.06, 141.35), '東京': rs(35.68, 139.75), '福岡': rs(33.59, 130.40), '那覇': rs(26.21, 127.68), 'モスクワ': rs(55.75, 37.62, 'Europe/Moscow'), 'ロンドン': rs(51.51, -0.13, 'Europe/London'), 'パリ': rs(48.86, 2.35, 'Europe/Paris'), 'ニューヨーク': rs(40.71, -74.0, 'America/New_York'), '冬至': {k: day(2026, 12, 22, a, o, off(z, 2026, 12, 22)) for k, a, o, z in WS}, 'alt': ALT, 'places': PL}, ensure_ascii=False), encoding='utf-8')

# ---- 場面と作家と語彙のページ（URIを開くと出るもの）
E = lambda s: html.escape(str(s if s is not None else ''))
hm = lambda m: f'{m//60}:{m%60:02}'
def dt(s):
    m = re.fullmatch(r'(?:(\d{4})-)?(\d\d)(?:-(\d\d))?', s or '')
    return ((m[1]+'年' if m[1] else '')+str(int(m[2]))+'月'+(str(int(m[3]))+'日' if m[3] else '')) if m else (s+'年' if re.fullmatch(r'\d{4}', s or '') else (s or ''))
def strip(d, t):
    if not d or None in d[1:3]: return ''
    X = lambda m: round(m/1440*600, 1); g = '<rect x="0" y="16" width="600" height="16" class="n"/>'
    if d[0] is not None and d[3] is not None: g += f'<rect x="{X(d[0])}" y="16" width="{X(d[3]-d[0])}" height="16" class="t"/>'
    g += f'<rect x="{X(d[1])}" y="16" width="{X(d[2]-d[1])}" height="16" class="d"/>'
    for k in (0, 6, 12, 18, 24): g += f'<text x="{min(598, max(2, X(k*60)))}" y="44" text-anchor="{"start" if k == 0 else "end" if k == 24 else "middle"}">{k}時</text>'
    if t is not None: g += f'<line x1="{X(t)}" x2="{X(t)}" y1="12" y2="35" class="w"/><line x1="{X(t)}" x2="{X(t)}" y1="12" y2="35" class="k"/><text x="{X(t)}" y="10" text-anchor="middle" class="kt">本文の時刻 {hm(t)}</text>'
    return f'<svg class="strip" viewBox="0 0 600 46" role="img" aria-label="日の出 {hm(d[1])}、日の入り {hm(d[2])}">{g}</svg><p class="src">濃いところが夜、中くらいが薄明、薄いところが昼です。</p>'
def page(path, title, bodyhtml, up='../', extra=''):
    path.write_text(f'<!DOCTYPE html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}｜{NAME}</title><link rel="stylesheet" href="{up}page.css">{extra}</head><body><main>\n<p class="src"><a href="{up}">{NAME}</a></p>\n{bodyhtml}\n</main></body></html>\n', encoding='utf-8')
a_ = lambda u, t: f'<a href="{E(u)}">{E(t)}</a>'
(O/'scene').mkdir(exist_ok=True); (O/'person').mkdir(exist_ok=True)
for f in list((O/'scene').glob('*'))+list((O/'person').glob('*')): f.unlink()
byp = collections.defaultdict(list)
for x in rows:
    byp[x['author_id']].append(x); t = x['time'] and re.fullmatch(r'(\d\d):(\d\d)', x['time']); t = int(t[1])*60+int(t[2]) if t else None
    tr = [('作品', a_(x['card'], f"『{x['title']}』"+(' '+x['subtitle'] if x['subtitle'] else ''))+(f"　{a_(x['work_wikidata'], 'Wikidata')}" if x['work_wikidata'] else '')),
          ('作家', a_('../person/'+x['author_id'], x['author'])), ('訳', E(x['translator'])), ('底本', E(x['base_text'])),
          ('場所', E(x['place'])+(f"　{a_(x['wikidata'], 'Wikidata')}" if x['wikidata'] else '')+(f"　緯度{x['lat']}、経度{x['lon']}" if x['lat'] is not None else '')),
          ('日付', E(dt(x['date']))+('（年は推定）' if x['year_basis'] == '推定' else '')+(f"　{a_(x['hutime'], 'HuTime')}" if x['hutime'] else '')), ('旧暦の日付', (a_(HU+'1001.1/date/'+urllib.parse.quote(x['lunar_date']), x['lunar_date']) if x['lunar_date'] else '')), ('暦の注', E(x['calendar_note'])), ('時刻', E(x['time'])+(f"（{E(x['time_word'])}）" if x['time_word'] else '')),
          ('空の言葉', a_('../ns#sky-'+x['sky'], SKY[x['sky']]) if x['sky'] else ''), ('種類', E(x['kind'])),
          ('計算した日の出・日の入り', f"{x['sunrise']}、{x['sunset']}" if x['sunset'] else (f"その月の日の出 {x['month_sunrise_min']}〜{x['month_sunrise_max']}、日の入り {x['month_sunset_min']}〜{x['month_sunset_max']}" if x['month_sunset_min'] else '')),
          ('太陽の高さ', f"{x['sun_altitude']}度" if x['sun_altitude'] is not None else ''), ('計算との照合', E(x['verdict'])), ('本文の天気', E(x['weather_text'])), ('天気の照合', (f"本文は「{x['weather_class']}」、観測の降水は{x['obs_class']}。{'合う' if x['weather_match'] else '合わない'}" if x['weather_match'] is not None else '')), ('その日の観測', (f"{E(x['obs_station'])}（{x['obs_km']}km）　"+'、'.join(t for t in (x['precipitation_text'] and '降水 '+x['precipitation_text'], x['temp_max'] is not None and f"最高 {x['temp_max']}度", x['temp_min'] is not None and f"最低 {x['temp_min']}度", x['snow_depth'] and f"積雪 {x['snow_depth']:g}cm") if t)+f"　{a_(x['obs_source'], '気象庁')}") if x['obs_station'] else ''), ('合わない理由', E(x['mismatch'])+(f"（{E(x['mismatch_note'])}）" if x['mismatch_note'] else '')), ('注', E(x['note']))]
    h = f'<blockquote>{E(x["quote"])}</blockquote>\n{strip(TW.get(x["id"]), t)}\n<table>'+''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in tr if v)+f'</table>\n<p class="src">この場面のURI：<code>{BASE}scene/{x["id"]}</code>　{a_(x["id"]+".ttl", "Turtle")}</p>'
    page(O/'scene'/f'{x["id"]}.html', f"{x['author']}『{x['title']}』", h, extra=f'<link rel="alternate" type="text/turtle" href="{x["id"]}.ttl">')
    (O/'scene'/f'{x["id"]}.ttl').write_text(PFX+'\n'.join([scene(x), book(x), person(x['author_id'])]+([skyttl[list(SKY).index(x['sky'])]] if x['sky'] else []))+'\n', encoding='utf-8')
for k, xs in byp.items():
    a = AU[k]; ln = [a_(u, t) for u, t in ((a['aozora'], '青空文庫'), (a['wikidata'] and WD+a['wikidata'], 'Wikidata'), (a['ndl'] and 'https://id.ndl.go.jp/auth/ndlna/'+a['ndl'], '国立国会図書館の典拠'), (a['viaf'] and 'https://viaf.org/viaf/'+a['viaf'], 'VIAF')) if u]
    h = f'<h1>{E(a["name"])}</h1>\n<p>{"　".join(ln)}</p>\n<p class="src">{len(xs)}場面</p>\n'+''.join(f'<div class="card"><div>{E(x["quote"])}</div><div class="src">{a_("../scene/"+x["id"], "『"+x["title"]+"』")}　{E(x["place"] or "")}　{E(dt(x["date"]))} {E(x["time"] or "")}</div></div>' for x in xs)+f'\n<p class="src">この作家のURI：<code>{BASE}person/{k}</code></p>'
    page(O/'person'/f'{k}.html', a['name'], h)
vt = '<h1>語彙</h1>\n<p>このデータで使う言葉の一覧です。名前空間は <code>'+BASE+'ns#</code>、Turtleは '+a_('ns.ttl', 'ns.ttl')+' です。</p>\n<h2>種類</h2>\n<table><tr id="Scene"><th>sora:Scene</th><td>場面</td><td>本文の引用ひとつと、その時刻・空の言葉・場所・日付、太陽の計算をまとめたもの</td></tr><tr id="Sky"><th>sora:Sky</th><td>空の言葉</td><td>空の明るさを10に分けたもの</td></tr></table>\n<h2>空の言葉</h2>\n<p>区切りは薄明の定義（日の出・日の入り -0.833度、市民薄明 -6度、航海薄明 -12度、天文薄明 -18度）に合わせています。照合では、境目の前後に2度（時刻にして10分ほど）の余裕を足した幅を使います。</p>\n<table><tr><th></th><th>名前</th><th>区切り</th><th>照合に使う幅</th></tr>'+''.join(f'<tr id="sky-{k}"><th>sora:sky-{k}</th><td>{SKY[k]}</td><td>{SKYDEF[k]}</td><td>{ALT[k][0]}度〜{ALT[k][1]}度</td></tr>' for k in SKY)+'</table>\n<h2>場面の項目</h2>\n<table>'+''.join(f'<tr id="{p.split(":")[1]}"><th>{p}</th><td>{lb}</td><td>{cm}</td></tr>' for k, p, f, lb, cm, rg in PR)+''.join(f'<tr id="{p.split(":")[1]}"><th>{p}</th><td>{lb}</td><td>{cm}</td></tr>' for p, lb, cm, dm, rg in PR2)+'</table>\n<h2>ほかの語彙から使うもの</h2>\n<table><tr><th>dcterms:isPartOf</th><td>場面が載っている作品</td></tr><tr><th>schema:author</th><td>作品の作家</td></tr><tr><th>schema:sameAs</th><td>作家・作品の、Wikidata・国立国会図書館の典拠・VIAFでの同じもの</td></tr><tr><th>schema:contentLocation</th><td>場面の場所（Wikidata）</td></tr><tr><th>dcterms:temporal</th><td>場面の日付（HuTimeの暦LOD）。旧暦の日付があれば、その日付も</td></tr><tr><th>geo:lat、geo:long</th><td>場所の緯度・経度</td></tr></table>'
page(O/'ns.html', '語彙', vt, up='./', extra='<link rel="alternate" type="text/turtle" href="ns.ttl">')
for f in ('index.html', 'page.css', 'sparql.html', 'map.json'):
    if (R/'site'/f).exists(): shutil.copy(R/'site'/f, O/f)
print('場面のページ', len(rows), '作家のページ', len(byp))
