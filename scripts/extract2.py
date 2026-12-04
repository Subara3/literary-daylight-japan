"""広い網。A=時刻と空の言葉が近い場面 / B=時刻なしで日の長短・白夜・冬の暗さを語る場面
空の言葉は種類(kind)に分け、時刻は分に直す。機械の点数(score)で並べ、判定は別工程"""
import gzip, json, re, collections, pathlib, unicodedata
R = pathlib.Path(__file__).resolve().parent.parent
D = '[一二三四五六七八九十〇廿0-9０-９]'
HOUR = '(?:十[一二]|[一二三四五六七八九十]|1[0-2]|[1-9]|１[０-２]|[１-９])'
AP = '午前|午后|午後|朝の?|今朝の?|夕方の?|夕の?|夜の?|晩の?|明方の?|明け方の?|暁の?|夜明けの?'
H2 = '(?:十[一二]|[二三四五六七八九十]|1[0-2]|[2-9]|１[０-２]|[２-９])'
X = '(?:間|代|期|々|雨|限|世|節|的|候|艱|流)'
MI = '(?:半|[一二三四五六七八九十0-9０-９]{1,4}分)'
# 「一時」は「いっとき」が混ざるので、午前・午後か、半・分・頃・過ぎ・前が付くときだけ
T = re.compile('(?P<ap>'+AP+')?(?<!'+D+')(?P<h>'+H2+')時(?!'+X+')(?P<m>'+MI+')?'
               '|(?P<ap2>'+AP+')(?P<h2>[一1１])時(?!'+X+')(?P<m2>'+MI+')?'
               '|(?<!'+D+')(?P<h3>[一1１])時(?=半|頃|ごろ|過|すぎ|前|[一二三四五六七八九十]{1,3}分)(?P<m3>'+MI+')?')
KIND = {
 'sunset': '[日陽](?:が|は|も|の)?(?:[ぁ-ん]{0,6})?(?:沈[みむんま]|落ち(?![着つ])|没[しす]|入[りる](?=頃|時|方))|日没|日の入り|入日|落日|落陽|夕日|夕陽|入り日|斜陽',
 'sunrise': '日の出(?!新聞|町|座|丸|楼|屋|号)|[日陽](?:が|は)(?:[ぁ-ん]{0,4})?(?:昇[りるっ]|のぼ[りるっ])|朝日が|朝陽が|旭日|日出(?!男|夫|子|国|づ)',
 'dusk': '[日陽](?:が|は|も|の)?(?:[ぁ-んッー]{0,7})?暮れ|日暮|黄昏|たそがれ|薄暮|暮色|夕闇|夕やみ|夕暗|宵闇|夕方|夕刻|晩方|暮方|暮れ方|暮れかか|暮れかけ|昏れ|灯ともし頃|火ともし頃|夕まぐれ|夕ぐれ|夕暮|夕焼|夕映',
 'dawn': '夜[がはもの](?:[ぁ-ん]{0,6})?明け|夜明|東[がのは]?(?:の?空[がは]?)?(?:[ぁ-ん]{0,5})?白[みむんく]|しののめ|東雲|黎明|払暁|暁(?=の|が|け|方)|曙|明け方|明方|暁方|未明|朝まだき|白々と|朝焼',
 'dark': '(?:真暗|真っ暗|まっ暗|まつ暗|真つ暗|薄暗|うす暗|小暗|ほの暗)|暗くな|暗い(?=のに|内|うち)|闇になっ|とっぷり',
 'light': '(?:まだ|もう|未だ)(?:[ぁ-ん]{0,4})?明る[いくか]|明るくな|明るい(?=うち|内|のに)|薄明|うす明|ほの明',
 'lamp': '(?:電[燈灯]|ランプ|洋燈|瓦斯|ガス燈|街[燈灯]|[燈灯火](?:り|火|影)?)(?:が|を|も)(?:[ぁ-ん]{0,4})?(?:つ[いくけ]|点[いくけじっ]|とも|灯[りっ])',
 'star': '(?:星|宵の明星)(?:が|も)(?:[ぁ-ん]{0,5})?(?:出|光|輝|またた|瞬)',
 'angle': '日(?:脚|足|ざし|差し)|西日|[日陽](?:が|は|も)(?:[ぁ-ん]{0,5})?(?:傾[いきく]|高[いくか])',
}
K = {k: re.compile(v) for k, v in KIND.items()}
B = re.compile('日[がのは](?:[ぁ-ん]{0,4})?短[いかくう]|日[がのは](?:[ぁ-ん]{0,4})?(?:長|永)[いかくう]|短日|日短|日永|短夜|白夜|夜の?長い|日が詰ま|日がつま|日がのび|日が延び|昼が(?:短|長)|極夜|暮れ(?:る|るの)[がはも](?:早|はや)|早く暮れ|夜明けが(?:遅|おそ|早|はや)')
NORTH = re.compile('北海道|札幌|小樽|函館|旭川|釧路|根室|網走|室蘭|石狩|十勝|狩太|倶知安|岩内|稚内|樺太|帯広|留萌|千歳|苫小牧|蝦夷|北見|天塩|日高|胆振|後志|渡島|厚岸|夕張|空知|オホーツク|カムサツカ|カムチャ|択捉|国後|千島')
NEG = re.compile('映画|舞台|電球|ランプが|蝋燭が|場内|トンネル')
SEA = re.compile('正月|元旦|一月|二月|三月|四月|五月|六月|七月|八月|九月|十月|十一月|十二月|師走|春|夏|秋|冬|彼岸|冬至|夏至|梅雨|節分|盆|桜|紅葉|雪|蝉|氷')
EDO = re.compile('[一二三四五六七八九][つツ]半?[（(]|[子丑寅卯辰巳午未申酉戌亥](?:の)?刻')
Z = {c: i for i, c in enumerate('〇一二三四五六七八九')}
def num(s):
    s = unicodedata.normalize('NFKC', s or '')
    if s.isdigit(): return int(s)
    if '十' in s:
        a, b = s.split('十', 1); return (Z.get(a, 1) if a else 1)*10+(Z.get(b, 0) if b else 0)
    return int(''.join(str(Z.get(c, 0)) for c in s) or 0)
def tmin(m):
    g = m.groupdict(); h = num(g['h'] or g['h2'] or g['h3']); x = g['m'] or g['m2'] or g['m3'] or ''
    return h*60+(30 if x == '半' else num(x[:-1]) if x else 0), (g['ap'] or g['ap2'] or '')
C = collections.Counter(); A_, B_ = [], []; seenA, seenB = set(), set()
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']
    if re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']): continue
    txt = d['text']; north = len(NORTH.findall(txt))
    s = [x.strip() for x in re.split('(?<=[。\n])', txt) if x.strip()]
    base = dict(title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'], ndc=m.get('分類番号') or '', first=m.get('初出') or '', north=north)
    used = -9
    for i, x in enumerate(s):
        ctx = lambda a, b: ''.join(s[max(0, a):max(0, b)])
        if '時' in x: C['1 時を含む文'] += 1; C['2 時刻の形'] += bool(T.search(x)); C['2b 直前採用で飛ばした'] += i-used < 2
        if i-used >= 2 and '時' in x:
            w = ctx(i-3, i+4); off = len(ctx(i-3, i))
            lo = max(0, off-250); w = w[lo:off+len(x)+250]; off -= lo; best = None
            if len(x) < 600:
                for t in T.finditer(x):
                    for k, p in K.items():
                        for q in p.finditer(w):
                            a, b = t.start()+off, t.end()+off
                            g = max(0, max(a, q.start())-min(b, q.end()))
                            same = off <= q.start() < off+len(x)
                            sc = (40 if same else 10)-min(g, 200)/4+(8 if k in ('sunset', 'sunrise', 'dusk', 'dawn') else 0)
                            if best is None or sc > best[0]: best = (sc, t, k, q.group(), g)
                C['3 近くに空の言葉'] += bool(best)
                if best and best[4] <= 200:
                    C['4 200字以内'] += 1
                    key = re.sub('[^一-龥ぁ-んァ-ヶ]', '', w)[:60]
                    if key not in seenA:
                        seenA.add(key); used = i; mm, ap = tmin(best[1])
                        sc = best[0]+(10 if SEA.search(w) else 0)-(15 if NEG.search(w) else 0)
                        A_.append(dict(base, id=f'A{len(A_)+1:05}', time=best[1].group(), min12=mm, ampm=ap, kind=best[2], word=best[3], gap=best[4], score=round(sc, 1), edo=bool(EDO.search(w)), quote=w, before=ctx(i-8, i-3)[-200:], after=ctx(i+4, i+6)[:120]))
        ctx2 = lambda a, b: ''.join(s[max(0, a):max(0, b)])
        if B.search(x) and len(x) < 400:
            key = re.sub('[^一-龥ぁ-んァ-ヶ]', '', ctx2(i-1, i+2))[:60]
            if key not in seenB:
                seenB.add(key); B_.append(dict(base, id=f'B{len(B_)+1:05}', word=B.search(x).group(), quote=x, before=ctx(i-2, i)[-200:], after=ctx(i+1, i+3)[:150]))
for n, X in (('wide_A', A_), ('wide_B', B_)):
    (R/f'data/{n}.json').write_text(json.dumps(X, ensure_ascii=False, indent=0), encoding='utf-8')
    print(n, len(X), '場面', len({h['card'] for h in X}), '作品', len({h['author'] for h in X}), '作家', '北(3語以上)', sum(h['north'] >= 3 for h in X))
print(dict(C))
c = collections.Counter(h['kind'] for h in A_); print(c)
for lo in (45, 40, 35, 30, 20, 0): print('score>=', lo, sum(h['score'] >= lo for h in A_))
import random; random.seed(3)
for lo, hi in ((45, 99), (35, 45), (20, 35)):
    P = [h for h in A_ if lo <= h['score'] < hi]; print('==', lo, hi, len(P))
    for h in random.sample(P, min(18, len(P))):
        j = h['quote'].find(h['time']); print(h['id'], h['author'], h['title'][:10], h['time'], h['kind'], '|', h['quote'][max(0, j-45):j+60])
