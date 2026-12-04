"""青空文庫のテキストから候補を拾う部品（new_works.py と monthly.py が使う）
空の言葉は more2.py と more3.py のものを全部使う。組は D1・D2・F・S・T（more3.py と同じ）と、B＝日の長短を語る文（extract2.py）"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; ns = {'re': re}
src = (R/'scripts/extract2.py').read_text(encoding='utf-8')
for n in ('D', 'HOUR', 'AP', 'H2', 'X', 'MI', 'B'):
    exec(re.search(rf"^{n} = .*$", src, re.M).group(), ns)
i = src.index("T = re.compile("); exec(src[i:src.index('KIND = {')], ns); T, BB = ns['T'], ns['B']
s2 = (R/'scripts/more2.py').read_text(encoding='utf-8')
for n in ('SKY', 'K', 'HEAD', 'SEA'): exec(re.search(rf"^{n} = .*$", s2, re.M).group(), ns)
s3 = (R/'scripts/more3.py').read_text(encoding='utf-8'); exec(s3[s3.index('STRONG = '):s3.index('seen = ')], ns)
OLD, HEAD, SEA, STRONG, WEAK = ns['SKY'], ns['HEAD'], ns['SEA'], ns['STRONG'], ns['WEAK']

def clean(t):
    """青空文庫のテキストファイルから、前書き・底本の記載・ルビ・注記を落とす"""
    t = t.replace('\r\n', '\n'); L = t.split('\n'); k = [i for i, x in enumerate(L) if re.fullmatch('-{20,}', x.strip())]
    if len(k) >= 2 and k[1] < 60: L = L[k[1]+1:]
    else: L = L[next((i for i, x in enumerate(L) if not x.strip()), 0):]
    e = next((i for i, x in enumerate(L) if re.match('底本[：:]', x)), len(L)); t = '\n'.join(L[:e])
    t = re.sub('《[^》\n]*》', '', t); t = re.sub('［＃[^］\n]*］', '', t); t = t.replace('｜', '')
    return re.sub('\n{3,}', '\n\n', t).strip()

def pick(t, m):
    """本文 t と作品の情報 m（作品一覧の1行。翻訳者は名前のリスト）から候補を返す"""
    tr = bool(m.get('翻訳者')) or bool(re.fullmatch('[ァ-ヶー・=＝ ]+', m['姓']))
    H = [x.start() for x in HEAD.finditer(t)]; diary = len(H) >= 1; last = -999; j = 0
    M = sorted([(x.start(), x.group(), 1) for x in OLD.finditer(t)]+[(x.start(), x.group(), 1) for x in STRONG.finditer(t)]+[(x.start(), x.group(), 2) for x in BB.finditer(t)]+[(x.start(), x.group(), 0) for x in WEAK.finditer(t)])
    for p, word, strong in M:
        if p-last < 80: continue
        a, b = max(0, p-150), min(len(t), p+150); w = t[a:b]
        near = min([max(0, y.start()-(p-a), (p-a)-y.end()) for y in T.finditer(w)] or [999])
        while j+1 < len(H) and H[j+1] <= p: j += 1
        dated = diary and H[j] <= p and p-H[j] < 3000
        if strong == 2: k = 'B'
        elif strong: k = 'D1' if dated and near < 150 else 'D2' if dated else 'F' if near <= 130 else 'S' if SEA.search(t[max(0, p-110):p+110]) else None
        else: k = 'D1' if dated and near <= 90 else 'F' if near <= 90 else None
        if tr and k != 'B': k = 'T' if near <= (120 if strong else 80) else None
        if not k: continue
        if word.startswith('朝日') and re.match('朝日(?![がはのにをも])|朝日の(?![光影輝さ出])', t[p:p+4]): continue
        if re.search('[子丑寅卯辰巳午未申酉戌亥]の?刻|銭形|捕物|[五六七八九四]つ(?:半|過|前|の鐘)', m['作品名']+w): continue
        if word in ('有明', '曙', '茜', '日足', '入相') and re.search('有明[海湾町屋楼]|有明の[月海]|曙[町楼覧新]|茜[さ屋]|日足らず|入相の鐘', t[p-2:p+6]): continue
        last = p
        yield dict(kind=k, title=m['作品名'], sub=m.get('副題') or '', author=m['姓']+m['名'], card=m['図書カードURL'], kana=m['文字遣い種別'], first=m.get('初出') or '', head=t[H[j]:H[j]+28].replace('\n', ' ').strip() if dated else '', word=word, near=near, pos=p, quote=w,
                   wide=t[max(0, p-300):p]+'【'+t[p:p+len(word)]+'】'+t[p+len(word):p+310], translator=m.get('翻訳者') or [])
