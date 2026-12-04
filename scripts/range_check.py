"""日付まで決まる場面で、空の言葉ごとに太陽の高さを並べ、半分で幅を決めて残り半分で確かめる。作家ごとに半分へ分ける"""
import json, pathlib, collections, zlib, statistics as st
R = pathlib.Path(__file__).resolve().parent.parent
S = [r for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if 'alt' in r and not r.get('weak')]
G = collections.defaultdict(list)
for r in S: G[r['sky']].append(r)
tot = [0, 0]
for k, v in sorted(G.items(), key=lambda x: -st.median([r['alt'] for r in x[1]])):
    a = [r['alt'] for r in v if zlib.crc32(r['author'].encode()) % 2 == 0]; b = [r['alt'] for r in v if zlib.crc32(r['author'].encode()) % 2]
    print(k, len(v), '中央', st.median([r['alt'] for r in v]), sorted(r['alt'] for r in v))
    if len(a) >= 4 and b:
        h = sum(min(a) <= x <= max(a) for x in b); tot[0] += h; tot[1] += len(b); print('   半分の幅', min(a), max(a), 'n', len(a), '残り半分で収まる', h, '/', len(b))
print('計', tot, '場面', len(S), '作家', len({r['author'] for r in S}), '百合子', sum(r['author'] == '宮本百合子' for r in S))
