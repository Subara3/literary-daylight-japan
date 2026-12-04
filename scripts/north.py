"""北海道・樺太・千島が舞台らしい作品を選び、空・明暗・日の長短の箇所を時刻や季節の条件なしで全部出す"""
import gzip, json, re, pathlib, collections, sys
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/extract2.py').read_text(encoding='utf-8'); ns = {'re': re}
exec(re.search(r"^NORTH = .*$", src, re.M).group(), ns)
NORTH = re.compile(ns['NORTH'].pattern.replace('|日高', '').replace('|北見', '').replace('|千歳', '')+'|余市|定山渓|手稲|真駒内|月寒|砂川|岩見沢|名寄|富良野|美瑛|襟裳|浦河|苫前|寿都|江差|松前|洞爺|支笏|阿寒|摩周|屈斜路|知床|羅臼|野付|大雪山|羊蹄|蝦夷富士|アイヌ|豊原|大泊|真岡|敷香|幌筵|占守|樽前|有珠|昭和新山|忍路|銭函|張碓|江別|当別|美唄|歌志内|幾春別|十勝岳|層雲峡|ノサップ|宗谷')
SKY = re.compile('[日陽](?:が|は|も|の)(?:[ぁ-ん]{0,7})?(?:沈|落ち(?![着つ])|暮れ|昇|のぼ|傾|短|長|永|出[るた])|日没|日の入|入日|落日|落陽|夕日|夕陽|夕焼|夕映|朝焼|黄昏|たそがれ|夕闇|夕暗|夕方|夕暮|薄暮|暮色|日暮|夜明|夜[がは](?:[ぁ-ん]{0,5})?明け|明け方|暁|曙|黎明|日の出|朝日|朝陽|真暗|真っ暗|まっ暗|まつ暗|薄暗|うす暗|暗くな|暗い(?:うち|内|のに)|明るくな|まだ明る|もう明る|日脚|日足|西日|西陽|薄明|白夜|短夜|とっぷり|とつぷり|東の空|西の空|暮れ(?:か|て|る|た)')
NOISE = re.compile('明日の出|日出雄|途方に暮|途方にくれ|思案に暮|涙に暮')
hit, W = [], []
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']; t = d['text']
    if re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']): continue
    f = NORTH.findall(t); n = len(f)
    if n < 3 or n/len(t) < 1/2500: continue
    s = [x.strip() for x in re.split('(?<=[。\n])', t) if x.strip()]; k0 = len(hit); last = -9
    for i, x in enumerate(s):
        if i-last < 2 or not SKY.search(x) or NOISE.search(x) or len(x) > 500: continue
        last = i
        hit.append(dict(id=f'H{len(hit)+1:05}', title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'], first=m.get('初出') or '', north=n, word=SKY.search(x).group(), quote=''.join(s[max(0, i-1):i+2])[:420], before=''.join(s[max(0, i-5):max(0, i-1)])[-200:], after=''))
    if len(hit) > k0: W.append((len(hit)-k0, m['姓']+m['名'], m['作品名'], len(t), n, collections.Counter(f).most_common(2), m['文字遣い種別']))
(R/'data/north_raw.json').write_text(json.dumps(hit, ensure_ascii=False, indent=0), encoding='utf-8')
print(len(W), '作品', len(hit), '箇所', sum(len(h['quote']) for h in hit), '字')
for w in sorted(W, key=lambda w: -w[0])[:130]: print(w[0], w[1], w[2][:16], w[3], [f'{a}{b}' for a, b in w[5]], w[6][:4])
