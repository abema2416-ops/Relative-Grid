# Дума Ады: держать сколько угодно предметов, видеть все связи между ними, думать на сколько угодно шагов.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, ruka

SYM = [lambda q: q, lambda q: q[:, ::-1], lambda q: q[::-1], lambda q: q[::-1, ::-1], lambda q: q.T, lambda q: np.rot90(q), lambda q: np.rot90(q, -1), lambda q: q[::-1, ::-1].T]

# ---------------------------------------------------------------- связи между предметами (каждая — воображаемая картинка)
def over(g, new, only_empty=True):
    return np.where((g == 0) & (new != 0), new, g).astype(np.int16) if only_empty else np.where(new != 0, new, g).astype(np.int16)

def fall_all(S, d):
    """Все предметы падают в сторону d кучей: каждый ложится на край или на уже упавших."""
    r = np.zeros_like(S.g); T = sorted(S.things, key=lambda t: -(t.y1 if d == (1, 0) else -t.y0 if d == (-1, 0) else t.x1 if d == (0, 1) else -t.x0))
    for t in T:
        k = 0
        while all(0 <= a+d[0]*(k+1) < S.H and 0 <= b+d[1]*(k+1) < S.W and r[a+d[0]*(k+1), b+d[1]*(k+1)] == 0 for a, b in t.cells): k += 1
        for a, b in t.cells: r[a+d[0]*k, b+d[1]*k] = S.g[a, b]
    return r

def sand(g, d):
    G = g if d[0] else g.T; r = np.zeros_like(G)
    for x in range(G.shape[1]):
        c = G[:, x]; c = c[c != 0]
        if len(c):
            if sum(d) > 0: r[-len(c):, x] = c
            else: r[:len(c), x] = c
    return (r if d[0] else r.T).copy()

def between(S):
    """Что лежит между любыми двумя предметами, которые «смотрят» друг на друга."""
    z = lambda: np.zeros_like(S.g); same, diff, first, mid, cnt = z(), z(), z(), z(), z(); T = S.things
    for i, a in enumerate(T):
        for j, b in enumerate(T):
            if i == j: continue
            for ax in (0, 1):
                a0, a1, b0, b1, p1, q0 = (a.y0, a.y1, b.y0, b.y1, a.x1, b.x0) if ax == 0 else (a.x0, a.x1, b.x0, b.x1, a.y1, b.y0)
                lo, hi = max(a0, b0), min(a1, b1)
                if lo > hi or q0 <= p1 + 1: continue
                R = (slice(lo, hi+1), slice(p1+1, q0)) if ax == 0 else (slice(p1+1, q0), slice(lo, hi+1))
                if S.g[R].any(): continue
                (same if a.col == b.col else diff)[R] = a.col; first[R] = a.col; cnt[R] += 1
                if (hi - lo) % 2 == 0:
                    m = (lo+hi)//2; mid[(slice(m, m+1), slice(p1+1, q0)) if ax == 0 else (slice(p1+1, q0), slice(m, m+1))] = a.col
    return {'между предметами одного цвета': same, 'между разными': diff, 'между любыми': first, 'дорожка по середине': mid, '#сколько пар по сторонам': np.minimum(cnt, 4)}

def groups(g):
    """Все клетки одного цвета как одна группа: её рамка и заполнение."""
    r = np.zeros_like(g); e = r.copy()
    for c in sorted(np.unique(g[g != 0]).tolist(), key=lambda c: -int((g == c).sum())):
        ys, xs = np.nonzero(g == c); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        r[y0:y1+1, x0:x1+1] = c; e[y0, x0:x1+1] = c; e[y1, x0:x1+1] = c; e[y0:y1+1, x0] = c; e[y0:y1+1, x1] = c
    return {'рамка группы: заполнить': r, 'рамка группы: край': e}

def repeat_sample(g, S):
    """Повторить образец: пёстрый предмет узнаётся по своим меткам в других местах (в любом повороте и масштабе)."""
    out = g.copy(); own = g.copy(); H, W = g.shape; hit = False
    for t in sorted((t for t in S.things if t.nc > 1), key=lambda t: -t.n)[:4]:
        mask = np.zeros(g.shape, bool); ys, xs = zip(*t.cells); mask[list(ys), list(xs)] = True; done = set()
        for body in np.unique(t.pic[t.pic != 0]).tolist():
            for k in (1, 2, 3, 4):
                for F in SYM:
                    p = F(np.kron(t.pic, np.ones((k, k), np.int16)) if k > 1 else t.pic); A = np.argwhere((p != 0) & (p != body))
                    if p.shape[0] > H + 3 or p.shape[1] > W + 3 or not len(A): continue
                    ay, ax = A[0]; val = p[A[:, 0], A[:, 1]]
                    for y, x in np.argwhere((g == p[ay, ax]) & ~mask):
                        oy, ox = y-ay, x-ax; Y = A[:, 0]+oy; X = A[:, 1]+ox
                        if (Y < 0).any() or (X < 0).any() or (Y >= H).any() or (X >= W).any() or not (g[Y, X] == val).all() or mask[Y, X].any(): continue
                        key = tuple(sorted(zip(Y.tolist(), X.tolist())))
                        if key in done: continue
                        if len(A) == 1 and k > 1: continue
                        done.add(key); hit = True
                        for a, b in np.argwhere(p != 0):
                            if 0 <= a+oy < H and 0 <= b+ox < W: out[a+oy, b+ox] = p[a, b]
        if done: own[mask] = 0
    if not hit: return {}
    r = {'повторить образец': out}
    q = out.copy(); q[(own == 0) & (g != 0) & (out == g)] = 0; r['повторить образец, сам образец убрать'] = q
    return r

def sample_on_points(g, S):
    T = [t for t in S.things if t.n > 1]; r = {}
    if not T: return r
    t = max(T, key=lambda t: (t.nc, t.n)); cy, cx = t.h//2, t.w//2; H, W = g.shape
    a, b, c = g.copy(), g.copy(), g.copy(); hit = False
    for q in S.things:
        if q is t: continue
        if q.n == 1:
            hit = True; y, x = q.cells[0]
            for i, j in np.argwhere(t.pic != 0):
                if 0 <= y+i-cy < H and 0 <= x+j-cx < W: a[y+i-cy, x+j-cx] = t.pic[i, j]; b[y+i-cy, x+j-cx] = q.col
        if (q.h, q.w) == (t.h, t.w) and q.nc == 1: c[q.y0:q.y1+1, q.x0:q.x1+1] = t.pic; hit = True
    return {'образец на каждой точке': a, 'образец на каждой точке её цветом': b, 'образец вместо похожих по размеру': c} if hit else r

def symmetry_fill(g, m):
    """Достроить картину по её собственной симметрии; m — цвет «неизвестно»."""
    H, W = g.shape; known = g != m; r = g.copy()
    if known.sum() < 8 or not (~known).any(): return None
    def best(G, K):
        """ось лево-право: столбец x ↔ s-x"""
        b = None; n = G.shape[1]
        for s in range(n//2, n + n//2):
            xs = np.arange(max(0, s-n+1), min(n, s+1)); A, B = G[:, xs], G[:, s-xs]; k = K[:, xs] & K[:, s-xs]; tot = k.sum()
            if tot < 0.4 * K.sum() or (A[k] != B[k]).any(): continue
            if len(np.unique(A[k])) < 2: continue
            if b is None or tot > b[0]: b = (tot, s)
        return b
    ax = [('lr', best(g, known)), ('ud', best(g.T, known.T))]; T = []
    if ax[0][1]: s = ax[0][1][1]; T.append(lambda y, x: (y, s-x))
    if ax[1][1]: q = ax[1][1][1]; T.append(lambda y, x: (q-y, x))
    if ax[0][1] and ax[1][1] and (s - q) % 2 == 0:
        d = (s - q)//2; T.append(lambda y, x: (x-d, y+d))
        yy, xx = np.mgrid[:H, :W]; a, b = xx-d, yy+d; ok = (a >= 0) & (a < H) & (b >= 0) & (b < W); k = ok.copy(); k[ok] = known[ok] & known[a[ok], b[ok]]
        if (g[k] != g[a[k], b[k]]).any(): T.pop()
    if not T: return None
    yy, xx = np.mgrid[:H, :W]; K = known.copy()
    for _ in range(6):
        ch = False
        for t in T:
            a, b = t(yy, xx); ok = (a >= 0) & (a < H) & (b >= 0) & (b < W) & ~K; f = ok.copy(); f[ok] = K[a[ok], b[ok]]
            if f.any(): r[f] = r[a[f], b[f]]; K |= f; ch = True
        if not ch: break
    return r if (r != g).any() else None

def period_fill(g, m):
    """Достроить узор, который повторяется сдвигом; m — цвет «неизвестно»."""
    H, W = g.shape; known = g != m; nk = int(known.sum())
    if nk < 6 or not (~known).any(): return None
    V_ = []
    for dy in range(0, H):
        for dx in range(-W+1, W):
            if (dy, dx) <= (0, 0): continue
            a = (slice(dy, H), slice(max(0, dx), W + min(0, dx))); b = (slice(0, H-dy), slice(max(0, -dx), W - max(0, dx)))
            k = known[a] & known[b]; n = int(k.sum())
            if n < max(3, 0.25 * nk) or (g[a][k] != g[b][k]).any(): continue
            V_.append((dy + abs(dx), dy, dx))
    if not V_: return None
    V_ = sorted(V_)[:6]; r = g.copy(); K = known.copy()
    for _ in range(40):
        ch = False
        for _, dy, dx in V_:
            for sg in (1, -1):
                q = V.shift(np.where(K, r, -1), sg*dy, sg*dx); f = ~K & (q >= 0)
                if f.any(): r[f] = q[f]; K |= f; ch = True
        if not ch: break
    return r if (r != g).any() else None

def layers(g):
    """Все воображаемые картинки сцены сразу."""
    L = {}; S = O.Scene(g, (True, False)); M = O.Scene(g, (True, True))
    if len(S.things) <= 60 and S.things:
        L.update(repeat_sample(g, S)); L.update(sample_on_points(g, S))
        for d, n in zip(O.D4, O.DN): L[f'все падают {n}'] = fall_all(S, d)
    if len(M.things) <= 45 and M.things: L.update(between(M))
    if g.any(): L.update(groups(g))
    for d, n in zip(O.D4, O.DN): L[f'песок сыплется {n}'] = sand(g, d)
    for c in np.unique(g).tolist():
        for n, F in (('достроить симметрию', symmetry_fill), ('продолжить узор', period_fill)):
            r = F(g, c)
            if r is not None: L[f'{n}, неизвестно = {c}'] = r
    return L

MEMO = {}
def layers_m(g):
    k = g.tobytes() + bytes(g.shape)
    if k not in MEMO:
        if len(MEMO) > 400: MEMO.clear()
        MEMO[k] = layers(g)
    return MEMO[k]

def world_lens(names, base=None):
    """Линза «весь мир»: сцена + все связи (только те, что есть во всех примерах)."""
    def L(g):
        v = (g, {}) if base is None else base(g)
        if v is None: return None
        l = layers_m(v[0]); ex = dict(v[1])
        if any(n not in l for n in names): return None
        ex.update({n: l[n] for n in names}); return v[0], ex
    return L

def common(gs):
    N = None
    for g in gs: k = set(layers_m(g)); N = k if N is None else N & k
    return sorted(N or [])

# ---------------------------------------------------------------- думать, пока картина не перестанет меняться
NB = [(dy, dx) for dy in range(-2, 3) for dx in range(-2, 3) if (dy, dx) != (0, 0) and (max(abs(dy), abs(dx)) == 1 or dy == 0 or dx == 0 or abs(dy) == abs(dx))]

def stages(a, b):
    """Разложить ответ на волны: каждая новая клетка появляется рядом с уже готовыми."""
    st = a.copy(); out = [a]; todo = a != b
    H, W = a.shape; ready = (~todo) & (b != 0)
    for _ in range(80):
        if not todo.any(): break
        n = np.zeros((H, W), bool)
        for d in V.D8: n |= V.shift(ready.astype(np.int16), *d, fill=0) == 1
        f = todo & n
        if not f.any(): return None
        st = st.copy(); st[f] = b[f]; todo &= ~f; ready |= f & (b != 0); out.append(st)
    return out if not todo.any() else None

def near_cells(s): return np.stack([s.ravel()] + [V.shift(s, dy, dx).ravel() for dy, dx in NB], 1)
NN = ['сейчас здесь'] + [f'сейчас рядом {dy},{dx}' for dy, dx in NB]

def learn_until(pairs, tests, limit=8.0):
    """Правило одного шага, повторяемое сколько угодно раз."""
    t0 = time.time(); res = []; views = [('', pairs, lambda f: f)]; s = zrenie.see(pairs, tests)
    if s: views.insert(0, (', фон = пустота', s[0], zrenie.back))
    for vn, P, wrap in views:
        W = [stages(a, b) for a, b in P]
        if any(w is None for w in W) or max(len(w) for w in W) < 3 or sum(len(w) * w[0].size for w in W) > 40000: continue
        L = lambda g: (g, {}); tabs = [V.table([a], L) for a, _ in P]; cn, qn = tabs[0][0], [q for q in tabs[0][1] if ' есть ' not in q]
        if any(t[0] != cn for t in tabs): cn = [n for n in cn if all(n in t[0] for t in tabs)]
        rows = []
        for t, w in zip(tabs, W):
            C = t[2][:, [t[0].index(n) for n in cn]]; Q = t[3][:, [t[1].index(n) for n in qn]]; X = []; y = []
            for i, st in enumerate(w): X.append(np.concatenate([near_cells(st), C, Q], 1)); y.append(w[min(i+1, len(w)-1)].ravel())
            Z = np.unique(np.concatenate([np.concatenate(X), np.concatenate(y)[:, None]], 1), axis=0); rows.append(Z)
        for static in (False, True):                                          # сначала только «сейчас», потом ещё и вход
            c2 = NN + (cn if static else []); q2 = qn if static else []; nc = len(NN)
            def fit(ids):
                Z = np.concatenate([rows[i] for i in ids]); y = Z[:, -1]; C = Z[:, :nc + (len(cn) if static else 0)]; Q = Z[:, nc+len(cn):-1] if static else np.zeros((len(Z), 0), np.int16)
                n = sum(len(np.unique(X[:, j])) for X in (C, Q) for j in range(X.shape[1])); r = V.grow(C, Q, y, c2, q2, np.zeros(n), 14)
                if not r: return None
                t, k, names = r
                def f(g):
                    if static:
                        v = V.vision(g)
                        if any(n not in v[0] for n in cn) or any(n not in v[1] for n in qn): return None
                        Cs = np.stack([v[0][n].ravel() for n in cn], 1); Qs = np.stack([v[1][n].ravel() for n in qn], 1)
                    st = g.copy()
                    for _ in range(100):
                        N = near_cells(st); C = np.concatenate([N, Cs], 1) if static else N; X = np.concatenate([C, Qs], 1) if static else C; r = np.zeros(len(X), np.int16)
                        def go(t, idx):
                            if not len(idx): return
                            if t[0] == 'лист': r[idx] = t[1] if t[1] < 10 else C[idx, t[1]-10]; return
                            j, v_ = t[1]; m = X[idx, j] == v_; go(t[2], idx[m]); go(t[3], idx[~m])
                        go(t, np.arange(len(X)))
                        if (r < 0).any(): return None
                        r = r.reshape(g.shape)
                        if np.array_equal(r, st): return st
                        st = r
                    return None
                return (f, k, V.words(t, c2, names)) if all(uroki.eq(uroki.safe(f, P[i][0]), P[i][1]) for i in ids) else None
            if time.time() - t0 > limit: break
            m = fit(range(len(P)))
            if not m: continue
            fe = 0
            for i in range(len(P) if len(P) > 1 else 0):
                q = fit([j for j in range(len(P)) if j != i]); fe += bool(q) and uroki.eq(uroki.safe(q[0], P[i][0]), P[i][1])
            res.append((f'думать, пока меняется{vn} (уверенность {fe/len(P):.2f}, правил {m[1]}): {V.txt(m[2])}', wrap(m[0]), fe / len(P)))
    return res

# ---------------------------------------------------------------- поправлять свой черновик, пока есть ошибки
def deep_lens(L, pairs, most=6, leaves=5):
    """Черновик → взгляд на черновик → новый черновик … сколько понадобится. Возвращает линзы всё большей глубины."""
    ys = np.concatenate([b.ravel() for _, b in pairs]); out = []; prev = None
    for depth in range(most):
        tab = V.table([a for a, _ in pairs], L); n = sum(len(np.unique(X[:, j])) for X in tab[2:] for j in range(X.shape[1]))
        r = V.grow(tab[2], tab[3], ys, tab[0], tab[1], np.zeros(n), leaves, True)
        if not r: break
        def L2(g, L=L, r=r, cn=tab[0], qn=tab[1]):
            v = L(g)
            if v is None: return None
            d = V.apply_tree(r[0], cn, qn, g, L)
            if d is None: return None
            C, Q = V.vision(d); ex = {k: m for k, m in v[1].items() if 'черновик' not in k}
            ex.update({'черновик: ' + k: m for k, m in C.items()}); ex.update({'#черновик: ' + k: m for k, m in Q.items()}); return v[0], ex
        e = sum(int((V.apply_tree(r[0], tab[0], tab[1], a, L) != b).sum()) for a, b in pairs)
        if prev is not None and e >= prev: break                              # думать дальше бесполезно
        out.append(L2); L = L2; prev = e
        if e == 0: break
    return out

def learn_deep(pairs, tests, L, name, limit=10.0):
    t0 = time.time(); res = []
    if sum(b.size for _, b in pairs) > 3000: return []
    try: D = deep_lens(L, pairs)
    except Exception: return []
    for d, Ld in list(enumerate(D))[1:]:
        if time.time() - t0 > limit: break
        def again(q, d=d):
            r = deep_lens(L, q, d+1); return r[d] if len(r) > d else None
        r = V.look_through(pairs, tests, f'{name}, мысль глубины {d+2}', Ld, 1, remake=again); res += [q[:3] for q in r]
        if r: break
    return res

# ---------------------------------------------------------------- цепочки ходов любой длины
def moves():
    M = O.first_moves()
    def lay(n): return lambda g: layers_m(g).get(n)
    base = [f'все падают {n}' for n in O.DN] + [f'песок сыплется {n}' for n in O.DN] + ['повторить образец', 'повторить образец, сам образец убрать', 'образец на каждой точке', 'образец на каждой точке её цветом', 'образец вместо похожих по размеру'] + \
           [f'{n}, неизвестно = {c}' for n in ('достроить симметрию', 'продолжить узор') for c in range(10)]
    M += [(n, lay(n)) for n in base]
    for n in ('между предметами одного цвета', 'между любыми', 'дорожка по середине', 'рамка группы: заполнить', 'рамка группы: край'):
        M.append(('дорисовать: ' + n, lambda g, n=n: (lambda l: None if n not in l else over(g, l[n]))(layers_m(g))))
    for c in range(1, 10): M.append((f'убрать цвет {c}', lambda g, c=c: np.where(g == c, 0, g).astype(np.int16) if (g == c).any() else None))
    M.append(('обрезать', lambda g: O.crop_to(g, 'обрезать')))
    for n, F in (('зеркало', SYM[1]), ('переворот', SYM[2]), ('диагональ', SYM[4]), ('поворот', SYM[5])): M.append((n, lambda g, F=F: F(g).copy()))
    return M

def far(x, b):
    """Насколько картина далека от ответа (разный размер — тоже расстояние)."""
    if x.shape == b.shape: return float((x != b).sum()) / b.size
    ca, cb = np.bincount(x.ravel(), minlength=10), np.bincount(b.ravel(), minlength=10)
    return 1.0 + abs(np.log(x.size / b.size)) + 0.5 * float(np.abs(ca[1:] - cb[1:]).sum()) / max(1, cb[1:].sum() + ca[1:].sum())

def learn_chain(pairs, tests, P=None, limit=20.0, wide=5):
    """Лучшие продолжения мысли; останавливается, когда ответ найден, время вышло или новые ходы ничего не дают."""
    t0 = time.time(); M = moves() + [(n, p) for n, p in (P or {}).items() if n != 'id']; res = []
    A0 = [a for a, _ in pairs]; B = [b for _, b in pairs]; key = lambda A: b''.join(x.tobytes() + bytes(x.shape) for x in A)
    seen = {key(A0)}; front = [(sum(far(x, b) for x, b in zip(A0, B)), (), A0, list(tests))]; best = front[0][0]; stuck = 0; depth = 0; good = []
    while front and stuck < 2 and time.time() - t0 < limit:
        depth += 1; nxt = []
        for d0, path, A, T in front:
            for n, f in M:
                if time.time() - t0 > limit: break
                x = uroki.safe(f, A[0])
                if x is None or x.size == 0 or max(x.shape) > 30: continue
                X = [x] + [uroki.safe(f, a) for a in A[1:]]
                if any(q is None or q.size == 0 or max(q.shape) > 30 for q in X): continue
                k = key(X)
                if k in seen: continue
                seen.add(k); Y = [uroki.safe(f, t) for t in T]
                if any(q is None for q in Y): continue
                d = sum(far(q, b) for q, b in zip(X, B)); s = (d, path + ((n, f),), X, Y)
                if d == 0: res.append(s)
                else: nxt.append(s)
        if res: break
        nxt.sort(key=lambda q: q[0]); front = nxt[:wide]; good += [q for q in front if q[0] < pairs_dist(pairs)]
        if front and front[0][0] < best - 1e-9: best = front[0][0]; stuck = 0
        else: stuck += 1
    run = lambda path: (lambda g: __import__('functools').reduce(lambda r, m: None if r is None else m[1](r), path, g))
    out = [(f'цепочка из {len(p)}: ' + ' → '.join(n for n, _ in p), run(p), 1.0 if len(pairs) > 1 else 0.5) for _, p, _, _ in res[:3]]
    if not out:                                                               # не дошли: последний шаг пусть додумает взгляд
        good.sort(key=lambda q: q[0])
        for d, p, X, Y in good[:4]:
            if time.time() - t0 > limit * 1.5: break
            if any(x.shape != b.shape for x, b in zip(X, B)): continue
            try: r = V.look_through(list(zip(X, B)), Y, 'после цепочки', lambda g: (g, {}), 1)
            except Exception: continue
            for q in r[:1]: out.append((f'цепочка из {len(p)}: ' + ' → '.join(n for n, _ in p) + ' → ' + q[0], lambda g, h=run(p), f=q[1]: (lambda x: None if x is None else f(x))(h(g)), q[2]))
    return out

def pairs_dist(pairs): return sum(far(a, b) for a, b in pairs)

# ---------------------------------------------------------------- вырезать место из воображаемой картины
def window_lenses(pairs, tests):
    """Ответ — окно в воображаемую картину: например, то, что скрыто под заплаткой."""
    G = [a for a, _ in pairs] + list(tests); names = common(G); out = []
    for c in range(10):
        if any((g == c).sum() == 0 or (g == c).all() for g in G): continue
        box = [np.nonzero(g == c) for g in G]; hw = [(y.max()-y.min()+1, x.max()-x.min()+1) for y, x in box]
        if any(q != b.shape for q, (_, b) in zip(hw, pairs)): continue
        def L(g, c=c):
            y, x = np.nonzero(g == c)
            if not len(y): return None
            R = (slice(y.min(), y.max()+1), slice(x.min(), x.max()+1)); l = layers_m(g); ex = {n: l[n][R].copy() for n in names if n in l}
            H, W = g.shape; ex['зеркало картины'] = g[:, ::-1][R].copy(); ex['переворот картины'] = g[::-1][R].copy(); ex['поворот картины'] = g[::-1, ::-1][R].copy()
            if H == W: ex['диагональ картины'] = g.T[R].copy()
            return g[R].copy(), ex
        out.append((f'окно на месте цвета {c}', L))
    for n in names:
        if n.startswith('#'): continue
        def L(g, n=n):
            l = layers_m(g).get(n)
            if l is None: return None
            ys, xs = np.nonzero(l); return (l[ys.min():ys.max()+1, xs.min():xs.max()+1].copy(), {}) if len(ys) else None
        out.append((f'обрезать картину «{n}»', L))
    return out

class Enough(BaseException):
    """Будильник: на одну мысль отведено время."""

def alarm(sec, f):
    import signal
    def ring(*_): raise Enough()
    old = signal.signal(signal.SIGALRM, ring); signal.setitimer(signal.ITIMER_REAL, sec)
    try: return f()
    except Enough: return []
    finally: signal.setitimer(signal.ITIMER_REAL, 0); signal.signal(signal.SIGALRM, old)

def learn(pairs, tests, P=None, limit=40.0):
    t0 = time.time(); same = all(a.shape == b.shape for a, b in pairs); R = []; sure = lambda: any(q[2] == 1 for q in R)
    def attempt(f):
        try: R.extend(q[:3] for q in alarm(25, f))
        except Exception: pass
    if same:
        views = [('', pairs, tests, lambda f: f)]; s = zrenie.see(pairs, tests)
        if s: views.insert(0, (', фон = пустота', s[0], s[1], zrenie.back))
        attempt(lambda: learn_until(pairs, tests))
        for vn, Q, T, wrap in views:
            if sum(b.size for _, b in Q) > 6000: continue
            try: names = alarm(25, lambda: [common([a for a, _ in Q] + list(T))])
            except Exception: continue
            if not names: continue
            L = world_lens(names[0])
            attempt(lambda: [(q[0], wrap(q[1]), q[2]) for q in V.look_through(Q, T, 'весь мир' + vn, L, 5)])
            if not sure() and time.time() - t0 < limit: attempt(lambda: [(n, wrap(f), fe) for n, f, fe in learn_deep(Q, T, L, 'весь мир' + vn)])
            if not sure() and time.time() - t0 < limit: attempt(lambda: [(n, wrap(f), fe) for n, f, fe in ruka.learn_draw(Q, T, L, ' [весь мир' + vn + ']', 6)])
    else:
        try: W = alarm(30, lambda: window_lenses(pairs, tests))
        except Exception: W = []
        seen = set()
        for n, L in W:
            if time.time() - t0 > limit: break
            v = [uroki.safe(L, a) for a, _ in pairs]
            if any(q is None or q[0].shape != b.shape for q, (_, b) in zip(v, pairs)): continue
            k = b''.join(q[0].tobytes() for q in v) + str(len(v[0][1])).encode()
            if k not in seen: seen.add(k); attempt(lambda: V.look_through(pairs, tests, n, L, 3))
    if not sure(): attempt(lambda: learn_chain(pairs, tests, P))
    box = {}
    for n, f, fe in R:
        o = alarm(15, lambda: [uroki.safe(f, t) for t in tests])
        if not o or any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, [0, n, f, fe]); q[0] += 1
        if fe > q[3]: q[1:] = [n, f, fe]
    return [(n, f, fe) for c, n, f, fe in sorted(box.values(), key=lambda q: (-q[3], -q[0]))]
