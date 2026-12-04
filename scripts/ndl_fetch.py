"""選んだ本のOCR全文を取り（data/raw/ndl/、1.5秒おき）、時刻か日付と空の語が近い所を抜き出す→data/ndl_raw.json"""
import urllib.request, json, time, pathlib, re, collections
R = pathlib.Path(__file__).resolve().parent.parent; D = R/'data/raw/ndl'; D.mkdir(exist_ok=True)
IDS = '992461 993606 760976 1098516 1236077 1232477 1192503 767187 932896 951598 960787 962160 1179725 1025070 1173740 1094480 1052488 872367 908610 965138 947791 983203 1209080 767184'.split()
M = {x['id']: x for x in json.loads((R/'data/ndl_list.json').read_text(encoding='utf-8'))}
SKY = '日沒|日没|日の出|日ノ出|日の入|日出|入日|落日|夕日|夕陽|朝日|旭日|斜陽|薄暮|黄昏|夕暮|夕燒|夕焼|日暮|日は暮|日ハ暮|日暮れ|暮れ|暮色|薄暗|眞暗|真暗|暗く|闇|黎明|未明|拂曉|払暁|夜明|曙|東天|明るく|明け|白夜|日が短|日が長|晝が|西に沒|西山'
N = '[一二三四五六七八九十廿〇0-9]'; TIME = f'(?:午前|午後|朝|夕)?{N}{{1,3}}時(?!代|間|期)(?:半|{N}{{1,3}}分)?'; DATE = f'{N}{{1,3}}月{N}{{1,3}}日'
out = []
for i in IDS:
    f = D/f'{i}.json'
    if not f.exists(): time.sleep(1.5); f.write_bytes(urllib.request.urlopen(f'https://lab.ndl.go.jp/dl/api/book/fulltext-json/{i}', timeout=90).read())
    j = json.loads(f.read_text(encoding='utf-8')); L = j.get('list', j) if isinstance(j, dict) else j
    if i == IDS[0]: print(type(j), list(j)[:8] if isinstance(j, dict) else '', list(L[0]) if L else '')
    P = sorted(((p['page'], re.sub(r'\s', '', p.get('contents') or '')) for p in L)); n = 0; date = ''
    for pg, t in P:
        last = -300
        for x in re.finditer(SKY, t):
            a, b = max(0, x.start()-90), x.end()+90; w = t[a:b]
            if x.start()-last < 120: continue
            near = re.search(TIME, t[max(0, x.start()-70):x.end()+70]); d = re.findall(DATE, t[max(0, x.start()-500):x.start()])
            if near or d: last = x.start(); n += 1; out.append(dict(id=f'D{len(out)+1:05}', pid=i, page=pg, kind='時刻' if near else '日付', date_before=d[-1] if d else '', text=t[max(0, x.start()-260):x.end()+160], hit=x[0]))
    print(i, M[i]['title'][:22], M[i]['publishyear'], '字数', sum(len(t) for _, t in P), '候補', n, flush=True)
(R/'data/ndl_raw.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(out), collections.Counter(x['kind'] for x in out))
import random; random.seed(1)
for x in random.sample(out, min(14, len(out))): print(x['id'], M[x['pid']]['title'][:12], x['page'], x['kind'], x['date_before'], '|', x['text'][150:360])
