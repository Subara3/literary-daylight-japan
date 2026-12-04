"""手元の整形済みデータ（2023-07-24まで）より後に青空文庫で公開された作品を足す→data/raw/aozora_new.jsonl.gz
作品一覧（list_person_all_extended_utf8.zip、data/raw/aozora_new/list/ に置く）から、手元になく、作品の著作権フラグが「なし」で、
本文が www.aozora.gr.jp にあるものを選び、zip を1.5秒おきに取る（data/raw/aozora_new/zip/）。ルビと注記を落として、同じ形（text と meta）にする
  python -I -X utf8 scripts/aozora_new.py fetch   取る
  python -I -X utf8 scripts/aozora_new.py build   まとめる"""
import sys, zipfile, csv, io, gzip, json, re, time, pathlib, urllib.request, collections
R = pathlib.Path(__file__).resolve().parent.parent; N = R/'data/raw/aozora_new'
z = zipfile.ZipFile(N/'list/list_person_all_extended_utf8.zip'); rows = list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding='utf-8-sig')))
have = set()
for l in gzip.open(R/'data/raw/aozora.jsonl.gz', 'rt', encoding='utf-8'):
    i = l.find('"図書カードURL"'); have.add(l[i:i+90].split('"')[3])
by = collections.defaultdict(list)
for r in rows:
    if r['図書カードURL'] not in have and r['作品著作権フラグ'] == 'なし' and r['テキストファイルURL'].startswith('https://www.aozora.gr.jp/cards/') and r['テキストファイルURL'].endswith('.zip'): by[r['図書カードURL']].append(r)
W = {}
for c, rs in by.items():
    a = [r for r in rs if r['役割フラグ'] == '著者'] or rs
    W[c] = dict(a[0], 翻訳者=[r['姓']+r['名'] for r in rs if r['役割フラグ'] == '翻訳者'])
name = lambda c: W[c]['テキストファイルURL'].rsplit('/', 1)[1]
if sys.argv[1] == 'fetch':
    bad = 0
    for i, c in enumerate(sorted(W)):
        f = N/'zip'/name(c)
        if f.exists(): continue
        time.sleep(1.5)
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(W[c]['テキストファイルURL'], headers={'User-Agent': 'literary-daylight-dataset/0.1 (research script)'}), timeout=60).read()); bad = 0
        except Exception as e:
            print('失敗', c, e, flush=True); bad += 1
            if bad == 3: print('続けて失敗したので止める'); break
        if i % 50 == 0: print(i, len(W), flush=True)
    print('作品', len(W), '取れた', sum((N/'zip'/name(c)).exists() for c in W))
def clean(t):
    t = t.replace('\r\n', '\n'); L = t.split('\n'); k = [i for i, x in enumerate(L) if re.fullmatch('-{20,}', x.strip())]
    if len(k) >= 2 and k[1] < 60: L = L[k[1]+1:]
    else: L = L[next((i for i, x in enumerate(L) if not x.strip()), 0):]
    e = next((i for i, x in enumerate(L) if re.match('底本[：:]', x)), len(L)); t = '\n'.join(L[:e])
    t = re.sub('《[^》\n]*》', '', t); t = re.sub('［＃[^］\n]*］', '', t); t = t.replace('｜', '')
    return re.sub('\n{3,}', '\n\n', t).strip()
if sys.argv[1] == 'build':
    n = 0; C = collections.Counter()
    with gzip.open(R/'data/raw/aozora_new.jsonl.gz', 'wt', encoding='utf-8') as o:
        for c in sorted(W):
            f = N/'zip'/name(c)
            if not f.exists(): C['zipなし'] += 1; continue
            try:
                zz = zipfile.ZipFile(f); m = [x for x in zz.namelist() if x.lower().endswith('.txt')]; t = clean(zz.read(m[0]).decode('cp932', 'replace'))
            except Exception as e: C['読めない'] += 1; print(c, e); continue
            if len(t) < 200: C['短い'] += 1; continue
            meta = {k: v for k, v in W[c].items()}; o.write(json.dumps(dict(text=t, meta=meta), ensure_ascii=False)+'\n'); n += 1; C[meta['公開日'][:4]] += 1; C['字'] += len(t)
    print('作品', n, dict(C))
