"""これまでの抽出語に無かった空の言葉で拾い直す→data/more3_raw.json
強い語（曙・未明・残照・日脚・暮れ残る…）は more2.py と同じ4つの組（D1・D2・F・S）と翻訳T、
弱い語（灯がつく・星が出る・夜になる…）は時刻が近いとき（D1・F・T）だけ"""
import gzip, json, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/extract2.py').read_text(encoding='utf-8'); ns = {'re': re}
for n in ('D', 'HOUR', 'AP', 'H2', 'X', 'MI'):
    m = re.search(rf"^{n} = .*$", src, re.M)
    if m: exec(m.group(), ns)
i = src.index("T = re.compile("); exec(src[i:src.index('KIND = {')], ns); T = ns['T']
s2 = (R/'scripts/more2.py').read_text(encoding='utf-8')
for n in ('SKY', 'K', 'HEAD', 'SEA'): exec(re.search(rf"^{n} = .*$", s2, re.M).group(), ns)
OLD, HEAD, SEA = ns['SKY'], ns['HEAD'], ns['SEA']
STRONG = re.compile('(?<![一-龥])曙(?=の|が|は|に|を|、|。|と)|あけぼの|未明|払暁|拂曉|東雲|しののめ|朝まだき|朝ぼらけ|有明(?=の空|方|の頃)|薄明|うす明|薄あかり|薄ら明|ほの明|ほのぼのと(?:明|白|夜)|残照|殘照|夕明[りか]|夕あかり|夕空|茜|あかね[色雲]|一番星|宵の明星|明けの明星|'
    '暮れ(?:なず|なづ|泥|残|殘|のこ|そめ|初め|果て|はて|きっ|切っ|きつ|切つ|落ち|ゆ[くき]|行[くき]|近|方|がた|ぎわ|際|早|やす|易|かね|ぬ(?:うち|内|中|間))|暮方|晩方|[日陽][がはも]?(?:[ぁ-ん]{0,4})昏れ|夕昏|薄闇|うす闇|夕まぐれ|[灯火燈]ともし|[灯火燈]点し|'
    '日脚|日足|[日陽](?:が|は|も)(?:[^。、「」]{0,6})(?:高[いくか]|上[っつりる]|あが[っつりる]|廻[っつりる]|かげ[っつり]|翳[っつり]|西に|山の端|のこ[っつり]|残[っつり])|日輪|'
    '(?:まだ|もう|未だ)(?:お)?[日陽][がのは]|[日陽]の(?:ある|高い|暮れぬ|暮れない|あた[るっ]|当[るっ])(?:うち|内|中|間)|明るい(?:うち|内)|暗い(?:うち|内)|[灯燈火]のつく頃|明け(?:はなれ|放れ|離れ|そめ|初め|かか|かゝ|きら|切ら|やら)|(?:白々|しらじら|しらしら)と?(?:[^。、「」]{0,4})(?:明|あけ|夜)|夜の?明けぬ|引明け|ひきあけ|かわたれ|かはたれ|逢魔|雀色|入相|太陽[がはも](?:[^。、「」]{0,6})(?:出|上|あが|のぞ|顔|かくれ|隠れ|消え|見えな)')
WEAK = re.compile('(?:電[燈灯]|ランプ|洋燈|瓦斯[燈灯]?|ガス[燈灯]?|街[燈灯]|[燈灯]火?|あかり|明り)(?:が|を|も)(?:[ぁ-ん]{0,4})(?:つ[いくけ]|点[いくけじっ]|とも[っつしすり]|灯[りっ]|入[っつる])|点[燈灯]|'
    '星[がも](?:[^。、「」]{0,5})(?:出|光|輝|またた|瞬|消え|見え)|日盛り|日ざかり|すっかり夜|闇にな[っつ]|とっぷり|とつぷり|日ざし|日差し|陽ざし|陽差し|[日陽](?:が|は|も)(?:[^。、「」]{0,5})(?:射[しす]|さし[てこ]|あた[っつり]|当[っつり]|照[っつり])|お日[様さ]ま|お天道|月[がは](?:[^。、「」]{0,5})(?:出|昇|のぼ|上[っつ])')
seen = collections.defaultdict(list)
for h in json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')).values(): seen[h['card']].append(re.sub(r'\s', '', h['quote']))
out, C, W = [], collections.Counter(), collections.defaultdict(set)
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']; t = d['text']; c = m['図書カードURL']
    tr = bool(re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']))
    H = [x.start() for x in HEAD.finditer(t)]; diary = len(H) >= 1; last = -999; j = 0
    M = sorted([(x.start(), x.group(), 1) for x in STRONG.finditer(t)]+[(x.start(), x.group(), 0) for x in WEAK.finditer(t)])
    for p, word, strong in M:
        if p-last < 80: continue
        a, b = max(0, p-150), min(len(t), p+150); w = t[a:b]
        near = min([max(0, y.start()-(p-a), (p-a)-y.end()) for y in T.finditer(w)] or [999])
        while j+1 < len(H) and H[j+1] <= p: j += 1
        dated = diary and H[j] <= p and p-H[j] < 3000
        if strong: k = 'D1' if dated and near < 150 else 'D2' if dated else 'F' if near <= 130 else 'S' if SEA.search(t[max(0, p-110):p+110]) else None
        else: k = 'D1' if dated and near <= 90 else 'F' if near <= 90 else None
        if tr: k = 'T' if near <= (120 if strong else 80) else None
        if not k: continue
        z = re.sub(r'\s', '', t[max(0, p-12):p+12])
        if any(z in q for q in seen[c]): last = p; continue
        if re.search('[子丑寅卯辰巳午未申酉戌亥]の?刻|銭形|捕物|[五六七八九四]つ(?:半|過|前|の鐘)', m['作品名']+w): continue
        if word in ('有明', '曙', '茜', '日足', '入相') and re.search('有明[海湾町屋楼]|有明の[月海]|曙[町楼覧新]|茜[さ屋]|日足らず|入相の鐘', t[p-2:p+6]): continue
        last = p; C[k] += 1; C[k+('強' if strong else '弱')] += 1; W[k].add(c)
        out.append(dict(kind=k, strong=strong, title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=c, kana=m['文字遣い種別'], first=m.get('初出') or '', head=t[H[j]:H[j]+28].replace('\n', ' ').strip() if dated else '', word=word, near=near, pos=p, quote=w, wide=t[max(0, p-420):p]+'【'+t[p:p+len(word)]+'】'+t[p+len(word):p+400]))
(R/'data/more3_raw.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print(len(out), sorted(C.items()), {k: len(v) for k, v in W.items()})
print(collections.Counter(re.sub('[ぁ-ん]{3,}', '', h['word'])[:4] for h in out).most_common(60))
import random; random.seed(2)
for k in ('D1', 'D2', 'F', 'S', 'T'):
    print('==', k)
    for h in random.sample([h for h in out if h['kind'] == k], 8): print(h['author'], h['title'][:10], '['+h['head'][:14]+']', h['word'], '|', h['quote'][95:215].replace('\n', '／'))
