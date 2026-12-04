"""地図の陸地の形を作る→site/map.json
もとは Natural Earth（パブリックドメイン）を TopoJSON にした world-atlas の land-110m.json と land-50m.json。
data/raw/map/ に置いてから実行する。
  w: 世界（110m）、j: 日本とその周り（50m を枠で切ったもの）。どちらも [経度, 緯度, 経度, 緯度, …] の輪の並び
"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent

def rings(path):
    t = json.loads((R/'data/raw/map'/path).read_text(encoding='utf-8')); (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']; arcs = []
    for a in t['arcs']:
        x = y = 0; pts = []
        for dx, dy in a: x += dx; y += dy; pts.append((x*sx+tx, y*sy+ty))
        arcs.append(pts)
    out = []
    for g in t['objects']['land']['geometries']:
        for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
            for ring in poly:
                pts = []
                for i in ring:
                    a = arcs[i] if i >= 0 else arcs[~i][::-1]; pts += a[1:] if pts else a
                out.append(pts)
    return out

def clip(pts, x0, x1, y0, y1):
    # 四角で切る（Sutherland–Hodgman）
    for inside, cut in ((lambda p: p[0] >= x0, lambda p, q: (x0, p[1]+(q[1]-p[1])*(x0-p[0])/(q[0]-p[0]))), (lambda p: p[0] <= x1, lambda p, q: (x1, p[1]+(q[1]-p[1])*(x1-p[0])/(q[0]-p[0]))),
                        (lambda p: p[1] >= y0, lambda p, q: (p[0]+(q[0]-p[0])*(y0-p[1])/(q[1]-p[1]), y0)), (lambda p: p[1] <= y1, lambda p, q: (p[0]+(q[0]-p[0])*(y1-p[1])/(q[1]-p[1]), y1))):
        if not pts: break
        o = []
        for i, q in enumerate(pts):
            p = pts[i-1]
            if inside(q):
                if not inside(p): o.append(cut(p, q))
                o.append(q)
            elif inside(p): o.append(cut(p, q))
        pts = o
    return pts

def flat(pts, nd):
    o = []
    for x, y in pts:
        x, y = round(x, nd), round(y, nd)
        if o[-2:] != [x, y]: o += [x, y]
    return o

def unwrap(pts):
    # 経度180度をまたぐ輪は、つながるように経度をずらし、360度ずらした写しも足す
    o = [pts[0]]
    for x, y in pts[1:]:
        px = o[-1][0]
        while x-px > 180: x -= 360
        while x-px < -180: x += 360
        o.append((x, y))
    xs = [x for x, _ in o]
    if max(xs) <= 180 and min(xs) >= -180: return [o]
    return [o, [(x+(360 if min(xs) < -180 else -360), y) for x, y in o]]

W = [flat(q, 1) for p in rings('land-110m.json') for q in unwrap(p)]
J = [flat(c, 2) for c in (clip(p, 114, 162, 18, 60) for p in rings('land-50m.json')) if len(c) >= 3]
W, J = [r for r in W if len(r) >= 8], [r for r in J if len(r) >= 8]
(R/'site/map.json').write_text(json.dumps(dict(w=W, j=J), separators=(',', ':')), encoding='utf-8')
print('世界', len(W), sum(map(len, W))//2, '日本とその周り', len(J), sum(map(len, J))//2, (R/'site/map.json').stat().st_size)
