"""場面ごとに太陽の高さ、または当てはまる日付の幅を計算して data/result.json に書く"""
import sys, json, re, math, datetime as D, pathlib, collections
from zoneinfo import ZoneInfo
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from places import find
R = pathlib.Path(__file__).resolve().parent.parent
# 空の言葉→太陽中心の高さの幅（度）。区切りは薄明の定義に合わせ、境目の前後に2度（時刻にして10分ほど）の余裕を足した
#   -0.833 日の出・日の入り（太陽の上のふちが地平線、大気差こみ）／-6 市民薄明／-12 航海薄明／-18 天文薄明
DEF = dict(sunrise=(-.833, -.833), sunset=(-.833, -.833), sun_low=(-.833, 15), sun_up=(-.833, 90), dawn_begin=(-18, -6), getting_light=(-12, 0), light=(-6, 90), getting_dark=(-12, 6), dusk=(-12, 0), dark=(-90, -6))
ALT = {k: (max(-90, round(a-2, 1)), min(90, round(b+2, 1))) for k, (a, b) in DEF.items()}
# 本文に無い年を、担当の読みや初出から補ったもの。dateには混ぜず year_inferred に出す
YEAR = {'A02801': (1929, '翌日に時計を戻す記述'), 'A03164': (1912, '滞在年'), 'A01045': (1949, '名人戦の対局'), 'A01048': (1948, '後楽園の対局か興行。担当の推定'), 'A01846': (1956, '初出が1957年で、場面は十二月'), 'N00097': (1956, '初出が1957年で、場面は十二月')}
HIGH = {'A00737': 3776}  # 見晴らしのよい高い場所（m）。地平線の下がりを足す
def alt(y, m, d, minute, lat, lon, off):
    ut = minute/60-off; n = D.date(y, m, d).timetuple().tm_yday; g = 2*math.pi/365*(n-1+(ut-12)/24)
    eq = 229.18*(7.5e-5+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    dc = .006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    ha = math.radians((ut*60+eq+4*lon)/4-180); L = math.radians(lat)
    return math.degrees(math.asin(math.sin(L)*math.sin(dc)+math.cos(L)*math.cos(dc)*math.cos(ha)))
FZ = {'ちょうど': (5, 5), '頃': (20, 20), '過ぎ': (0, 30), '前': (30, 0), '以降': (0, 90), '以前': (90, 0)}
NOYEAR = False
def off(zone, y, m, d, lon=None):
    if zone == 'LMT' or (zone == 'Asia/Tokyo' and y < 1888 and lon is not None): return lon/15  # 標準時の前は地方平均時
    if NOYEAR: m, d = 1, 15  # 年がわからない場面は夏時間を入れない（仮の年の夏時間に引きずられないように、1月の値を使う）
    return ZoneInfo(zone).utcoffset(D.datetime(y, m, d, 12)).total_seconds()/3600
def fits(r, p, y, m, d):
    h, mi = map(int, r['time'].split(':')); t = h*60+mi; a, b = FZ.get(r['fuzz'], (15, 15)); lo, hi = ALT[r['sky']]; dip = .0321*math.sqrt(r.get('height', 0)); lo -= dip if lo > -90 else 0
    A = [alt(y, m, d, t+x, p['lat'], p['lon'], off(p['zone'], y, m, d, p['lon'])) for x in range(-a, b+1, 5)]
    return min(A) <= hi and max(A) >= lo, round(alt(y, m, d, t, p['lat'], p['lon'], off(p['zone'], y, m, d, p['lon'])), 1)
S = json.loads((R/'data/scenes.json').read_text(encoding='utf-8')); C = collections.Counter(); miss = collections.Counter()
for r in [r for r in S if r['time2']]: S.append(dict(r, id=r['id']+'-2', type='clock', time2=None, **{'fuzz': None, **r['time2']}))
for r in S:
    p = find(r['place']); r['geo'] = p
    ky = re.match(r'(\d{4})-', r['date_fixed'] or '')
    if p and not p['zone'] and ky and int(ky[1]) < 1888: p = dict(p, zone='LMT'); r['geo'] = p  # 標準時のない時代は、どこでも地方平均時
    if r['id'] in YEAR: r['year_inferred'], r['year_why'] = YEAR[r['id']]
    NOYEAR = not (re.match(r'\d{4}', r['date_fixed'] or r['date'] or '') or r.get('year_inferred'))
    r['height'] = HIGH.get(r['id'], 0)
    if r['place'] and not p: miss[r['place']] += 1
    # 日付と場所があれば、その日の日の出・日の入り（太陽の上のふち、平地）を添える。年がなければ1930年で計算（夏時間は入れない）
    k = re.fullmatch(r'(?:(\d{4})-)?(\d\d)-(\d\d)', r['date_fixed'] or r['date'] or '')
    if k and p and p['zone']:
        y = int(k[1] or r.get('year_inferred') or 1930); z = off(p['zone'], y, int(k[2]), int(k[3]), p['lon']); A = [alt(y, int(k[2]), int(k[3]), x, p['lat'], p['lon'], z) > -.833 for x in range(1440)]
        hm = lambda x: None if x is None else f'{x//60:02}:{x%60:02}'
        r['calc_rise'] = hm(next((x for x in range(1, 1440) if A[x] and not A[x-1]), None)); r['calc_set'] = hm(next((x for x in range(1, 1440) if A[x-1] and not A[x]), None)); r['calc_year_given'] = bool(k[1] or r.get('year_inferred'))
        C['日の出入りの時刻を添えた'] += 1
    # 月だけわかる場面には、その月の日の出・日の入りの幅（1日・11日・21日・末日の最小と最大）を添える
    k = re.fullmatch(r'(?:(\d{4})-)?(\d\d)', r['date_fixed'] or r['date'] or '')
    if k and p and p['zone'] and r['type'] != 'clock':
        y = int(k[1] or r.get('year_inferred') or 1930); q = []
        for dd in (1, 11, 21, (D.date(y+int(k[2])//12, int(k[2])%12+1, 1)-D.timedelta(1)).day):
            z = off(p['zone'], y, int(k[2]), dd, p['lon']); A = [alt(y, int(k[2]), dd, x, p['lat'], p['lon'], z) > -.833 for x in range(1440)]
            q.append((next((x for x in range(1, 1440) if A[x] and not A[x-1]), None), next((x for x in range(1, 1440) if A[x-1] and not A[x]), None)))
        if all(None not in x for x in q):
            hm = lambda x: f'{x//60:02}:{x%60:02}'; r['month_rise'] = [hm(min(x[0] for x in q)), hm(max(x[0] for x in q))]; r['month_set'] = [hm(min(x[1] for x in q)), hm(max(x[1] for x in q))]; C['月の日の出入りの幅を添えた'] += 1
    # winter は担当の印（日の短さを含む）。冬とわかるものだけ winter に残し、ほかは short_day に移す
    if r['winter']:
        mm = re.search(r'(?:^|-)(\d\d)(?:-\d\d)?$', r['date_fixed'] or r['date'] or ''); r['short_day'] = True
        r['winter'] = (mm[1] in ('12', '01', '02')) if mm else bool(re.search('冬|雪|十二月|一月|二月|師走|クリスマス|大晦日|元日', (r['season'] or '')+r['quote'])) and not re.search('十一月|初冬', r['season'] or '')
    if r['type'] != 'clock' or not r['time'] or not r['sky']: continue
    if not p: r['verdict'] = '場所なし'; C[r['verdict']] += 1; continue
    if not p['zone']: r['verdict'] = '標準時不明'; C[r['verdict']] += 1; continue
    m = re.fullmatch(r'(?:(\d{4})-)?(\d\d)-(\d\d)', r['date_fixed'] or r['date'] or ''); mo = re.fullmatch(r'(?:(\d{4})-)?(\d\d)', r['date_fixed'] or r['date'] or '')
    if m:
        y = int(m[1] or r.get('year_inferred') or 1930);  ok, a = fits(r, p, y, int(m[2]), int(m[3]))
        r['alt'] = a; r['verdict'] = '日付あり・合う' if ok else '日付あり・合わない'
    elif mo:
        y = int(mo[1] or r.get('year_inferred') or 1930); x = D.date(y, int(mo[2]), 1); n = 0; k = 0
        while x.month == int(mo[2]): k += 1; n += fits(r, p, y, x.month, x.day)[0]; x += D.timedelta(1)
        r['month_fit'] = [n, k]; r['verdict'] = '月のみ・合う日がある' if n else '月のみ・合わない'
    else:
        Y = r.get('year_inferred') or 1930; days = [D.date(Y, 1, 1)+D.timedelta(i) for i in range(365)]; f = [fits(r, p, x.year, x.month, x.day)[0] for x in days]; n = sum(f)
        r['fit_days'] = n; sp = []
        for i, x in enumerate(days):
            if f[i] and (i == 0 or not f[i-1]): s0 = x
            if f[i] and (i == 364 or not f[i+1]): sp.append([s0.strftime('%m-%d'), x.strftime('%m-%d')])
        r['fit'] = sp; r['verdict'] = '日付なし・該当なし' if n == 0 else '日付なし・絞れる' if n <= 240 else '日付なし・絞れない'
    C[r['verdict']] += 1
(R/'data/result.json').write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
n1 = sum(C[k] for k in ('日付あり・合う', '日付あり・合わない')); print(C, '日付あり', n1); print('座標なし', dict(miss))
for v in ('日付あり・合わない', '月のみ・合わない', '日付なし・該当なし'):
    print('==', v)
    for r in S:
        if r.get('verdict') == v: print(r['id'], r['author'], r['title'][:12], r['place'], r['date'], r['time'], r['fuzz'], r['sky'], r.get('alt'), '|', r['quote'][:70], '|', r['note'][:40])
