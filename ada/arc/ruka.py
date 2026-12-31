# Рука Ады: рисовать шаг за шагом, взять предмет и дорисовать, разложить по порядку.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O

# ---------------------------------------------------------------- рисовать строка за строкой, видя уже нарисованное
def drawn(b, rows=None):
    """Что клетка видит из уже нарисованного: выше на 1 и 2 строки, наискось."""
    H, W = b.shape; f = {}
    for n, dy, dx in (('над', -1, 0), ('над слева', -1, -1), ('над справа', -1, 1), ('через строку', -2, 0), ('через строку слева', -2, -1), ('через строку справа', -2, 1), ('через две строки', -3, 0), ('наискось на 2 слева', -1, -2), ('наискось на 2 справа', -1, 2)):
        f['нарисовано ' + n] = V.shift(b, dy, dx)
    return f

DR = list(drawn(np.zeros((1, 1), np.int16)))

def step_fit(tab, B, y, L, turn):
    cn, qn, C, Q = tab; C2 = np.concatenate([C, B], 1); c2 = cn + DR
    n = sum(len(np.unique(C2[:, j])) for j in range(C2.shape[1])) + sum(len(np.unique(Q[:, j])) for j in range(Q.shape[1]))
    r = V.grow(C2, Q, y, c2, qn, np.zeros(n))
    if not r: return None
    t, k, names = r
    if not any(d in V.words(t, c2, names) for d in DR): return None          # не смотрит на нарисованное — это обычный взгляд
    def f(g):
        S = V.seen_through(L, np.rot90(g, turn).copy())
        if S is None: return None
        for q in qn:
            if ' есть ' in q: S[2].setdefault(q, np.zeros(S[0], np.int16))
        if any(q not in S[1] for q in cn) or any(q not in S[2] for q in qn): return None
        H, W = S[0]; Cg = np.stack([S[1][q] for q in cn], -1); Qg = np.stack([S[2][q] for q in qn], -1); b = np.zeros((H, W), np.int16)
        for yy in range(H):
            lo = max(0, yy-3); D = drawn(b[lo:yy+1]) if lo else drawn(b[:yy+1])
            c = np.concatenate([Cg[yy], np.stack([D[q][yy-lo] for q in DR], -1)], 1); X = np.concatenate([c, Qg[yy]], 1); r = np.zeros(W, np.int16)
            def go(t, idx):
                if not len(idx): return
                if t[0] == 'лист': r[idx] = t[1] if t[1] < 10 else c[idx, t[1]-10]; return
                j, v = t[1]; m = X[idx, j] == v; go(t[2], idx[m]); go(t[3], idx[~m])
            go(t, np.arange(W))
            if (r < 0).any(): return None
            b[yy] = r
        return np.rot90(b, -turn).copy()
    return f, k, V.words(t, c2, names)

def learn_draw(pairs, tests, L0=None, name='', limit=10.0):
    if sum(b.size for _, b in pairs) > 3000: return []
    L = L0 or (lambda g: (g, {})); t0 = time.time(); res = []; views = [('', pairs, lambda f: f)]; s = zrenie.see(pairs, tests)
    if s and not L0: views.append((', фон = пустота', s[0], zrenie.back))
    for vn, P, wrap in views:
        for turn, way in enumerate(('сверху вниз', 'справа налево' , 'снизу вверх', 'слева направо')):
            if time.time() - t0 > limit: break
            A = [(np.rot90(a, turn).copy(), np.rot90(b, turn).copy()) for a, b in P]
            try:
                if not all(V.seen_through(L, a)[0] == b.shape for a, b in A): continue
                tab = V.table([a for a, _ in A], L)
            except Exception: continue
            ys = [b.ravel() for _, b in A]; y = np.concatenate(ys); B = np.concatenate([np.stack([m.ravel() for m in drawn(b).values()], 1) for _, b in A])
            m = step_fit(tab, B, y, L, turn)
            if not m or not all(uroki.eq(uroki.safe(m[0], a), b) for a, b in P): continue
            fe = 0; cut = np.cumsum([0] + [len(q) for q in ys])
            for i in range(len(P) if len(P) > 1 else 0):
                k = np.ones(len(y), bool); k[cut[i]:cut[i+1]] = False
                q = step_fit((tab[0], tab[1], tab[2][k], tab[3][k]), B[k], y[k], L, turn); fe += bool(q) and uroki.eq(uroki.safe(q[0], P[i][0]), P[i][1])
            res.append((f'рука рисует {way}{name}{vn} (уверенность {fe/len(P):.2f}, правил {m[1]}): {V.txt(m[2])}', wrap(m[0]), fe / len(P), m[1]))
    res.sort(key=lambda r: (-r[2], r[3])); return [r[:3] for r in res]

# ---------------------------------------------------------------- взять предмет в руки (кусок нужного размера) и дорисовать
def grab_lenses(pairs, tests, top=8):
    G = [a for a, _ in pairs] + list(tests); PP = [V.pieces(g) for g in G]; box = {}
    for kind in PP[0]:
        if not all(kind in p for p in PP): continue
        if not all(any(q[0].shape == b.shape for q in p[kind]) for p, (_, b) in zip(PP, pairs)): continue
        M = [V.piece_marks(p[kind]) for p in PP]
        for m in V.ASK:
            for how in ('самый большой', 'самый маленький', 'единственный', 'второй'):
                idx = [pick(p[kind], q, m, how) for p, q in zip(PP, M)]
                if any(i is None for i in idx) or any(p[kind][i][0].shape != b.shape for p, i, (_, b) in zip(PP, idx, pairs)): continue
                k = b''.join(p[kind][i][0].tobytes() for p, i in zip(PP, idx)); box.setdefault(k, []).append((kind, m, how))
    out = []
    for k, L in sorted(box.items(), key=lambda q: -len(q[1]))[:top]:
        kind, m, how = L[0]
        def f(g, kind=kind, m=m, how=how):
            r = V.pieces(g).get(kind)
            i = pick(r, V.piece_marks(r), m, how) if r else None
            if i is None: return None
            c, o, *_ = r[i]; ex = {'только сам предмет': o}
            rest = [q for j, q in enumerate(r) if j != i]
            if rest and len({q[0].shape for q in r}) == 1:                    # соседи того же размера — видны сквозь
                for j, q in enumerate(rest[:4]): ex[f'другой предмет {j+1}'] = q[0]
            return c.astype(np.int16).copy(), ex
        out.append((f'взять {kind}: {how} по «{m}»', f))
    return out

def pick(r, marks, m, how):
    v = [d[m] for d in marks]
    if how == 'единственный': idx = [i for i, a in enumerate(v) if v.count(a) == 1]
    else:
        t = {'самый большой': max(v), 'самый маленький': min(v), 'второй': sorted(set(v))[-2] if len(set(v)) > 1 else None}[how]; idx = [i for i, a in enumerate(v) if a == t]
    ans = {r[i][0].tobytes() + r[i][1].tobytes() + bytes(r[i][0].shape): i for i in idx}
    return next(iter(ans.values())) if len(ans) == 1 else None

# ---------------------------------------------------------------- разложить по порядку
KEYS = {'по размеру': lambda t: -t.n, 'слева направо': lambda t: t.x0, 'сверху вниз': lambda t: t.y0, 'по высоте': lambda t: -t.h, 'по ширине': lambda t: -t.w}

def order_lenses(pairs):
    out = []
    H = {b.shape[0] for _, b in pairs}; W = {b.shape[1] for _, b in pairs}
    for hn in ('одного цвета с углами', 'пёстрые с углами', 'одного цвета'):
        for kn, key in list(KEYS.items()) + [('цвета по числу клеток', None)]:
            for vert in (0, 1):
                def f(g, how=O.HOWS[hn], key=key, vert=vert):
                    S = O.Scene(g, how); T = S.things
                    if not T or len(T) > 30: return None
                    if key is None:
                        v, k = np.unique(g[g != 0], return_counts=True); o = np.argsort(-k, kind='stable'); T = [(int(v[i]), int(k[i])) for i in o]
                        if len(set(k)) != len(k): return None
                    else:
                        if len({key(t) for t in T}) != len(T): return None
                        T = [(t.col, t.n) for t in sorted(T, key=key)]
                    a, b = (len(T) if len(L) > 1 else next(iter(L)) for L in ((H, W) if vert else (W, H)))
                    line = np.array([T[i][0] if i < len(T) else 0 for i in range(a)], np.int16); num = np.array([T[i][1] if i < len(T) else 0 for i in range(a)])
                    if b > 30: return None
                    m = np.repeat(line[:, None], b, 1); n = np.repeat(num[:, None], b, 1); jj = np.repeat(np.arange(b)[None], a, 0)
                    ex = {'#длина больше места': (n > jj).astype(np.int16), '#из скольких': np.full(m.shape, min(len(T), 9), np.int16), '#номер': np.repeat(np.arange(a)[:, None], b, 1), '#место': jj}
                    if not vert: m = m.T; ex = {q: e.T for q, e in ex.items()}
                    return m.copy(), ex
                out.append((f'разложить {kn} {"столбиком" if vert else "в ряд"} ({hn})', f))
    return out

def honest(pairs, fe):
    """Двойник спрятанного примера остаётся в учёбе, поэтому такой уверенности верим не до конца."""
    return min(fe, 0.5)

def sense_lens(hn):
    memo = {}
    def L(g):
        k = g.tobytes() + bytes(g.shape)
        if k not in memo:
            r = O.cell_sense(g, O.HOWS[hn], O.ACTS); memo[k] = None if r is None else (g, {**r[0], **{'#' + n: m for n, m in r[1].items()}})
        return memo[k]
    return L

def learn(pairs, tests, P=None, limit=15.0):
    t0 = time.time(); same = all(a.shape == b.shape for a, b in pairs); R = []; ls = []
    if same:
        R += learn_draw(pairs, tests)
        if not any(q[2] == 1 for q in R):                                    # рисовать, чувствуя предметы и видя воображаемое
            for hn in ('одного цвета с углами', 'пёстрые с углами'):
                if time.time() - t0 > limit or sum(a.size for a, _ in pairs) > 1500: break
                R += learn_draw(pairs, tests, sense_lens(hn), f' на ощупь [{hn}]', 5)
        if not any(q[2] == 1 for q in R):                                    # двойники в других цветах
            tw = [V.recolor(pairs, i) for i in (0, 1)]
            if tw[0]: R += [(n + ' (с двойниками в других цветах)', f, honest(pairs, fe)) for n, f, fe in learn_draw(pairs + tw[0] + tw[1], tests, limit=5)]
    else:
        for G in (lambda: grab_lenses(pairs, tests), lambda: order_lenses(pairs)):
            try: ls += G()
            except Exception: pass
        ls += [(n, L) for n, L in V.lenses(pairs, P or {}) if not isinstance(L, tuple)]
        seen = set()
        for n, L in ls:
            if time.time() - t0 > limit: break
            try:
                v = [L(a) for a, _ in pairs]
                if any(q is None or q[0].shape != b.shape for q, (_, b) in zip(v, pairs)): continue
                k = b''.join(q[0].tobytes() for q in v)
                if k in seen: continue
                seen.add(k)
                r = [] if n.startswith(('панели', 'увеличение', 'ячейки', 'действие')) else [q[:3] for q in V.look_through(pairs, tests, n, L, 3)]
                R += r
                if not any(q[2] == 1 for q in r) and n.startswith(('взять', 'увеличение', 'действие')): R += learn_draw(pairs, tests, L, f' [{n}]', 3)
            except Exception: continue
    box = {}
    for n, f, fe in R:
        o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, [0, n, f, fe]); q[0] += 1
        if fe > q[3]: q[1:] = [n, f, fe]
    return [(n, f, fe) for c, n, f, fe in sorted(box.values(), key=lambda q: (-q[3], -q[0]))]
