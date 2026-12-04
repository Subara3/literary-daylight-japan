"""旧字・異表記で落ちていた空の言葉だけを拾い直す（既存の候補にある箇所は除く）"""
import gzip, json, re, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/extract2.py').read_text(encoding='utf-8'); ns = {'re': re}
for n in ('D', 'HOUR', 'AP', 'H2', 'X', 'MI'): 
    m = re.search(rf"^{n} = .*$", src, re.M)
    if m: exec(m.group(), ns)
i = src.index("T = re.compile("); exec(src[i:src.index('KIND = {')], ns); T = ns['T']
ns2 = {'re': re}; exec(re.search(r"^SKY = .*$", (R/'scripts/north.py').read_text(encoding='utf-8'), re.M).group(), ns2); OLD = ns2['SKY']
exec(re.search(r"^NORTH = .*$", (R/'scripts/north.py').read_text(encoding='utf-8'), re.M).group().replace("ns['NORTH']", "N0"), {'re': re, 'N0': re.compile(re.search(r"^NORTH = re.compile\('(.*)'\)", src, re.M).group(1))}, ns3 := {}); NORTH = ns3['NORTH']
NEW = re.compile('眞[つっツッ]?暗|[真まマ][ッツつ]暗|真闇|眞闇|まっくら|まつくら|まっ?くらやみ|眞黒に暮|暮れ?(?:ん|なん)とす|暮[るれ](?:ゝ|々)|夜明[けが]?(?=前|頃|に)|曉|黎明|東天|曙光|夕燒|朝燒|夕映え|薄ら?明|ほの白|仄白|仄暗|ほのぐら|うすぐら|うすぐらく|くらくな|あかるくな|あかるい(?:うち|のに)|日がつま|日がみじか|日がなが|暮早|暮れ早|日ぐれ|日くれ|ひぐれ|ゆふぐれ|夕ぐれ|よあけ|夜あけ|日が(?:くれ|あが)|陽があが|お日(?:さま|様)が')
A = json.loads((R/'data/pool_all.json').read_text(encoding='utf-8')); have = {}
for h in [h for k, h in A.items() if k[0] != 'K']: have.setdefault(h['card'], []).append(re.sub(r'\s', '', h['quote']))
out = []
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); m = d['meta']; t = d['text']
    if re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']): continue
    n = len(NORTH.findall(t)); north = n >= 3 and n/len(t) >= 1/2500
    s = [x.strip() for x in re.split('(?<=[。\n])', t) if x.strip()]; last = -9
    for i, x in enumerate(s):
        if i-last < 2 or len(x) > 400: continue
        q = NEW.search(x)
        if not q: continue
        w = ''.join(s[max(0, i-1):i+2]); o = w.find(x)
        g = min([max(0, max(a.start(), o+q.start())-min(a.end(), o+q.end())) for a in T.finditer(w)] or [999])
        if not (g <= 35 or north): continue
        if any(re.sub(r'\s', '', x)[:40] in z for z in have.get(m['図書カードURL'], [])): continue
        last = i
        out.append(dict(id=f'K{len(out)+1:05}', title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'], first=m.get('初出') or '', north=n if north else 0, word=q.group(), gap=g, quote=w[max(0, o-120):o+len(x)+120], before='', after=''))
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); seen, X = set(), []
for h in sorted(out, key=lambda h: h['kana'] != '新字新仮名'):
    k = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[12:34])
    if k not in seen: seen.add(k); X.append(h)
X.sort(key=lambda h: (not h['north'], h['author'], h['title'], h['id']))
(R/'data/kyuji.json').write_text(json.dumps(X, ensure_ascii=False, indent=0), encoding='utf-8')
A = {k: h for k, h in A.items() if k[0] != 'K'} | {h['id']: h for h in X}; (R/'data/pool_all.json').write_text(json.dumps(A, ensure_ascii=False), encoding='utf-8')
print('拾い直し', len(out), '重複を除いて', len(X), '北', sum(h['north'] > 0 for h in X), '時刻つき', sum(h['gap'] <= 35 for h in X), '字', sum(len(h['quote']) for h in X))
for h in X:
    if '防雪林' in h['title']: print(h['id'], h['gap'], h['word'], h['quote'][:170])
