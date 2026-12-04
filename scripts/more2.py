"""まだ読んでいない場面を、(D)日付見出しのある作品 (F)時刻と空が離れている (S)月か季節と空 に分けて拾う→data/more_raw.json。more2.py は条件をさらに広げたもの→data/more2_raw.json"""
import gzip, json, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/extract2.py').read_text(encoding='utf-8'); ns = {'re': re}
for n in ('D', 'HOUR', 'AP', 'H2', 'X', 'MI'):
    m = re.search(rf"^{n} = .*$", src, re.M)
    if m: exec(m.group(), ns)
i = src.index("T = re.compile("); exec(src[i:src.index('KIND = {')], ns); T = ns['T']
SKY = re.compile('日の出|日の入|日の出|日没|[日陽](?:が|は|も)(?:[^。、]{0,6})(?:暮れ|くれ|沈|落ち|昇|のぼ|登|傾|出[たるて]|短|みじか|長く|永く|入[るっつ])|夕[日陽]|西日|朝日|旭日|落日|入日|斜陽|夕[焼燒]|朝[焼燒]|夕映|黄昏|たそがれ|薄暮|暮色|夕闇|宵闇|薄暗|うす暗|うすぐら|[真眞][っつッツ]?暗|まっくら|まつくら|夜[がはも](?:明|あけ|白)|夜明|夜あけ|明け方|あけがた|暁|曉|黎明|白み|白む|しらみ|明るくな|あかるくな|明るい(?:うち|のに)|まだ明る|まだ暗|もう暗|暗くな|くらくな|日暮|日ぐれ|ひぐれ|暮れかか|暮れかゝ|暮れ(?:て|た|る)')
K = '[一二三四五六七八九十〇0-9０-９]'
HEAD = re.compile(rf'(?m)^[　 ○◯◎]*(?:(?:明治|大正|昭和)?{K}+年)?[　 ]*(?:{K}{{1,3}}月[　 ]*{K}{{1,3}}日|{K}{{1,3}}日)(?=[　 \n（(、。，,]|$)')
SEA = re.compile(rf'(?<!年){K}{{1,3}}月(?:の|[上中下]旬|に|末|初|半|も)|真冬|眞冬|真夏|眞夏|冬至|夏至|彼岸|初冬|晩秋|初秋|早春|晩春|初夏|大晦日|元日|元旦|(?:春|夏|秋|冬)の(?:日|夕|朝|暮|夜)|日が(?:短|長)|日の(?:短|長)')
seen = collections.defaultdict(list)
for h in json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')).values(): seen[h['card']].append(re.sub(r'\s', '', h['quote']))
out, C, W, dia = [], collections.Counter(), collections.defaultdict(set), collections.Counter()
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']; t = d['text']; c = m['図書カードURL']
    tr = bool(re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']))  # 翻訳は時刻が近いものだけ T として別に拾う
    H = [x.start() for x in HEAD.finditer(t)]; diary = len(H) >= 1; last = -999; j = 0
    if diary: dia[m['姓']+m['名']] += 1
    for x in SKY.finditer(t):
        p = x.start()
        if p-last < 60: continue
        a, b = max(0, p-150), min(len(t), p+150); w = t[a:b]
        near = min([max(0, y.start()-(p-a), (p-a)-y.end()) for y in T.finditer(w)] or [999])
        while j+1 < len(H) and H[j+1] <= p: j += 1
        dated = diary and H[j] <= p and p-H[j] < 3000
        k = 'D1' if dated and near < 150 else 'D2' if dated else 'F' if near <= 130 else 'S' if SEA.search(t[max(0, p-110):p+110]) else None
        if tr: k = 'T' if near <= 120 else None
        if not k: continue
        z = re.sub(r'\s', '', t[max(0, p-12):p+12])
        if any(z in q for q in seen[c]): last = p; continue
        if x.group().startswith('朝日') and re.match('朝日(?![がはのにをも])|朝日の(?![光影輝さ出])', t[p:p+4]): continue
        if re.search('[子丑寅卯辰巳午未申酉戌亥]の?刻|銭形|捕物|[五六七八九四]つ(?:半|過|前|の鐘)', m['作品名']+w): continue
        last = p; C[k] += 1; W[k].add(c)
        out.append(dict(kind=k, title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=c, kana=m['文字遣い種別'], first=m.get('初出') or '', head=t[H[j]:H[j]+28].replace('\n', ' ').strip() if dated else '', word=x.group(), near=near, pos=p, quote=w))
(R/'data/more2_raw.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print(C, {k: len(v) for k, v in W.items()}); print('日付見出しのある作品', sum(dia.values()), dia.most_common(30))
for k in ('D1', 'D2'): print(k, collections.Counter(h['author'] for h in out if h['kind'] == k).most_common(20))
import random; random.seed(1)
for k in C:
    print('==', k)
    for h in random.sample([h for h in out if h['kind'] == k], 10): print(h['author'], h['title'][:10], '['+h['head'][:16]+']', h['quote'][85:215].replace('\n', '／'))
