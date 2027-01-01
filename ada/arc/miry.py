# Миры внутри миров.
# Картина часто состоит из отдельных миров: комнаты между линиями, цветные плиты, рамки с содержимым.
# 1) Законы мира: каждый мир — маленькая задача. Из трёх примеров получается десять-двадцать, и закон виден лучше.
# 2) В разных мирах законы разные: миры делятся на рода (по главному цвету, размеру, рамке, месту), у каждого рода свой закон.
# 3) Взгляд сверху: каждый мир — одна клетка карты; карта и есть ответ.
# 4) Выбор мира: ответ — один из миров, единственный в своём роде.
import time
import numpy as np
from scipy import ndimage as nd
import uroki, zrenie, vzglyad as V, duma, predmety as Pr

# ================================================================ КАК РАЗДЕЛИТЬ НА МИРЫ
def lines(g):
    """Комнаты между сплошными линиями одного цвета."""
    H, W = g.shape; best = None
    for c in np.unique(g):
        R = [i for i in range(H) if (g[i] == c).all()]; C = [j for j in range(W) if (g[:, j] == c).all()]
        if len(R) + len(C) == 0: continue
        def cut(L, n): q = [-1] + L + [n]; return [(a+1, b) for a, b in zip(q, q[1:]) if b - a > 1]
        y, x = cut(R, H), cut(C, W); n = len(y) * len(x)
        if 2 <= n <= 120 and (best is None or n > best[0]): best = (n, [(a, b, p, q) for a, b in y for p, q in x], (len(y), len(x)))
    return best and (best[1], best[2])

def order(Z):
    """Плиты на сетке? Тогда известны строки и столбцы карты."""
    ys = sorted({z[0] for z in Z}); xs = sorted({z[2] for z in Z}); return (len(ys), len(xs)) if len(ys) * len(xs) == len(Z) else None

def slabs(g, diag=False):
    """Плиты: сплошные прямоугольники не из фона."""
    l, n = nd.label(g != 0, np.ones((3, 3)) if diag else None); Z = []
    for i, s in enumerate(nd.find_objects(l)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h * w >= 4 and (g[s] != 0).all(): Z.append((s[0].start, s[0].stop, s[1].start, s[1].stop))
    Z.sort(); return (Z, order(Z)) if 1 <= len(Z) <= 40 else None

def frames(g, inside=True):
    """Содержимое рамок."""
    Z = []
    for c in np.unique(g):
        l, n = nd.label(g == c, np.ones((3, 3)))
        if n > 60: continue
        for i, s in enumerate(nd.find_objects(l)):
            q = l[s] == i+1; h, w = q.shape
            if h >= 3 and w >= 3 and (h, w) != g.shape and q[0].all() and q[-1].all() and q[:, 0].all() and q[:, -1].all() and not q.all():
                d = 1 if inside else 0; Z.append((s[0].start+d, s[0].stop-d, s[1].start+d, s[1].stop-d))
    Z = sorted(set(Z)); return (Z, order(Z)) if 1 <= len(Z) <= 40 else None

def groups(g):
    """Скопления: пёстрые предметы вместе с пустотой вокруг них."""
    l, n = nd.label(g != 0, np.ones((3, 3)))
    if not 1 <= n <= 30: return None
    Z = sorted((s[0].start, s[0].stop, s[1].start, s[1].stop) for s in nd.find_objects(l)); return Z, order(Z)

def patches(g):
    """Одноцветные плиты с вкраплениями: мир — прямоугольник, где край почти одного цвета, фон картины другой."""
    bg = zrenie.bg_of(g); l, n = nd.label(g != bg, np.ones((3, 3))); Z = []
    for s in nd.find_objects(l):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if min(h, w) >= 2 and (g[s] != bg).mean() > 0.5: Z.append((s[0].start, s[0].stop, s[1].start, s[1].stop))
    Z.sort(); return (Z, order(Z)) if 1 <= len(Z) <= 30 else None

def equal(k, ax):
    def f(g):
        n = g.shape[ax]
        if n % k or n // k < 2: return None
        m = n // k; H, W = g.shape; return ([(i*m, (i+1)*m, 0, W) for i in range(k)], (k, 1)) if ax == 0 else ([(0, H, i*m, (i+1)*m) for i in range(k)], (1, k))
    return f
WAYS = {'комнаты между линиями': lines, 'плиты': slabs, 'плиты и углы': lambda g: slabs(g, True), 'внутри рамок': frames, 'рамки целиком': lambda g: frames(g, False), 'скопления': groups, 'плиты на фоне': patches,
        'две половины по высоте': equal(2, 0), 'две половины по ширине': equal(2, 1), 'три части по высоте': equal(3, 0), 'три части по ширине': equal(3, 1)}

def cutall(f, G):
    Z = [f(g) for g in G]; return None if any(z is None for z in Z) else Z

# ================================================================ РОДА МИРОВ
def kinds(Z, G):
    """Чем миры отличаются: род → список меток для каждого мира каждой картины."""
    K = {'все одинаковы': [[0] * len(z[0]) for z in Z]}
    def each(f): return [[f(g[a:b, c:d], (a, b, c, d), i, z[0], g) for i, (a, b, c, d) in enumerate(z[0])] for z, g in zip(Z, G)]
    main = lambda w: int(np.bincount(w.ravel()).argmax())
    K['главный цвет'] = each(lambda w, r, i, z, g: main(w)); K['размер'] = each(lambda w, r, i, z, g: w.shape); K['сколько цветов'] = each(lambda w, r, i, z, g: len(np.unique(w)))
    K['какие цвета внутри'] = each(lambda w, r, i, z, g: tuple(c for c in np.unique(w) if c != main(w))); K['первый или нет'] = each(lambda w, r, i, z, g: i == 0); K['последний или нет'] = each(lambda w, r, i, z, g: i == len(z)-1); K['номер'] = each(lambda w, r, i, z, g: i if len(z) < 7 else -1)
    K['пустой или нет'] = each(lambda w, r, i, z, g: len(np.unique(w)) == 1)
    def around(w, r, i, z, g):
        a, b, c, d = r; q = [g[y, x] for y in (a-1, b) for x in range(c, d) if 0 <= y < g.shape[0]] + [g[y, x] for x in (c-1, d) for y in range(a, b) if 0 <= x < g.shape[1]]; return int(np.bincount(q).argmax()) if q else -1
    K['цвет вокруг'] = each(around); size = each(lambda w, r, i, z, g: w.size); K['самый большой'] = [[v == max(q) for v in q] for q in size]; K['самый маленький'] = [[v == min(q) for v in q] for q in size]
    fill = each(lambda w, r, i, z, g: int((w != main(w)).sum())); K['самый заполненный'] = [[v == max(q) for v in q] for q in fill]; K['чётный по порядку'] = each(lambda w, r, i, z, g: i % 2); return K

# ================================================================ ЗАКОН ОДНОГО РОДА
QUICK = ('predmety', 'ruka', 'pieces', 'vzglyad')
def law(pairs, tests, sec=3.5):
    """Быстрый ум: закон маленького мира. Возвращает ответы для tests и уверенность, или None."""
    U = {}
    for a, b in pairs: U.setdefault((a.tobytes(), a.shape), (a, b))
    P = list(U.values())
    if any(not uroki.eq(U[(a.tobytes(), a.shape)][1], b) for a, b in pairs): return None   # одинаковый мир, разный исход — одного закона нет
    known = {k: b for k, (a, b) in U.items()}
    if all(uroki.eq(a, b) for a, b in P): return [t.copy() for t in tests], 1.0, 'ничего не меняется'
    if all(uroki.eq(b, P[0][1]) for a, b in P) and len(P) > 1: return [P[0][1].copy() for t in tests], 1.0, 'всегда одно и то же'
    if len(P) < 2: return None
    P = sorted(P, key=lambda q: uroki.eq(q[0], q[1]))[:9]; T = []; idx = []                                     # изменившиеся миры важнее
    out = [known.get((t.tobytes(), t.shape)) for t in tests]
    for i, t in enumerate(tests):
        if out[i] is None: T.append(t); idx.append(i)
    if not T: return out, 1.0, 'такие миры уже встречались'
    U = {(t.tobytes(), t.shape): t for t in T}; T1 = list(U.values())[:12]; best = []; t0 = time.time()
    if len(U) > 12: return None
    import osyazanie, ruka
    def run(nm):
        if nm == 'predmety': return Pr.learn(P, T1, budget=3)
        if nm == 'vzglyad': return V.learn_view(P, T1)
        if nm == 'pieces': return [(n, f, 0.9) for n, f in V.learn_pieces_vote(P, T1)[:1]]
        if nm == 'ruka': return ruka.learn(P, T1)
        import arc
        q = arc.solve({'train': [{'input': a.tolist(), 'output': b.tolist()} for a, b in P], 'test': [{'input': t.tolist()} for t in T1]}, budget=1.5); return [(n, f, 0.8) for n, f in list(q)[:1] if callable(f)] if isinstance(q, (list, tuple)) else []
    for nm in QUICK:
        if time.time() - t0 > sec: break
        try: r = duma.alarm(3, lambda: run(nm)) or []
        except Exception: r = []
        for q in r[:2]:
            o = [uroki.safe(q[1], t) for t in T1]
            if all(x is not None for x in o): best.append((q[2], q[0], o))
        if best and max(b[0] for b in best) == 1: break
    if not best: return None
    fe, nm, o = max(best, key=lambda q: q[0]); m = dict(zip(U, o))
    for i, t in zip(idx, T): out[i] = m[(t.tobytes(), t.shape)]
    return out, fe, nm

def same_size(pairs, tests, way, f, kindmax=6):
    """Каждый мир меняется внутри себя по закону своего рода."""
    n = len(pairs); G = [a for a, _ in pairs] + list(tests); Z = cutall(f, G)
    if Z is None or sum(len(z[0]) for z in Z[:n]) < 2 or all(len(z[0]) == 1 for z in Z) and way not in ('внутри рамок', 'плиты', 'плиты на фоне', 'рамки целиком', 'скопления'): return []
    for (a, b), z in zip(pairs, Z):                                            # вне миров ничего не меняется
        m = np.ones(a.shape, bool)
        for y0, y1, x0, x1 in z[0]: m[y0:y1, x0:x1] = False
        if (a[m] != b[m]).any(): return []
    res = []; K = kinds(Z, G); t0 = time.time(); seen = set(); memo = {}
    for kn, lab in K.items():
        if time.time() - t0 > 9: break
        k = repr([[{v: i for i, v in enumerate(dict.fromkeys(sum(lab[:n], [])))}.get(x, -1) for x in q] for q in lab])
        if k in seen: continue
        seen.add(k); tr = {}; te = {}
        for i, (a, b) in enumerate(pairs):
            for v, (y0, y1, x0, x1) in zip(lab[i], Z[i][0]): tr.setdefault(v, []).append((a[y0:y1, x0:x1], b[y0:y1, x0:x1]))
        for i, t in enumerate(tests):
            for j, (v, (y0, y1, x0, x1)) in enumerate(zip(lab[n+i], Z[n+i][0])): te.setdefault(v, []).append((i, j, t[y0:y1, x0:x1]))
        if not set(te) <= set(tr) or len(tr) > 9: continue
        out = [t.copy() for t in tests]; fe = 1.0; say = []; ok = True
        if sum(len({(a.tobytes(), b.tobytes()) for a, b in q}) > 1 for q in tr.values()) > 4: continue   # слишком много разных законов — уже не законы
        for v, L in sorted(te.items(), key=lambda q: -sum(not uroki.eq(a, b) for a, b in tr[q[0]])):
            k = (tuple(a.tobytes() + b.tobytes() for a, b in tr[v]), tuple(w.tobytes() for _, _, w in L))
            if k not in memo: memo[k] = law(tr[v], [w for _, _, w in L])
            r = memo[k]
            if r is None or any(x.shape != w.shape for x, (_, _, w) in zip(r[0], L)): ok = False; break
            for x, (i, j, w) in zip(r[0], L): y0, y1, x0, x1 = Z[n+i][0][j]; out[i][y0:y1, x0:x1] = x
            fe = min(fe, r[1]); say.append(f'{v}: {V.txt(r[2])[:160]}' if len(tr) > 1 else V.txt(r[2])[:300])
        if ok: res.append((fe - 0.02 * (len(tr) > 1) - 0.03 * max(0, len(tr) - 2), out, f'{way}; род «{kn}»; ' + ' | '.join(say)))
        if res and max(q[0] for q in res) >= 0.97: break
    return res

# ================================================================ ВЗГЛЯД СВЕРХУ
def feats(w, all_, g):
    """Что видно в мире издалека."""
    m = int(np.bincount(w.ravel()).argmax()); v, k = np.unique(w[w != m], return_counts=True); z, kz = np.unique(w[w != 0], return_counts=True); f = {'главный цвет': m, 'чужих клеток': int(k.sum()), 'цветов': len(v) + 1}
    f['второй цвет'] = int(v[k.argmax()]) if len(v) else m; f['цвет не пустоты'] = int(z[kz.argmax()]) if len(z) else 0; f['непустых клеток'] = int(kz.sum()); f['редкий цвет'] = int(z[kz.argmin()]) if len(z) else 0
    f['середина'] = int(w[w.shape[0]//2, w.shape[1]//2]); f['первая клетка'] = int(w[0, 0]); f['симметричен'] = int(np.array_equal(w, w[:, ::-1])); f['симметричен верх-низ'] = int(np.array_equal(w, w[::-1]))
    f['кусков'] = nd.label(w != 0, np.ones((3, 3)))[1]; f['таких же миров'] = sum(x.shape == w.shape and np.array_equal(x, w) for x in all_); f['такой же формы'] = sum(x.shape == w.shape and np.array_equal(x != 0, w != 0) for x in all_)
    for c in range(10): f[f'есть цвет {c}'] = int((w == c).any())
    return f

def decide(F, y, T):
    """Одно-два условия: признак(и) мира → его цвет на карте. Голосование простых объяснений."""
    N = len(y); names = list(F[0]); X = np.array([[f[n] for n in names] for f in F]); Q = np.array([[f[n] for n in names] for f in T]); votes = [dict() for _ in T]; say = None
    def add(p, w, s):
        nonlocal say
        if any(v is None for v in p): return
        say = say or s
        for i, v in enumerate(p): votes[i][v] = votes[i].get(v, 0) + w
    for j, n in enumerate(names):
        if 'цвет' in n and not n.startswith('есть') and n != 'цветов' or n in ('середина', 'первая клетка'):
            if (X[:, j] == y).all(): add([int(v) for v in Q[:, j]], 1.0, f'возьми «{n}»')
        m = {}
        if all(m.setdefault(int(a), int(b)) == b for a, b in zip(X[:, j], y)) and len(m) < N: add([m.get(int(v)) for v in Q[:, j]], 2.0 ** -len(m), f'по признаку «{n}»: {m}')
    if say is None:
        cols = [j for j, n in enumerate(names) if 'цвет' in n and not n.startswith('есть') and n != 'цветов' or n in ('середина', 'первая клетка')]
        for j, n in enumerate(names):
            for v in np.unique(X[:, j]):
                a = X[:, j] == v
                if a.all(): continue
                def src(mask):
                    if len(set(y[mask])) == 1: return ('цвет', int(y[mask][0]))
                    return next((('поле', c) for c in cols if (X[mask, c] == y[mask]).all()), None)
                s, t = src(a), src(~a)
                if s and t: get = lambda s, i: s[1] if s[0] == 'цвет' else int(Q[i, s[1]]); add([get(s, i) if Q[i, j] == v else get(t, i) for i in range(len(T))], 0.25, f'если «{n}» = {v}: {s}, иначе {t}')
    if say is None or any(not v for v in votes): return None
    return [max(v, key=v.get) for v in votes], say

def above(pairs, tests, way, f):
    n = len(pairs); G = [a for a, _ in pairs] + list(tests); Z = cutall(f, G)
    if Z is None or any(z[1] is None or z[1] != b.shape for z, (_, b) in zip(Z, pairs)) or any(z[1] is None for z in Z): return []
    W = [[g[a:b, c:d] for a, b, c, d in z[0]] for z, g in zip(Z, G)]; F = [[feats(w, q, g) for w in q] for q, g in zip(W, G)]
    for q in F:                                                                # место мира среди других
        for k in ('чужих клеток', 'непустых клеток', 'кусков', 'цветов'):
            v = [f[k] for f in q]
            for f in q: f['больше всех: ' + k] = int(f[k] == max(v)); f['меньше всех: ' + k] = int(f[k] == min(v))
    def run(ids, k): return decide([f for i in ids for f in F[i]], np.concatenate([pairs[i][1].ravel() for i in ids]), F[k])
    r = [run(range(n), n+i) for i in range(len(tests))]
    if any(x is None for x in r): return []
    fe = 0
    for i in range(n if n > 1 else 0): q = run([j for j in range(n) if j != i], i); fe += q is not None and np.array_equal(np.array(q[0]), pairs[i][1].ravel())
    return [(fe / n, [np.array(x[0], np.int16).reshape(Z[n+i][1]) for i, x in enumerate(r)], f'{way}, взгляд сверху; {r[0][1]}')]

def choose(pairs, tests, way, f):
    """Ответ — один из миров (может быть, преображённый по закону)."""
    n = len(pairs); G = [a for a, _ in pairs] + list(tests); Z = cutall(f, G)
    if Z is None or any(len(z[0]) < 2 for z in Z): return []
    W = [[g[a:b, c:d] for a, b, c, d in z[0]] for z, g in zip(Z, G)]; F = [[feats(w, q, g) for w in q] for q, g in zip(W, G)]; res = []
    for q in F:
        for k in list(q[0]):
            v = [f[k] for f in q]
            for f in q: f['один такой: ' + k] = int(v.count(f[k]) == 1); f['больше всех: ' + k] = int(f[k] == max(v)); f['меньше всех: ' + k] = int(f[k] == min(v))
        for i, f in enumerate(q): f['первый'] = int(i == 0); f['последний'] = int(i == len(q)-1)
    hit = [[uroki.eq(w, b) for w in q] for q, (_, b) in zip(W, pairs)]
    for nm in F[0][0]:
        for v in {f[nm] for q in F[:n] for f in q}:
            s = [[i for i, f in enumerate(q) if f[nm] == v] for q in F]
            if any(len(x) != 1 for x in s): continue
            if all(hit[i][s[i][0]] for i in range(n)): res.append((1 if nm.startswith(('один', 'больше', 'меньше')) else .5, [W[n+i][s[n+i][0]] for i in range(len(tests))], f'{way}, выбрать мир: «{nm}» = {v}'))
    if not res: return []
    box = {}
    for w, o, s in res: q = box.setdefault(b''.join(x.tobytes() for x in o), [0, o, s]); q[0] += w
    L = sorted(box.values(), key=lambda q: -q[0]); tot = sum(q[0] for q in L); return [(0.9 * q[0] / tot, q[1], q[2]) for q in L[:2]]

def learn(pairs, tests, P=None, budget=15):
    """Сначала понять, где фон: он бывает любого цвета. Потом думать, будто фон — пустота."""
    s = zrenie.see(pairs, tests); R = []
    if s: R = [(n.replace('[', '[фон = пустота, ', 1), zrenie.back(f), fe) for n, f, fe in attempt(s[0], s[1], None, budget)]
    if not s or not any(q[2] >= 0.95 for q in R): R += attempt(pairs, tests, None, budget if not s else budget / 3)
    box = {}
    for a, f, fe in sorted(R, key=lambda q: -q[2]):
        o = [uroki.safe(f, t) for t in tests]
        if all(x is not None for x in o): box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a, f, fe))
    return list(box.values())

def attempt(pairs, tests, P=None, budget=35):
    R = []; t0 = time.time(); same = all(a.shape == b.shape for a, b in pairs); n = len(pairs)
    old = set()
    for way, f in WAYS.items():
        if time.time() - t0 > budget: break
        try: z = repr(cutall(f, [a for a, _ in pairs] + list(tests)))
        except Exception: continue
        if z == 'None' or z in old: continue
        old.add(z)
        def go():
            if same: return same_size(pairs, tests, way, f)
            return above(pairs, tests, way, f) + choose(pairs, tests, way, f)
        try: r = duma.alarm(14, go) or []
        except Exception:
            r = []
            if DEBUG: import traceback; traceback.print_exc()
        R += r
        if R and max(q[0] for q in R) >= 0.97: break
    if same:                                                                   # честность: спрятать пример целиком и решить его мирами
        R.sort(key=lambda q: -q[0])
        for q in range(min(2, len(R))):
            if R[q][0] >= 0.3 and n > 1 and time.time() - t0 < budget * 1.5:
                way = R[q][2].split(';')[0]; ok = 0
                for i in range(n):
                    try: h = duma.alarm(8, lambda: same_size(pairs[:i] + pairs[i+1:], [pairs[i][0]], way, WAYS[way])) or []
                    except Exception: h = []
                    ok += bool(h) and uroki.eq(max(h, key=lambda z: z[0])[1][0], pairs[i][1])
                R[q] = (ok / n if ok == n else max(ok / n * 0.95, R[q][0] * 0.6),) + R[q][1:]
    R.sort(key=lambda q: -q[0]); box = {}
    for fe, o, s in R:
        look = {t.tobytes() + bytes(t.shape): x for t, x in zip(tests, o)}; box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (f'миры [{s}] (уверенность {fe:.2f})', lambda g, look=look: look.get(g.tobytes() + bytes(g.shape)), max(0, min(1, fe))))
    return list(box.values())

DEBUG = False
