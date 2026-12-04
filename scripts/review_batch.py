"""採った場面の前後を広く読み直すための束を作る→data/review/in_N.txt
場所か日付が欠けている場面、根拠が「明記」でない場面が対象。前800字・後250字と、さらに前にある日付・年・月の手がかりを付ける"""
import gzip, json, pathlib, re, collections
R = pathlib.Path(__file__).resolve().parent.parent; O = R/'data/review'; O.mkdir(exist_ok=True)
S = [r for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if r['id'][0] != 'D']
full = lambda r: bool(re.search(r'\d\d-\d\d$', r.get('date_fixed') or r.get('date') or ''))
def need(r):
    if not r.get('geo'): return True
    if r['type'] not in ('clock', 'bound'): return False
    return not full(r) or r.get('place_basis') != '明記' or r.get('date_basis') != '明記'
X = [r for r in S if need(r)]; cards = collections.defaultdict(list)
for r in X: cards[r['card']].append(r)
K = '[一二三四五六七八九十〇0-9０-９]'
HEAD = re.compile(rf'(?m)^[　 ○◯◎]*(?:(?:明治|大正|昭和)?{K}+年)?[　 ]*(?:{K}{{1,3}}月[　 ]*{K}{{1,3}}日|{K}{{1,3}}日)(?=[　 \n（(、。，,]|$)')
YEAR = re.compile(rf'(?:明治|大正|昭和|安政|文久|慶応|天保|元禄|享保|寛政|文化|文政|嘉永)(?:元|{K}{{1,3}})年|一[七八九]{K}{{2}}年|1[789]\d\d年')
MON = re.compile(rf'(?<!{K}){K}{{1,3}}月(?:{K}{{1,3}}日|[上中下]旬|の(?:末|初|半|中))?|正月|師走|大晦日|元旦|彼岸|冬至|夏至|梅雨|立春|立秋|初[春夏秋冬]|晩[春夏秋冬]|真[夏冬]')
snip = lambda t, m: t[max(0, m.start()-18):m.end()+18].replace('\n', '／')
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    m = re.search(r'"図書カードURL": ?"([^"]+)"', l)
    if not m or m.group(1) not in cards: continue
    t = json.loads(l)['text']; idx = [i for i, c in enumerate(t) if not c.isspace()]
    for r in cards[m.group(1)]:
        q = re.sub(r'\s', '', r['quote']); a0 = idx[r['pos']]; b0 = idx[min(len(idx)-1, r['pos']+len(q)-1)]+1
        a = max(0, a0-800); far = t[max(0, a-8000):a]; H = []
        hs = list(HEAD.finditer(t[:a0]))
        if hs: H.append(f"直前の日付見出し（{a0-hs[-1].start()}字前）「{t[hs[-1].start():hs[-1].start()+24].strip()}」".replace('\n', '／'))
        ys = list(YEAR.finditer(far))[-1:]; ms = list(MON.finditer(far))[-2:]
        H += [f"年（{a0-(max(0, a-8000)+y.start())}字前）「{snip(far, y)}」" for y in ys]+[f"月・季節（{a0-(max(0, a-8000)+y.start())}字前）「{snip(far, y)}」" for y in ms]
        if a > 300: H.append('作品の書き出し「'+t[:110].replace('\n', '／')+'」')
        r['_ctx'] = (t[a:a0]+'【'+t[a0:b0]+'】'+t[b0:b0+250]).replace('\n', '／').replace('\r', ''); r['_hint'] = ' ｜ '.join(H)
X = [r for r in X if '_ctx' in r]; X.sort(key=lambda r: (r['author'], r['title'], r['pos']))
cur = lambda r: json.dumps({k: r.get(k) for k in ('type', 'time', 'fuzz', 'sky', 'place', 'place_basis', 'date', 'date_fixed', 'date_basis', 'season', 'weather', 'note')}, ensure_ascii=False)
n = 8; B = [X[len(X)*i//n:len(X)*(i+1)//n] for i in range(n)]
for i, b in enumerate(B, 1):
    blk = lambda r: '## '+r['id']+' '+r['author']+'『'+(r['title']+' '+r['sub']).strip()[:60]+'』初出:'+r['first'][:40]+'\n'+'今の値: '+cur(r)+'\n'+'手がかり: '+r['_hint']+'\n'+'本文: '+r['_ctx']+'\n'+'\n'
    (O/f'in_{i}.txt').write_text(''.join(blk(r) for r in b), encoding='utf-8')
    print(i, len(b), '件', b[0]['author'], '〜', b[-1]['author'], len((O/f'in_{i}.txt').read_text(encoding='utf-8')), '字')
print('対象', len(X), collections.Counter((r['type'], bool(r.get('geo')), full(r)) for r in X))
