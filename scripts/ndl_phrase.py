"""次世代デジタルライブラリーの本文を、時刻と空の言い回しで引く（NDC 913小説・914随筆・915日記紀行）→data/ndl_phrase.json（1.5秒おき）"""
import urllib.request, urllib.parse, json, time, pathlib, re, html, itertools
R = pathlib.Path(__file__).resolve().parent.parent; f = R/'data/ndl_phrase.json'; st = json.loads(f.read_text(encoding='utf-8')) if f.exists() else dict(done=[], hits={})
H = ['三時', '四時', '五時', '六時', '七時']
Q = [a+b for a, b in itertools.product(H, ['だといふのに', 'といふのに', 'だと云ふのに', 'と云ふのに', 'にはもう', 'にはまだ', 'になるともう', 'といへばもう'])]
Q += ['日の短い頃', '日の短い時分', '日の短い冬', '冬の日は短', '短い冬の日', '短い秋の日', '日が短いので', '日が短くなつて', '日の暮れるのが早', '日が暮れるのが早', '夜の明けるのが早', '夜が明けるのが遲', '日の長い頃', '永い夏の日も', '日が長いので', '日暮の早い', '暮れるに早い', '暮れやすい冬', '暮れ易い冬', '暮れ易い秋', '暮易い', '太陽が沈んだのは', '日が沈んだのは', '日の出は', '日の入りは', '日沒は', '日の出を拜', '日が沈むのを', '夜が明けたのは', '日が暮れたのは', '日が落ちたのは', '東が白', '東の空が白', '夕日が沈', '入日が', '丁度日の出', '丁度日の入', '丁度日が沈', '丁度日が暮れ', '朝日が昇る頃', '二の酉', '冬至の日', '冬至の夜', '夏至の日', '彼岸の中日', '大晦日の夕', '元日の朝日', '初日の出']
def get(u):
    for k in range(3):
        try: time.sleep(1.5); return json.loads(urllib.request.urlopen(u, timeout=90).read())
        except Exception as e: err = e; time.sleep(20)
    print('失敗', err, flush=True); return None
for q in Q:
    for ndc in ('913*', '914*', '915*'):
        k = q+ndc
        if k in st['done']: continue
        for fr in (0, 100, 200):
            d = get('https://lab.ndl.go.jp/dl/api/book/search?'+urllib.parse.urlencode({'keyword': q, 'searchfield': 'contentonly', 'f-ndc': ndc, 'fc-isClassic': 'false', 'size': 100, 'from': fr}))
            if d is None: break
            for x in d['list']:
                for h in x.get('highlights') or []:
                    t = re.sub(r'\s', '', html.unescape(re.sub('</?em>', '', h)))
                    st['hits'].setdefault(x['id']+'|'+t[:60], dict(pid=x['id'], title=x['title'], by=x.get('responsibility'), year=x['publishyear'], ndc=x['ndc'], q=q, text=t))
            if fr+100 >= d['hit']: break
        if d is not None: st['done'].append(k)
    f.write_text(json.dumps(st, ensure_ascii=False), encoding='utf-8'); print(q, len(st['hits']), flush=True)
