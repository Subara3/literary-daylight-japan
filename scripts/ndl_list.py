"""次世代デジタルライブラリー：書名に北の地名が入る本の一覧→data/ndl_list.json（1.5秒おき）"""
import urllib.request, urllib.parse, json, time, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; B = {}
def get(u):
    time.sleep(1.5); return json.loads(urllib.request.urlopen(u, timeout=60).read())
for q in '北海道 樺太 千島 蝦夷 北海 札幌 函館 小樽 釧路 根室 旭川 網走 十勝 石狩 択捉 北見 日高 大雪山 阿寒 利尻 カムチャツカ 北辺 北方 極北'.split():
    for ndc in ('29*', '9*'):
        for fr in range(0, 600, 100):
            d = get('https://lab.ndl.go.jp/dl/api/book/search?'+urllib.parse.urlencode({'keyword': q, 'searchfield': 'metaonly', 'f-ndc': ndc, 'fc-isClassic': 'false', 'withouthighlight': 'true', 'size': 100, 'from': fr}))
            for x in d['list']:
                if q in (x.get('title') or ''): B[x['id']] = {k: x.get(k) for k in ('id', 'title', 'volume', 'responsibility', 'publishyear', 'publisher', 'ndc', 'page')}
            if fr+100 >= d['hit']: break
    print(q, len(B), flush=True)
(R/'data/ndl_list.json').write_text(json.dumps(list(B.values()), ensure_ascii=False, indent=1), encoding='utf-8')
for x in sorted(B.values(), key=lambda x: (x['ndc'] or '', str(x['publishyear']))): print(x['id'], x['title'][:34], x['responsibility'][:14] if x['responsibility'] else '', x['publishyear'], x['ndc'], x['page'])
