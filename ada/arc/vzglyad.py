# Взгляд из клетки: Ада сама выводит правила из того, что «видит» каждая клетка.
# Видеть: признаки-цвета (что видно в 8 сторонах, в зеркальном месте, у соседей) и признаки-положения
#   (внутри/снаружи, размер своего куска, чётность, край).
# Правило-лист: «клетка берёт цвет, который видит в признаке k» (или постоянный цвет). Поэтому правило
#   переносится на новые цвета. Дерево растёт, пока все клетки примеров не объяснены.
# Чувствовать: спрятать один пример, выучить на остальных и угадать спрятанный — честная уверенность.
import numpy as np
import uroki

D8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
NAMES = ['вверху', 'внизу', 'слева', 'справа', 'вверху-слева', 'вверху-справа', 'внизу-слева', 'внизу-справа']

def shift(g, dy, dx, fill=-1):
    H, W = g.shape; r = np.full((H, W), fill, np.int16)
    ys, yd = (slice(max(0, dy), H + min(0, dy)), slice(max(0, -dy), H + min(0, -dy)))
    xs, xd = (slice(max(0, dx), W + min(0, dx)), slice(max(0, -dx), W + min(0, -dx)))
    if abs(dy) < H and abs(dx) < W: r[yd, xd] = g[ys, xs]
    return r

def rays(g, d):
    """Первый цвет, который клетка видит в сторону d, и расстояние до него (0/99 — ничего не видно)."""
    H, W = g.shape; c = np.zeros((H, W), np.int16); dist = np.full((H, W), 99, np.int16)
    yo = range(H) if d[0] <= 0 else range(H-1, -1, -1); xo = range(W) if d[1] <= 0 else range(W-1, -1, -1)
    for y in yo:
        for x in xo:
            a, b = y + d[0], x + d[1]
            if 0 <= a < H and 0 <= b < W:
                if g[a, b]: c[y, x] = g[a, b]; dist[y, x] = 1
                else: c[y, x] = c[a, b]; dist[y, x] = min(99, dist[a, b] + 1)
    return c, dist

WIDE = True

def beyond(g, d):
    """Второй по счёту другой цвет в сторону d."""
    H, W = g.shape; r = np.zeros((H, W), np.int16)
    for y in range(H):
        for x in range(W):
            a, b, first = y + d[0], x + d[1], 0
            while 0 <= a < H and 0 <= b < W:
                if g[a, b]:
                    if not first: first = g[a, b]
                    elif g[a, b] != first: r[y, x] = g[a, b]; break
                a += d[0]; b += d[1]
    return r

def vision(g):
    """C — признаки-цвета, Q — признаки-положения."""
    H, W = g.shape; C = {'сама клетка': g}; Q = {}
    R = []
    for d, n in zip(D8, NAMES):
        C[f'сосед {n}'] = shift(g, *d); c, ds = rays(g, d); C[f'видно {n}'] = c; R.append(c)
        Q[f'близко {n}'] = np.minimum(ds, 3)
    for i, j, n in ((0, 1, 'сверху и снизу'), (2, 3, 'слева и справа'), (4, 7, 'по диагонали \\'), (5, 6, 'по диагонали /')):
        Q[f'один цвет {n}'] = ((R[i] == R[j]) & (R[i] != 0)).astype(np.int16)
    Q['сколько сторон видно'] = sum((r != 0).astype(np.int16) for r in R[:4])
    C['зеркало лево-право'] = g[:, ::-1]; C['зеркало верх-низ'] = g[::-1]; C['напротив через центр'] = g[::-1, ::-1]
    if H == W: C['через диагональ'] = g.T; C['через другую диагональ'] = g[::-1, ::-1].T
    v, n = np.unique(g[g != 0], return_counts=True)
    C['частый цвет'] = np.full((H, W), v[n.argmax()] if len(v) else 0, np.int16)
    C['редкий цвет'] = np.full((H, W), v[n.argmin()] if len(v) else 0, np.int16)
    for nm, G, T in (('строки', g, False), ('столбца', g.T, True)):
        f = np.zeros(G.shape, np.int16); l = f.copy(); k = f.copy(); full = f.copy()
        for i, row in enumerate(G):
            nz = row[row != 0]
            if len(nz): f[i] = nz[0]; l[i] = nz[-1]
            k[i] = min(len(set(nz.tolist())), 3); full[i] = 0 if not len(nz) else (2 if len(nz) == len(row) else 1)
        for nn, m, dst in ((f'первый цвет {nm}', f, C), (f'последний цвет {nm}', l, C), (f'цветов в {nm}', k, Q), (f'заполненность {nm}', full, Q)):
            dst[nn] = m.T if T else m
    yy, xx = np.mgrid[:H, :W]
    for m in (2, 3):
        Q[f'строка mod {m}'] = yy % m; Q[f'столбец mod {m}'] = xx % m; Q[f'сумма mod {m}'] = (yy + xx) % m
    Q['до края'] = np.minimum(np.minimum(np.minimum(yy, H-1-yy), np.minimum(xx, W-1-xx)), 3)
    Q['соседей 4'] = sum((shift(g, *d, fill=0) != 0).astype(np.int16) for d in D8[:4])
    Q['соседей 8'] = sum((shift(g, *d, fill=0) != 0).astype(np.int16) for d in D8)
    # свой кусок
    for diag, tag in ((False, ''), (True, ' (с углами)')):
        ps = uroki.comps(g, 0, diag, True)
        big = max((len(p) for p in ps), default=0); sm = min((len(p) for p in ps), default=0)
        z = lambda: np.zeros((H, W), np.int16)
        S, B, M, E, RR = z(), z(), z(), z(), z()
        for p in ps:
            ys, xs = zip(*p); i = (np.array(ys), np.array(xs))
            S[i] = min(len(p), 30); B[i] = len(p) == big; M[i] = len(p) == sm
            E[i] = min(ys) == 0 or min(xs) == 0 or max(ys) == H-1 or max(xs) == W-1
            RR[i] = (max(ys)-min(ys)+1) * (max(xs)-min(xs)+1) == len(p)
        for n, m in (('размер куска', S), ('кусок самый большой', B), ('кусок самый маленький', M), ('кусок у края', E), ('кусок — прямоугольник', RR)): Q[n + tag] = m
    # пустота: внутри или снаружи, размер, цвет стенок
    IN, HS, WC = np.zeros((H, W), np.int16), np.zeros((H, W), np.int16), np.zeros((H, W), np.int16)
    for p in uroki.comps((g == 0).astype(np.int16), 0, False, True):
        ys, xs = zip(*p); i = (np.array(ys), np.array(xs))
        if min(ys) > 0 and min(xs) > 0 and max(ys) < H-1 and max(xs) < W-1:
            IN[i] = 1; HS[i] = min(len(p), 30)
            w = {int(g[a+dy, b+dx]) for a, b in p for dy, dx in D8[:4]} - {0}
            if len(w) == 1: WC[i] = w.pop()
    if WIDE:
        # пёстрые куски: место клетки внутри, цвета куска
        z = lambda: np.zeros((H, W), np.int16)
        top, bot, lft, rgt, nc, ns, odd, main_, big2, same = (z() for _ in range(10))
        ps = uroki.comps(g, 0, True, False); mx = max((len(p) for p in ps), default=0)
        shp = []
        for p in ps:
            ys, xs = zip(*p); shp.append(frozenset((a-min(ys), b-min(xs)) for a, b in p))
        for p, sh_ in zip(ps, shp):
            ys, xs = zip(*p); i = (np.array(ys), np.array(xs)); y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
            top[i] = np.minimum(i[0]-y0, 4); bot[i] = np.minimum(y1-i[0], 4); lft[i] = np.minimum(i[1]-x0, 4); rgt[i] = np.minimum(x1-i[1], 4)
            v_, n_ = np.unique(g[i], return_counts=True); nc[i] = len(v_); ns[i] = min(len(p), 30); main_[i] = v_[n_.argmax()]; odd[i] = v_[n_.argmin()]
            big2[i] = len(p) == mx; same[i] = min(shp.count(sh_), 4)
        for n, m in (('от верха куска', top), ('от низа куска', bot), ('от левого края куска', lft), ('от правого края куска', rgt), ('цветов в куске', nc),
                     ('размер пёстрого куска', ns), ('пёстрый кусок самый большой', big2), ('таких же форм', same)): Q[n] = m
        C['главный цвет куска'] = main_; C['редкий цвет куска'] = odd
        for c in np.unique(g):
            if c: Q[f'в строке есть {c}'] = np.repeat((g == c).any(1)[:, None], W, 1).astype(np.int16); Q[f'в столбце есть {c}'] = np.repeat((g == c).any(0)[None], H, 0).astype(np.int16)
        for d, n, r in zip(D8[:4], NAMES, R):                                  # что видно ЗА первым предметом
            C[f'за предметом {n}'] = beyond(g, d)
    Q['внутри'] = IN; Q['размер дыры'] = HS; C['цвет стенок'] = WC
    return C, Q

def seen_through(L, g):
    """Посмотреть через линзу L: главная картинка + дополнительные (вторая половина, плитка и т. п.)."""
    v = L(g)
    if v is None: return None
    main, extra = v
    if main.size == 0 or main.shape[0] > 30 or main.shape[1] > 30: return None
    C, Q = vision(main.astype(np.int16))
    for n, m in extra.items():
        if n.startswith('#'): Q[n[1:]] = m
        else:
            C[n] = m.astype(np.int16); Q[f'{n}: то же, что главная'] = (m == main).astype(np.int16)
    return main.shape, C, Q

def table(gs, L):
    V = [seen_through(L, g) for g in gs]
    names_q = [n for v in V for n in v[2] if ' есть ' in n]
    for v in V:
        for n in names_q: v[2].setdefault(n, np.zeros(v[0], np.int16))
    cn = [n for n in V[0][1] if all(n in v[1] for v in V)]; qn = [n for n in V[0][2] if all(n in v[2] for v in V)]
    C = np.concatenate([np.stack([v[1][n].ravel() for n in cn], 1) for v in V]).astype(np.int16)
    Q = np.concatenate([np.stack([v[2][n].ravel() for n in qn], 1) for v in V]).astype(np.int16)
    return cn, qn, C, Q

def grow(C, Q, y, cn, qn, pen, max_leaves=12, draft=False):
    """Жадное дерево. Ошибка узла = сколько клеток не объяснено лучшим «возьми цвет, который видишь»."""
    X = np.concatenate([C, Q], 1); names = cn + qn
    tests = [(j, v) for j in range(X.shape[1]) for v in np.unique(X[:, j]).tolist()]
    B = np.stack([X[:, j] == v for j, v in tests], 1)                       # клетки × вопросы
    K = np.concatenate([np.stack([y == c for c in range(10)], 1), C == y[:, None]], 1)  # клетки × ответы
    cost = np.concatenate([np.full(10, 0.02), np.full(C.shape[1], 0.01)])   # при равенстве — копия вместо постоянного
    Bf = B.astype(np.float32); Kf = K.astype(np.float32)
    leaves = [1]
    def node(idx, depth):
        hit = Kf[idx].sum(0); best = int(np.argmax(hit - cost))
        if hit[best] == len(idx): return ('лист', best)
        if depth > 7 or leaves[0] >= max_leaves: return ('лист', best) if draft else None
        yes = Bf[idx].T @ Kf[idx]                                           # вопросы × ответы
        ny = Bf[idx].sum(0); err = (ny - yes.max(1)) + ((len(idx) - ny) - (hit[None] - yes).max(1))
        err = np.where((ny == 0) | (ny == len(idx)), 1e9, err + pen)
        q = int(np.argmin(err))
        if err[q] >= 1e8: return ('лист', best) if draft else None
        leaves[0] += 1
        a = node(idx[B[idx, q]], depth + 1)
        if a is None: return None
        b = node(idx[~B[idx, q]], depth + 1)
        return None if b is None else ('если', tests[q], a, b)
    t = node(np.arange(len(y)), 0)
    return (t, leaves[0], names) if t else None

def apply_tree(tree, cn, qn, g, L):
    V = seen_through(L, g)
    if V is not None:
        for n in qn:
            if ' есть ' in n: V[2].setdefault(n, np.zeros(V[0], np.int16))
    if V is None or any(n not in V[1] for n in cn) or any(n not in V[2] for n in qn): return None
    C = np.stack([V[1][n].ravel() for n in cn], 1); Q = np.stack([V[2][n].ravel() for n in qn], 1); X = np.concatenate([C, Q], 1)
    r = np.zeros(len(X), np.int16)
    def go(t, idx):
        if not len(idx): return
        if t[0] == 'лист': r[idx] = t[1] if t[1] < 10 else C[idx, t[1]-10]; return
        j, v = t[1]; m = X[idx, j] == v; go(t[2], idx[m]); go(t[3], idx[~m])
    go(tree, np.arange(len(X)))
    return None if (r < 0).any() else r.reshape(V[0])

def words(t, cn, names):
    if t[0] == 'лист': return f'цвет {t[1]}' if t[1] < 10 else f'возьми «{cn[t[1]-10]}»'
    return f'если «{names[t[1][0]]}» = {t[1][1]}: {words(t[2], cn, names)}; иначе {words(t[3], cn, names)}'

def fit(tab, y, L, seed=None):
    cn, qn, C, Q = tab
    n = sum(len(np.unique(C[:, j])) for j in range(C.shape[1])) + sum(len(np.unique(Q[:, j])) for j in range(Q.shape[1]))
    # разный «характер»: немного меняем, какие вопросы кажутся привлекательнее
    pen = np.zeros(n) if seed is None else np.random.default_rng(seed).random(n) * 3
    r = grow(C, Q, y, cn, qn, pen)
    if not r: return None
    t, k, names = r
    return (lambda g: apply_tree(t, cn, qn, g, L)), k, words(t, cn, names)

def lenses(pairs, P):
    """Линзы, через которые картинка становится того же размера, что ответ."""
    import zrenie
    out = []; fitsz = lambda L: all((lambda v: v is not None and v[0].shape == b.shape)(L(a)) for a, b in pairs)
    def lens(n, L):
        try:
            if fitsz(L): out.append((n, L))
        except Exception: pass
    lens('прямо', lambda g: (g, {}))
    a0, b0 = pairs[0]
    if not all(a.shape == b.shape for a, b in pairs):
        for kind in uroki.split(a0):                                         # половины и панели — все сразу
            def L(g, kind=kind):
                p = uroki.split(g).get(kind)
                return None if not p or len({q.shape for q in p}) != 1 else (p[0], {f'панель {i+2}': q for i, q in enumerate(p[1:])})
            lens(f'панели «{kind}»', L)
        ky, kx = b0.shape[0] // a0.shape[0], b0.shape[1] // a0.shape[1]
        if ky >= 1 and kx >= 1 and ky * kx > 1:                              # увеличение и плитка одновременно
            def L(g):
                h, w = g.shape; big = np.kron(g, np.ones((ky, kx), np.int16)); tile = np.tile(g, (ky, kx))
                yy, xx = np.mgrid[:h*ky, :w*kx]
                return big, {'плитка': tile, 'плитка-зеркало': np.block([[g[::(-1)**i, ::(-1)**j] for j in range(kx)] for i in range(ky)]),
                             '#ряд копии': yy // h, '#столбец копии': xx // w}
            lens('увеличение и плитка', L)
        def L(g):                                                             # ячейка сетки → одна клетка
            r = uroki.cells_grid(g)
            if not r: return None
            s_, X = r; f = [[uroki.cell_feats(c, s_) for c in row] for row in X]
            n = np.array([[q['сколько меток'] for q in row] for row in f])
            return (np.array([[q['главный цвет'] or 0 for q in row] for row in f], np.int16),
                    {'#меток в ячейке': np.minimum(n, 30), '#больше всех меток': (n == n.max()).astype(int), '#меньше всех меток': (n == n.min()).astype(int)})
        lens('ячейки сетки', L)
        for n, p in P.items():
            if n != 'id': lens(f'действие {n}', lambda g, p=p: (lambda r: None if r is None else (r, {}))(uroki.safe(p, g)))
    # тот же взгляд, но цвет фона считается пустотой
    if any(zrenie.bg_of(a) for a, _ in pairs):
        for n, L in list(out)[:3]:
            out.append((n + ', фон = пустота', ('фон', L)))
    return out

def look_through(pairs, tests, name, L, votes, remake=None):
    import zrenie
    wrap = lambda f: f
    if isinstance(L, tuple):                                                  # фон → пустота, а в конце обратно
        s = zrenie.see(pairs, tests)
        if not s: return []
        pairs, L, wrap = s[0], L[1], zrenie.back
    ys = [b.ravel() for _, b in pairs]
    if sum(len(y) for y in ys) > 9000: return []
    tab = table([a for a, _ in pairs], L); y = np.concatenate(ys)
    main = fit(tab, y, L)
    if not main: return []
    feel = 0
    if len(pairs) > 1:
        cut = np.cumsum([0] + [len(q) for q in ys])
        for i in range(len(pairs)):
            m = np.ones(len(y), bool); m[cut[i]:cut[i+1]] = False
            if remake:                                                       # черновик тоже учится без спрятанного примера
                rest = pairs[:i] + pairs[i+1:]; Li = remake(rest)
                f = fit(table([a for a, _ in rest], Li), y[m], Li) if Li else None
            else: f = fit((tab[0], tab[1], tab[2][m], tab[3][m]), y[m], L)
            p = f[0](pairs[i][0]) if f else None
            feel += p is not None and np.array_equal(p, pairs[i][1])
        feel /= len(pairs)
    box = {}
    for sd in [None] + list(range(votes - 1)):
        m = main if sd is None else fit(tab, y, L, sd)
        if not m: continue
        f = wrap(m[0]); o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); w = 1.0 / m[1]
        if k in box: box[k][0] += w
        else: box[k] = [w, m, f]
    return [(f'взгляд [{name}] (уверенность {feel:.2f}, правил {m[1]}): {txt(m[2])}', f, feel, w, m[1], k) for k, (w, m, f) in box.items()]

AUG = {'зеркало': [lambda q: q[:, ::-1]], 'переворот': [lambda q: q[::-1]], 'диагональ': [lambda q: q.T],
       'все повороты': [lambda q, k=k, m=m: (np.rot90(q, k)[:, ::-1] if m else np.rot90(q, k)) for k in range(4) for m in (0, 1) if k or m]}

def recolor(pairs, seed):
    """Те же примеры в других цветах: меняются только цвета, которые не одинаковы во всех примерах."""
    const = set.intersection(*[set(np.unique(a).tolist()) | set(np.unique(b).tolist()) for a, b in pairs]) | {0}
    free = [c for c in range(1, 10) if c not in const]
    if len(free) < 2: return None
    p = np.arange(10); p[free] = np.random.default_rng(seed).permutation(free)
    return [(p[a].astype(np.int16), p[b].astype(np.int16)) for a, b in pairs]

def look_turned(pairs, tests, L=lambda g: (g, {})):
    """Настоящее правило переживает поворот, зеркало и смену цветов: учиться на примерах и их двойниках."""
    def twins(P, nm):
        if nm == 'другие цвета': 
            r = [recolor(P, 0), recolor(P, 1)]
            return None if r[0] is None else P + r[0] + r[1]
        return P + [(T(a).copy(), T(b).copy()) for T in AUG[nm] for a, b in P]
    out = []
    for nm in list(AUG) + ['другие цвета']:
        X = twins(pairs, nm)
        if X is None or sum(b.size for _, b in X) > 12000: continue
        f = fit(table([a for a, _ in X], L), np.concatenate([b.ravel() for _, b in X]), L)
        if not f: continue
        feel = 0
        for i in range(len(pairs)):
            Y = twins(pairs[:i] + pairs[i+1:], nm) if len(pairs) > 1 else None
            if not Y: continue
            q = fit(table([a for a, _ in Y], L), np.concatenate([b.ravel() for _, b in Y]), L); p = q[0](pairs[i][0]) if q else None
            feel += p is not None and np.array_equal(p, pairs[i][1])
        o = [uroki.safe(f[0], t) for t in tests]
        if any(x is None for x in o): continue
        out.append((f'взгляд [{nm}] (уверенность {feel/len(pairs):.2f}, правил {f[1]}): {txt(f[2])}', f[0], feel / len(pairs), 2.0 / f[1], f[1], b''.join(x.tobytes() + bytes(x.shape) for x in o)))
    return out

def learn_view(pairs, tests, votes=9, P=None, limit=8.0):
    """Посмотреть через все подходящие линзы; ответы — по чувству уверенности, потом по голосам, потом по простоте."""
    import time
    t0 = time.time(); res = []; seen = set()
    for n, L in lenses(pairs, P or {}):
        if time.time() - t0 > limit: break
        try: 
            if not isinstance(L, tuple):                                      # одинаковые линзы не смотреть дважды
                k = b''.join(L(a)[0].tobytes() for a, _ in pairs) + n.split(' ')[0].encode()
                if k in seen: continue
                seen.add(k)
            res += look_through(pairs, tests, n, L, votes)
        except Exception: continue
    if all(a.shape == b.shape for a, b in pairs) and time.time() - t0 < limit:
        try: res += look_turned(pairs, tests)
        except Exception: pass
    if P and not any(r[2] == 1 for r in res) and all(a.shape == b.shape for a, b in pairs) and time.time() - t0 < limit:
        good = []; seen_p = set()                                             # какие действия дают картинку того же размера и что-то новое
        for n, p in P.items():
            o = [uroki.safe(p, a) for a, _ in pairs] + [uroki.safe(p, t) for t in tests]
            if any(x is None or x.shape != a.shape for x, a in zip(o, [a for a, _ in pairs] + list(tests))): continue
            k = b''.join(x.tobytes() for x in o)
            if n != 'id' and k not in seen_p: seen_p.add(k); good.append((n, p))
        def LP(g):
            ex = {}
            for n, p in good:
                x = uroki.safe(p, g)
                if x is None or x.shape != g.shape: return None
                ex[f'после «{n}»'] = x
            return g, ex
        try: res += look_through(pairs, tests, 'прямо и после действий', LP, 5)
        except Exception: pass
    if not any(r[2] == 1 for r in res):
        for n, L in lenses(pairs, P or {})[:6]:
            if time.time() - t0 > limit: break
            if isinstance(L, tuple): continue
            try:
                L2 = second_look(L, pairs)
                if L2: res += look_through(pairs, tests, n + ', второй взгляд', L2, 3, remake=lambda q, L=L: second_look(L, q))
            except Exception: continue
    V = {}
    for r in res:
        if r[2] == 1 or not any(q[2] == 1 for q in res): V[r[5]] = V.get(r[5], 0) + r[3]
    res.sort(key=lambda r: (-r[2], 'второй взгляд' in r[0], -V.get(r[5], 0))); out = []; ks = set()
    for r in res:
        if r[5] in ks: continue
        ks.add(r[5]); out.append(r[:3])
    return out

def second_look(L, pairs):
    """Подумать ещё раз: сначала черновик (короткое неточное дерево), потом взгляд на вход И на черновик вместе."""
    ys = [b.ravel() for _, b in pairs]; y = np.concatenate(ys); tab = table([a for a, _ in pairs], L); cn, qn, C, Q = tab
    n = sum(len(np.unique(C[:, j])) for j in range(C.shape[1])) + sum(len(np.unique(Q[:, j])) for j in range(Q.shape[1]))
    r = grow(C, Q, y, cn, qn, np.zeros(n), 4, True)
    if not r: return None
    def L2(g):
        v = L(g)
        if v is None: return None
        d = apply_tree(r[0], cn, qn, g, L)
        if d is None: return None
        C2, Q2 = vision(d); ex = dict(v[1])
        ex.update({'черновик: ' + k: m for k, m in C2.items()}); ex.update({'#черновик: ' + k: m for k, m in Q2.items()})
        return v[0], ex
    return L2

# ---------------------------------------------------------------- взгляд на куски: какой из них — ответ
def pieces(g):
    """Все «вещи», которые можно вырезать: куски, панели, ячейки, рамки цветов."""
    import zrenie
    out = {}
    def crops(G, tag):
        for diag in (False, True):
            for mono in (False, True):
                r = []
                for p in uroki.comps(G, 0, diag, mono):
                    ys, xs = zip(*p); y0, y1, x0, x1 = min(ys), max(ys)+1, min(xs), max(xs)+1
                    only = np.zeros((y1-y0, x1-x0), np.int16)
                    for a, b in p: only[a-y0, b-x0] = G[a, b]
                    r.append((g[y0:y1, x0:x1], only, y0, x0, len(p)))
                if 1 < len(r) <= 40: out[f'куски{tag}{" с углами" if diag else ""}{" одного цвета" if mono else ""}'] = r
    crops(g, '')
    c = zrenie.bg_of(g)
    if c: crops(zrenie.swap(g, c), ' (фон = пустота)')
    for k, ps in uroki.split(g).items(): out[f'панели «{k}»'] = [(p, p, i, i, int((p != 0).sum())) for i, p in enumerate(ps)]
    r = uroki.cells_grid(g)
    if r: out['ячейки'] = [(c, c, i, j, int((c != 0).sum())) for i, row in enumerate(r[1]) for j, c in enumerate(row)]
    bx = []
    for c in np.unique(g):
        ys, xs = np.nonzero(g == c); q = g[ys.min():ys.max()+1, xs.min():xs.max()+1]
        bx.append((q, np.where(q == c, q, 0), ys.min(), xs.min(), len(ys)))
    if len(bx) > 1: out['рамки цветов'] = bx
    return out

def piece_marks(r):
    """Оценки каждой вещи; ответ ищем как самую-самую или единственную по какой-то оценке."""
    F = {}
    key = [o.tobytes() + bytes(o.shape) for _, o, *_ in r]; sh = [(o != 0).tobytes() + bytes(o.shape) for _, o, *_ in r]
    rows = []
    for (c, o, y, x, n) in r:
        h, w = c.shape; col = np.unique(c[c != 0]); sym = lambda q: int(np.array_equal(q, q[:, ::-1])) + int(np.array_equal(q, q[::-1]))
        hol = uroki.holes(o)
        d = {'клеток': n, 'площадь': h*w, 'высота': h, 'ширина': w, 'цветов': len(col), 'плотность': round(n / (h*w), 3), 'симметрия': sym(o),
             'симметрия с содержимым': sym(c), 'дыр': len(hol), 'верх': y, 'лево': x, 'пустых клеток': int((c == 0).sum()), 'кусков внутри': len(uroki.comps(c, 0, True, True)),
             'квадрат': int(h == w)}
        for k in range(1, 10): d[f'клеток цвета {k}'] = int((c == k).sum())
        rows.append(d)
    for i, d in enumerate(rows):
        d['таких же'] = key.count(key[i]); d['такой же формы'] = sh.count(sh[i])
        cs = set(np.unique(r[i][1]).tolist()) - {0}
        d['кусков с этим цветом'] = sum(bool(cs & set(np.unique(q[1]).tolist())) for q in r)
    return rows

def pick(r, m, how):
    v = [d[m] for d in piece_marks(r)]
    if how == 'единственный': idx = [i for i, a in enumerate(v) if v.count(a) == 1]
    else:
        t = {'самый большой': max(v), 'самый маленький': min(v), 'второй': sorted(set(v))[-2] if len(set(v)) > 1 else None}[how]; idx = [i for i, a in enumerate(v) if a == t]
    ans = {r[i][0].tobytes() + r[i][1].tobytes() + bytes(r[i][0].shape): i for i in idx}   # одинаковые вещи — один ответ
    return next(iter(ans.values())) if len(ans) == 1 else None

ASK = ['клеток', 'площадь', 'высота', 'ширина', 'цветов', 'плотность', 'симметрия', 'симметрия с содержимым', 'дыр', 'верх', 'лево', 'пустых клеток',
       'кусков внутри', 'квадрат', 'таких же', 'такой же формы', 'кусков с этим цветом'] + [f'клеток цвета {k}' for k in range(1, 10)]
FIN = {'': lambda q: q, ', отражён лево-право': lambda q: q[:, ::-1], ', отражён верх-низ': lambda q: q[::-1], ', повёрнут на 180': lambda q: q[::-1, ::-1],
       ', повёрнут на 90': lambda q: np.rot90(q, -1), ', повёрнут на 270': lambda q: np.rot90(q), ', перевёрнут по диагонали': lambda q: q.T}

def learn_pieces(pairs):
    PP = [pieces(a) for a, _ in pairs]; out = []
    for kind in PP[0]:
        if not all(kind in p for p in PP): continue
        for part, pn in ((0, 'с содержимым'), (1, 'только сам')):
            for fn, F in FIN.items():
                if not all(any(uroki.eq(F(q[part]), b) for q in p[kind]) for p, (_, b) in zip(PP, pairs)): continue
                for m in ASK:
                    for how in ('самый большой', 'самый маленький', 'единственный', 'второй'):
                        def f(g, kind=kind, part=part, F=F, m=m, how=how):
                            r = pieces(g).get(kind)
                            i = pick(r, m, how) if r else None
                            return None if i is None else F(r[i][part]).astype(np.int16).copy()
                        if uroki.fits(f, pairs): out.append((f'взгляд на {kind}: ответ — {how} по «{m}» ({pn}{fn})', f))
    return out

def learn_pieces_vote(pairs, tests):
    """Голосование: сколько разных объяснений ведут к одному ответу — столько и уверенности."""
    box = {}
    for n, f in learn_pieces(pairs):
        o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); box.setdefault(k, []).append((n, f))
    return [(v[0][0] + f' [объяснений: {len(v)}]', v[0][1]) for v in sorted(box.values(), key=lambda v: -len(v))]

def txt(s): return s if len(s) < 220 else s[:220] + '…'
