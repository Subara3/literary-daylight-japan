"""言い回しの検索結果を重複なしにし、読む順に並べる→data/ndl_short.json"""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; H = list(json.loads((R/'data/ndl_phrase.json').read_text(encoding='utf-8'))['hits'].values()); seen = set(); out = []
BAD = '講談|全譯|物語新釋|源氏|通解|講義|新釈|評釈|註釈|落語|軍記|実記|太平記|平家|枕草|徒然|西鶴|近松|馬琴|全伝|お伽|童話|忠臣|義士|侠客|仇討|膝栗毛|講演|讀本|演義|聖人|和尚|大師'
for h in sorted(H, key=lambda h: int(h['year'] or 0)):
    t = h['text']; k = t.find(h['q']); key = t[max(0, k-8):k+len(h['q'])+10]; key2 = t[k:k+len(h['q'])+12]
    if key2 in seen or re.search(BAD, h['title'] or ''): continue
    seen.add(key2); tm = re.search('[一二三四五六七八九十]{1,3}時(?!代|間|節)', t)
    if h['q'] in ('東が白', '東の空が白', '彼岸の中日', '入日が', '日の出を拜', '夕日が沈', '初日の出', '丁度日が暮れ', '冬至の日') and not tm and not re.search('[一二三四五六七八九十]{1,3}月[一二三四五六七八九十]{1,3}日', t): continue
    h['id'] = f'E{len(out)+1:04}'; h['at'] = max(0, k); out.append(h)
(R/'data/ndl_short.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(out), sum(len(h['text']) for h in out))
