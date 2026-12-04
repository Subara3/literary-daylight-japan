"""時刻と空の言葉が60字以内にある候補だけを短く並べる（人が読む選別用）"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'scripts/extract.py').read_text(encoding='utf-8')
ns = {'re': __import__('re')}
for l in src.splitlines():
    if l.startswith(('K =', 'T =', 'S =')): exec(l, ns)
out = []
for h in json.loads((R/'data/candidates.json').read_text(encoding='utf-8')):
    q = h['quote']; best = None
    for t in ns['T'].finditer(q):
        for s in ns['S'].finditer(q):
            g = max(t.start(), s.start())-min(t.end(), s.end())
            if best is None or g < best[0]: best = (g, min(t.start(), s.start()), max(t.end(), s.end()))
    if best and best[0] <= 60:
        out.append(f"{h['id']} {h['author']}『{h['title'][:12]}』{q[max(0,best[1]-28):best[2]+22]}")
(R/'data/shortlist.txt').write_text('\n'.join(out), encoding='utf-8')
print(len(out), sum(map(len, out)))
