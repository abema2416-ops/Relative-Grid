# Соединение умений Ады внутри одной задачи: почистить → взять нужное → посчитать → представить → нарисовать.
# Каждое действие превращает картину в новую «промежуточную». Их можно накладывать одно на другое.
# В конце одно правило смотрит сразу на все промежуточные картины нужного размера.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, ruka, duma, svyazi

PM = {}
def table_of(g):
    k = g.tobytes() + bytes(g.shape)
    if k not in PM:
        if len(PM) > 500: PM.clear()
        p = V.pieces(g); PM[k] = (p, {n: V.piece_marks(r) for n, r in p.items() if len(r) <= 40})
    return PM[k]

def grab(kind, m, how, part):
    def f(g):
        p, M = table_of(g)
        if kind not in M: return None
        i = ruka.pick(p[kind], M[kind], m, how); return None if i is None else p[kind][i][part].astype(np.int16).copy()
    return f

def hide(kind, m, how):
    """Убрать выбранный предмет, оставить остальное."""
    def f(g):
        p, M = table_of(g)
        if kind not in M: return None
        i = ruka.pick(p[kind], M[kind], m, how)
        if i is None: return None
        _, o, y, x, _ = p[kind][i]; r = g.copy(); r[y:y+o.shape[0], x:x+o.shape[1]][o != 0] = 0; return r
    return f

MAIN = ['клеток', 'площадь', 'цветов', 'плотность', 'симметрия', 'дыр', 'таких же', 'такой же формы', 'кусков с этим цветом', 'кусков внутри', 'верх', 'лево']

def panel(kind, i):
    def f(g):
        p = uroki.split(g).get(kind); return p[i].copy() if p and i < len(p) else None
    return f

def grid_small(g):
    r = uroki.cells_grid(g)
    if not r: return None
    s, X = r; return np.array([[uroki.cell_feats(c, s)['главный цвет'] or 0 for c in row] for row in X], np.int16)

def no_lines(g):
    """Вынуть линии сетки, оставить содержимое."""
    r = uroki.cells_grid(g)
    if not r: return None
    s, _ = r; a = [i for i in range(len(g)) if not (g[i] == s).all()]; b = [j for j in range(g.shape[1]) if not (g[:, j] == s).all()]
    return g[np.ix_(a, b)].copy() if a and b else None

def unbg(g):
    c = zrenie.bg_of(g); return zrenie.swap(g, c).copy() if c else None

def shrink(g):
    """Уменьшить в целое число раз, если каждая клетка была увеличена."""
    for k in range(min(g.shape), 1, -1):
        if g.shape[0] % k == 0 and g.shape[1] % k == 0 and np.array_equal(np.kron(g[::k, ::k], np.ones((k, k), np.int16)), g): return g[::k, ::k].copy()

def ops(gs):
    """Все одиночные действия, осмысленные для этих картин."""
    A = [('фон = пустота', unbg), ('сжать', svyazi.squeeze), ('убрать пустые линии', svyazi.drop_empty), ('обрезать', lambda g: O.crop_to(g, 'обрезать')), ('ячейки → клетки', grid_small), ('без линий сетки', no_lines), ('уменьшить', shrink)]
    A += list(svyazi.cleaners().items())
    g0 = gs[0]
    for kind, p in uroki.split(g0).items(): A += [(f'{kind}: часть {i+1}', panel(kind, i)) for i in range(min(len(p), 4))]
    try: kinds = list(table_of(g0)[1])
    except Exception: kinds = []
    for kind in kinds:
        for m in MAIN + [f'клеток цвета {c}' for c in range(1, 10) if all((g == c).any() for g in gs)]:
            for how in ('самый большой', 'самый маленький', 'единственный'):
                A.append((f'взять {kind}: {how} по «{m}»', grab(kind, m, how, 0))); A.append((f'взять только сам {kind}: {how} по «{m}»', grab(kind, m, how, 1)))
        for m in ('клеток', 'цветов', 'такой же формы'):
            for how in ('самый большой', 'самый маленький', 'единственный'): A.append((f'убрать {kind}: {how} по «{m}»', hide(kind, m, how)))
    for n in duma.common(gs):
        if not n.startswith('#'): A.append((f'представить: {n}', lambda g, n=n: duma.layers_m(g).get(n)))
    for c in range(1, 10):
        if all((g == c).any() and (g != c).any() for g in gs): A.append((f'без цвета {c}', lambda g, c=c: np.where(g == c, 0, g).astype(np.int16))); A.append((f'только цвет {c}', lambda g, c=c: np.where(g == c, g, 0).astype(np.int16)))
    return A

def comp(p):
    def f(g):
        for _, h in p:
            g = uroki.safe(h, g)
            if g is None or not g.size or max(g.shape) > 30: return None
        return g
    return f

def studio(pairs, tests, sec=25, wide=6, most=260):
    """Мастерская: промежуточные картины первого и второго слоя. Одинаковые по содержанию — один раз."""
    t0 = time.time(); G = [a for a, _ in pairs] + list(tests); B = [b for _, b in pairs]; n = len(pairs)
    key = lambda X: b''.join(x.tobytes() + bytes(x.shape) for x in X); box = {key(G): ((), G)}; layer = [((), G)]
    for depth in (1, 2, 3):
        new = []
        for path, X in layer:
            if time.time() - t0 > sec: break
            try: A = ops(X)
            except Exception: continue
            for name, f in A:
                if time.time() - t0 > sec or len(box) > most * depth: break
                y = uroki.safe(f, X[0])
                if y is None or not y.size or max(y.shape) > 30 or (len(np.unique(y)) == 1 and not y.any()): continue
                Y = [y] + [uroki.safe(f, x) for x in X[1:]]
                if any(q is None or not q.size or max(q.shape) > 30 for q in Y): continue
                k = key(Y)
                if k in box: continue
                box[k] = (path + ((name, f),), Y); new.append(box[k])
        # развивать разные по духу картины: близкие к ответу и заметно упростившие сцену
        d = lambda q: sum(duma.far(x, b) for x, b in zip(q[1], B)); s = lambda q: sum(int((x != 0).sum()) for x in q[1])
        near = sorted(new, key=d)[:wide]; layer = near + [q for q in sorted(new, key=s) if s(q) > 3 * n and not any(q is z for z in near)][:wide]
    return list(box.values())

def show(p): return ' → '.join(n for n, _ in p) or 'как есть'

def joint_lens(items, extra=None):
    """Одна главная картина и все остальные того же размера — видны сразу."""
    F = [(show(p), comp(p)) for p, _ in items]
    def L(g):
        m = F[0][1](g)
        if m is None: return None
        ex = {}
        for n, f in F[1:]:
            x = f(g)
            if x is None or x.shape != m.shape: return None
            ex[f'[{n}]'] = x
        if extra:
            e = extra(g)
            if e is None or e[0].shape != m.shape: return None
            ex.update({(k if k.startswith('#') else f'[{k}]'): v for k, v in e[1].items()})
        return m, ex
    return L

def learn(pairs, tests, P=None):
    R = []; n = len(pairs); B = [b for _, b in pairs]; t0 = time.time()
    def attempt(f, sec):
        try: R.extend(q[:3] for q in duma.alarm(sec, f))
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    S = duma.alarm(45, lambda: studio(pairs, tests))
    if not S: return []
    far = lambda q: sum(duma.far(x, b) for x, b in zip(q[1], B)); S.sort(key=lambda q: (far(q), len(q[0])))
    for p, X in S:                                                            # промежуточная картина уже и есть ответ (или её поворот)
        for fn, F in V.FIN.items():
            if all(uroki.eq(F(x), b) for x, b in zip(X, B)): R.append((f'соединение: {show(p)}{fn}', lambda g, f=comp(p), F=F: (lambda r: None if r is None else F(r).copy())(f(g)), 1.0))
    R = sorted(R, key=lambda q: len(q[0]))[:6]
    fit = [q for q in S if all(x.shape == b.shape for x, b in zip(q[1], B))]
    fit = [q for q in fit if all(x.shape == y.shape for x, y in zip(q[1][n:], fit[0][1][n:]))] if fit else []
    size = svyazi.size_law(pairs); sheet = svyazi.sheet_lens(size[0], svyazi.count_keys(pairs, tests, 12)) if size and all(size[0](a) == b.shape for a, b in pairs) else None
    if fit and (len(fit) > 1 or sheet):
        for k in (12, 45):                                                    # сначала немного самых близких картин, потом все
            L = joint_lens(fit[:k], sheet); attempt(lambda: V.look_through(pairs, tests, f'соединение {min(k, len(fit))} картин', L, 3), 25)
            if any(q[2] == 1 for q in R): break
        if not any(q[2] == 1 for q in R): attempt(lambda: svyazi.learn_needed(pairs, tests, joint_lens(fit[:30], sheet), 'соединение', 9), 25)
        if not any(q[2] == 1 for q in R): attempt(lambda: ruka.learn_draw(pairs, tests, joint_lens(fit[:12]), ' [соединение]', 6), 12)
    # дальше решать промежуточную картину другими умениями: числа, выбор куска, осязание
    mid = sorted((q for q in S if q[0]), key=lambda q: (len(q[0]), sum(x.size for x in q[1])))
    def deeper(X, T):
        out = []; same = all(x.shape == b.shape for x, b in X)
        try: out += [(a, f, min(1.0, int(a.rsplit('объяснений: ', 1)[1][:-1]) / 10)) for a, f in V.learn_pieces_vote(X, T)[:1]]
        except Exception: pass
        if not same:
            try: out += svyazi.learn_numbers(X, T, 1)[:1]
            except Exception: pass
        else:
            try: out += O.learn_touch(X, T, 3)[:1]
            except Exception: pass
        return out
    for p, X in ([q for q in fit if q[0]][:6] + mid[:60]):
        if time.time() - t0 > 110 or sum(q[2] == 1 for q in R) >= 3: break
        Q = list(zip(X, B)); attempt(lambda: [(f'соединение: {show(p)} → {a}', lambda g, f=f, h=comp(p): (lambda r: None if r is None else f(r))(h(g)), fe) for a, f, fe in deeper(Q, X[n:]) if fe > 0], 6)
    box = {}
    for a, f, fe in R:
        o = duma.alarm(12, lambda: [uroki.safe(f, t) for t in tests])
        if not o or any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, [0, a, f, fe]); q[0] += 1
        if fe > q[3]: q[1:] = [a, f, fe]
    return [(a, f, fe) for c, a, f, fe in sorted(box.values(), key=lambda q: (-q[3], -q[0], len(q[1])))]

DEBUG = False
