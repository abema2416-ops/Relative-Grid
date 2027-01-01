# Один мир — много обликов.
# В одном примере ключ сверху, в другом сбоку; в одном главный цвет красный, в другом синий. Закон один, облик разный.
# Ада приводит каждую картину к одному облику (поворот по приметному месту, цвета по ролям), решает, а ответ возвращает в родной облик.
import importlib, time
import numpy as np
from scipy import ndimage as nd
import uroki, zrenie, duma

F = [lambda q: q, lambda q: np.rot90(q, 1), lambda q: np.rot90(q, 2), lambda q: np.rot90(q, 3), lambda q: q[:, ::-1], lambda q: q[::-1], lambda q: q.T, lambda q: np.rot90(q, 2).T]
B = [0, 3, 2, 1, 4, 5, 6, 7]                                                   # обратное действие

def side(m):
    """С какой стороны картины лежит примета."""
    if not m.any() or m.all(): return None
    H, W = m.shape; y, x = np.nonzero(m); dy, dx = y.mean() / max(H-1, 1) - .5, x.mean() / max(W-1, 1) - .5
    if max(abs(dy), abs(dx)) < 0.06 or abs(abs(dy) - abs(dx)) < 0.04: return None
    return (0 if dy < 0 else 2) if abs(dy) > abs(dx) else (3 if dx < 0 else 1)   # 0 верх, 1 право, 2 низ, 3 лево

def marks(g):
    """Приметы: самый большой предмет, редкий цвет, вся масса, линия-граница, одинокий цвет у края."""
    r = {}; l, n = nd.label(g != 0, np.ones((3, 3)))
    if n:
        z = np.bincount(l.ravel())[1:]
        if (z == z.max()).sum() == 1: r['самый большой предмет'] = l == z.argmax()+1
        if (z == z.min()).sum() == 1 and n > 1: r['самый маленький предмет'] = l == z.argmin()+1
        r['все предметы'] = g != 0
    v, k = np.unique(g[g != 0], return_counts=True)
    if len(v) > 1:
        if (k == k.min()).sum() == 1: r['редкий цвет'] = g == v[k.argmin()]
        if (k == k.max()).sum() == 1: r['частый цвет'] = g == v[k.argmax()]
    for c in v: r[f'цвет {c}'] = g == c
    e = np.zeros(g.shape, bool); e[0] = e[-1] = True; e[:, 0] = e[:, -1] = True; r['то, что у края'] = (g != 0) & e; return r

def turns(G, n):
    """Повороты: имя → какое действие для каждой картины (чтобы примета оказалась снизу / картина лежала)."""
    R = {}; M = [marks(g) for g in G]
    for m in M[0]:
        if all(m in q for q in M):
            s = [side(q[m]) for q in M]
            if all(x is not None for x in s): R[f'{m} — вниз'] = [{2: 0, 1: 3, 0: 2, 3: 1}[x] for x in s]
            s2 = []                                                            # зеркалом, без поворота
            for q in M:
                y, x = np.nonzero(q[m]); H, W = q[m].shape; s2.append(None if not len(x) or abs(x.mean() - (W-1)/2) < .3 else 0 if x.mean() < (W-1)/2 else 4)
            if all(x is not None for x in s2): R[f'{m} — влево (зеркалом)'] = s2
    if any(g.shape[0] != g.shape[1] for g in G): R['картина лежит'] = [6 if g.shape[0] > g.shape[1] else 0 for g in G]
    def stripes(g): a = sum(len(np.unique(r)) == 1 and r[0] != 0 for r in g); b = sum(len(np.unique(r)) == 1 and r[0] != 0 for r in g.T); return None if a == b else 0 if a > b else 6
    s = [stripes(g) for g in G]
    if all(x is not None for x in s): R['полосы лежат'] = s
    out = {}; seen = set()
    for k, v in R.items():
        if len(set(v)) < 2 or len(set(v[:n])) < 2 and set(v[n:]) <= set(v[:n]): continue   # облик и так один
        if tuple(v) not in seen: seen.add(tuple(v)); out[k] = v
    return out

def paints(G, n, outs):
    """Цвета по ролям: самый частый — 1, следующий — 2…; постоянные цвета не трогаются."""
    S = [set(np.unique(g).tolist()) for g in G]; const = set.intersection(*S) | {0}; free = [c for c in range(1, 10) if c not in const]; R = {}
    if all(s <= const for s in S): return R
    def roles(keyf):
        P = []
        for g in G:
            v = [int(c) for c in np.unique(g) if c not in const]; k = sorted(v, key=lambda c: keyf(g, c)); 
            if len({keyf(g, c) for c in v}) < len(v) or len(k) > len(free): return None
            p = np.arange(10); used = free[:len(k)]
            for c, t in zip(k, used): p[c] = t
            rest = [c for c in range(10) if c not in const and c not in k]; left = [c for c in range(10) if c not in const and c not in used]
            for c, t in zip(rest, left): p[c] = t
            P.append(p)
        return P
    size = lambda g, c: (-int((g == c).sum()),); place = lambda g, c: tuple(int(q) for q in np.argwhere(g == c)[0]); col = lambda g, c: tuple(int(q) for q in np.argwhere(g.T == c)[0])
    for n_, f in (('цвета по числу клеток', size), ('цвета по порядку сверху', place), ('цвета по порядку слева', col)):
        p = roles(f)
        if p is not None and len({tuple(q) for q in p}) > 1 and all(set(np.unique(b)) <= S[i] | const | set(free) for i, b in enumerate(outs)): R[n_] = p
    return R

def quick(pairs, tests, mods, sec=6):
    """Быстрый ум: спросить несколько умений, остановиться на первом уверенном."""
    R = []; t0 = time.time()
    for m in mods:
        if time.time() - t0 > sec: break
        M = importlib.import_module(m)
        try: r = duma.alarm(max(1, int(sec)), lambda: M.learn(pairs, tests)) or []
        except Exception: r = []
        for q in r[:2]:
            o = [uroki.safe(q[1], t) for t in tests]
            if all(x is not None for x in o): R.append((q[2], m, q[0], o))
        if R and max(q[0] for q in R) == 1: break
    return sorted(R, key=lambda q: -q[0])

MODS = ('predmety', 'ruka', 'svyazi', 'osyazanie')
def learn(pairs, tests, P=None, budget=45, mods=None, sec=6, most=99):
    n = len(pairs); R = []; t0 = time.time(); s = zrenie.see(pairs, tests); jobs = [('', pairs, tests, lambda i, r: r)]
    if s: bg = [zrenie.bg_of(t) for t in tests]; jobs = [('фон = пустота, ', s[0], s[1], lambda i, r: zrenie.swap(r, bg[i]))]
    for nm, Q, T, home in jobs:
        G = [a for a, _ in Q] + list(T); outs = [b for _, b in Q]; views = []
        for k, v in turns(G, n).items(): views.append((k, [(F[v[i]](a), F[v[i]](b)) for i, (a, b) in enumerate(Q)], [F[v[n+i]](t) for i, t in enumerate(T)], lambda i, r, v=v: F[B[v[n+i]]](r)))
        for k, p in paints(G, n, outs).items():
            inv = [np.argsort(q) for q in p]; views.append((k, [(p[i][a].astype(a.dtype), p[i][b].astype(a.dtype)) for i, (a, b) in enumerate(Q)], [p[n+i][t].astype(t.dtype) for i, t in enumerate(T)], lambda i, r, inv=inv: inv[n+i][r].astype(r.dtype)))
        seen = set()
        for k, P2, T2, back in views[:most]:
            if time.time() - t0 > budget: break
            z = b''.join(a.tobytes() for a, _ in P2)
            if z in seen: continue
            seen.add(z); P2 = [(np.ascontiguousarray(a), np.ascontiguousarray(b)) for a, b in P2]; T2 = [np.ascontiguousarray(t) for t in T2]
            for fe, m, name, o in quick(P2, T2, mods or MODS, sec)[:3]:
                x = [np.ascontiguousarray(home(i, back(i, r))) for i, r in enumerate(o)]; R.append((fe, x, f'облик [{nm}{k}] → {name}'))
            if any(q[0] == 1 for q in R): break
    R.sort(key=lambda q: -q[0]); box = {}
    for fe, o, s in R:
        look = {t.tobytes() + bytes(t.shape): x for t, x in zip(tests, o)}; q = box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), [s, lambda g, look=look: look.get(g.tobytes() + bytes(g.shape)), fe, 0]); q[3] += 1
    return [tuple(q[:3]) for q in sorted(box.values(), key=lambda q: (-q[2], -q[3]))]
