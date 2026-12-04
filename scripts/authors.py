"""作家をWikidata・国会図書館の典拠・VIAFにつなぐ→data/authors.json、作品をWikidataにつなぐ→data/work_links.json
もとは Wikidata Query Service の結果（data/wd_authors.csv＝青空文庫の作家ID P7311、data/wd_works.csv＝作品ID P7312）。
  SELECT ?p ?id ?ndl ?viaf WHERE { ?p wdt:P7311 ?id . OPTIONAL{?p wdt:P349 ?ndl} OPTIONAL{?p wdt:P214 ?viaf} }
  SELECT ?p ?id WHERE { ?p wdt:P7312 ?id }
青空文庫のIDで引けない作家（国会図書館の本）は、名前で引いて生没年を見て手で選んだ（NAME）。"""
import json, csv, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; rd = lambda n: list(csv.DictReader(open(R/'data'/n, encoding='utf-8')))
A = {}
for r in sorted(rd('wd_authors.csv'), key=lambda r: (int(r['p'].rsplit('Q', 1)[1]), r['ndl'], r['viaf'])): A.setdefault(r['id'].lstrip('0'), r)
# 名前, Wikidata, 国会図書館の典拠ID, VIAF
NAME = {'安倍季雄': ('Q20038501', '00000241', '1553074'), '大谷繞石': ('Q51166631', '00063218', '51306231'), '室生犀星': ('Q331339', '00049300', '51808546'), '久保田万太郎': ('Q461320', '00036778', '16100470'), '永井荷風': ('Q530588', '00049619', '68933376'), '林若樹': ('Q11533293', '00136936', '75237725'), '嘉村礒多': ('Q1723404', '00201456', '10645393'), '佐藤春夫': ('Q2226953', '00067911', '2515972'), '島木健作': ('Q2278889', '00071191', '18292297'), '佐藤紅緑': ('Q11384332', '00068175', '6482687'), '三浦藤作': ('Q15304320', None, None), '巌谷小波': ('Q19366455', None, '87475984'), '泉鏡花': ('Q1064272', '00024402', '27207488'), '吉田絃二郎': ('Q3100750', '00096729', '222129055')}
S = json.loads((R/'data/result.json').read_text(encoding='utf-8')); out = {}; n = 0
for r in sorted(S, key=lambda r: 'aozora' not in r['card']):  # 青空文庫の作家を先に。国会図書館の本の作家が同じ名前なら、そちらにまとめる
    m = re.search(r'cards/(\d+)/', r['card']); k = 'a'+m[1] if m else 'n'+re.sub(r'\D', '', r['card'])
    if (m and k in out) or (not m and any(v['name'] == r['author'] for v in out.values())): continue
    w = A.get(m[1].lstrip('0')) if m else None; q, ndl, viaf = (w['p'].rsplit('/', 1)[1], w['ndl'] or None, w['viaf'] or None) if w else NAME.get(r['author'], (None, None, None))
    out[k] = dict(name=r['author'], aozora=m and f"https://www.aozora.gr.jp/index_pages/person{int(m[1])}.html", wikidata=q, ndl=ndl, viaf=viaf)
(R/'data/authors.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
W = {r['id']: r['p'] for r in rd('wd_works.csv')}; L = {}
for r in S:
    m = re.search(r'cards/(\d+/card\d+)', r['card'])
    if m and m[1] in W: L[r['card']] = W[m[1]]
(R/'data/work_links.json').write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf-8')
print('作家', len(out), 'Wikidata', sum(1 for v in out.values() if v['wikidata']), '国会図書館の典拠', sum(1 for v in out.values() if v['ndl']), 'VIAF', sum(1 for v in out.values() if v['viaf']), '作品のWikidata', len(L))
