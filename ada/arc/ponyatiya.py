# Ада придумывает понятия сама.
# Понятие — картинка «да/нет» по клеткам, собранная из простых кирпичей: «внутри самого большого», «на луче от красной точки», …
# Ищется не наугад: берётся то, что законы ещё НЕ объяснили (остаток), и собирается признак, который лучше всего делит остаток.
# Цена честная: понятие принимается, только если объясняет больше битов, чем стоит его описание, и помогает в разных примерах.
import json, os, time
import numpy as np
from scipy import ndimage as nd
import uroki, zrenie, vzglyad as V, duma, soedinenie as Z

S4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool); S8 = np.ones((3, 3), bool)
DIR = {'вверх': (-1, 0), 'вниз': (1, 0), 'влево': (0, -1), 'вправо': (0, 1)}
DIA = {'вверх-влево': (-1, -1), 'вверх-вправо': (-1, 1), 'вниз-влево': (1, -1), 'вниз-вправо': (1, 1)}

def sh(m, d):
    r = np.zeros_like(m); dy, dx = d; H, W = m.shape
    r[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = m[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]; return r

def ray(m, d, free=None):
    r = np.zeros_like(m); c = m
    for _ in range(max(m.shape)):
        c = sh(c, d)
        if free is not None: c = c & free
        if not c.any(): break
        r |= c
    return r & ~m if free is not None else r

def by_comp(m, st, f):
    """Оставить куски, для которых верно f(размеры, метки, число)."""
    l, n = nd.label(m, st)
    if n == 0 or n > 200: return None
    k = f(np.bincount(l.ravel(), minlength=n+1)[1:], l, n)
    if k is None: return None
    return np.concatenate([[False], k])[l]

def border(z, l, n):
    e = np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]])); k = np.zeros(n+1, bool); k[e] = True; return k[1:]

def boxes(m, inner=False):
    l, n = nd.label(m, S8); r = np.zeros_like(m)
    if n > 60: return None
    for s in nd.find_objects(l): r[s] = True
    return r

def square(l, n):
    r = np.zeros(n, bool)
    for i, s in enumerate(nd.find_objects(l)): q = l[s] == i+1; r[i] = q.all()
    return r

UN = {'соседи по стороне': lambda m, g: nd.binary_dilation(m, S4) & ~m, 'соседи вокруг': lambda m, g: nd.binary_dilation(m, S8) & ~m,
      'край': lambda m, g: m & ~nd.binary_erosion(m, S8, border_value=1), 'сердцевина': lambda m, g: nd.binary_erosion(m, S4, border_value=0),
      'внутренность': lambda m, g: nd.binary_fill_holes(m, S4) & ~m, 'внутренность (и углы)': lambda m, g: nd.binary_fill_holes(m, S8) & ~m, 'рамка куска': lambda m, g: boxes(m),
      'строки, где есть': lambda m, g: np.broadcast_to(m.any(1)[:, None], m.shape), 'столбцы, где есть': lambda m, g: np.broadcast_to(m.any(0)[None], m.shape),
      'строки целиком из': lambda m, g: np.broadcast_to(m.all(1)[:, None], m.shape), 'столбцы целиком из': lambda m, g: np.broadcast_to(m.all(0)[None], m.shape),
      'между по горизонтали': lambda m, g: ray(m, (0, 1)) & ray(m, (0, -1)) & ~m, 'между по вертикали': lambda m, g: ray(m, (1, 0)) & ray(m, (-1, 0)) & ~m,
      'зеркально слева-справа': lambda m, g: m[:, ::-1], 'зеркально сверху-снизу': lambda m, g: m[::-1], 'повёрнуто на пол-оборота': lambda m, g: m[::-1, ::-1], 'отражено по диагонали': lambda m, g: m.T if m.shape[0] == m.shape[1] else None,
      'самый большой кусок': lambda m, g: by_comp(m, S4, lambda z, l, n: z == z.max()), 'самый маленький кусок': lambda m, g: by_comp(m, S4, lambda z, l, n: z == z.min()),
      'самый большой кусок (и углы)': lambda m, g: by_comp(m, S8, lambda z, l, n: z == z.max()), 'самый маленький кусок (и углы)': lambda m, g: by_comp(m, S8, lambda z, l, n: z == z.min()),
      'куски у края': lambda m, g: by_comp(m, S4, border), 'куски не у края': lambda m, g: by_comp(m, S4, lambda z, l, n: ~border(z, l, n)),
      'одинокие клетки': lambda m, g: by_comp(m, S4, lambda z, l, n: z == 1), 'одинокие клетки (и без углов)': lambda m, g: by_comp(m, S8, lambda z, l, n: z == 1),
      'куски из двух': lambda m, g: by_comp(m, S4, lambda z, l, n: z == 2), 'куски из трёх': lambda m, g: by_comp(m, S4, lambda z, l, n: z == 3), 'куски из четырёх и больше': lambda m, g: by_comp(m, S4, lambda z, l, n: z >= 4),
      'сплошные прямоугольники': lambda m, g: by_comp(m, S4, lambda z, l, n: square(l, n)), 'чётные куски': lambda m, g: by_comp(m, S8, lambda z, l, n: z % 2 == 0),
      'куски с дыркой': lambda m, g: by_comp(m, S8, lambda z, l, n: np.isin(np.arange(1, n+1), l[nd.binary_dilation(nd.binary_fill_holes(m, S4) & ~m, S4) & m])),
      'через один по горизонтали': lambda m, g: alt(m, (0, 1)), 'через один по вертикали': lambda m, g: alt(m, (1, 0)), 'через один от начала (строки)': lambda m, g: every(m, 0), 'через один от начала (столбцы)': lambda m, g: every(m, 1),
      'самая верхняя строка': lambda m, g: only(m, 0, 0), 'самая нижняя строка': lambda m, g: only(m, 0, -1), 'самый левый столбец': lambda m, g: only(m, 1, 0), 'самый правый столбец': lambda m, g: only(m, 1, -1),
      'строка, где больше всего': lambda m, g: most(m, 1), 'столбец, где больше всего': lambda m, g: most(m, 0), 'квадрат 2×2': lambda m, g: nd.binary_opening(m, np.ones((2, 2), bool)), 'квадрат 3×3': lambda m, g: nd.binary_opening(m, np.ones((3, 3), bool)),
      'окружено с двух сторон': lambda m, g: sum(sh(m, d).astype(np.int8) for d in DIR.values()) == 2, 'окружено с трёх сторон и больше': lambda m, g: sum(sh(m, d).astype(np.int8) for d in DIR.values()) >= 3}
for n, d in {**DIR, **DIA}.items():
    UN['луч ' + n + ' от'] = lambda m, g, d=d: ray(m, d, g == 0); UN['всё ' + n + ' от'] = lambda m, g, d=d: ray(m, d); UN['клетка ' + n + ' от'] = lambda m, g, d=d: sh(m, d)

def alt(m, d):
    """Через одну клетку вдоль луча от куска."""
    f = ray(m, d); a = m.copy(); c = m.copy()
    for i in range(max(m.shape)):
        c = sh(sh(c, d), d)
        if not c.any(): break
        a |= c
    return a & f
def every(m, ax):
    k = np.cumsum(m, 1 - ax) if ax == 0 else np.cumsum(m, 0); return m & (k % 2 == 1)
def only(m, ax, w):
    q = np.nonzero(m.any(1 - ax))[0]
    if not len(q): return m
    r = np.zeros_like(m)
    if ax == 0: r[q[w]] = m[q[w]]
    else: r[:, q[w]] = m[:, q[w]]
    return r
def most(m, ax):
    k = m.sum(ax); r = k == k.max(); r = r if k.max() else np.zeros_like(r); return np.broadcast_to(r[:, None] if ax == 1 else r[None], m.shape)

def touching(a, b, st, reach):
    l, n = nd.label(a, st)
    if n == 0 or n > 200: return None
    k = np.zeros(n+1, bool); k[np.unique(l[(nd.binary_dilation(b, st) if reach else b)])] = True; k[0] = False; return k[l]
BI = {'и': lambda a, b, g: a & b, 'или': lambda a, b, g: a | b, 'но не': lambda a, b, g: a & ~b, 'куски, что касаются': lambda a, b, g: touching(a, b, S4, True), 'куски, где внутри есть': lambda a, b, g: touching(a, b, S8, False),
      'докуда дотечёт по': lambda a, b, g: touching(b | a, a, S4, False)}

def base(g):
    r = {('пусто',): g == 0, ('предметы',): g != 0}
    for c in range(1, 10): r[('цвет', c)] = g == c
    v, k = np.unique(g[g != 0], return_counts=True)
    if len(v):
        o = v[np.lexsort((v, -k))]; r[('самый частый цвет',)] = g == o[0]; r[('самый редкий цвет',)] = g == o[-1]
        if len(o) > 1: r[('второй по частоте цвет',)] = g == o[1]
    H, W = g.shape; y, x = np.mgrid[:H, :W]; r[('край картины',)] = (y == 0) | (x == 0) | (y == H-1) | (x == W-1); r[('шахматные клетки',)] = (x + y) % 2 == 0; r[('чётные строки',)] = y % 2 == 0; r[('чётные столбцы',)] = x % 2 == 0
    if H == W: r[('диагонали',)] = (x == y) | (x + y == H-1)
    bg = np.stack([sh(g, d) == g for d in DIR.values()]); r[('граница цветов',)] = ~bg.all(0) & (g != 0)
    l, n = nd.label(g != 0, S8)                                                # предметы из нескольких цветов
    if 0 < n < 80:
        k = np.zeros(n+1, bool)
        for i, s in enumerate(nd.find_objects(l)): k[i+1] = len(np.unique(g[s][l[s] == i+1])) > 1
        r[('многоцветные предметы',)] = k[l]
    P = uroki.comps(g, 0, False, True)                                         # одноцветные куски: размер, единственность, дырки, форма
    if 0 < len(P) < 60:
        n = [len(p) for p in P]; T = {}
        def put(name, k):
            m = np.zeros(g.shape, bool)
            for p, q in zip(P, k):
                if q:
                    for c in p: m[c] = True
            r[(name,)] = m
        put('самый большой одноцветный кусок', [q == max(n) for q in n]); put('самый маленький одноцветный кусок', [q == min(n) for q in n]); put('одноцветный кусок единственного размера', [n.count(q) == 1 for q in n]); put('одноцветная одинокая клетка', [q == 1 for q in n])
        bx = [(max(y for y, _ in p)-min(y for y, _ in p)+1, max(x for _, x in p)-min(x for _, x in p)+1) for p in P]; put('одноцветный полный прямоугольник', [h*w == q for (h, w), q in zip(bx, n)]); put('одноцветный кусок шире, чем выше', [w > h for h, w in bx])
        hs = []; shp = []
        for p in P:
            y0, x0 = min(y for y, _ in p), min(x for _, x in p); m = np.zeros((max(y for y, _ in p)-y0+3, max(x for _, x in p)-x0+3), bool)
            for y_, x_ in p: m[y_-y0+1, x_-x0+1] = True
            hs.append(nd.label(~m, S4)[1] - 1); shp.append(m.tobytes() + bytes(m.shape))
        for i in (0, 1, 2): put(f'одноцветный кусок, дырок {i}', [q == i for q in hs])
        put('одноцветный кусок единственной формы', [shp.count(q) == 1 for q in shp]); put('одноцветный симметричный кусок', [q == np.frombuffer(q[:-2], bool).reshape(q[-2], q[-1])[:, ::-1].tobytes() + q[-2:] for q in shp])
    if OBJ: r.update(things(g))
    return r

OBJ = os.environ.get('ADA_PREDM', '0') == '1'
OWN = 'предметы, '
def things(g):
    """Понятия про предметы и связи — как кирпичи для понятий про клетки."""
    import predmety, osyazanie
    r = {}; how = osyazanie.HOWS['одного цвета с углами']
    if not 1 < len(uroki.comps(g, 0, *how)) <= 32: return r
    tb = predmety.Table([g], how); mask = lambda z: np.isin(tb.sc[0].S.own, np.nonzero(z)[0])
    for n in ('точно такой же формы', 'такой же, может быть повёрнутый', 'такой же, но повёрнутый', 'той же формы, но другого цвета', 'полная копия', 'того же числа клеток', 'касается его', 'вокруг него', 'внутри него', 'в тех же строках', 'в тех же столбцах', 'того же цвета'):
        z = tb.R[n].any(1); r[(OWN + 'у которых есть ' + n,)] = mask(z); r[(OWN + 'у которых нет того, кто ' + n,)] = mask(~z)
    same = tb.R['того же цвета']
    for n, v in tb.attr.items():
        r[(f'{OWN}у которых наибольшее «{n}»',)] = mask(v == v.max()); r[(f'{OWN}у которых наименьшее «{n}»',)] = mask(v == v.min())
        r[(f'{OWN}у которых «{n}» больше, чем у всех того же цвета',)] = mask(~(same & (v[None] >= v[:, None])).any(1) & same.any(1))
    c = np.bincount(tb.attr['копий']); u = tb.attr['копий']; r[(OWN + 'чья форма встречается чаще всего',)] = mask(u == u.max()); return r

class Head:
    """Одна картина и всё, что про неё уже подумали."""
    def __init__(s, g): s.g = g; s.m = base(g)
    def __call__(s, e):
        if e in s.m: return s.m[e]
        r = None
        if e[0] in UN and len(e) == 2:
            a = s(e[1]); r = None if a is None else UN[e[0]](a, s.g)
        elif e[0] in BI and len(e) == 3:
            a, b = s(e[1]), s(e[2]); r = None if a is None or b is None else BI[e[0]](a, b, s.g)
        s.m[e] = r; return r

WORDS = set()                                                                 # слова из опыта: короче в описании
def size(e): return 1.5 if e in WORDS else 1 + sum(size(x) for x in e[1:] if isinstance(x, tuple))
def say(e):
    if e[0] == 'цвет': return f'цвет {e[1]}'
    if len(e) == 1: return e[0]
    return f'{e[0]} ({say(e[1])})' if len(e) == 2 else f'[{say(e[1])}] {e[0]} [{say(e[2])}]'

def entropy(k):
    """Биты, нужные чтобы досказать ответ: k — группы × ответы."""
    n = k.sum(-1, keepdims=True); 
    with np.errstate(divide='ignore', invalid='ignore'): q = np.where(k > 0, k * np.log2(n / np.maximum(k, 1e-9)), 0)
    return q.sum((-1, -2))

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ponyatiya.json')
def tup(x): return tuple(tup(q) if isinstance(q, list) else q for q in x)
def library():
    W = [tup(x) for x in json.load(open(LIB))] if os.path.exists(LIB) and os.environ.get('ADA_SLOVA', '1') == '1' else []
    WORDS.clear(); WORDS.update(W); return W

def invent(heads, target, start, known, limit=2.5, most_=5, price=5.0):
    """Придумать до most_ понятий: каждое следующее объясняет то, что осталось после прежних."""
    t0 = time.time(); N = len(target); cut = np.cumsum([h.g.size for h in heads])[:-1]; _, part = np.unique(start, return_inverse=True); K = int(target.max()) + 1; seen = {}; pool = []
    first = {'предметы': 0, 'пусто': 1, 'цвет': 2, 'самый частый цвет': 3, 'самый редкий цвет': 4, 'край картины': 5}
    def look(e, root=False):
        ms = [h(e) for h in heads]
        if any(m is None for m in ms): return None
        z = np.concatenate([m.ravel() for m in ms]); k = z.tobytes()
        if k in seen or not z.any() or z.all(): return None
        k2 = (~z).tobytes()
        if k2 in seen and not root: return None
        seen[k] = e; pool.append((e, z)); return z
    def worth(z, part, P, H0):
        k = np.bincount((part * 2 + z) * K + target, minlength=P * 2 * K).reshape(P, 2, K); new = (k.sum(2) > 0).all(1).sum()
        return H0 - entropy(k.reshape(P * 2, K)) - 2.0 * new
    def front(part, n, only=None):
        P = part.max() + 1; H0 = entropy(np.bincount(part * K + target, minlength=P * K).reshape(P, K)); s = [(worth(z, part, P, H0) - price * size(e), e, z) for e, z in (only or pool)]
        s.sort(key=lambda q: -q[0]); return s[:n], H0
    L0 = sorted({e for h in heads for e in h.m if len(e) == 1 or e[0] == 'цвет'}, key=lambda e: (first.get(e[0], 9), str(e)))
    for e in L0: look(e, True)
    roots = [e for e, _ in pool if not e[0].startswith(OWN)]
    for e in known: look(e)
    for e in roots:
        for u in UN: look((u, e))
    out = []
    for step in range(most_):
        best, H0 = front(part, 28)
        if H0 < 1e-6: break
        for depth in range(3):
            if time.time() - t0 > limit: break
            n0 = len(pool); B = [e for _, e, _ in best[:28 if depth == 0 else 12]]
            for e in B:
                if size(e) < 5:
                    for u in UN: look((u, e))
            if time.time() - t0 < limit:
                for a in B[:14]:
                    for b in (roots + B[:14]):
                        if a != b and size(a) + size(b) < 7:
                            for q in BI: look((q, a, b))
                    if time.time() - t0 > limit: break
            nb = sorted(best + front(part, 28, pool[n0:])[0], key=lambda q: -q[0])[:28] if len(pool) > n0 else best
            if nb[0][0] <= best[0][0] + 1e-9 and depth: best = nb; break
            best = nb
        good = None
        for w, e, z in best:                                                   # понятие должно работать больше чем в одном примере
            if w <= 0: break
            if len(heads) == 1 or sum(0 < q.sum() < q.size for q in np.split(z, cut)) >= min(2, len(heads)): good = (w, e, z); break
        if not good: break
        out.append(good[1]); _, part = np.unique(part * 2 + good[2], return_inverse=True)
    return out

# ================================================================ УЧИТЬСЯ С НОВЫМИ ПОНЯТИЯМИ
def colours(h, E):
    """Что клетка видит через новое понятие: его цвет в своей строке, столбце, по диагонали, в своём куске."""
    g = h.g; C = {'свой цвет': g}; v, k = np.unique(g[g != 0], return_counts=True)
    for n, i in (('самый частый цвет', np.argmax(k) if len(k) else None), ('самый редкий цвет', np.argmin(k) if len(k) else None)): C[n] = np.full(g.shape, v[i] if i is not None else 0, np.int16)
    for n, r in (('справа налево', g[:, ::-1]), ('сверху вниз', g[::-1]), ('на пол-оборота', g[::-1, ::-1])): C['зеркало ' + n] = r
    for j, e in enumerate(E):
        m = h(e)
        if m is None: return None
        q = np.where(m, g, 0)
        w, c = np.unique(q[q != 0], return_counts=True); C[f'цвет понятия {j+1}'] = np.full(g.shape, w[np.argmax(c)] if len(w) else 0, np.int16)
        for n, a in (('в строке', q.max(1)[:, None]), ('в столбце', q.max(0)[None])): C[f'{n}: понятие {j+1}'] = np.broadcast_to(a, g.shape)
        for n, d in {**DIR, **DIA}.items(): C[f'{n}: понятие {j+1}'] = V.beyond(np.where(m, g, 0), d) if False else carry(q, d)
        l, k = nd.label(g != 0, S8); mx = nd.maximum(q, l, np.arange(k+1)) if k else np.zeros(1); mx = np.asarray(mx).copy(); mx[0] = 0; C[f'в своём предмете: понятие {j+1}'] = mx[l]
    return {n: np.asarray(c, np.int16) for n, c in C.items()}

def carry(q, d):
    r = np.zeros_like(q); c = q
    for _ in range(max(q.shape)):
        c = sh(c, d)
        if not c.any(): break
        r = np.where(r == 0, c, r)
    return r

HM = {}
def head(g):
    k = g.tobytes() + bytes(g.shape)
    if k not in HM:
        if len(HM) > 60: HM.clear()
        HM[k] = Head(g)
    return HM[k]

def concepts(pairs, known, limit):
    """Понятия по двум вопросам: «где меняется» и «каким станет»."""
    H = [head(a) for a, _ in pairs]; y = np.concatenate([b.ravel() for _, b in pairs]).astype(int); a = np.concatenate([a.ravel() for a, _ in pairs]).astype(int); same = (y != a).astype(int); E = []
    for t in (same, y):
        for e in invent(H, t, a, known, limit / 2):
            if e not in E: E.append(e)
    return E

def tab(gs, E):
    R = [(colours(head(g), E), [head(g)(e) for e in E]) for g in gs]
    if any(c is None or any(m is None for m in q) for c, q in R): return None
    cn = list(R[0][0]); C = np.concatenate([np.stack([c[n].ravel() for n in cn], 1) for c, _ in R]); Q = np.concatenate([np.stack([m.ravel() for m in q], 1) for _, q in R]).astype(np.int16) if E else np.zeros((len(C), 0), np.int16); return cn, C, Q

def rule(pairs, E, seed=None, leaves=12, draft=False):
    """Правило только на новых понятиях — самое чистое объяснение."""
    if not E: return None
    T = tab([a for a, _ in pairs], E)
    if T is None: return None
    cn, C, Q = T; qn = [f'понятие: {say(e)}' for e in E]; y = np.concatenate([b.ravel() for _, b in pairs]); n = sum(len(np.unique(X[:, j])) for X in (C, Q) for j in range(X.shape[1])); pen = np.zeros(n) if seed is None else np.random.default_rng(seed).random(n) * 3
    nc = sum(len(np.unique(C[:, j])) for j in range(C.shape[1])); pen[:nc] += 0.5 # вопросы про понятия важнее вопросов про цвета
    r = V.grow(C, Q, y, cn, qn, pen, leaves, draft)
    if not r: return None
    def f(g):
        T = tab([g], E)
        if T is None: return None
        _, C, Q = T; X = np.concatenate([C, Q], 1); o = np.zeros(len(X), np.int16)
        def go(t, i):
            if not len(i): return
            if t[0] == 'лист': o[i] = t[1] if t[1] < 10 else C[i, t[1]-10]; return
            j, v = t[1]; m = X[i, j] == v; go(t[2], i[m]); go(t[3], i[~m])
        go(r[0], np.arange(len(X))); return o.reshape(g.shape)
    f.words = V.words(r[0], cn, r[2]); f.leaves = r[1]; f.E = E; return f

def study(pairs, tests, name, known, limit=2.5):
    if sum(b.size for _, b in pairs) > 6000: return []
    E = concepts(pairs, known, limit)
    if not E: return []
    out = []; box = {}
    for sd in (None, 0, 1, 2, 3):
        f = rule(pairs, E, sd)
        if not f or not all(uroki.eq(uroki.safe(f, a), b) for a, b in pairs): continue
        o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        k = b''.join(x.tobytes() for x in o); q = box.setdefault(k, [0, f]); q[0] += 1 / f.leaves
    n = len(pairs); EH = None
    if n > 1:
        EH = [concepts(pairs[:i] + pairs[i+1:], known, limit * 0.7) for i in range(n)]   # понятия придуманы без спрятанного примера
    if box:
        fe = 0
        for i in range(n if n > 1 else 0):
            f = rule(pairs[:i] + pairs[i+1:], EH[i]); fe += f is not None and uroki.eq(uroki.safe(f, pairs[i][0]), pairs[i][1])
        for w, f in sorted(box.values(), key=lambda q: -q[0])[:2]: out.append((f'понятия [{name}] (уверенность {fe/n:.2f}, правил {f.leaves}): {V.txt(f.words)}', f, fe / n, f.E))
    if not any(q[2] == 1 for q in out) and sum(b.size for _, b in pairs) <= 3000:   # старые глаза + новые понятия
        names = duma.common([a for a, _ in pairs] + list(tests))
        def lens(E):
            L0 = duma.world_lens(names)
            def L(g):
                v = L0(g)
                if v is None: return None
                C = colours(head(g), E[:4]); ex = dict(v[1])
                if C is None: return None
                ex.update({k: c for k, c in C.items() if 'поняти' in k})
                for e in E:
                    m = head(g)(e)
                    if m is None: return None
                    ex['#понятие: ' + say(e)] = m.astype(np.int16)
                return v[0], ex
            return L
        memo = {tuple(len(b) and b.tobytes() for _, b in pairs[:i] + pairs[i+1:]): EH[i] for i in range(n)} if EH else {}
        def again(q): e = memo.get(tuple(b.tobytes() for _, b in q)); return lens(e) if e else None
        for q in V.look_through(pairs, tests, name + ', старые глаза и новые понятия', lens(E), 3, remake=again)[:2]: out.append((q[0], q[1], q[2], E))
    return out

def floors(pairs, known, limit, most_=3):
    """Этажи: законы первого этажа меняют картину, на новой картине придумываются новые понятия, и так до ответа."""
    F = []; Q = pairs; d = sum(int((a != b).sum()) for a, b in Q)
    for lvl in range(most_):
        E = concepts(Q, known, limit)
        if not E: return None
        if lvl:
            f = rule(Q, E, leaves=8)
            if f and all(uroki.eq(uroki.safe(f, a), b) for a, b in Q): F.append(f); break
        if lvl == most_ - 1: return None
        f = rule(Q, E, leaves=5, draft=True); X = [uroki.safe(f, a) for a, _ in Q] if f else [None]
        if any(x is None for x in X): return None
        d2 = sum(int((x != b).sum()) for x, (_, b) in zip(X, Q))
        if d2 == 0: F.append(f); break
        if d2 > 0.8 * d: return None
        F.append(f); Q = [(x, b) for x, (_, b) in zip(X, Q)]; d = d2
    def g(x):
        for f in F:
            x = f(x)
            if x is None: return None
        return x
    g.words = ' ⇒ потом '.join(f.words for f in F); g.leaves = sum(f.leaves for f in F); g.E = [e for f in F for e in f.E]; g.n = len(F); return g

def study_floors(pairs, tests, name, known, limit=1.6):
    if sum(b.size for _, b in pairs) > 4000: return []
    f = floors(pairs, known, limit)
    if f is None or f.n < 2 or any(uroki.safe(f, t) is None for t in tests): return []
    n = len(pairs); fe = 0
    for i in range(n if n > 1 else 0): h = floors(pairs[:i] + pairs[i+1:], known, limit * 0.7); fe += h is not None and uroki.eq(uroki.safe(h, pairs[i][0]), pairs[i][1])
    return [(f'понятия в {f.n} этажа [{name}] (уверенность {fe/n:.2f}, правил {f.leaves}): {V.txt(f.words)}', f, fe / n, f.E)]

def learn(pairs, tests, P=None, budget=70):
    R = []; same = all(a.shape == b.shape for a, b in pairs); t0 = time.time(); known = library(); jobs = []; HM.clear()
    if same:
        jobs.append(('прямо', pairs, tests, lambda f: f)); s = zrenie.see(pairs, tests)
        if s: jobs.append(('фон = пустота', s[0], s[1], zrenie.back))
    else:
        S = duma.alarm(20, lambda: Z.studio(pairs, tests, 12, 4, 150)) or []; B = [b for _, b in pairs]; n = len(pairs)
        fit = sorted((q for q in S if q[0] and all(x.shape == b.shape for x, b in zip(q[1], B))), key=lambda q: (sum(duma.far(x, b) for x, b in zip(q[1], B)), len(q[0])))
        for p, X in fit[:3]:
            h = Z.comp(p); jobs.append((Z.show(p), [(x, b) for x, b in zip(X, B)], X[n:], lambda f, h=h: (lambda g: (lambda r: None if r is None else f(r))(h(g)))))
    for nm, Q, T, wrap in jobs:
        if time.time() - t0 > budget or any(q[2] == 1 for q in R): break
        try: R += duma.alarm(40, lambda: [(a, wrap(f), fe, E) for a, f, fe, E in study(Q, T, nm, known, LIMIT)])
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    for nm, Q, T, wrap in jobs[:2]:
        if time.time() - t0 > budget or any(q[2] == 1 for q in R): break
        try: R += duma.alarm(30, lambda: [(a, wrap(f), fe, E) for a, f, fe, E in study_floors(Q, T, nm, known)])
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    R.sort(key=lambda q: -q[2]); learn.last = R; box = {}
    for a, f, fe, E in R:
        o = duma.alarm(10, lambda: [uroki.safe(f, t) for t in tests])
        if not o or any(x is None for x in o): continue
        box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a, f, fe))
    return list(box.values())

DEBUG = False; LIMIT = 4.0
