"""判定にかける候補を作る。P=時刻つき / Q=日の長短・白夜 / N=北の作品で冬や雪と空の明暗（時刻なし可）"""
import gzip, json, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
J = lambda n: json.loads((R/f'data/{n}.json').read_text(encoding='utf-8'))
NOISE = re.compile('夕陽新聞|日出雄|日出夫|明日の出|今日の出|毎日の出|昨日の出|日の出新聞|日入り|一縷の曙光|曙光を認|途方に暮|途方にくれ|思案に暮|涙に暮|東雲師|日暮里|世の中が明るく|[顔気心]{1}[がもは]?明るくな')
LABEL = {'夕方', '夕刻', '未明', '晩方', '明け方', '明方', '暁方', '暮方', '暮れ方', '夜明', '夕暮', '日暮'}
RANGE = {'sunset': (14, 24), 'dusk': (14, 24), 'dawn': (0, 11), 'sunrise': (0, 11)}
def ok(h):
    if h['edo'] or NOISE.search(h['quote']) or h['gap'] > 50 or h['kind'] == 'star': return False
    if h['kind'] == 'lamp' and h['gap'] > 25: return False
    if h['kind'] == 'dark' and h['gap'] > 35: return False
    hr = h['min12']/60; c = {hr, hr+12 if hr < 12 else hr}
    if re.match('午前|朝|今朝|明|暁|夜明', h['ampm']): c = {hr}
    if re.match('午後|午后|夕|晩', h['ampm']): c = {hr+12 if hr < 12 else hr}
    if h['kind'] in RANGE and not any(RANGE[h['kind']][0] <= x <= RANGE[h['kind']][1] for x in c): return False
    if h['word'] in LABEL and h['gap'] > 12: return False
    return True
# 新旧の版違いをまとめる：ひらがなだけの並びで比べ、新字新仮名を優先
def dedupe(X):
    X = sorted(X, key=lambda h: h['kana'] != '新字新仮名'); seen = set(); out = []
    for h in X:
        k = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(str.maketrans('ゐゑを', 'いえお')).replace('ひ', 'い').replace('っ', 'つ').replace('ゃ', 'や').replace('ゅ', 'ゆ').replace('ょ', 'よ')[20:45])
        if k in seen: continue
        seen.add(k); out.append(h)
    return sorted(out, key=lambda h: h['id'])
P = dedupe([h for h in J('wide_A') if ok(h)]); Q = dedupe(J('wide_B'))
src = (R/'scripts/extract2.py').read_text(encoding='utf-8'); ns = {'re': re}
exec(re.search(r"^NORTH = .*$", src, re.M).group(), ns); NORTH = ns['NORTH']
SKY = re.compile('[日陽](?:が|は|も|の)(?:[ぁ-ん]{0,6})?(?:沈|落ち|暮れ)|日没|入日|落日|夕日|夕陽|黄昏|たそがれ|夕闇|夕暗|薄暮|夕暮|日暮|夜明|夜が明け|日の出|朝日|真暗|真っ暗|まっ暗|薄暗|暗くな|日脚|西日')
WIN = re.compile('冬|雪|吹雪|凍|氷|寒|師走|一月|二月|十一月|十二月|[三四五六]時')
N = []
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']; t = d['text']
    if re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']): continue
    n = len(NORTH.findall(t))
    if n < 4 or n/len(t) < 1/4000: continue
    s = [x.strip() for x in re.split('(?<=[。\n])', t) if x.strip()]; last = -9
    for i, x in enumerate(s):
        if i-last < 3 or len(x) > 300 or not SKY.search(x): continue
        w = ''.join(s[max(0, i-1):i+2])
        if not WIN.search(w) or NOISE.search(x): continue
        last = i
        N.append(dict(id=f'N{len(N)+1:05}', title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'], first=m.get('初出') or '', north=n, word=SKY.search(x).group(), quote=w[:400], before=''.join(s[max(0, i-5):max(0, i-1)])[-200:], after=''.join(s[i+2:i+4])[:120]))
N = dedupe(N)
for n, X in (('pool_P', P), ('pool_Q', Q), ('pool_N', N)):
    (R/f'data/{n}.json').write_text(json.dumps(X, ensure_ascii=False, indent=0), encoding='utf-8')
    print(n, len(X), '場面', len({h['card'] for h in X}), '作品', len({h['author'] for h in X}), '作家', sum(len(h['quote'])+len(h['before']) for h in X), '字')
print(collections.Counter((h['author'], h['title']) for h in N).most_common(25))
old = {h['id']: h for h in J('selected')}; ptxt = [re.sub(r'\s', '', h['quote']) for h in P]
miss = [h for h in old.values() if not any(re.sub(r'\s', '', h['quote'])[30:60] in p for p in ptxt)]
print('1回目の112場面のうちPに無いもの', len(miss)); [print('  ', h['id'], h['author'], h['title'][:10], h['quote'][:90]) for h in miss[:30]]
