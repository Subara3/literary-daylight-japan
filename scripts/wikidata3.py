"""番号のない地名の3回目の問い合わせ文→data/wd_query3.txt。2026-12-04 に足した地名。正式名は N3。道中・広い所は付けない"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/wikidata.py').read_text(encoding='utf-8'); exec(src[src.index('G = '):src.index('items = []')])
N3 = {'四日市': '四日市', '霞ガ浦': '霞ヶ浦', 'ハイラル': 'ハイラル区', 'コロネル港': 'コロネル', '飯坂': '飯坂温泉', '高島（諏訪': '諏訪', '六甲': '六甲山', '南高来郡': '南高来郡', 'ニース': 'ニース', 'ベル・イル': 'ベル＝イル＝アン＝メール', '別所温泉': '別所温泉', '彦根': '彦根', '西谷田村': '西谷田', 'マニラ': 'マニラ', '伊香保': '伊香保', '白布高湯': '白布温泉', 'ウィーン': 'ウィーン', '唐松尾': '唐松尾山', '湯ヶ島': '湯ヶ島温泉', 'アデン': 'アデン', 'ブダペスト': 'ブダペスト', '江見': '江見', '大町（東山': '大町', '鵠沼': '鵠沼', '法師温泉': '法師温泉', '関ヶ原': '関ケ原', '作並': '作並温泉', '平ヶ岳': '平ヶ岳', '穂高岳 東面': '穂高岳', 'サリヴァン島': 'サリバンズ島', 'ワーテルロー': 'ワーテルロー', '富士見高原': '富士見', '淵江村': '淵江', '宮崎・青島': '青島', '塩山': '塩山', '小坪': '小坪', '須原': '須原宿', '日在浜': '日在'}
if __name__ == '__main__':
    it = sorted({f'("{v}" {G[k]["lat"]:.1f} {G[k]["lon"]:.1f})' for k, v in N3.items() if k in G})
    q = 'SELECT (GROUP_CONCAT(DISTINCT ?x;separator=";") AS ?r) WHERE{hint:Query hint:optimizer "None".VALUES(?b ?a ?o){'+''.join(it)+'}VALUES ?s{"" "市" "町" "村"}BIND(STRLANG(CONCAT(?b,?s),"ja") AS ?n)?i rdfs:label ?n.?i p:P625/psv:P625 ?v.?v wikibase:geoLatitude ?la;wikibase:geoLongitude ?lo.FILTER(ABS(?la-?a)<0.3&&ABS(?lo-?o)<0.4)BIND(CONCAT(STR(?n),",",STRAFTER(STR(?i),"entity/"),",",STR(ROUND(?la*1000)/1000),",",STR(ROUND(?lo*1000)/1000)) AS ?x)}'
    (R/'data/wd_query3.txt').write_text(q, encoding='utf-8'); print(len(it), len(q))
