"""選んだ候補の本の全文を取り、前後を見る（1.5秒おき）。引数：id の並び"""
import urllib.request, urllib.error, json, time, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent; D = R/'data/raw/ndl'; D.mkdir(exist_ok=True); H = {h['id'][1:]: h for h in json.loads((R/'data/ndl_short.json').read_text(encoding='utf-8'))}
A, B = int(sys.argv[1]), int(sys.argv[2])
bad = 0
for i in sys.argv[3:]:
    h = H[i]; f = D/f"{h['pid']}.json"
    if not f.exists():
        time.sleep(1.5)
        try: f.write_bytes(urllib.request.urlopen(f"https://lab.ndl.go.jp/dl/api/book/fulltext-json/{h['pid']}", timeout=120).read()); bad = 0
        except urllib.error.HTTPError as e:
            print('##', i, h['title'], h['pid'], e.code); bad += 1
            if bad == 2: print('続けて断られたので止める'); break   # 追いかけない
            continue
    P = sorted((p['page'], re.sub(r'\s', '', p['contents'] or '')) for p in json.loads(f.read_text(encoding='utf-8'))['list']); k = h['text'][h['at']:h['at']+14]
    hit = next(((n, t) for n, t in P if k in t), None) or next(((n, t) for n, t in P if h['q'] in t), None)
    if not hit: print('##', i, h['title'], 'なし', k); continue
    n, t = hit; a = t.find(k) if k in t else t.find(h['q']); d = []
    for m, u in P:
        if n-6 <= m <= n+3: d += [f"{m}:{x}" for x in re.findall('[一二三四五六七八九十]{1,3}月(?:[一二三四五六七八九十]{1,3}日)?|初冬|晩秋|冬至|正月|師走|三の酉|一の酉', u)]
    print(f"## {i} {h['title'][:14]} {(h['by'] or '')[:8]} {h['year']} pid{h['pid']} コマ{n}/{P[-1][0]} |", t[max(0, a-A):a+B], '| 日付', ' '.join(dict.fromkeys(d))[:130])
