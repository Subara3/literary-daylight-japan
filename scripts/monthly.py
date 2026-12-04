"""月に1回、青空文庫に新しく公開された作品から候補を拾う（.github/workflows/monthly.yml が動かす）
1. 青空文庫の作品一覧を取り、data/aozora_seen.txt にない作品IDを新しい作品とする
2. 著作権フラグが「なし」で、本文が www.aozora.gr.jp にあるものを1.5秒おきに取る
3. pickup.py の拾い方で候補を出し、あれば monthly_issue.md に書く（ワークフローがIssueにする）
4. data/aozora_seen.txt を更新する（取れなかった作品は次の回に回す）
候補を場面として採るかどうかは、人が data/JUDGE.md の決まりで読んで決める"""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
sys.path[:] = [x for x in sys.path if pathlib.Path(x or '.').resolve() != R/'scripts']  # scripts/select.py が標準の select と同じ名前なので、検索先から外す
import os, zipfile, csv, io, re, time, urllib.request, collections, datetime, importlib.util
_s = importlib.util.spec_from_file_location('pickup', R/'scripts/pickup.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); clean, pick = _m.clean, _m.pick
UA = {'User-Agent': 'literary-daylight-dataset/0.1 (research script)'}; LIMIT = 400
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read(40_000_000)
S = R/'data/aozora_seen.txt'; seen = set(S.read_text(encoding='utf-8').split())
z = zipfile.ZipFile(io.BytesIO(get('https://www.aozora.gr.jp/index_pages/list_person_all_extended_utf8.zip')))
rows = list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding='utf-8-sig')))
by = collections.defaultdict(list)
for r in rows:
    if r['作品ID'] not in seen: by[r['作品ID']].append(r)
ok = lambda r: r['作品著作権フラグ'] == 'なし' and r['テキストファイルURL'].startswith('https://www.aozora.gr.jp/cards/') and r['テキストファイルURL'].endswith('.zip')
todo = sorted(k for k, rs in by.items() if ok(rs[0]))[:LIMIT]; later = set(sorted(k for k, rs in by.items() if ok(rs[0]))[LIMIT:])
X, works, fail = [], 0, set()
for k in todo:
    rs = by[k]; m = dict(([r for r in rs if r['役割フラグ'] == '著者'] or rs)[0], 翻訳者=[r['姓']+r['名'] for r in rs if r['役割フラグ'] == '翻訳者'])
    time.sleep(1.5)
    try:
        zz = zipfile.ZipFile(io.BytesIO(get(m['テキストファイルURL']))); t = clean(zz.read([x for x in zz.namelist() if x.lower().endswith('.txt')][0]).decode('cp932', 'replace'))
    except Exception as e: print('取れない', k, e); fail.add(k); continue
    works += 1; X += list(pick(t, m))
fold = str.maketrans('ゐゑをひふへほっゃゅょ', 'いえおいうえおつやゆよ'); sig, C = set(), []
for h in sorted(X, key=lambda h: h['kana'] != '新字新仮名'):
    v = (h['author'], re.sub('[^ぁ-ん]', '', h['quote']).translate(fold)[30:52])
    if v not in sig: sig.add(v); C.append(h)
C.sort(key=lambda h: (h['kind'] == 'T', h['author'], h['title'], h['pos']))
ym = datetime.date.today().strftime('%Y年%m月'); print('新しい作品ID', len(by), '読んだ作品', works, '候補', len(C), '取れない', len(fail), '次回へ', len(later))
if C:
    KIND = dict(D1='日記・時刻あり', D2='日記', F='時刻が近い', S='季節の語が近い', T='翻訳', B='日の長短')
    L = [f'青空文庫に新しく公開された作品のうち、著作権の切れている{works}作品を読み、候補が{len(C)}件ありました。', '', '場面として採るかどうかは `data/JUDGE.md` の決まりで読んで決めます。【　】は拾った言葉、「／」は改行です。', '']; n = 0
    for h in C:
        b = [f"### {h['author']}『{(h['title']+' '+h['sub']).strip()[:60]}』", f"{KIND[h['kind']]}　[図書カード]({h['card']})"+(f"　初出：{re.sub('<[^>]*>', ' ', h['first'])[:60]}" if h['first'] else '')+(f"　見出し：{h['head']}" if h['head'] else ''), '', '> '+h['wide'].replace('\n', '／').replace('@', '＠').replace('<', '＜'), '']
        if sum(map(len, L))+sum(map(len, b)) > 58000: L.append(f'ほかに{len(C)-n}件あります（`python scripts/monthly.py` を手元で動かすと全部出ます）。'); break
        L += b; n += 1
    (R/'monthly_issue.md').write_text('\n'.join(L), encoding='utf-8')
    if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8').write(f'issue=1\ntitle={ym} 青空文庫の新しい作品の候補 {len(C)}件\n')
if '--dry' not in sys.argv: S.write_text('\n'.join(sorted((seen | {r['作品ID'] for r in rows}) - fail - later))+'\n', encoding='utf-8')
