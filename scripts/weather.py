"""年月日と日本の場所がそろう場面に、その日の気象台の観測（降水量・気温・雪）を付ける→data/weather.json
気象庁「過去の気象データ検索」の日ごとの値を、3秒おきに取る（取ったページは data/raw/jma/ に残し、取り直さない）
  python -I -X utf8 scripts/weather.py stations   気象台の一覧（data/jma_stations.json）
  python -I -X utf8 scripts/weather.py            観測を付ける
出典：気象庁ホームページ（https://www.data.jma.go.jp/stats/etrn/index.php）を加工して作成"""
import sys, json, re, html, math, time, pathlib, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; J = R/'data/raw/jma'; J.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'literary-daylight-dataset/0.1 (research script)'}; B = 'https://www.data.jma.go.jp/stats/etrn/'
def get(name, url):
    f = J/name
    if not f.exists(): time.sleep(3); f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    return f.read_text(encoding='utf-8', errors='replace')
if sys.argv[1:] == ['stations']:
    P = sorted(set(re.findall(r'prec_no=(\d+)', get('prec00.html', B+'select/prefecture00.php')))); S = {}
    for p in P:
        for a in re.findall(r"viewPoint\('s',([^)]*)\)", get(f'prec{p}.html', B+f'select/prefecture.php?prec_no={p}')):
            v = re.findall(r"'([^']*)'", a)
            S[v[0]] = dict(block=v[0], prec=p, name=v[1], lat=round(int(v[3])+float(v[4])/60, 4), lon=round(int(v[5])+float(v[6])/60, 4), height=float(v[7] or 0), end=None if v[14] == '9999' else int(v[14]))
    (R/'data/jma_stations.json').write_text(json.dumps(sorted(S.values(), key=lambda s: s['block']), ensure_ascii=False, indent=1), encoding='utf-8'); print('県', len(P), '気象台', len(S)); sys.exit()
ST = json.loads((R/'data/jma_stations.json').read_text(encoding='utf-8'))
km = lambda a, o, s: 111.2*math.hypot(a-s['lat'], (o-s['lon'])*math.cos(math.radians(a)))
def month(s, y, m):
    t = get(f"d_{s['block']}_{y}_{m:02}.html", B+f"view/daily_s1.php?prec_no={s['prec']}&block_no={s['block']}&year={y}&month={m}&day=&view="); tb = re.search(r'<table id=.tablefix1.*?</table>', t, re.S); o = {}
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', tb.group() if tb else '', re.S):
        c = [html.unescape(re.sub('<[^>]+>', '', x)).strip() for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S)]
        if len(c) == 21 and c[0].isdigit(): o[int(c[0])] = c
    return o
num = lambda x: (lambda m: float(m.group()) if m else None)(re.match(r'-?\d+(?:\.\d+)?', x or ''))
S = json.loads((R/'data/result.json').read_text(encoding='utf-8')); W = {}; n = 0
for r in S:
    g = r['geo']; d = r.get('date_fixed') or r.get('date') or ''; m = re.fullmatch(r'(?:(\d{4})-)?(\d\d)-(\d\d)', d)
    if not g or not m or g['zone'] not in ('Asia/Tokyo', 'LMT') or not (24 < g['lat'] < 46 and 122 < g['lon'] < 146.5): continue
    y = int(m[1] or r.get('year_inferred') or 0); mo, dd = int(m[2]), int(m[3])
    if y < 1872 or r.get('lunar_date'): continue
    n += 1
    for s in sorted(ST, key=lambda s: km(g['lat'], g['lon'], s))[:3]:
        k = km(g['lat'], g['lon'], s)
        if k > 60 or (s['end'] and s['end'] < y): continue
        c = month(s, y, mo).get(dd)
        if not c or not (c[3] or c[6] or c[7]): continue   # 降水量も気温もない日は次の気象台へ
        p = c[3]; W[r['id']] = dict(station=s['name'], block=s['block'], km=round(k), precip=None if p in ('', '///', '×', '#') else 0.0 if p == '--' else num(p), precip_raw=p, tavg=num(c[6]), tmax=num(c[7]), tmin=num(c[8]), snowfall=num(c[17]), snowdepth=num(c[18]),
                            url=B+f"view/daily_s1.php?prec_no={s['prec']}&block_no={s['block']}&year={y}&month={mo}&day=&view=")
        break
(R/'data/weather.json').write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding='utf-8'); print('対象', n, '観測あり', len(W))
