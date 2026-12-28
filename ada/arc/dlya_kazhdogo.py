# Язык «для каждого объекта: если …, то …, иначе …».
# 1) По учебным парам Ада смотрит, что случилось с КАЖДЫМ объектом: остался, исчез, перекрашен (в какой цвет),
#    перекрашен в цвет соседа, сдвинут, обведён, залит внутри.
# 2) Потом ищет правило-«если»: какой признак объекта (или пара признаков) однозначно говорит, что с ним делать.
# 3) Правило принимается, только если оно объясняет все объекты всех пар и все остальные клетки не изменились.
import itertools
import numpy as np
from arc import objects, bg_color

def neigh_colors(o, g, bg):
    H, W = g.shape; S = set(o['cells']); cs = []
    for (y, x) in o['cells']:
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            a, b = y+dy, x+dx
            if 0 <= a < H and 0 <= b < W and (a, b) not in S and g[a, b] != bg: cs.append(int(g[a, b]))
    return cs

def features(o, g, objs, bg):
    H, W = g.shape; ys = [c[0] for c in o['cells']]; xs = [c[1] for c in o['cells']]
    sizes = sorted(p['size'] for p in objs); cols = [int(g[c]) for c in o['cells']]; main = max(set(cols), key=cols.count)
    nb = neigh_colors(o, g, bg)
    shp = tuple(map(tuple, (o['sub'] != bg)))
    same_shape = sum(1 for p in objs if tuple(map(tuple, (p['sub'] != bg))) == shp)
    allcols = [max(set(int(g[c]) for c in p['cells']), key=[int(g[c]) for c in p['cells']].count) for p in objs]
    F = {
        'цвет': main, 'размер': o['size'], 'самый большой': o['size'] == sizes[-1], 'самый маленький': o['size'] == sizes[0],
        'касается края': min(ys) == 0 or min(xs) == 0 or max(ys) == H-1 or max(xs) == W-1,
        'касается другого': bool(nb), 'прямоугольник': o['size'] == o['sub'].size,
        'одна клетка': o['size'] == 1, 'форма уникальна': same_shape == 1, 'форма повторяется': same_shape > 1,
        'цвет уникален': allcols.count(main) == 1, 'высота': o['sub'].shape[0], 'ширина': o['sub'].shape[1],
        'симметричен': bool((o['sub'] == o['sub'][:, ::-1]).all()), 'есть дыра': bool((o['sub'] == bg).any()) and min(o['sub'].shape) >= 3,
        'выше середины': (min(ys)+max(ys))/2 < (H-1)/2, 'левее середины': (min(xs)+max(xs))/2 < (W-1)/2,
    }
    for c in range(10): F[f'касается цвета {c}'] = c in nb
    bbs = [(min(q[0] for q in p['cells']), min(q[1] for q in p['cells']), max(q[0] for q in p['cells']), max(q[1] for q in p['cells'])) for p in objs]
    me = (min(ys), min(xs), max(ys), max(xs))
    F['внутри другого'] = any(b[0] < me[0] and b[1] < me[1] and b[2] > me[2] and b[3] > me[3] for b in bbs)
    F['содержит другой'] = any(b[0] > me[0] and b[1] > me[1] and b[2] < me[2] and b[3] < me[3] for b in bbs)
    big = max(objs, key=lambda p: p['size']); bcl = [int(g[c]) for c in big['cells']]
    F['цвет как у самого большого'] = main == max(set(bcl), key=bcl.count) and big is not o
    F['чётный размер'] = o['size'] % 2 == 0
    F['одного цвета'] = o['colors'] == 1
    return F

def candidate_actions(o, g, b, bg):
    cols = sorted(set(int(v) for v in np.unique(b)) | {bg})
    A_ = [('оставить',), ('убрать',), ('в цвет соседа',), ('в цвет метки',), ('в цвет самого большого',),
          ('отразить', 'H'), ('отразить', 'V'), ('отразить', '180')]
    for d in ('вверх', 'вниз', 'влево', 'вправо'):
        A_ += [('сдвинуть до упора', d), ('луч', d), ('луч до препятствия', d)]
    A_ += [('луч', 'верт'), ('луч', 'гор'), ('луч', 'крест')]
    for c in cols:
        if c == bg: continue
        A_ += [('перекрасить', c), ('обвести', c), ('залить дыры', c), ('залить рамку', c)]
    return A_

def what_happened(o, g, b, bg):
    """Что стало с объектом: все действия, которые согласны с выходом в затронутых клетках."""
    L = []; om = np.zeros(g.shape, bool)
    for c in o['cells']: om[c] = True
    for act in candidate_actions(o, g, b, bg):
        r = g.copy()
        try:
            if not apply_action(act, o, g, r, bg): continue
        except Exception: continue
        m = (r != g) | om
        if act[0] != 'оставить' and not (r != g).any(): continue
        if (b[m] == r[m]).all(): L.append(act)
    return L

def apply_action(act, o, g, r, bg):
    if act[0] == 'оставить': return True
    if act[0] == 'убрать':
        for c in o['cells']: r[c] = bg
        return True
    if act[0] == 'перекрасить':
        for c in o['cells']: r[c] = act[1]
        return True
    if act[0] == 'обвести':
        H, W = g.shape; S = set(o['cells'])
        for (y, x) in o['cells']:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    a, b2 = y+dy, x+dx
                    if 0 <= a < H and 0 <= b2 < W and (a, b2) not in S and g[a, b2] == bg: r[a, b2] = act[1]
        return True
    if act[0] == 'залить дыры':
        ys = [c[0] for c in o['cells']]; xs = [c[1] for c in o['cells']]; y0, x0 = min(ys), min(xs)
        sub = (o['sub'] != bg); h, w = sub.shape; out = np.zeros_like(sub); st = []
        for y in range(h):
            for x in range(w):
                if (y in (0, h-1) or x in (0, w-1)) and not sub[y, x]: out[y, x] = True; st.append((y, x))
        while st:
            a, b2 = st.pop()
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                c2, d2 = a+dy, b2+dx
                if 0 <= c2 < h and 0 <= d2 < w and not sub[c2, d2] and not out[c2, d2]: out[c2, d2] = True; st.append((c2, d2))
        holes = ~sub & ~out
        if not holes.any(): return False
        for y, x in zip(*np.where(holes)):
            if g[y0+y, x0+x] == bg: r[y0+y, x0+x] = act[1]
        return True
    if act[0] == 'в цвет метки':
        objs = objects(g, bg, True); marks = [p for p in objs if p['size'] == 1 and p['cells'][0] not in set(o['cells'])]
        cs = set(int(g[p['cells'][0]]) for p in marks)
        if len(cs) != 1: return False
        c = cs.pop()
        for cc in o['cells']: r[cc] = c
        return True
    if act[0] == 'в цвет самого большого':
        objs = objects(g, bg, True); big = max(objs, key=lambda p: p['size'])
        if big['cells'] == o['cells']: return False
        cl = [int(g[c]) for c in big['cells']]; c = max(set(cl), key=cl.count)
        for cc in o['cells']: r[cc] = c
        return True
    if act[0] == 'залить рамку':
        ys = [c[0] for c in o['cells']]; xs = [c[1] for c in o['cells']]
        sub = r[min(ys):max(ys)+1, min(xs):max(xs)+1]; gs = g[min(ys):max(ys)+1, min(xs):max(xs)+1]
        sub[gs == bg] = act[1]; return True
    if act[0] == 'отразить':
        ys = [c[0] for c in o['cells']]; xs = [c[1] for c in o['cells']]; y0, x0 = min(ys), min(xs)
        S = o['sub']; T = S[:, ::-1] if act[1] == 'H' else S[::-1, :] if act[1] == 'V' else S[::-1, ::-1]
        for c in o['cells']: r[c] = bg
        for a in range(T.shape[0]):
            for b2 in range(T.shape[1]):
                if T[a, b2] != bg: r[y0+a, x0+b2] = T[a, b2]
        return True
    if act[0] == 'сдвинуть до упора':
        dy, dx = {'вверх': (-1, 0), 'вниз': (1, 0), 'влево': (0, -1), 'вправо': (0, 1)}[act[1]]
        H, W = g.shape; S = set(o['cells']); k = 0
        while all(0 <= y+(k+1)*dy < H and 0 <= x+(k+1)*dx < W and ((y+(k+1)*dy, x+(k+1)*dx) in S or g[y+(k+1)*dy, x+(k+1)*dx] == bg) for y, x in o['cells']): k += 1
        if k == 0: return False
        vals = {c: g[c] for c in o['cells']}
        for c in o['cells']: r[c] = bg
        for (y, x), v in vals.items(): r[y+k*dy, x+k*dx] = v
        return True
    if act[0] in ('луч', 'луч до препятствия'):
        dirs = {'вверх': [(-1, 0)], 'вниз': [(1, 0)], 'влево': [(0, -1)], 'вправо': [(0, 1)], 'верт': [(-1, 0), (1, 0)], 'гор': [(0, -1), (0, 1)], 'крест': [(-1, 0), (1, 0), (0, -1), (0, 1)]}[act[1]]
        H, W = g.shape; S = set(o['cells'])
        for (y, x) in o['cells']:
            for dy, dx in dirs:
                a, b2 = y+dy, x+dx
                while 0 <= a < H and 0 <= b2 < W and (a, b2) not in S:
                    if g[a, b2] != bg:
                        if act[0] == 'луч до препятствия': break
                    else: r[a, b2] = g[y, x]
                    a += dy; b2 += dx
        return True
    if act[0] == 'в цвет соседа':
        nb = neigh_colors(o, g, bg)
        if not nb: return False
        c = max(set(nb), key=nb.count)
        for cc in o['cells']: r[cc] = c
        return True
    return False

def learn(pairs, diag=True):
    rows = []  # (признаки, возможные действия)
    for g, b in pairs:
        if g.shape != b.shape: return None
        bg = bg_color(g); objs = objects(g, bg, diag)
        if not objs or len(objs) > 40: return None
        mask = np.zeros(g.shape, bool)
        for o in objs:
            for c in o['cells']: mask[c] = True
            acts = what_happened(o, g, b, bg)
            if not acts: return None
            rows.append((features(o, g, objs, bg), acts))
    if len(rows) < 2: return None
    names = sorted(rows[0][0], key=lambda k: (k in ('размер', 'высота', 'ширина', 'цвет'), k))
    def try_rule(keys):
        """для каждого значения признаков выбрать действие, общее для всех объектов с этим значением"""
        groups = {}
        for F, acts in rows:
            k = tuple(F[x] for x in keys); groups.setdefault(k, []).append(set(acts))
        R = {}
        for k, L in groups.items():
            common = set.intersection(*L)
            if not common: return None
            # предпочесть самое «простое» действие
            order = {'оставить': 0, 'в цвет соседа': 1, 'убрать': 2, 'перекрасить': 3, 'обвести': 4, 'залить дыры': 4}
            R[k] = min(common, key=lambda a: (order[a[0]], a))
        if len(R) > max(2, len(rows)//2): return None  # защита от подгонки: правило должно обобщать
        return R
    # одно действие для всех
    def full(rule):
        return all((lambda r: r is not None and np.array_equal(r, b))(run(rule, g)) for g, b in pairs)
    allc = set.intersection(*[set(a) for _, a in rows])
    if allc:
        for a in sorted(allc, key=lambda a: ({'оставить': 9}.get(a[0], 0), a)):
            if a[0] != 'оставить' and full(([], {(): a}, diag)): return ([], {(): a}, diag)
    for k in (1, 2):
        for keys in itertools.combinations(names, k):
            R = try_rule(keys)
            if R and len(set(R.values())) > 1 and full((list(keys), R, diag)): return (list(keys), R, diag)
    return None

def describe(rule):
    keys, R, _ = rule
    def da(a): return a[0] + (f' в {a[1]}' if len(a) > 1 else '')
    if not keys: return f'для каждого объекта: {da(R[()])}'
    parts = [f'если {", ".join(f"{k}={v}" for k, v in zip(keys, kv))} — {da(a)}' for kv, a in list(R.items())[:4]]
    return 'для каждого объекта: ' + '; '.join(parts)

def run(rule, g):
    keys, R, diag = rule; bg = bg_color(g); objs = objects(g, bg, diag); r = g.copy()
    for o in objs:
        F = features(o, g, objs, bg); k = tuple(F[x] for x in keys)
        if k not in R: return None
        if not apply_action(R[k], o, g, r, bg): return None
    return r

def hyp_foreach(pairs):
    out = []
    for diag in (True, False):
        try: rule = learn(pairs, diag)
        except Exception: rule = None
        if rule: out.append((describe(rule), (lambda rule: lambda g: run(rule, g))(rule)))
    return out
