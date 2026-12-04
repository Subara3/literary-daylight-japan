"""次世代デジタルライブラリーの本文を、時刻と空の言い回しで引く（NDC 913小説・914随筆・915日記紀行）→data/ndl_phrase2.json（1.5秒おき）"""
import urllib.request, urllib.parse, json, time, pathlib, re, html, itertools
R = pathlib.Path(__file__).resolve().parent.parent; f = R/'data/ndl_phrase2.json'; st = json.loads(f.read_text(encoding='utf-8')) if f.exists() else dict(done=[], hits={})
# 2回目：北の暮らし・灯の時刻の言い回し
Q = ['北國の日は短', '北國の冬は', '北海道の冬は', '北海道の日は', '樺太の冬は', '札幌の冬は', '小樽の冬は', '函館の冬は', '旭川の冬は', '釧路の冬は', '雪國の日は', '雪國の冬は', '北國の夏は', '北海道の夏は', '三時にはもう暗', '三時半にはもう', '四時にはもう暗', '四時にはもう灯', '四時にはもう電燈', '四時半にはもう', '三時にはもう灯', '三時頃からもう', '晝から灯', '晝間から電燈', '朝の八時でもまだ暗', '九時頃まで明る', '十時頃まで明る', '夜の九時でも', '夜の十時でも', '白夜']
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
