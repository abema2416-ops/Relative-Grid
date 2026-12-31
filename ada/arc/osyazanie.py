# Осязание и воображение Ады.
# Трогать: каждый предмет ощупывается со всех сторон (края, соседи, расстояния, дырки, симметрия).
# Представлять: с предметом в уме проделываются действия; воображаемое сравнивается с ответом примера.
# Понимать: дерево «на ощупь такой → делай так», одно для всех предметов всех примеров.
import time
import numpy as np
import uroki, zrenie

D4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]; DN = ['вверх', 'вниз', 'влево', 'вправо']
D8 = D4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]; DN8 = DN + ['вверх-влево', 'вверх-вправо', 'вниз-влево', 'вниз-вправо']

class Thing:
    def __init__(s, g, cells):
        s.cells = cells; s.set = set(cells); ys, xs = zip(*cells)
        s.y0, s.y1, s.x0, s.x1 = min(ys), max(ys), min(xs), max(xs); s.h, s.w = s.y1-s.y0+1, s.x1-s.x0+1; s.n = len(cells)
        s.pic = np.zeros((s.h, s.w), np.int16)
        for a, b in cells: s.pic[a-s.y0, b-s.x0] = g[a, b]
        v, k = np.unique(s.pic[s.pic != 0], return_counts=True); s.col = int(v[k.argmax()]); s.rare = int(v[k.argmin()]); s.nc = len(v)
        s.shape = (s.pic != 0).tobytes() + bytes(s.pic.shape)

class Scene:
    """Стол с предметами: кого касается рука с каждой стороны и как далеко сосед."""
    def __init__(s, g, how):
        s.g = g; s.H, s.W = g.shape; s.things = [Thing(g, p) for p in uroki.comps(g, 0, *how)]
        s.own = np.full(g.shape, -1, int)
        for i, t in enumerate(s.things):
            for c in t.cells: s.own[c] = i
        s.free = [[s.reach(i, t, d) for d in D8] for i, t in enumerate(s.things)]
        s.touch = [s.around(i, t) for i, t in enumerate(s.things)]
        s.dist = np.array([[s.gap(a, b) for b in s.things] for a in s.things]) if s.things else np.zeros((0, 0))
        s.inside = [next((j for j, q in enumerate(s.things) if j != i and q.y0 < t.y0 and q.y1 > t.y1 and q.x0 < t.x0 and q.x1 > t.x1), -1) for i, t in enumerate(s.things)]
    def gap(s, a, b):
        return max(a.y0-b.y1, b.y0-a.y1, 0) + max(a.x0-b.x1, b.x0-a.x1, 0)
    def reach(s, i, t, d):
        """(сколько можно двигаться до упора, во что упёрся: -1 край, иначе номер предмета)"""
        k = 0
        while True:
            for a, b in t.cells:
                y, x = a+d[0]*(k+1), b+d[1]*(k+1)
                if not (0 <= y < s.H and 0 <= x < s.W): return k, -1
                if s.own[y, x] not in (-1, i): return k, s.own[y, x]
            k += 1
    def around(s, i, t):
        r = set()
        for a, b in t.cells:
            for dy, dx in D8:
                y, x = a+dy, b+dx
                if 0 <= y < s.H and 0 <= x < s.W and s.own[y, x] not in (-1, i): r.add(int(s.own[y, x]))
        return r
    def near(s, i, ok=lambda t: True):
        c = [(s.dist[i, j], j) for j, t in enumerate(s.things) if j != i and ok(t)]
        if not c: return None
        m = min(c)[0]; c = [j for q, j in c if q == m]
        return c[0] if len(c) == 1 else None

def feel(S, i):
    """Всё, что рука чувствует на предмете."""
    t = S.things[i]; T = S.things; N = [q.n for q in T]; p = t.pic; m = p != 0
    f = {'цвет': t.col, 'цветов': t.nc, 'клеток': min(t.n, 40), 'высота': t.h, 'ширина': t.w, 'квадратная рамка': int(t.h == t.w), 'сплошной': int(t.n == t.h*t.w),
         'лежит': int(t.w > t.h), 'стоит': int(t.h > t.w), 'точка': int(t.n == 1), 'чётный размер': t.n % 2,
         'самый большой': int(t.n == max(N)), 'самый маленький': int(t.n == min(N)), 'ранг': min(sorted(set(N), reverse=True).index(t.n), 5),
         'дырок': min(len(uroki.holes(p)), 5), 'симметрия лево-право': int(np.array_equal(m, m[:, ::-1])), 'симметрия верх-низ': int(np.array_equal(m, m[::-1])),
         'таких же форм': min(sum(q.shape == t.shape for q in T), 5), 'того же цвета': min(sum(q.col == t.col for q in T), 5),
         'касаний': min(len(S.touch[i]), 4), 'внутри другого': int(S.inside[i] >= 0), 'содержит другого': int(i in S.inside),
         'самый верхний': int(t.y0 == min(q.y0 for q in T)), 'самый нижний': int(t.y1 == max(q.y1 for q in T)),
         'самый левый': int(t.x0 == min(q.x0 for q in T)), 'самый правый': int(t.x1 == max(q.x1 for q in T)), 'предметов': min(len(T), 9)}
    for d, (k, j) in zip(DN8, S.free[i]):
        f[f'упор {d}: цвет'] = -1 if j < 0 else T[j].col
        if d in DN: f[f'свободно {d}'] = min(k, 6)
    for d, e in zip(DN, (t.y0 == 0, t.y1 == S.H-1, t.x0 == 0, t.x1 == S.W-1)): f[f'у края {d}'] = int(e)
    f['у края'] = int(any(f[f'у края {d}'] for d in DN))
    for c in range(1, 10):
        f[f'есть цвет {c}'] = int((p == c).any()); f[f'касается цвета {c}'] = int(any((T[j].pic == c).any() for j in S.touch[i]))
    return f

# ---------------------------------------------------------------- воображение: форма
def put(pic, y, x, S):
    r = {}
    for a in range(pic.shape[0]):
        for b in range(pic.shape[1]):
            if pic[a, b]:
                if not (0 <= y+a < S.H and 0 <= x+b < S.W): return None
                r[(y+a, x+b)] = int(pic[a, b])
    return r

def clip(pic, y, x, S, r):
    for a in range(pic.shape[0]):
        for b in range(pic.shape[1]):
            if pic[a, b] and 0 <= y+a < S.H and 0 <= x+b < S.W: r[(y+a, x+b)] = int(pic[a, b])

def shapes(S, i, shifts=()):
    """Все воображаемые превращения предмета: имя → {клетка: цвет}."""
    t = S.things[i]; p = t.pic; same = put(p, t.y0, t.x0, S); R = {'стоять': same, 'исчезнуть': {}}
    mv = lambda dy, dx: put(p, t.y0+dy, t.x0+dx, S)
    for (dy, dx) in shifts: R[f'сдвиг {dy},{dx}'] = mv(dy, dx)
    for d, n, (k, j) in zip(D8, DN8, S.free[i]):
        R[f'двигать {n} до упора'] = mv(d[0]*k, d[1]*k)
        if j >= 0: R[f'двигать {n} до соседа'] = R[f'двигать {n} до упора']
        R[f'двигать {n} на свой размер'] = mv(d[0]*t.h, d[1]*t.w)
        # копии и лучи
        r = {}; q = 0
        while q < 30:
            q += 1; y, x = t.y0+d[0]*t.h*q, t.x0+d[1]*t.w*q
            if y+t.h <= 0 or x+t.w <= 0 or y >= S.H or x >= S.W: break
            clip(p, y, x, S, r)
        r.update(same); R[f'копии {n} до края'] = r
        for stop in (0, 1):
            r = {}
            for a, b in t.cells:
                y, x = a+d[0], b+d[1]
                while 0 <= y < S.H and 0 <= x < S.W:
                    if stop and S.own[y, x] not in (-1, i): break
                    r[(y, x)] = int(S.g[a, b]); y += d[0]; x += d[1]
            r.update(same); R[f'луч {n} до {"упора" if stop else "края"}'] = r
    for n, ds in (('луч в обе стороны поперёк', (0, 1)), ('луч в обе стороны вдоль', (2, 3)), ('крест лучей', (0, 1, 2, 3)), ('косой крест', (4, 5, 6, 7))):
        for e in ('края', 'упора'):
            r = {}
            for q in ds: r.update(R[f'луч {DN8[q]} до {e}'])
            r.update(same); R[f'{n} до {e}'] = r
    for n, F in (('отразить лево-право', lambda q: q[:, ::-1]), ('отразить верх-низ', lambda q: q[::-1]), ('повернуть на 180', lambda q: q[::-1, ::-1])):
        R[n] = put(F(p), t.y0, t.x0, S); r = dict(R[n]); r.update(same); R['дополнить: ' + n] = r
    if t.h == t.w:
        for n, F in (('повернуть на 90', lambda q: np.rot90(q, -1)), ('повернуть на 270', np.rot90), ('по диагонали', lambda q: q.T)): R[n] = put(F(p), t.y0, t.x0, S)
        r = {}
        for k in range(4): r.update(put(np.rot90(p, k), t.y0, t.x0, S))
        r.update(same); R['дополнить поворотами'] = r
    for d, n, F in zip(D4, DN, (lambda q: q[::-1], lambda q: q[::-1], lambda q: q[:, ::-1], lambda q: q[:, ::-1])):
        r = {}; clip(F(p), t.y0+d[0]*t.h, t.x0+d[1]*t.w, S, r); r.update(same); R[f'отражение рядом {n}'] = r
        r = {}; clip(p, t.y0+d[0]*t.h, t.x0+d[1]*t.w, S, r); r.update(same); R[f'копия рядом {n}'] = r
    # к другим предметам
    for n, j in targets(S, i).items():
        if j is None: continue
        q = S.things[j]
        if q.y0 <= t.y1 and t.y0 <= q.y1: d = (0, 1) if q.x0 > t.x1 else (0, -1)
        elif q.x0 <= t.x1 and t.x0 <= q.x1: d = (1, 0) if q.y0 > t.y1 else (-1, 0)
        else: d = (int(np.sign(q.y0-t.y0)), int(np.sign(q.x0-t.x0)))
        k = 0
        while k < 30 and not any((a+d[0]*(k+1), b+d[1]*(k+1)) in q.set for a, b in t.cells): k += 1
        if k < 30:
            R[f'подъехать к: {n}'] = mv(d[0]*k, d[1]*k); r = {}
            for a, b in t.cells:
                for z in range(1, k+1):
                    y, x = a+d[0]*z, b+d[1]*z
                    if 0 <= y < S.H and 0 <= x < S.W and (y, x) not in q.set: r[(y, x)] = int(S.g[a, b])
            r.update(same); R[f'протянуться к: {n}'] = r
    return {n: r for n, r in R.items() if r is not None}

def extras(S, i):
    """Части, которые красятся отдельным цветом: дырки, середина, край, рамка вокруг, пустота прямоугольника."""
    t = S.things[i]; m = np.pad(t.pic != 0, 1); at = lambda M: [(a+t.y0-1, b+t.x0-1) for a, b in zip(*np.nonzero(M)) if 0 <= a+t.y0-1 < S.H and 0 <= b+t.x0-1 < S.W]
    n4 = np.zeros(m.shape, int); n8 = n4.copy()
    for d in D8:
        s = np.roll(np.roll(m, d[0], 0), d[1], 1); n8 += s
        if d in D4: n4 += s
    box = np.zeros(m.shape, bool); box[1:-1, 1:-1] = True; hol = np.zeros(m.shape, bool)
    for cells, _ in uroki.holes(m.astype(np.int16)):
        for a, b in cells: hol[a, b] = True
    ring = np.ones(m.shape, bool); ring[1:-1, 1:-1] = False
    return {'дырки': at(hol), 'пустоту прямоугольника': at(box & ~m), 'середину': at(m & (n8 == 8)), 'нутро': at(m & (n4 == 4)), 'край': at(m & (n4 < 4)), 'контур вокруг': at(~m & (n8 > 0)),
            'рамку вокруг': at(ring), 'касания сторонами': at(~m & (n4 > 0))}

def targets(S, i):
    t = S.things[i]; T = S.things; big = max(range(len(T)), key=lambda j: T[j].n); r = {'ближайший': S.near(i), 'самый большой': big if big != i else None,
         'ближайший того же цвета': S.near(i, lambda q: q.col == t.col), 'ближайший другого цвета': S.near(i, lambda q: q.col != t.col), 'ближайший такой же формы': S.near(i, lambda q: q.shape == t.shape)}
    for c in sorted({q.col for q in T}):
        L = [j for j, q in enumerate(T) if q.col == c and j != i]
        r[f'цвет {c}'] = L[0] if len(L) == 1 else S.near(i, lambda q: q.col == c)
    return r

def colors(S, i):
    """Цвета, которые предмет может «перенять» на ощупь."""
    t = S.things[i]; T = S.things; r = {'свой главный': t.col, 'свой редкий': t.rare}
    for n, j in targets(S, i).items():
        if j is not None and not n.startswith('цвет') and 'того же' not in n: r['у: ' + n] = T[j].col
    if len(S.touch[i]) == 1: r['у того, кого касается'] = T[next(iter(S.touch[i]))].col
    if S.inside[i] >= 0: r['у того, внутри кого'] = T[S.inside[i]].col
    ch = [j for j, q in enumerate(S.inside) if q == i]
    if ch and len({T[j].col for j in ch}) == 1: r['у того, кто внутри'] = T[ch[0]].col
    for d, (k, j) in zip(DN8, S.free[i]):
        if j >= 0: r['у соседа ' + d] = T[j].col
    v, k = np.unique([q.col for q in T], return_counts=True)
    r['самый частый среди предметов'] = int(v[k.argmax()]); r['самый редкий среди предметов'] = int(v[k.argmin()])
    for c in range(1, 10): r[f'всегда {c}'] = c
    return r

def imagine(S, i, act, shifts):
    """Представить действие: (форма, часть, цвет)."""
    sh, part, col = act; mem = S.__dict__.setdefault('mem', {}); k = (i, tuple(shifts))
    if k not in mem: mem[k] = shapes(S, i, shifts)
    r = mem[k].get(sh)
    return paint(S, i, r, part, col)

def paint(S, i, r, part, col, cols=None, ex=None):
    if r is None: return None
    if part is None: return r
    c = (cols or colors(S, i)).get(col)
    if c is None: return None
    if part == 'весь': return {k: c for k in r}
    if part == 'новое': return {k: (v if k in S.things[i].set else c) for k, v in r.items()}
    r = dict(r)
    for k in (ex or extras(S, i))[part]: r[k] = c
    return r

def options(S, b, shifts):
    """Для каждого предмета — какие воображаемые действия совпали с ответом, и сколько клеток объясняют."""
    out = []
    for i, t in enumerate(S.things):
        sh = shapes(S, i, shifts); co = colors(S, i); ex = extras(S, i); ok = {}
        def test(act, r):
            if r is None: return
            for k, v in r.items():
                if b[k] != v: return
            if not r and all(b[c] == S.g[c] for c in t.cells): return      # предмет на месте — он не исчез
            ok[act] = sum(1 for k in r if r[k] != S.g[k]) + 0.001 * len(r)
        for n, r in sh.items():
            test((n, None, None), r)
            if not r or any(b[k] == 0 for k in r): continue
            c0 = b[next(iter(r))]
            if all(b[k] == c0 for k in r):
                for cn, c in co.items():
                    if c == c0: test((n, 'весь', cn), {k: c for k in r})
            nw = [k for k in r if k not in t.set]
            if nw and len(nw) < len(r):
                for cn, c in co.items():
                    if c == b[nw[0]]: test((n, 'новое', cn), paint(S, i, r, 'новое', cn, co, ex))
        for pn, cells in ex.items():
            if not cells: continue
            for cn, c in co.items():
                if c == b[cells[0]]: test(('стоять', pn, cn), paint(S, i, sh['стоять'], pn, cn, co, ex))
        out.append(ok)
    return out

SIMPLE = lambda a: (a[0] not in ('стоять', 'исчезнуть')) + (a[0].startswith('сдвиг')) + (a[1] is not None) + (a[2] is not None and a[2].startswith('всегда'))

def understand(F, O, max_leaves=6, strict=True):
    """Дерево по предметам: лист — одно действие, верное для всех предметов листа."""
    acts = sorted({a for o in O for a in o}, key=lambda a: (SIMPLE(a), str(a)))
    if not acts: return None
    V = np.array([[o.get(a, -1.0) for a in acts] for o in O]); K = V >= 0
    if strict: K = K & (V >= V.max(1, keepdims=True) - 0.5)                 # действие должно объяснять столько же нового, сколько лучшее
    pri = np.array([SIMPLE(a) for a in acts]) * 0.01; gain = np.where(K, V, 0)
    names = list(F[0]); X = np.array([[f[n] for n in names] for f in F]); Q = [(j, v, X[:, j] == v) for j in range(len(names)) for v in np.unique(X[:, j])]
    Q += [(j, -v-0.5, X[:, j] > v) for j, n in enumerate(names) if n in ('клеток', 'высота', 'ширина') for v in np.unique(X[:, j])[:-1]]
    leaves = [1]
    def node(idx, depth):
        hit = K[idx].sum(0); full = np.nonzero(hit == len(idx))[0]
        if len(full):
            s = gain[idx][:, full].sum(0) - pri[full]; return ('действие', acts[full[int(np.argmax(s))]])
        if depth > 4 or leaves[0] >= max_leaves: return None
        best = None
        for q, (j, v, m) in enumerate(Q):
            a = idx[m[idx]]; b = idx[~m[idx]]
            if not len(a) or not len(b): continue
            e = len(idx) - K[a].sum(0).max() - K[b].sum(0).max()
            if best is None or e < best[0]: best = (e, q, a, b)
        if best is None: return None
        leaves[0] += 1
        x = node(best[2], depth+1); y = node(best[3], depth+1) if x else None
        return ('если', names[Q[best[1]][0]], Q[best[1]][1], x, y) if y else None
    t = node(np.arange(len(O)), 0)
    return (t, leaves[0]) if t else None

def decide(t, f):
    while t[0] == 'если': t = t[3] if ((f[t[1]] == t[2]) if t[2] == int(t[2]) else (f[t[1]] > -t[2]-0.5)) else t[4]
    return t[1]

RECENT = {}
def scene_of(g, how):
    """Кратковременная память: недавние сцены не ощупывать заново."""
    k = (g.tobytes(), g.shape, how)
    if k not in RECENT:
        if len(RECENT) > 60: RECENT.clear()
        RECENT[k] = Scene(g, how)
    return RECENT[k]

def act_out(g, how, tree, shifts):
    if len(uroki.comps(g, 0, *how)) > 60: return None
    S = scene_of(g, how)
    if not S.things or len(S.things) > 60: return None
    r = np.zeros_like(g); top = {}
    for i, t in enumerate(S.things):
        p = imagine(S, i, tree[1] if tree[0] == 'действие' else decide(tree, feel(S, i)), shifts)
        if p is None: return None
        for k, v in p.items():
            if k in t.set: top[k] = v
            else: r[k] = v
    for k, v in top.items(): r[k] = v
    return r

def say(t):
    if t[0] == 'действие':
        a, p, c = t[1]; return a + (f', {p} красить в цвет «{c}»' if p else '')
    q = f'= {t[2]}' if t[2] == int(t[2]) else f'> {-t[2]-0.5:g}'
    return f'если «{t[1]}» {q}: {say(t[3])}; иначе {say(t[4])}'

HOWS = {'одного цвета с углами': (True, True), 'одного цвета': (False, True), 'пёстрые с углами': (True, False), 'пёстрые': (False, False)}

def shift_list(pairs, how):
    """Сдвиги, которые вообще встречались: одинаковая картинка предмета во входе и в ответе."""
    c = {}
    for a, b in pairs:
        B = [Thing(b, p) for p in uroki.comps(b, 0, *how)]
        for t in Scene(a, how).things:
            for q in B:
                if q.pic.shape == t.pic.shape and np.array_equal(q.pic, t.pic) and (q.y0, q.x0) != (t.y0, t.x0): c[(q.y0-t.y0, q.x0-t.x0)] = c.get((q.y0-t.y0, q.x0-t.x0), 0) + 1
    return [k for k, _ in sorted(c.items(), key=lambda kv: -kv[1])[:12]]

def learn_touch(pairs, tests, limit=10.0):
    """[(описание, решение, уверенность)] — уверенность через спрятанный пример, как у взгляда."""
    if not all(a.shape == b.shape for a, b in pairs): return []
    t0 = time.time(); views = [('', pairs, lambda f: f)]; s = zrenie.see(pairs, tests); res = []
    if s: views.append((' (фон = пустота)', s[0], zrenie.back))
    for vn, P, wrap in views:
        for hn, how in HOWS.items():
            if time.time() - t0 > limit: break
            SS = [Scene(a, how) for a, _ in P]
            if any(not q.things or len(q.things) > 40 for q in SS): continue
            sh = shift_list(P, how); F = [[feel(q, i) for i in range(len(q.things))] for q in SS]; O = [options(q, b, sh) for q, (_, b) in zip(SS, P)]
            if any(not o for os_ in O for o in os_): continue                # есть предмет, судьбу которого не представить
            for strict in (True, False):
                def make(ids, how=how, sh=sh, P=P, F=F, O=O, strict=strict):
                    r = understand([f for i in ids for f in F[i]], [o for i in ids for o in O[i]], strict=strict)
                    if not r: return None
                    f = lambda g, t=r[0], how=how, sh=sh: act_out(g, how, t, sh)
                    return (f, r) if all(uroki.eq(uroki.safe(f, P[i][0]), P[i][1]) for i in ids) else None
                m = make(range(len(P)))
                if not m: continue
                fe = 0
                if len(P) > 1:
                    for i in range(len(P)):
                        q = make([j for j in range(len(P)) if j != i]); fe += bool(q) and uroki.eq(uroki.safe(q[0], P[i][0]), P[i][1])
                fe /= len(P); f = wrap(m[0]); o = [uroki.safe(f, t) for t in tests]
                if any(x is None for x in o): continue
                res.append((f'осязание [{hn}{vn}] (уверенность {fe:.2f}, правил {m[1][1]}): {say(m[1][0])}', f, fe, m[1][1], b''.join(x.tobytes() for x in o))); break
    res.sort(key=lambda r: (-r[2], r[3])); out = []; ks = set()
    for r in res:
        if r[4] not in ks: ks.add(r[4]); out.append(r[:3])
    return out

# ---------------------------------------------------------------- осязание + взгляд: клетка чувствует свой предмет и видит воображаемое
def cell_sense(g, how, acts):
    S = Scene(g, how); C = {}; Q = {}
    if len(S.things) > 40: return None
    F = [feel(S, i) for i in range(len(S.things))]
    if F:
        for n in F[0]:
            if n in ('предметов', 'квадратная рамка'): continue
            m = np.full(g.shape, -2, np.int16)
            for i, t in enumerate(S.things):
                for c in t.cells: m[c] = F[i][n]
            Q['на ощупь: ' + n] = m
    CO = [colors(S, i) for i in range(len(S.things))]
    for n in ('у: ближайший', 'у: ближайший другого цвета', 'у: самый большой', 'у: ближайший такой же формы', 'у того, кого касается', 'у того, внутри кого', 'у того, кто внутри'):
        m = np.zeros(g.shape, np.int16)
        for i, t in enumerate(S.things):
            for c in t.cells: m[c] = CO[i].get(n, 0)
        C['цвет ' + n] = m
    SH = [shapes(S, i) for i in range(len(S.things))]
    for a in acts:
        m = np.zeros(g.shape, np.int16)
        for r in SH:
            for k, v in (r.get(a) or {}).items(): m[k] = v
        C[f'представить «{a}»'] = m
    for part in ('дырки', 'пустоту прямоугольника', 'нутро', 'контур вокруг', 'рамку вокруг', 'касания сторонами'):
        m = np.zeros(g.shape, np.int16)
        for i, t in enumerate(S.things):
            for c in extras(S, i)[part]: m[c] = t.col
        C[f'чьё: {part}'] = m
    return C, Q

ACTS = [f'двигать {n} до {e}' for n in DN8 for e in ('упора', 'соседа')] + [f'луч {n} до упора' for n in DN8] + [f'отражение рядом {n}' for n in DN] + [f'копии {n} до края' for n in DN] + \
       ['отразить лево-право', 'отразить верх-низ', 'повернуть на 180', 'повернуть на 90', 'дополнить поворотами', 'дополнить: отразить лево-право', 'дополнить: отразить верх-низ', 'дополнить: повернуть на 180'] + \
       [f'{v}: {n}' for v in ('подъехать к', 'протянуться к') for n in ['ближайший', 'самый большой', 'ближайший того же цвета', 'ближайший другого цвета'] + [f'цвет {c}' for c in range(1, 10)]]

def learn_sense(pairs, tests, limit=12.0, votes=5):
    import vzglyad
    if not all(a.shape == b.shape for a, b in pairs) or sum(a.size for a, _ in pairs) > 2500: return []
    t0 = time.time(); res = []; views = [('', pairs, tests, lambda f: f)]; s = zrenie.see(pairs, tests)
    if s: views = [(' (фон = пустота)', s[0], s[1], zrenie.back)] + views
    for vn, P, T, wrap in views:
        for hn in ('одного цвета с углами', 'пёстрые с углами', 'одного цвета'):
            if time.time() - t0 > limit: break
            memo = {}
            def L(g, how=HOWS[hn], memo=memo):
                k = g.tobytes() + bytes(g.shape)
                if k not in memo:
                    r = cell_sense(g, how, ACTS); memo[k] = None if r is None else (g, {**r[0], **{'#' + n: m for n, m in r[1].items()}})
                return memo[k]
            try: r = vzglyad.look_through(P, T, f'осязание и взгляд, {hn}{vn}', L, votes)
            except Exception: continue
            res += [(q[0], wrap(q[1])) + q[2:] for q in r]
    res.sort(key=lambda r: (-r[2], -r[3])); out = []; ks = set()
    for r in res:
        o = [uroki.safe(r[1], t) for t in tests]
        if any(x is None for x in o): continue
        k = b''.join(x.tobytes() for x in o)
        if k not in ks: ks.add(k); out.append(r[:3])
    return out

# ---------------------------------------------------------------- два хода в уме и ответ другого размера
UNI = [(f'двигать {n} до {e}', None, None) for n in DN8 for e in ('упора', 'соседа')] + [(f'луч {n} до упора', None, None) for n in DN8] + \
      [('стоять', p, 'свой главный') for p in ('дырки', 'пустоту прямоугольника')] + [(f'протянуться к: {n}', None, None) for n in ('ближайший того же цвета', 'ближайший')] + \
      [('крест лучей до упора', None, None), ('косой крест до края', None, None), ('дополнить поворотами', None, None)]

def first_moves():
    """Первый ход: все предметы делают одно и то же, или остаются только какие-то одни."""
    M = []
    for hn in ('одного цвета с углами', 'пёстрые с углами'):
        for a in UNI: M.append((f'все: {a[0]}' + (f', {a[1]}' if a[1] else '') + f' ({hn})', lambda g, a=a, h=HOWS[hn]: act_out(g, h, ('действие', a), ())))
        for n, v in (('самый большой', 1), ('самый маленький', 1), ('у края', 0), ('у края', 1), ('точка', 0), ('таких же форм', 1), ('внутри другого', 1), ('содержит другого', 1), ('дырок', 0)):
            M.append((f'оставить: {n} = {v} ({hn})', lambda g, h=HOWS[hn], n=n, v=v: act_out(g, h, ('если', n, v, ('действие', ('стоять', None, None)), ('действие', ('исчезнуть', None, None))), ())))
    return M

def crop_to(g, how):
    ys, xs = np.nonzero(g)
    if not len(ys): return None
    return g[ys.min():ys.max()+1, xs.min():xs.max()+1] if how == 'обрезать' else g

def learn_two(pairs, tests, solver, limit=12.0):
    """Представить первый ход, а дальше решать уже новую картинку (solver = осязание или взгляд)."""
    t0 = time.time(); res = []; seen = {b''.join(a.tobytes() for a, _ in pairs)}
    same = all(a.shape == b.shape for a, b in pairs); ends = ['так'] if same else ['обрезать']
    base = sum(int((a != b).sum()) for a, b in pairs) if same else None
    todo = []
    for n, f in first_moves():
        if time.time() - t0 > limit / 2: break
        for e in ends:
            h = lambda g, f=f, e=e: (lambda r: None if r is None else crop_to(r, e))(f(g))
            A = [uroki.safe(h, a) for a, _ in pairs]; T = [uroki.safe(h, t) for t in tests]
            if any(x is None for x in A + T) or any(x.shape != b.shape for x, (_, b) in zip(A, pairs)): continue
            k = b''.join(x.tobytes() for x in A)
            if k in seen: continue
            seen.add(k); d = sum(int((x != b).sum()) for x, (_, b) in zip(A, pairs)); todo.append((d, n + (', обрезать' if e != 'так' else ''), h, A, T))
    todo.sort(key=lambda q: q[0])
    for d, n, h, A, T in todo[:8]:
        if d == 0: res.append((f'осязание: {n}', h, 1.0)); continue
        if (base is not None and d >= base) or time.time() - t0 > limit: continue   # первый ход должен приблизить к ответу
        for m, f, fe in solver([(x, b) for x, (_, b) in zip(A, pairs)], T)[:1]:
            res.append((f'два хода: {n} → {m}', lambda g, f=f, h=h: (lambda r: None if r is None else f(r))(h(g)), fe))
    res.sort(key=lambda r: -r[2]); return res

def learn(pairs, tests, P=None, limit=12.0):
    """Всё вместе: осязание, осязание+взгляд, два хода. По уверенности; при равной — короче путь."""
    R = [(q, k) for k, L in enumerate((learn_touch(pairs, tests), learn_sense(pairs, tests))) for q in L]
    if not any(q[2] == 1 for q, _ in R):
        R += [(q, 2) for q in learn_two(pairs, tests, learn_touch, limit)]
        if not any(q[2] == 1 for q, _ in R):
            import vzglyad
            R += [(q, 3) for q in learn_two(pairs, tests, lambda p, t: vzglyad.learn_view(p, t, votes=3, limit=2), limit)]
    vote = {}; box = {}
    for (n, f, fe), k in R:
        o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        key = b''.join(x.tobytes() + bytes(x.shape) for x in o); vote[key] = vote.get(key, 0) + (fe == 1); box.setdefault(key, []).append((-fe, k, n, f))
    L = sorted(((min(v, key=lambda q: q[:2]), key) for key, v in box.items()), key=lambda q: (q[0][0], -vote[q[1]], q[0][1]))
    return [(n, f, -fe) for (fe, k, n, f), _ in L]
