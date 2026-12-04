"""青空文庫から「時刻」と「空の明暗」が近くにある場面を候補として拾う"""
import gzip, json, re, sys, collections, pathlib
sys.stdout.reconfigure(encoding='utf-8')
R = pathlib.Path(__file__).resolve().parent.parent
K = '[一二三四五六七八九十0-9０-９]'
T = re.compile('(?<!'+K+')(?:十[一二]|[二三四五六七八九十]|1[0-2]|[2-9]|１[０-２]|[２-９])時(?!間|代|期|々|雨|限|世|節)')
S = re.compile('[日陽](?:が|は|も|の)?(?:とっぷり)?(?:暮れ|沈|落ち|没)|日没|日の入|入日|夕日|夕陽|日の出(?!新聞|町|座)|[日陽]が(?:昇|のぼ|出[たるて])|夜[がは](?:すっかり)?明け|薄暗く|うす暗く|暗くな[っつりる]|暮れかか|暮れかけ|明るくな[っつりる]|夕闇|黄昏|東が白|白み')
HK = re.compile('北海道|札幌|小樽|函館|旭川|釧路|根室|網走|室蘭|石狩|十勝|狩太|倶知安|岩内|稚内|樺太|帯広|留萌|千歳|苫小牧')
seen = set(); H = []; hk_works = []
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']
    if re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']): continue  # 海外の著者（翻訳）を外す
    hk = len(HK.findall(d['text']))
    s = [x.strip() for x in re.split('(?<=[。\n])', d['text']) if x.strip()]
    last = -9
    for i, x in enumerate(s):
        if i-last < 3 or not T.search(x): continue
        w = ''.join(s[max(0, i-1):i+2])
        if len(w) >= 400 or not S.search(w): continue
        k = re.sub('[^一-龥]', '', w)[:25]
        if k in seen: continue
        seen.add(k); last = i
        H.append(dict(id=len(H)+1, title=m['作品名'], author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'],
                      first=m.get('初出') or '', hk=hk, quote=w, before=''.join(s[max(0, i-5):max(0, i-1)])[-300:], after=''.join(s[i+2:i+5])[:200]))
(R/'data/candidates.json').write_text(json.dumps(H, ensure_ascii=False, indent=1), encoding='utf-8')
print('候補', len(H), '作品', len({h['card'] for h in H}), '作家', len({h['author'] for h in H}))
for h in H:
    if h['hk'] >= 3: print('★', h['id'], h['author'], h['title'], 'hk', h['hk'], '|', h['quote'][:230])
