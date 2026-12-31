# Связи Ады: что от чего зависит, что значат числа предметов, где шум и что действительно нужно.
import itertools, time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, duma

# ---------------------------------------------------------------- числа: всё, что в картине можно сосчитать
def numbers(g):
    N = {'высота картины': g.shape[0], 'ширина картины': g.shape[1]}
    bg = zrenie.bg_of(g); q = zrenie.swap(g, bg) if bg else g
    v, k = np.unique(q[q != 0], return_counts=True)
    N['сколько цветов'] = len(v); N['закрашенных клеток'] = int(k.sum())
    if len(v): N['клеток частого цвета'] = int(k.max()); N['клеток редкого цвета'] = int(k.min())
    for c in range(1, 10): N[f'клеток цвета {c}'] = int((q == c).sum())
    for tag, how in (('', (True, True)), (' (пёстрых)', (True, False)), (' (по сторонам)', (False, True))):
        T = [O.Thing(q, p) for p in uroki.comps(q, 0, *how)]
        N['предметов' + tag] = len(T)
        if not T or len(T) > 200: continue
        big = max(T, key=lambda t: t.n); sm = min(T, key=lambda t: t.n); sh = [t.shape for t in T]; cl = [t.col for t in T]
        N.update({'высота большего' + tag: big.h, 'ширина большего' + tag: big.w, 'клеток в большем' + tag: big.n, 'высота меньшего' + tag: sm.h, 'ширина меньшего' + tag: sm.w, 'клеток в меньшем' + tag: sm.n,
                  'разных форм' + tag: len(set(sh)), 'самая частая форма: штук' + tag: max(map(sh.count, sh)), 'предметов частого цвета' + tag: max(map(cl.count, cl)), 'предметов редкого цвета' + tag: min(map(cl.count, cl)),
                  'точек' + tag: sum(t.n == 1 for t in T), 'не точек' + tag: sum(t.n > 1 for t in T), 'касаются края' + tag: sum(t.y0 == 0 or t.x0 == 0 or t.y1 == g.shape[0]-1 or t.x1 == g.shape[1]-1 for t in T)})
        if not tag:
            for c in range(1, 10): N[f'предметов цвета {c}'] = cl.count(c)
            N['дырок всего'] = len(uroki.holes(q)); N['предметов с дыркой'] = sum(bool(uroki.holes(t.pic)) for t in T)
    ys, xs = np.nonzero(q)
    if len(ys): N['высота рамки всего'] = int(ys.max()-ys.min()+1); N['ширина рамки всего'] = int(xs.max()-xs.min()+1)
    N['разных строк'] = len({r.tobytes() for r in g}); N['разных столбцов'] = len({r.tobytes() for r in g.T})
    N['смен цвета вниз'] = max(sum(a != b for a, b in zip(c, c[1:])) for c in g.T.tolist()) + 1; N['смен цвета вправо'] = max(sum(a != b for a, b in zip(r, r[1:])) for r in g.tolist()) + 1
    return N

NM = {}
def numbers_m(g):
    k = g.tobytes() + bytes(g.shape)
    if k not in NM:
        if len(NM) > 800: NM.clear()
        NM[k] = numbers(g)
    return NM[k]

def laws(xs, ys):
    """Чему равно число y? Все простые законы через числа картины, от простых к сложным."""
    out = []
    if len(set(ys)) == 1: out.append((0, f'всегда {ys[0]}', lambda n, c=ys[0]: c))
    K = [k for k in xs[0] if all(k in x for x in xs)]
    for k in K:
        v = [x[k] for x in xs]
        if len(set(v)) == 1 and len(set(ys)) > 1: continue
        for a in (0, 1, -1, 2, -2, 4, -4):
            if all(p + a == y for p, y in zip(v, ys)): out.append((1 + abs(a)*0.3, f'«{k}»' + (f' {a:+d}' if a else ''), lambda n, k=k, a=a: n[k] + a))
        for a in (2, 3, 4, 5):
            if all(p * a == y for p, y in zip(v, ys)): out.append((1.6 + a*0.1, f'«{k}» × {a}', lambda n, k=k, a=a: n[k] * a))
            if all(p == y * a for p, y in zip(v, ys)): out.append((1.6 + a*0.1, f'«{k}» : {a}', lambda n, k=k, a=a: n[k] // a if n[k] % a == 0 else -1))
    if not out and len(set(ys)) > 1:                                          # два числа вместе
        for a, b in itertools.combinations(K, 2):
            p = [x[a] for x in xs]; q = [x[b] for x in xs]
            if all(i * j == y for i, j, y in zip(p, q, ys)): out.append((3, f'«{a}» × «{b}»', lambda n, a=a, b=b: n[a] * n[b]))
            if all(i + j == y for i, j, y in zip(p, q, ys)): out.append((3.2, f'«{a}» + «{b}»', lambda n, a=a, b=b: n[a] + n[b]))
            if all(abs(i - j) == y for i, j, y in zip(p, q, ys)): out.append((3.4, f'|«{a}» − «{b}»|', lambda n, a=a, b=b: abs(n[a] - n[b])))
    return sorted(out, key=lambda q: q[0])

def guess(L, n):
    """Ответ законов на новых числах: простые законы весят больше."""
    w = {}
    for c, _, f in L:
        try: v = int(f(n))
        except KeyError: continue
        w[v] = w.get(v, 0) + 0.4 ** c
    return max(w, key=w.get) if w else None

def size_law(pairs):
    xs = [numbers_m(a) for a, _ in pairs]; Ls = [laws(xs, [b.shape[i] for _, b in pairs]) for i in (0, 1)]
    if not all(Ls): return None
    f = lambda g: tuple(guess(L, numbers_m(g)) for L in Ls); ok = 0
    for i in range(len(pairs)):                                               # честность: угадать размер спрятанного примера
        r = [p for j, p in enumerate(pairs) if j != i]
        if not r: continue
        q = [laws([numbers_m(a) for a, _ in r], [b.shape[d] for _, b in r]) for d in (0, 1)]
        ok += all(q) and tuple(guess(L, numbers_m(pairs[i][0])) for L in q) == pairs[i][1].shape
    return f, ok / len(pairs), Ls

# ---------------------------------------------------------------- что с чем связано (отчёт словами)
def connections(pairs):
    """Для каждого свойства ответа — от чего оно зависит; отдельно — что меняется, но ни на что не влияет."""
    X = [numbers_m(a) for a, _ in pairs]; Y = [numbers_m(b) for _, b in pairs]; rep = {}; used = set()
    for k in Y[0]:
        if not all(k in y for y in Y): continue
        ys = [y[k] for y in Y]
        if len(set(ys)) == 1: continue
        L = laws(X, ys)
        if L: rep[k] = [n for _, n, _ in L[:3]]; used |= {q for q in X[0] if any(f'«{q}»' in n for _, n, _ in L[:3])}
    vary = [k for k in X[0] if all(k in x for x in X) and len({x[k] for x in X}) > 1]
    return {'зависит': rep, 'меняется, но не влияет': [k for k in vary if k not in used]}

# ---------------------------------------------------------------- чистый лист нужного размера
def roles(g):
    """Цвета по ролям: чей это цвет?"""
    bg = zrenie.bg_of(g); q = zrenie.swap(g, bg) if bg else g; r = {}
    if not q.any(): return None
    back = (lambda c: 0 if c == bg else bg if c == 0 else c) if bg else (lambda c: c)
    v, k = np.unique(q[q != 0], return_counts=True); o = np.argsort(-k, kind='stable')
    for i in range(4): r[f'{i+1}-й цвет по числу клеток'] = int(v[o[i]]) if i < len(o) else 0
    T = [O.Thing(q, p) for p in uroki.comps(q, 0, True, True)]
    if len(T) > 150: return {n: back(c) if c else 0 for n, c in r.items()} | {'фон': bg}
    cl = [t.col for t in T]; sh = [t.shape for t in T]; box = [t.h*t.w for t in T]
    r['цвет самого большого'] = T[int(np.argmax([t.n for t in T]))].col; r['цвет самого маленького'] = T[int(np.argmin([t.n for t in T]))].col; r['цвет самой большой рамки'] = T[int(np.argmax(box))].col
    u = sorted(set(cl), key=lambda c: (-cl.count(c), c)); r['цвет, которого больше всего предметов'] = u[0]; r['цвет, которого меньше всего предметов'] = u[-1]
    one = [t.col for t in T if sh.count(t.shape) == 1]; r['цвет единственной формы'] = one[0] if len(one) == 1 else 0
    hol = {t.col for t in T if uroki.holes(t.pic)}; r['цвет предмета с дыркой'] = next(iter(hol)) if len(hol) == 1 else 0
    for n, key in (('верхнего', lambda t: t.y0), ('нижнего', lambda t: -t.y1), ('левого', lambda t: t.x0), ('правого', lambda t: -t.x1)): r['цвет самого ' + n] = min(T, key=key).col
    return {n: back(c) if c else 0 for n, c in r.items()} | {'фон': bg}

def sheet_lens(size, keys):
    def L(g):
        s = size(g)
        if not s or None in s or min(s) < 1 or max(s) > 30: return None
        h, w = s; N = numbers_m(g); R = roles(g)
        if R is None: return None
        yy, xx = np.mgrid[:h, :w]; ex = {}
        H, W = g.shape; ys = (np.arange(h) * H // h + H // (2*h)).clip(0, H-1); xs = (np.arange(w) * W // w + W // (2*w)).clip(0, W-1); main = g[np.ix_(ys, xs)].copy()
        ex['плитка входа'] = g[np.ix_(np.arange(h) % H, np.arange(w) % W)].copy()
        blk = np.zeros((h, w), np.int16); rare = blk.copy()
        for i in range(h):
            for j in range(w):
                b = g[i*H//h:max(i*H//h+1, (i+1)*H//h), j*W//w:max(j*W//w+1, (j+1)*W//w)].ravel(); v, k = np.unique(b[b != 0], return_counts=True)
                if len(v): blk[i, j] = v[k.argmax()]; rare[i, j] = v[k.argmin()]
        ex['главный цвет участка'] = blk; ex['редкий цвет участка'] = rare
        for n, c in R.items(): ex[n] = np.full((h, w), c, np.int16)
        read = yy * w + xx; snake = yy * w + np.where(yy % 2, w-1-xx, xx); col = xx * h + yy
        for k in keys:
            n = N.get(k, 0)
            for nm, m in (('строка', yy), ('столбец', xx), ('место по порядку', read), ('место змейкой', snake), ('место по столбцам', col), ('диагональ', np.where(yy == xx, yy, 99))): ex[f'#{nm} меньше числа «{k}»'] = (m < n).astype(np.int16)
        o = [R[f'{i+1}-й цвет по числу клеток'] for i in range(4)]; line = np.array(o + [0]*30, np.int16)
        ex['цвет номер строки'] = np.repeat(line[:h, None], w, 1); ex['цвет номер столбца'] = np.repeat(line[None, :w], h, 0)
        cnt = sorted((int((g == c).sum()) for c in np.unique(g) if c != zrenie.bg_of(g)), reverse=True) + [0]*30
        ex['#длиннее, чем клеток цвета строки'] = (xx < np.array(cnt[:h])[:, None]).astype(np.int16); ex['#выше, чем клеток цвета столбца'] = (yy < np.array(cnt[:w])[None]).astype(np.int16)
        return main, ex
    return L

def count_keys(pairs, tests, most=26):
    """Нужные числа: меняются от примера к примеру и малы; похожие друг на друга — один раз."""
    X = [numbers_m(a) for a, _ in pairs] + [numbers_m(t) for t in tests]; out = {}; top = max(b.size for _, b in pairs)
    for k in X[0]:
        if not all(k in x for x in X): continue
        v = tuple(x[k] for x in X)
        if len(set(v[:len(pairs)])) > 1 and max(v[:len(pairs)]) <= top and v not in out: out[v] = k
    return list(out.values())[:most]

def learn_numbers(pairs, tests, votes=5):
    s = size_law(pairs)
    if not s: return []
    f, sure, Ls = s
    if any(f(a) != b.shape for a, b in pairs): return []
    L = sheet_lens(f, count_keys(pairs, tests)); nm = ' и '.join(q[0][1] for q in Ls)
    return [(f'числа (размер: {nm}) → {q[0]}', q[1], min(q[2], sure)) for q in V.look_through(pairs, tests, 'чистый лист', L, votes)]

# ---------------------------------------------------------------- шум
def around_mode(g, y, x, bad):
    c = [int(g[a, b]) for dy, dx in V.D8 for a, b in ((y+dy, x+dx),) if 0 <= a < g.shape[0] and 0 <= b < g.shape[1] and not bad[a, b]]
    return max(set(c), key=c.count) if c else 0

def patch(g, bad):
    """Заменить шумные клетки тем, что вокруг, — от краёв пятна внутрь."""
    r = g.copy(); bad = bad.copy()
    for _ in range(12):
        if not bad.any(): break
        pts = [(y, x) for y, x in np.argwhere(bad) if any(0 <= y+dy < g.shape[0] and 0 <= x+dx < g.shape[1] and not bad[y+dy, x+dx] for dy, dx in V.D8)]
        if not pts: return None
        v = [around_mode(r, y, x, bad) for y, x in pts]
        for (y, x), c in zip(pts, v): r[y, x] = c; bad[y, x] = False
    return r

def solid(g, k=2):
    """Клетки, которые входят хотя бы в один сплошной квадрат k×k одного цвета."""
    H, W = g.shape; m = np.zeros(g.shape, bool)
    for y in range(H-k+1):
        for x in range(W-k+1):
            q = g[y:y+k, x:x+k]
            if (q == q[0, 0]).all(): m[y:y+k, x:x+k] = True
    return m

def small_parts(g, n):
    m = np.zeros(g.shape, bool)
    for v in np.unique(g):
        for p in uroki.comps((g == v).astype(np.int16), 0, False, True):
            if len(p) <= n:
                for c in p: m[c] = True
    return m

def noise_color(g):
    """Цвет, который рассыпан мелочью по всей картине."""
    best = None
    for c in np.unique(g[g != 0]).tolist():
        p = uroki.comps((g == c).astype(np.int16), 0, True, True)
        if len(p) >= 5: s = np.mean([len(q) for q in p]); best = min(best or (99, 0), (s, c))
    return best[1] if best and best[0] <= 2.5 else None

def cleaners():
    C = {'убрать крошки (1)': lambda g: patch(g, small_parts(g, 1)), 'убрать крошки (до 2)': lambda g: patch(g, small_parts(g, 2)), 'убрать крошки (до 4)': lambda g: patch(g, small_parts(g, 4)),
         'оставить сплошное 2×2': lambda g: patch(g, ~solid(g, 2)), 'оставить сплошное 3×3': lambda g: patch(g, ~solid(g, 3)),
         'сплошное 2×2, прочее — пусто': lambda g: np.where(solid(g, 2), g, 0).astype(np.int16), 'сплошное 3×3, прочее — пусто': lambda g: np.where(solid(g, 3), g, 0).astype(np.int16)}
    def nc(g, fill):
        c = noise_color(g)
        return None if c is None else (patch(g, g == c) if fill else np.where(g == c, 0, g).astype(np.int16))
    C['закрасить шумный цвет соседями'] = lambda g: nc(g, True); C['стереть шумный цвет'] = lambda g: nc(g, False)
    def holes_in(g):                                                          # шум-дырки: пустые крошки внутри цветного
        b = np.zeros(g.shape, bool)
        for p in uroki.comps((g == 0).astype(np.int16), 0, False, True):
            if len(p) <= 3:
                for c in p: b[c] = True
        return patch(g, b) if b.any() else None
    C['залатать мелкие дырки'] = holes_in
    return C

def squeeze(g):
    """Одинаковые соседние строки и столбцы — один раз."""
    r = g[[i for i in range(len(g)) if i == 0 or not np.array_equal(g[i], g[i-1])]]
    return r[:, [j for j in range(r.shape[1]) if j == 0 or not np.array_equal(r[:, j], r[:, j-1])]].copy()

def drop_empty(g):
    r = g[(g != 0).any(1)]; return r[:, (r != 0).any(0)].copy() if r.size else None

def learn_noise(pairs, tests, P=None, limit=30.0):
    """Почистить данные, затем решать. Чистка годится, только если она одинаково помогает во всех примерах."""
    t0 = time.time(); res = []; seen = {b''.join(a.tobytes() for a, _ in pairs)}
    for n, C in cleaners().items():
        if time.time() - t0 > limit: break
        A = [uroki.safe(C, a) for a, _ in pairs]; T = [uroki.safe(C, t) for t in tests]
        if any(x is None or not x.size for x in A + T) or all(np.array_equal(x, a) for x, (a, _) in zip(A, pairs)): continue
        k = b''.join(x.tobytes() for x in A)
        if k in seen: continue
        seen.add(k); Q = [(x, b) for x, (_, b) in zip(A, pairs)]
        for m, F in (('', lambda g: g), (' → сжать', squeeze), (' → убрать пустые линии', drop_empty), (' → обрезать', lambda g: O.crop_to(g, 'обрезать'))):
            h = lambda g, C=C, F=F: (lambda r: None if r is None else F(r))(C(g))
            if all(uroki.eq(uroki.safe(h, a), b) for a, b in pairs): res.append((f'шум: {n}{m}', h, 1.0))
        if res and res[-1][2] == 1: continue
        for m, F in (('', lambda g: g), (' → сжать', squeeze), (' → убрать пустые линии', drop_empty)):
            Z = [(uroki.safe(F, a), b) for a, b in Q]; Y = [uroki.safe(F, t) for t in T]
            if any(a is None or not a.size for a, _ in Z) or any(y is None or not y.size for y in Y): continue
            if m and all(a.shape == q.shape for (a, _), (q, _) in zip(Z, Q)): continue
            if not m and sum(a.size for a, _ in Z) > 6000: pieces = V.learn_pieces_vote(Z, Y)[:1]; r = [(p, f, 0.5) for p, f in pieces]
            else:
                try: r = V.learn_view(Z, Y, votes=3, P=P, limit=4)[:2]
                except Exception: r = []
                try: r += [(p, f, min(1.0, int(p.rsplit('объяснений: ', 1)[1][:-1]) / 10)) for p, f in V.learn_pieces_vote(Z, Y)[:1]]
                except Exception: pass
            res += [(f'шум: {n}{m} → {p}', lambda g, f=f, F=F, C=C: (lambda x: None if x is None else f(F(x)))(C(g)), fe) for p, f, fe in r if fe > 0]
    return res

# ---------------------------------------------------------------- нужное и лишнее: много независимых объяснений
def learn_needed(pairs, tests, L, name, trees=15, seed=0):
    """Каждому объяснению показать только половину признаков. Верный ответ находят разными путями, случайный — одним."""
    ys = [b.ravel() for _, b in pairs]; y = np.concatenate(ys)
    if len(y) > 2500: return []
    tab = V.table([a for a, _ in pairs], L); cn, qn, C, Q = tab; rng = np.random.default_rng(seed)
    subs = [(np.sort(rng.permutation(len(cn))[:max(3, len(cn)//2)]), np.sort(rng.permutation(len(qn))[:max(3, len(qn)//2)])) for _ in range(trees)]
    def grow(rows, s):
        c, q = s; c = np.union1d(c, [0])                                      # саму клетку видно всегда
        return (V.fit(([cn[i] for i in c], [qn[i] for i in q], C[rows][:, c], Q[rows][:, q]), y[rows], L))
    def vote(rows, gs, m):
        box = {}
        for s in subs[:m]:
            r = grow(rows, s)
            if not r: continue
            o = [uroki.safe(r[0], g) for g in gs]
            if any(x is None for x in o): continue
            k = b''.join(x.tobytes() for x in o); e = box.setdefault(k, [0, r, o]); e[0] += 1 / r[1]
        return sorted(box.values(), key=lambda e: -e[0])
    B = vote(np.arange(len(y)), tests, trees)
    if not B: return []
    fe = 0; cut = np.cumsum([0] + [len(q) for q in ys])
    for i in range(len(pairs) if len(pairs) > 1 else 0):
        rows = np.concatenate([np.arange(0, cut[i]), np.arange(cut[i+1], len(y))]); b = vote(rows, [pairs[i][0]], 7); fe += bool(b) and np.array_equal(b[0][2][0], pairs[i][1])
    tot = sum(e[0] for e in B)
    return [(f'нужное [{name}] (уверенность {fe/len(pairs):.2f}, согласие {e[0]/tot:.2f}): {V.txt(e[1][2])}', e[1][0], fe / len(pairs)) for e in B[:2]]

def learn(pairs, tests, P=None):
    R = []; same = all(a.shape == b.shape for a, b in pairs)
    def attempt(f, sec=25):
        try: R.extend(q[:3] for q in duma.alarm(sec, f))
        except Exception as e:
            if DEBUG: import traceback; traceback.print_exc()
    attempt(lambda: learn_noise(pairs, tests, P), 40)
    if same:
        views = [('', pairs, tests, lambda f: f)]; s = zrenie.see(pairs, tests)
        if s: views.insert(0, (', фон = пустота', s[0], s[1], zrenie.back))
        for vn, X, T, wrap in views:
            attempt(lambda: [(n, wrap(f), fe) for n, f, fe in learn_needed(X, T, duma.world_lens(duma.common([a for a, _ in X] + list(T))), 'весь мир' + vn)], 30)
    else: attempt(lambda: learn_numbers(pairs, tests))
    box = {}
    for n, f, fe in R:
        o = duma.alarm(15, lambda: [uroki.safe(f, t) for t in tests])
        if not o or any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, [0, n, f, fe]); q[0] += 1
        if fe > q[3]: q[1:] = [n, f, fe]
    return [(n, f, fe) for c, n, f, fe in sorted(box.values(), key=lambda q: (-q[3], -q[0]))]

DEBUG = False
