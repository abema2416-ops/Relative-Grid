# Уроки для Ады: не зубрёжка ответов, а понимание метода.
# Каждый урок = 1) объяснение простыми словами (что увидеть, какой метод, какой тип решения),
#               2) метод, который сам подбирает свои параметры по учебным парам задачи,
#               3) генератор НОВЫХ похожих задач (другие размеры, цвета, места, параметры).
# Ада сдаёт урок, только если решает 100% свежих похожих задач, которых никто раньше не видел.
# Ответы настоящих задач ARC в уроки не вписаны: проверка на них — отдельный экзамен.
import itertools
import numpy as np
from arc import safe

LESSONS = []

def lesson(name, explain):
    def deco(learn):
        LESSONS.append({'имя': name, 'объяснение': explain, 'learn': learn, 'gen': None})
        return learn
    return deco

def generator(name):
    def deco(g):
        [L for L in LESSONS if L['имя'] == name][0]['gen'] = g
        return g
    return deco

def eq(a, b):
    return a is not None and a.shape == b.shape and np.array_equal(a, b)

def fits(f, pairs):
    return all(eq(safe(f, a), b) for a, b in pairs)

def I(x):
    return np.asarray(x, np.int16)

def comps(g, bg=0, diag=False, by_color=True):
    """Связные куски: одного цвета (by_color) или любого не-фона."""
    H, W = g.shape; seen = np.zeros(g.shape, bool); out = []
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if diag else [])
    for y in range(H):
        for x in range(W):
            if seen[y, x] or g[y, x] == bg: continue
            c0 = g[y, x]; st = [(y, x)]; seen[y, x] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a, b))
                for dy, dx in nb:
                    c, d = a+dy, b+dx
                    if 0 <= c < H and 0 <= d < W and not seen[c, d] and g[c, d] != bg and (not by_color or g[c, d] == c0):
                        seen[c, d] = True; st.append((c, d))
            out.append(cells)
    return out

# ---------------------------------------------------------------- 1. Панели и логика
def split(g):
    """Все способы разрезать картинку на одинаковые панели: по линиям-разделителям или поровну."""
    H, W = g.shape; res = {}
    for axis in (0, 1):
        n = H if axis == 0 else W
        line = (lambda i: g[i, :]) if axis == 0 else (lambda i: g[:, i])
        for c in set(np.unique(g).tolist()) - {0}:
            lines = [i for i in range(n) if np.all(line(i) == c)]
            if not lines or len(lines) >= n - 1: continue
            cuts = [-1] + lines + [n]; parts = []
            for a, b in zip(cuts, cuts[1:]):
                if b - a > 1: parts.append(g[a+1:b, :] if axis == 0 else g[:, a+1:b])
            if len(parts) >= 2 and len({p.shape for p in parts}) == 1:
                res[f'разделитель-{"строки" if axis == 0 else "столбцы"} цвета {c}'] = parts
        for k in (2, 3, 4):
            if n % k == 0 and axis == 0 and H % 2 == 0 and W % 2 == 0 and k == 2:
                h2, w2 = H // 2, W // 2
                res['четверти'] = [g[:h2, :w2], g[:h2, w2:], g[h2:, :w2], g[h2:, w2:]]
            if n % k == 0:
                m = n // k
                res[f'поровну-{k}-{"по высоте" if axis == 0 else "по ширине"}'] = [g[i*m:(i+1)*m, :] if axis == 0 else g[:, i*m:(i+1)*m] for i in range(k)]
    rows = [i for i in range(H) if len(np.unique(g[i])) == 1 and g[i, 0] != 0]
    cols = [j for j in range(W) if len(np.unique(g[:, j])) == 1 and g[0, j] != 0]
    if len(rows) == 1 and len(cols) == 1 and rows[0] == H // 2 and cols[0] == W // 2:
        y, x = rows[0], cols[0]
        res['четверти за крестом'] = [g[:y, :x], g[:y, x+1:], g[y+1:, :x], g[y+1:, x+1:]]
    return res

OPS = {'И': lambda a, b: a & b, 'ИЛИ': lambda a, b: a | b, 'ИЛИ-только-одно': lambda a, b: a ^ b,
       'НИ одного': lambda a, b: ~(a | b), 'первое без второго': lambda a, b: a & ~b,
       'второе без первого': lambda a, b: b & ~a, 'не оба': lambda a, b: ~(a & b)}

def _kinds(pairs, k=None):
    ks = None
    for a, b in pairs:
        s = {n for n, p in split(a).items() if p[0].shape == b.shape and (k is None or len(p) == k)}
        ks = s if ks is None else ks & s
    return sorted(ks or [])

@lesson('панели и логика',
        'Картинка разрезана линией (или ровно пополам) на две одинаковые панели. Смотри не на рисунок, а на '
        '«где закрашено». Ответ — клетка закрашена, если: в обеих панелях (И), хотя бы в одной (ИЛИ), ровно в одной, '
        'ни в одной... Выбери правило и цвет, которые подходят ко ВСЕМ примерам. Если панелей больше двух — '
        'их накладывают одну на другую по очереди, и верхняя закрывает нижние.')
def learn_panels(pairs):
    out = []
    ocols = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]))
    for kind in _kinds(pairs, 2):
        for tn, T in (('', lambda p: p), (', вторая отражена лево-право', lambda p: p[:, ::-1]), (', вторая отражена верх-низ', lambda p: p[::-1])):
            for first_top in (True, False):
                def f(g, kind=kind, T=T, first_top=first_top):
                    p = split(g).get(kind)
                    if p is None or len(p) != 2: return None
                    a_, b_ = p[0], T(p[1])
                    if a_.shape != b_.shape: return None
                    top, bot = (a_, b_) if first_top else (b_, a_)
                    return np.where(top != 0, top, bot).astype(np.int16)
                if tn and fits(f, pairs): return [(f'сложить пополам «{kind}»{tn}, сверху {"первая" if first_top else "вторая"}', f)]
        for opn, op in OPS.items():
            for c in ocols:
                for ob in ocols:
                    if c == ob: continue
                    def f(g, kind=kind, op=op, c=c, ob=ob):
                        p = split(g).get(kind)
                        if p is None or len(p) != 2: return None
                        return np.where(op(p[0] != 0, p[1] != 0), c, ob).astype(np.int16)
                    if fits(f, pairs): out.append((f'панели «{kind}»: {opn} → цвет {c}', f))
                if out: return out
    for kind in _kinds(pairs):
        k = len(split(pairs[0][0])[kind])
        if k > 4: continue
        for order in itertools.permutations(range(k)):
            def f(g, kind=kind, order=order):
                p = split(g).get(kind)
                if p is None or len(p) != len(order): return None
                r = p[order[-1]].copy()
                for i in reversed(order[:-1]): r = np.where(p[i] != 0, p[i], r)
                return r
            if fits(f, pairs): return [(f'панели «{kind}» наложены, сверху {order[0]+1}-я', f)]
    return out

@generator('панели и логика')
def gen_panels(rng):
    H, W = rng.integers(3, 7), rng.integers(3, 7); axis = rng.integers(2); sep = rng.integers(2)
    ca, cb, cs, co = rng.choice(range(1, 10), 4, replace=False)
    opn = rng.choice(list(OPS)); op = OPS[opn]
    def one():
        A = (rng.random((H, W)) < 0.5); B = (rng.random((H, W)) < 0.5)
        pa, pb = np.where(A, ca, 0), np.where(B, cb, 0)
        mid = [np.full((H, 1) if axis else (1, W), cs)] if sep else []
        x = np.concatenate([pa] + mid + [pb], axis=1 if axis else 0)
        return x, np.where(op(A, B), co, 0)
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 2. Выбрать панель
SEL = {
    'та, что не похожа на остальные': lambda ps: [i for i in range(len(ps)) if sum(np.array_equal(ps[i], q) for q in ps) == 1],
    'больше всего закрашенных клеток': lambda ps: [int(np.argmax([np.count_nonzero(p) for p in ps]))],
    'меньше всего закрашенных клеток': lambda ps: [int(np.argmin([np.count_nonzero(p) for p in ps]))],
    'больше всего цветов': lambda ps: [int(np.argmax([len(set(np.unique(p).tolist()) - {0}) for p in ps]))],
    'симметричная': lambda ps: [i for i, p in enumerate(ps) if np.array_equal(p, p[:, ::-1])],
    'несимметричная': lambda ps: [i for i, p in enumerate(ps) if not np.array_equal(p, p[:, ::-1])],
    'несимметричная по диагонали': lambda ps: [i for i, p in enumerate(ps) if p.shape[0] != p.shape[1] or not np.array_equal(p, p.T)],
    'симметричная по диагонали': lambda ps: [i for i, p in enumerate(ps) if p.shape[0] == p.shape[1] and np.array_equal(p, p.T)],
}

@lesson('выбрать панель',
        'Картинка состоит из одинаковых по размеру панелей, а ответ — одна из них. Найди признак, по которому '
        'её выбирают: всегда одно место (первая, вторая...) или особая — не похожая на другие, самая закрашенная, '
        'самая пустая, самая пёстрая, единственная симметричная. Признак должен работать во всех примерах.')
def learn_select(pairs):
    out = []
    for kind in _kinds(pairs):
        k = len(split(pairs[0][0])[kind])
        for i in range(k):
            f = (lambda kind, i: lambda g: (lambda p: p[i] if p and len(p) > i else None)(split(g).get(kind)))(kind, i)
            if fits(f, pairs): out.append((f'панель №{i+1} при разрезе «{kind}»', f))
        for sn, s in SEL.items():
            def f(g, kind=kind, s=s):
                p = split(g).get(kind)
                if not p: return None
                idx = s(p)
                return p[idx[0]] if len(idx) == 1 else None
            if fits(f, pairs): out.append((f'панель «{sn}» при разрезе «{kind}»', f))
        if out: return out[:2]
    return out

@generator('выбрать панель')
def gen_select(rng):
    k = int(rng.integers(2, 5)); h, w = int(rng.integers(2, 5)), int(rng.integers(2, 5)); axis = rng.integers(2)
    sep = rng.integers(2); cs = int(rng.integers(1, 10)); rule = rng.choice(['место', 'не похожа', 'больше'] if k >= 3 else ['место', 'больше'])
    pos = int(rng.integers(k))
    def one():
        cols = [c for c in range(1, 10) if c != cs]
        base = np.where(rng.random((h, w)) < 0.5, rng.choice(cols), 0)
        ps = [np.where(rng.random((h, w)) < 0.5, rng.choice(cols), 0) for _ in range(k)]
        if rule == 'не похожа':
            ps = [base.copy() for _ in range(k)]; j = int(rng.integers(k)); d = base.copy()
            while np.array_equal(d, base): d = np.where(rng.random((h, w)) < 0.5, rng.choice(cols), 0)
            ps[j] = d; ans = d
        elif rule == 'больше':
            cnt = rng.choice(range(1, h*w), k, replace=False) if h*w-1 >= k else None
            if cnt is None: return None
            ps = []
            for n in cnt:
                m = np.zeros(h*w, int); m[rng.choice(h*w, int(n), replace=False)] = 1
                ps.append(np.where(m.reshape(h, w), rng.choice(cols), 0))
            ans = ps[int(np.argmax(cnt))]
        else: ans = ps[pos]
        parts = []
        for i, p in enumerate(ps):
            if i and sep: parts.append(np.full((h, 1) if axis else (1, w), cs))
            parts.append(p)
        return np.concatenate(parts, axis=1 if axis else 0), ans
    r = [one() for _ in range(4)]
    return None if any(x is None for x in r) else r

# ---------------------------------------------------------------- 3. Признак → ответ
def feats(g):
    nz = g[g != 0]; vals, cnt = np.unique(nz, return_counts=True) if nz.size else (np.array([]), np.array([]))
    ys, xs = np.nonzero(g)
    mask = (g != 0)
    if ys.size: mask = mask[ys.min():ys.max()+1, xs.min():xs.max()+1]
    return {
        'сколько цветов': len(vals),
        'сколько закрашенных клеток': int(nz.size),
        'сколько кусков': len(comps(g, 0, True, False)),
        'сколько кусков (без диагоналей)': len(comps(g, 0, False, False)),
        'симметрия лево-право': bool(np.array_equal(g, g[:, ::-1])),
        'симметрия верх-низ': bool(np.array_equal(g, g[::-1, :])),
        'самый частый цвет': int(vals[np.argmax(cnt)]) if len(vals) else 0,
        'самый редкий цвет': int(vals[np.argmin(cnt)]) if len(vals) else 0,
        'форма закрашенного': (mask.shape, mask.tobytes()),
    }

@lesson('признак → ответ',
        'Иногда ответ зависит не от каждой клетки, а от одного признака всей картинки: сколько в ней цветов, '
        'сколько закрашенных клеток или кусков, симметрична ли она, какой цвет главный, какая у неё форма. '
        'Сравни примеры: найди один признак, у которого одинаковое значение всегда даёт одинаковый ответ. '
        'Если признак — число n, ответ может быть полоской длиной n из главного цвета.')
def learn_feature(pairs):
    out = []
    for name in ('сколько закрашенных клеток', 'сколько кусков', 'сколько кусков (без диагоналей)', 'сколько цветов'):
        for orient in ('строка', 'столбец'):
            for colr in ('самый частый цвет', 'самый редкий цвет'):
                def f(g, name=name, orient=orient, colr=colr):
                    fv = feats(g); n = fv[name]
                    if n < 1: return None
                    return np.full((1, n) if orient == 'строка' else (n, 1), fv[colr], np.int16)
                if fits(f, pairs): out.append((f'полоска ({orient}) длиной «{name}», цвет — {colr}', f))
    F = [feats(a) for a, _ in pairs]
    outs = [b.tobytes() + bytes(b.shape) for _, b in pairs]
    if len(set(outs)) >= 2:
        for name in F[0]:
            table = {}; ok = True
            for fv, (a, b), o in zip(F, pairs, outs):
                v = fv[name]
                if v in table and table[v][0] != o: ok = False; break
                table[v] = (o, b)
            # доказательство правила: хотя бы одно значение признака встретилось дважды и дало тот же ответ
            if not ok or len(table) < 2 or len(table) == len(pairs): continue
            f = (lambda name, table: lambda g: (lambda v: table[v][1] if v in table else None)(feats(g)[name]))(name, table)
            out.append((f'ответ по признаку «{name}»', f))
    return out

@generator('признак → ответ')
def gen_feature(rng):
    kind = rng.choice(['симметрия', 'цвета', 'полоска'])
    H, W = int(rng.integers(3, 6)), int(rng.integers(3, 6))
    oc = rng.choice(range(1, 10), 4, replace=False); NS = [int(v) for v in rng.choice([1, 2, 3], 2, replace=False)]
    def one(i):
        if kind == 'симметрия':
            sym = (i % 2 == 0) if i < 3 else bool(rng.integers(2)); c = int(rng.integers(1, 10))
            h = np.where(rng.random((H, (W+1)//2)) < 0.5, c, 0)
            x = np.concatenate([h, h[:, ::-1][:, W % 2:]], axis=1)
            if not sym:
                while np.array_equal(x, x[:, ::-1]): x[rng.integers(H), rng.integers(W)] = c if rng.random() < .5 else 0
            return x, I([[oc[0] if sym else oc[1]]])
        if kind == 'цвета':
            n = [NS[0], NS[1], NS[0]][i] if i < 3 else int(rng.choice(NS)); cs = rng.choice(range(1, 10), n, replace=False)
            x = rng.choice(cs, (H, W))
            return x, np.full((2, 2), oc[n])
        c = int(rng.integers(1, 10)); n = int(rng.integers(1, min(H*W, 8)))
        m = np.zeros(H*W, int); m[rng.choice(H*W, n, replace=False)] = c
        return m.reshape(H, W), np.full((1, n), c)
    return [one(i) for i in range(4)]

# ---------------------------------------------------------------- 4. Строка за строкой
def line_feats(r):
    nz = np.nonzero(r)[0]
    return {'одноцветная': bool(np.all(r == r[0])), 'где закрашено': tuple(nz.tolist()),
            'набор цветов': tuple(sorted(set(r.tolist()) - {0})), 'сколько закрашено': int(nz.size),
            'вся строка': r.tobytes()}

@lesson('строка за строкой',
        'Ответ собирается по строкам (или по столбцам): каждая строка ответа зависит только от своей строки '
        'входа. Найди, что в строке важно — одноцветная ли она, где в ней закрашенная клетка, какие в ней цвета — '
        'и составь таблицу «признак строки → строка ответа», одинаковую во всех примерах.')
def learn_rows(pairs):
    out = []
    for axis in (0, 1):
        P = pairs if axis == 0 else [(a.T, b.T) for a, b in pairs]
        if not all(a.shape[0] == b.shape[0] for a, b in P): continue
        for name in line_feats(P[0][0][0]):
            table = {}; ok = True
            for a, b in P:
                for ra, rb in zip(a, b):
                    v = line_feats(ra)[name]
                    if v in table and not np.array_equal(table[v], rb): ok = False; break
                    table[v] = rb
                if not ok: break
            if not ok or len(table) < 2: continue
            def f(g, name=name, table=table, axis=axis):
                G = g if axis == 0 else g.T; rows = []
                for r in G:
                    v = line_feats(r)[name]
                    if v not in table: return None
                    rows.append(table[v])
                if len({len(r) for r in rows}) != 1: return None
                R = np.array(rows, np.int16); return R if axis == 0 else R.T
            if fits(f, pairs):
                out.append((f'{"строка" if axis == 0 else "столбец"} за {"строкой" if axis == 0 else "столбцом"} по признаку «{name}»', f))
    return out

@generator('строка за строкой')
def gen_rows(rng):
    H, W = int(rng.integers(3, 6)), int(rng.integers(3, 6)); kind = rng.choice(['где', 'одноцветная'])
    oc = rng.choice(range(1, 10), W + 2, replace=False); mark = int(rng.integers(1, 10)); tr = bool(rng.integers(2))
    seen_pos = []
    def one(test=False):
        if kind == 'где':
            pos = rng.choice(sorted(set(seen_pos)), size=H) if test else rng.integers(W, size=H)
            seen_pos.extend(pos.tolist()); x = np.zeros((H, W), int); x[np.arange(H), pos] = mark
            y = np.repeat(oc[pos][:, None], W, axis=1)
        else:
            cs = rng.choice(range(1, 10), 3, replace=False); x = rng.choice(cs, (H, W))
            uni = rng.random(H) < 0.5; x[uni] = x[uni, :1]
            for i in np.nonzero(~uni)[0]:
                while np.all(x[i] == x[i, 0]): x[i, rng.integers(W)] = rng.choice(cs)
            y = np.where(uni[:, None], oc[0], 0).repeat(W, axis=1)
        return (x.T, y.T) if tr else (x, y)
    return [one() for _ in range(3)] + [one(True)]

# ---------------------------------------------------------------- 5. Роли цветов
def roles(g, how):
    v, c = np.unique(g, return_counts=True)
    if how == 'по частоте': return [int(x) for x in v[np.lexsort((v, -c))]]
    return [int(x) for x in v]

@lesson('роли цветов',
        'Цвета в разных примерах разные, но у каждого цвета есть роль: самый частый, второй, самый редкий '
        '(или: постоянный цвет и «тот, что меняется»). Правило пишется не через «синий → красный», а через роли: '
        '«частый становится цветом редкого, редкий исчезает». Так правило переносится на любые новые цвета.')
def learn_roles(pairs):
    out = []
    if not all(a.shape == b.shape for a, b in pairs): return out
    common = set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs])
    systems = {'по частоте': lambda g: roles(g, 'по частоте'),
               'постоянные и меняющиеся': lambda g: sorted(set(np.unique(g).tolist()) & common) + sorted(set(np.unique(g).tolist()) - common)}
    for sn, R in systems.items():
        Ls = [R(a) for a, _ in pairs]
        if len({len(l) for l in Ls}) != 1: continue
        k = len(Ls[0]); rule = {}; ok = True
        for (a, b), L in zip(pairs, Ls):
            for i, col in enumerate(L):
                ys = np.unique(b[a == col])
                if len(ys) != 1: ok = False; break
                y = int(ys[0]); cand = {('роль', j) for j, cc in enumerate(L) if cc == y} | {('цвет', y)}
                rule[i] = rule.get(i, cand) & cand
                if not rule[i]: ok = False; break
            if not ok: break
        if not ok: continue
        pick = {i: sorted(s, key=lambda t: t[0] != 'роль')[0] for i, s in rule.items()}
        if all(pick[i] == ('роль', i) for i in pick): continue
        def f(g, R=R, pick=pick, k=k):
            L = R(g)
            if len(L) != k: return None
            r = g.copy()
            for i, col in enumerate(L):
                t, v = pick[i]; r[g == col] = L[v] if t == 'роль' else v
            return r
        if fits(f, pairs): out.append((f'роли цветов ({sn})', f)); return out
    return out

@generator('роли цветов')
def gen_roles(rng):
    H, W = int(rng.integers(3, 7)), int(rng.integers(3, 7)); perm = rng.permutation(3); kill = int(rng.integers(3))
    def one():
        cs = rng.choice(range(1, 10), 3, replace=False); n = H*W
        counts = sorted(rng.choice(range(1, n), 2, replace=False))
        a, b2 = counts[0], counts[1]
        if b2 - a < 1 or n - b2 <= b2 - a or b2 - a <= a: return None
        flat = np.array([cs[2]]*a + [cs[1]]*(b2-a) + [cs[0]]*(n-b2)); rng.shuffle(flat); x = flat.reshape(H, W)
        L = roles(x, 'по частоте'); y = x.copy()
        for i, col in enumerate(L): y[x == col] = 0 if i == kill else L[perm[i]]
        return x, y
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(t is not None for t in r): return r
    return None

# ---------------------------------------------------------------- 6. Куски по свойству
def piece_feats(cells, g):
    ys = [c[0] for c in cells]; xs = [c[1] for c in cells]; H, W = g.shape
    h, w = max(ys)-min(ys)+1, max(xs)-min(xs)+1
    # сначала грубые признаки «да/нет» (бритва Оккама), точный размер — последним
    return {'одиночная клетка': len(cells) == 1,
            'касается края': min(ys) == 0 or min(xs) == 0 or max(ys) == H-1 or max(xs) == W-1,
            'прямоугольник': h*w == len(cells), 'горизонтальный': w > h, 'вертикальный': h > w,
            'размер': len(cells)}

@lesson('куски по свойству',
        'Каждый кусок (связные клетки одного цвета) перекрашивается целиком, и новый цвет зависит от его '
        'свойства: размера, того, одиночная ли это клетка, касается ли он края, прямоугольный ли он, лежит или стоит. '
        'Попробуй считать соседями только стороны, а потом стороны и углы. Правило «свойство → цвет» должно '
        'совпасть во всех примерах; если кусок не меняется — значит его свойство не входит в правило.')
def learn_pieces(pairs):
    out = []
    if not all(a.shape == b.shape for a, b in pairs): return out
    for diag in (False, True):
        P = [(a, b, comps(a, 0, diag, True)) for a, b in pairs]
        if any(not ps for _, _, ps in P): continue
        for name in piece_feats(P[0][2][0], P[0][0]):
            table = {}; ok = True
            for a, b, ps in P:
                if np.any((a == 0) & (b != 0)): ok = False; break
                for cells in ps:
                    ys = np.unique([b[y, x] for y, x in cells])
                    if len(ys) != 1: ok = False; break
                    col = int(a[cells[0]]); key = (col, piece_feats(cells, a)[name]); y = int(ys[0])
                    if table.get(key, y) != y: ok = False; break
                    table[key] = y
                if not ok: break
            if not ok or all(k[0] == v for k, v in table.items()): continue
            def f(g, name=name, table=table, diag=diag):
                r = g.copy()
                for cells in comps(g, 0, diag, True):
                    key = (int(g[cells[0]]), piece_feats(cells, g)[name])
                    if key not in table:
                        if any(k[0] == key[0] for k in table) and not isinstance(key[1], bool): return None
                        continue
                    for y, x in cells: r[y, x] = table[key]
                return r
            if fits(f, pairs): out.append((f'куски перекрашены по свойству «{name}»{" (с диагоналями)" if diag else ""}', f))
    return out

@generator('куски по свойству')
def gen_pieces(rng):
    H, W = int(rng.integers(6, 11)), int(rng.integers(6, 11)); c = int(rng.integers(1, 10))
    t, e = rng.choice([x for x in range(1, 10) if x != c], 2, replace=False); kind = rng.choice(['одиночная', 'прямоугольник'])
    def one():
        x = np.zeros((H, W), int); y = x.copy(); occ = np.zeros((H+2, W+2), bool)
        for _ in range(int(rng.integers(3, 6))):
            if kind == 'одиночная': h, w = (1, 1) if rng.random() < .5 else ((1, 2) if rng.random() < .5 else (2, 1))
            else: h, w = int(rng.integers(1, 4)), int(rng.integers(1, 4))
            yy, xx = int(rng.integers(0, H-h+1)), int(rng.integers(0, W-w+1))
            if occ[yy:yy+h+2, xx:xx+w+2].any(): continue
            occ[yy+1:yy+h+1, xx+1:xx+w+1] = True; m = np.ones((h, w), bool)
            if kind == 'прямоугольник' and h*w > 2 and rng.random() < .5: m[int(rng.integers(h)), int(rng.integers(w))] = False
            if kind == 'прямоугольник' and not m[0].any(): m[0, 0] = True
            x[yy:yy+h, xx:xx+w][m] = c
        kinds = set()
        for cells in comps(x, 0, False, True):
            pf = piece_feats(cells, x); good = pf['одиночная клетка'] if kind == 'одиночная' else pf['прямоугольник']
            kinds.add(good)
            for a, b in cells: y[a, b] = t if good else c
        return (x, y) if kinds == {True, False} else None
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 7. Мозаика из поворотов
D4 = {'как есть': lambda g: g, 'зеркало лево-право': lambda g: g[:, ::-1], 'зеркало верх-низ': lambda g: g[::-1, :],
      'поворот на 180°': lambda g: g[::-1, ::-1], 'поворот на 90°': lambda g: np.rot90(g, -1),
      'поворот на 270°': lambda g: np.rot90(g, 1), 'по диагонали': lambda g: g.T, 'по другой диагонали': lambda g: np.rot90(g, 2).T}

@lesson('мозаика из поворотов',
        'Ответ больше входа в целое число раз и состоит из клеток-копий входа. Каждая копия — сам вход, '
        'повёрнутый или отражённый, а иногда пустая. Найди для каждого места мозаики, какой поворот там стоит; '
        'либо правило «копия стоит там, где во входе закрашена клетка» (картинка из самой себя).')
def learn_mosaic(pairs):
    out = []
    a0, b0 = pairs[0]; H, W = a0.shape
    if b0.shape[0] % H or b0.shape[1] % W: return out
    ky, kx = b0.shape[0] // H, b0.shape[1] // W
    if ky * kx < 2 or not all(b.shape == (a.shape[0]*ky, a.shape[1]*kx) for a, b in pairs): return out
    plan = {}
    for a, b in pairs:
        h, w = a.shape
        for i in range(ky):
            for j in range(kx):
                blk = b[i*h:(i+1)*h, j*w:(j+1)*w]
                s = {n for n, T in D4.items() if eq(T(a), blk)} | ({'пусто'} if not blk.any() else set())
                plan[(i, j)] = plan.get((i, j), s) & s
    if all(plan.values()):
        pick = {k: sorted(v, key=lambda n: list(D4).index(n) if n in D4 else 99)[0] for k, v in plan.items()}
        def f(g, pick=pick):
            h, w = g.shape; r = np.zeros((h*ky, w*kx), np.int16)
            for (i, j), n in pick.items():
                if n != 'пусто':
                    blk = D4[n](g)
                    if blk.shape != (h, w): return None
                    r[i*h:(i+1)*h, j*w:(j+1)*w] = blk
            return r
        if fits(f, pairs): return [('мозаика: ' + ', '.join(pick[(i, j)] for i in range(ky) for j in range(kx)), f)]
    if (ky, kx) == (H, W):
        conds = [('закрашено', lambda g, i, j: g[i, j] != 0), ('пусто', lambda g, i, j: g[i, j] == 0),
                 ('клетка главного цвета', lambda g, i, j: g[i, j] == np.bincount(g.ravel()).argmax())]
        conds += [(f'клетка цвета {c}', (lambda c: lambda g, i, j: g[i, j] == c)(c)) for c in range(1, 10)]
        for cn, cond in conds:
            for n, T in D4.items():
                def f(g, cond=cond, T=T):
                    h, w = g.shape; r = np.zeros((h*h, w*w), np.int16); blk = T(g)
                    if blk.shape != (h, w): return None
                    for i in range(h):
                        for j in range(w):
                            if cond(g, i, j): r[i*h:(i+1)*h, j*w:(j+1)*w] = blk
                    return r
                if fits(f, pairs): return [(f'картинка из самой себя: копия «{n}» там, где {cn}', f)]
    return out

@generator('мозаика из поворотов')
def gen_mosaic(rng):
    ky, kx = int(rng.integers(1, 4)), int(rng.integers(1, 4))
    if ky * kx < 2: kx = 2
    names = list(D4)[:4] + ['пусто']; plan = [[rng.choice(names) for _ in range(kx)] for _ in range(ky)]
    if all(p == 'пусто' for row in plan for p in row): plan[0][0] = 'как есть'
    h, w = int(rng.integers(2, 5)), int(rng.integers(2, 5))
    def one():
        x = rng.choice(range(10), (h, w)); y = np.zeros((h*ky, w*kx), int)
        for i in range(ky):
            for j in range(kx):
                if plan[i][j] != 'пусто': y[i*h:(i+1)*h, j*w:(j+1)*w] = D4[plan[i][j]](x)
        return x, y
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 8. Узор по диагоналям и лучи
@lesson('узор и лучи',
        'Видна только часть узора, а ответ — весь узор. Узор может повторяться по строкам, по столбцам или по '
        'диагоналям: цвет клетки зависит от (строка + столбец) или (строка − столбец) по модулю шага. '
        'Найди шаг по видимым клеткам и закрась всё. Другой случай: каждая цветная клетка пускает луч в одну '
        'сторону до края; сторону находишь по примерам, иногда холст ответа больше входа.')
def learn_lattice(pairs):
    out = []
    if all(a.shape == b.shape for a, b in pairs):
        for kind, fn in (('строка+столбец', lambda y, x: y + x), ('строка−столбец', lambda y, x: y - x),
                         ('строка', lambda y, x: y), ('столбец', lambda y, x: x)):
            for k in range(2, 8):
                def f(g, fn=fn, k=k):
                    H, W = g.shape; C = {}
                    for y in range(H):
                        for x in range(W):
                            if g[y, x]:
                                r = fn(y, x) % k
                                if C.get(r, g[y, x]) != g[y, x]: return None
                                C[r] = g[y, x]
                    if len(C) < k: return None
                    return np.array([[C[fn(y, x) % k] for x in range(W)] for y in range(H)], np.int16)
                if fits(f, pairs): return [(f'узор: цвет зависит от «{kind}» с шагом {k}', f)]
    for s in (1, 2, 3):
        if not all(b.shape == (a.shape[0]*s, a.shape[1]*s) for a, b in pairs): continue
        for d in ((1, 1), (1, -1), (-1, 1), (-1, -1), (0, 1), (1, 0), (0, -1), (-1, 0)):
            def f(g, s=s, d=d):
                H, W = g.shape; r = np.zeros((H*s, W*s), np.int16); r[:H, :W] = g
                for y, x in zip(*np.nonzero(g)):
                    a, b = y + d[0], x + d[1]
                    while 0 <= a < H*s and 0 <= b < W*s:
                        if r[a, b] == 0: r[a, b] = g[y, x]
                        a += d[0]; b += d[1]
                return r
            if fits(f, pairs): return [(f'лучи в сторону {d}, холст ×{s}', f)]
    return out

@generator('узор и лучи')
def gen_lattice(rng):
    if rng.random() < 0.5:
        k = int(rng.integers(2, 6)); fn = [lambda y, x: y + x, lambda y, x: y - x][rng.integers(2)]
        def one():
            H, W = int(rng.integers(k+2, 10)), int(rng.integers(k+2, 10)); C = rng.choice(range(1, 10), k, replace=False)
            y = np.array([[C[fn(a, b) % k] for b in range(W)] for a in range(H)]); x = y.copy()
            m = rng.random((H, W)) < 0.55
            x[m] = 0
            for r in range(k):  # каждый остаток должен быть виден хотя бы раз
                cells = [(a, b) for a in range(H) for b in range(W) if fn(a, b) % k == r]
                a, b = cells[rng.integers(len(cells))]; x[a, b] = y[a, b]
            return x, y
        return [one() for _ in range(4)]
    s = int(rng.integers(1, 3)); d = [(1, 1), (1, -1), (0, 1), (1, 0)][rng.integers(4)]
    def one():
        H, W = int(rng.integers(3, 6)), int(rng.integers(3, 6)); x = np.zeros((H, W), int)
        for _ in range(int(rng.integers(1, 3))): x[rng.integers(H), rng.integers(W)] = rng.integers(1, 10)
        r = np.zeros((H*s, W*s), int); r[:H, :W] = x
        for y0, x0 in zip(*np.nonzero(x)):
            a, b = y0 + d[0], x0 + d[1]
            while 0 <= a < H*s and 0 <= b < W*s:
                if r[a, b] == 0: r[a, b] = x[y0, x0]
                a += d[0]; b += d[1]
        return x, r
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 9. Штамп по цвету
@lesson('штамп по цвету',
        'Вокруг каждой цветной клетки появляется один и тот же маленький узор, и узор зависит только от её цвета '
        '(красная получает одно, синяя другое, а какая-то — ничего). Посмотри на клетки вокруг каждой метки во всех '
        'примерах: что вокруг меток одного цвета всегда одинаково — это и есть штамп этого цвета.')
def learn_stamp(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    for R in (1, 2):
        T = {}
        for a, b in pairs:
            H, W = a.shape
            for y, x in zip(*np.nonzero(a)):
                c = int(a[y, x]); d = T.setdefault(c, {})
                for dy in range(-R, R+1):
                    for dx in range(-R, R+1):
                        yy, xx = y+dy, x+dx
                        if not (0 <= yy < H and 0 <= xx < W): continue
                        if (dy or dx) and a[yy, xx] != 0: continue
                        d.setdefault((dy, dx), set()).add(int(b[yy, xx]))
        st = {c: {o: next(iter(v)) for o, v in d.items() if len(v) == 1 and next(iter(v)) != 0 and o != (0, 0)} for c, d in T.items()}
        keep = {c: next(iter(d[(0, 0)])) if len(d.get((0, 0), ())) == 1 else c for c, d in T.items()}
        if not any(st.values()): continue
        def f(g, st=st, keep=keep, R=R):
            H, W = g.shape; r = g.copy()
            for y, x in zip(*np.nonzero(g)):
                c = int(g[y, x])
                if c not in st: return None
                r[y, x] = keep[c]
                for (dy, dx), v in st[c].items():
                    yy, xx = y+dy, x+dx
                    if 0 <= yy < H and 0 <= xx < W and g[yy, xx] == 0: r[yy, xx] = v
            return r
        if fits(f, pairs): return [(f'штамп вокруг каждой метки по её цвету (радиус {R})', f)]
    return []

@generator('штамп по цвету')
def gen_stamp(rng):
    k = int(rng.integers(1, 4)); cols = rng.choice(range(1, 10), k + 3, replace=False); R = int(rng.integers(1, 3))
    offs = [(dy, dx) for dy in range(-R, R+1) for dx in range(-R, R+1) if dy or dx]
    st = {}
    for i in range(k):
        sel = rng.choice(len(offs), int(rng.integers(2, 5)), replace=False)
        st[int(cols[i])] = {offs[j]: int(rng.choice(cols[k:])) for j in sel}
    quiet = int(cols[k]) if rng.random() < .5 else None
    seedc = list(st) + ([quiet] if quiet else [])
    def one():
        H, W = int(rng.integers(7, 12)), int(rng.integers(7, 12)); x = np.zeros((H, W), int); pts = []
        for _ in range(30):
            y0, x0 = int(rng.integers(R, H-R)), int(rng.integers(R, W-R))  # учитель показывает штамп целиком
            if all(max(abs(y0-a), abs(x0-b)) > 2*R for a, b in pts): pts.append((y0, x0))
            if len(pts) >= 4: break
        if len(pts) < len(seedc): return None
        order = list(rng.permutation(seedc))
        for i, (y0, x0) in enumerate(pts): x[y0, x0] = order[i % len(order)]
        y = x.copy()
        for y0, x0 in pts:
            for (dy, dx), v in st.get(int(x[y0, x0]), {}).items():
                if 0 <= y0+dy < H and 0 <= x0+dx < W: y[y0+dy, x0+dx] = v
        return x, y
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 10. Ближайший цвет
@lesson('ближайший цвет',
        'Есть большие куски (стены, блоки) и мелкие метки одного цвета. Каждая метка перекрашивается в цвет того '
        'большого куска, который к ней ближе всего. Расстояние — сколько шагов до ближайшей клетки куска.')
def learn_nearest(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    ms = None
    for a, b in pairs:
        ch = set(np.unique(a[a != b]).tolist()); ms = ch if ms is None else ms & ch
    out = []
    for m in sorted(ms or []):
        for metric in ('прямые шаги', 'шаги с диагоналями'):
            def f(g, m=m, metric=metric):
                big = [(cells, int(g[cells[0]])) for cells in comps(g, 0, False, True) if g[cells[0]] != m and len(cells) >= 2]
                if not big: return None
                r = g.copy()
                for y, x in zip(*np.nonzero(g == m)):
                    best = []
                    for cells, c in big:
                        if metric == 'прямые шаги': d = min(abs(y-a)+abs(x-b) for a, b in cells)
                        else: d = min(max(abs(y-a), abs(x-b)) for a, b in cells)
                        best.append((d, c))
                    best.sort(); 
                    if len(best) > 1 and best[0][0] == best[1][0] and best[0][1] != best[1][1]: return None
                    r[y, x] = best[0][1]
                return r
            if fits(f, pairs): out.append((f'метки цвета {m} берут цвет ближайшего большого куска ({metric})', f)); return out
    return out

@generator('ближайший цвет')
def gen_nearest(rng):
    m = int(rng.integers(1, 10)); walls = bool(rng.integers(2))
    def one():
        H, W = int(rng.integers(8, 13)), int(rng.integers(8, 13)); cs = [c for c in rng.permutation(range(1, 10)) if c != m][:2]
        x = np.zeros((H, W), int)
        if walls: x[:, 0] = cs[0]; x[:, -1] = cs[1]
        else:
            x[1:3, 1:3] = cs[0]; x[H-3:H-1, W-3:W-1] = cs[1]
        y = x.copy(); big = [(list(zip(*np.nonzero(x == c))), c) for c in cs]
        for _ in range(int(rng.integers(3, 7))):
            a, b = int(rng.integers(H)), int(rng.integers(W))
            if x[a, b] or (a > 0 and x[a-1, b]) or (b > 0 and x[a, b-1]) or (a < H-1 and x[a+1, b]) or (b < W-1 and x[a, b+1]): continue
            ds = sorted((min(abs(a-p)+abs(b-q) for p, q in cells), c) for cells, c in big)
            if ds[0][0] == ds[1][0]: continue
            x[a, b] = m; y[a, b] = ds[0][1]
        return (x, y) if (x == m).any() else None
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 11. Цвет-признак → заливка
def color_feats(g):
    ps = [(len(c), int(g[c[0]])) for c in comps(g, 0, True, True)]
    if not ps: return {}
    nz = g[g != 0]; v, n = np.unique(nz, return_counts=True)
    per = {}
    for s_, c in ps: per[c] = per.get(c, 0) + 1
    uniq = [c for c, k in per.items() if k == 1]
    return {'цвет самого большого куска': max(ps)[1] if sum(1 for p in ps if p[0] == max(ps)[0]) == 1 else None,
            'цвет самого маленького куска': min(ps)[1] if sum(1 for p in ps if p[0] == min(ps)[0]) == 1 else None,
            'цвет, у которого больше всего кусков': max(per, key=per.get) if list(per.values()).count(max(per.values())) == 1 else None,
            'самый частый цвет': int(v[np.argmax(n)]) if list(n).count(n.max()) == 1 else None,
            'самый редкий цвет': int(v[np.argmin(n)]) if list(n).count(n.min()) == 1 else None,
            'цвет единственного куска своего цвета': uniq[0] if len(uniq) == 1 else None}

@lesson('цвет-признак → заливка',
        'Ответ — маленькая картинка одного цвета, а размер у неё всегда одинаковый. Вопрос только: какой цвет? '
        'Это цвет с особой ролью: самого большого куска, самого маленького, цвета, кусков которого больше всего, '
        'или цвета, который встречается одним куском. Найди роль, которая верна во всех примерах.')
def learn_colorfill(pairs):
    shapes = {b.shape for _, b in pairs}
    if len(shapes) != 1 or not all(len(np.unique(b)) == 1 for _, b in pairs): return []
    shp = shapes.pop(); out = []
    for name in color_feats(pairs[0][0]):
        def f(g, name=name):
            c = color_feats(g).get(name)
            return None if c is None else np.full(shp, c, np.int16)
        if fits(f, pairs): out.append((f'картинка {shp[0]}×{shp[1]} цвета «{name}»', f))
    return out

@generator('цвет-признак → заливка')
def gen_colorfill(rng):
    rule = rng.choice(['цвет самого большого куска', 'цвет, у которого больше всего кусков']); shp = (int(rng.integers(1, 4)), int(rng.integers(1, 4)))
    def one():
        H, W = int(rng.integers(8, 13)), int(rng.integers(8, 13)); x = np.zeros((H, W), int)
        cs = rng.choice(range(1, 10), 3, replace=False); occ = np.zeros((H+2, W+2), bool)
        for i, c in enumerate(cs):
            for _ in range(int(rng.integers(1, 4))):
                h, w = int(rng.integers(1, 4)), int(rng.integers(1, 4)); yy, xx = int(rng.integers(0, H-h+1)), int(rng.integers(0, W-w+1))
                if occ[yy:yy+h+2, xx:xx+w+2].any(): continue
                occ[yy+1:yy+h+1, xx+1:xx+w+1] = True; x[yy:yy+h, xx:xx+w] = c
        c = color_feats(x).get(rule)
        return None if c is None else (x, np.full(shp, c))
    for _ in range(200):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 12. Продолжить период
def period(a, axis):
    n = a.shape[axis]
    for p in range(1, n):
        if all(np.array_equal(np.take(a, i, axis), np.take(a, i+p, axis)) for i in range(n-p)): return p
    return n

@lesson('продолжить период',
        'Вход — кусок повторяющегося узора, ответ — тот же узор, только другого размера (длиннее, шире). '
        'Найди самый короткий шаг, через который строки повторяются, и такой же шаг для столбцов, '
        'и продолжи узор до размера ответа. Если цвета в ответе другие — выучи замену цветов.')
def learn_period(pairs):
    from arc import learn_colormap, apply_map
    rules = []
    shapes = {b.shape for _, b in pairs}
    for ky in (1, 1.5, 2, 3):
        for kx in (1, 1.5, 2, 3):
            if (ky, kx) == (1, 1): continue
            if all(b.shape == (a.shape[0]*ky, a.shape[1]*kx) for a, b in pairs):
                rules.append((f'×{ky} по высоте, ×{kx} по ширине', (lambda ky, kx: lambda g: (int(g.shape[0]*ky), int(g.shape[1]*kx)))(ky, kx)))
    if len(shapes) == 1: rules.append(('постоянный размер', lambda g, s=next(iter(shapes)): s))
    for rn, size in rules:
        def f0(g, size=size):
            p, q = period(g, 0), period(g, 1); H, W = size(g)
            return np.array([[g[y % p, x % q] for x in range(W)] for y in range(H)], np.int16)
        outs = [safe(f0, a) for a, _ in pairs]
        if any(o is None or o.shape != b.shape for o, (_, b) in zip(outs, pairs)): continue
        if all(np.array_equal(o, b) for o, (_, b) in zip(outs, pairs)): return [(f'продолжить период ({rn})', f0)]
        M = learn_colormap([(o, b) for o, (_, b) in zip(outs, pairs)])
        if M:
            f = (lambda f0, M: lambda g: (lambda r: apply_map(r, M) if r is not None else None)(f0(g)))(f0, M)
            if fits(f, pairs): return [(f'продолжить период ({rn}) и заменить цвета', f)]
    return []

@generator('продолжить период')
def gen_period(rng):
    ky = [1.5, 2][rng.integers(2)]; axis = rng.integers(2); recol = bool(rng.integers(2))
    c1, c2 = (int(v) for v in rng.choice(range(1, 10), 2, replace=False))
    def one():
        p = int(rng.integers(2, 4)); w = int(rng.integers(2, 5))
        tile = np.where(rng.random((p, w)) < 0.5, c1, 0)
        while len(np.unique(tile, axis=0)) < p: tile = np.where(rng.random((p, w)) < 0.5, c1, 0)
        H = 2*p if ky == 1.5 else p + int(rng.integers(1, p+1))
        x = np.array([tile[i % p] for i in range(H)]); y = np.array([tile[i % p] for i in range(int(H*ky))])
        if recol: y = np.where(y == c1, c2, y)
        return (x.T, y.T) if axis else (x, y)
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 13. Выделить особенное
def special(g):
    ps = comps(g, 0, True, False)
    if len(ps) < 2: return {}
    info = []
    for cells in ps:
        cols = tuple(sorted({int(g[c]) for c in cells}))
        ys = [c[0] for c in cells]; xs = [c[1] for c in cells]
        m = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1), bool)
        for a, b in cells: m[a-min(ys), b-min(xs)] = True
        info.append((cells, cols, len(cells), (m.shape, m.tobytes())))
    res = {}
    def uniq(key):
        vals = [key(i) for i in info]; idx = [k for k, v in enumerate(vals) if vals.count(v) == 1]
        return info[idx[0]][0] if len(idx) == 1 else None
    res['с особым цветом'] = uniq(lambda i: i[1])
    res['с особой формой'] = uniq(lambda i: i[3])
    sz = [i[2] for i in info]
    res['самый большой'] = info[sz.index(max(sz))][0] if sz.count(max(sz)) == 1 else None
    res['самый маленький'] = info[sz.index(min(sz))][0] if sz.count(min(sz)) == 1 else None
    def symm(cells):
        ys = [c[0] for c in cells]; xs = [c[1] for c in cells]; sub = g[min(ys):max(ys)+1, min(xs):max(xs)+1]
        return np.array_equal(sub, sub[:, ::-1]) or np.array_equal(sub, sub[::-1])
    sy = [k for k, i in enumerate(info) if symm(i[0])]
    res['симметричный'] = info[sy[0]][0] if len(sy) == 1 else None
    ns = [k for k, i in enumerate(info) if not symm(i[0])]
    res['несимметричный'] = info[ns[0]][0] if len(ns) == 1 else None
    for c in range(1, 10):
        k = [sum(1 for q in i[0] if g[q] == c) for i in info]
        if max(k) > 0 and k.count(max(k)) == 1: res[f'больше всего клеток цвета {c}'] = info[k.index(max(k))][0]
    shapes = [i[3] for i in info]; freq = [shapes.count(x) for x in shapes]
    top = [k for k, f in enumerate(freq) if f == max(freq)]
    if max(freq) > 1 and len({shapes[k] for k in top}) == 1: res['самая частая форма'] = info[top[0]][0]
    cnt = {}
    for v in g[g != 0].tolist(): cnt[v] = cnt.get(v, 0) + 1
    once = [v for v, n in cnt.items() if n == 1]
    res['единственная клетка своего цвета'] = [tuple(int(t) for t in np.argwhere(g == once[0])[0])] if len(once) == 1 else None
    return res

@lesson('выделить особенное',
        'Среди нескольких кусков один особенный: единственный своего цвета, единственный своей формы, самый большой '
        'или самый маленький. Ответ — только он: вырезанный отдельно или оставленный на месте, а остальное стёрто; '
        'иногда вокруг него ещё рисуют рамку. Найди, чем он особенный во всех примерах.')
def learn_special(pairs):
    out = []
    ocols = sorted(set().union(*[set(np.unique(b).tolist()) for _, b in pairs]) - {0})
    for name in ('с особым цветом', 'с особой формой', 'самый большой', 'самый маленький', 'симметричный', 'несимметричный', 'единственная клетка своего цвета', 'самая частая форма') + tuple(f'больше всего клеток цвета {c}' for c in range(1, 10)):
        def crop(g, name=name):
            cells = special(g).get(name)
            if not cells: return None
            ys = [c[0] for c in cells]; xs = [c[1] for c in cells]
            r = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1), np.int16)
            for a, b in cells: r[a-min(ys), b-min(xs)] = g[a, b]
            return r
        if fits(crop, pairs): out.append((f'вырезать кусок «{name}»', crop)); continue
        for ring in [None] + ocols:
            def keep(g, name=name, ring=ring):
                cells = special(g).get(name)
                if not cells: return None
                r = np.zeros_like(g)
                for a, b in cells: r[a, b] = g[a, b]
                if ring is not None:
                    H, W = g.shape; S = set(cells)
                    for a, b in cells:
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                y, x = a+dy, b+dx
                                if 0 <= y < H and 0 <= x < W and (y, x) not in S: r[y, x] = ring
                return r
            if fits(keep, pairs): out.append((f'оставить на месте кусок «{name}»' + (f' в рамке цвета {ring}' if ring else ''), keep)); break
    return out

@generator('выделить особенное')
def gen_special(rng):
    mode = rng.choice(['вырезать', 'на месте', 'рамка']); ring = int(rng.integers(1, 10))
    def one():
        H, W = int(rng.integers(8, 12)), int(rng.integers(8, 12)); x = np.zeros((H, W), int)
        cols = [c for c in rng.permutation(range(1, 10)) if c != ring]
        common, odd = cols[0], cols[1]; occ = np.zeros((H+2, W+2), bool); placed = []
        for i in range(int(rng.integers(3, 6))):
            h, w = int(rng.integers(1, 3)), int(rng.integers(1, 3)); yy, xx = int(rng.integers(1, H-h)), int(rng.integers(1, W-w))
            if occ[yy-1:yy+h+3, xx-1:xx+w+3].any(): continue
            occ[yy+1:yy+h+1, xx+1:xx+w+1] = True
            c = odd if not placed else common; x[yy:yy+h, xx:xx+w] = c; placed.append((yy, xx, h, w, c))
        if len(placed) < 3: return None
        yy, xx, h, w, c = placed[0]
        info = (h*w >= sum(p[2]*p[3] for p in placed[1:]), h*w < max(p[2]*p[3] for p in placed[1:]))
        if mode == 'вырезать': return x, x[yy:yy+h, xx:xx+w].copy(), info
        y = np.zeros_like(x); y[yy:yy+h, xx:xx+w] = c
        if mode == 'рамка':
            y[max(0, yy-1):yy+h+1, max(0, xx-1):xx+w+1] = ring; y[yy:yy+h, xx:xx+w] = c
        return x, y, info
    for _ in range(300):
        r = [one() for _ in range(4)]
        if not all(p is not None for p in r): continue
        # хороший учитель: в примерах есть случай, где особый кусок НЕ самый редкий по клеткам и НЕ самый большой,
        # чтобы правило «особый цвет» нельзя было спутать с «редкий цвет» или «самый большой»
        if any(p[2][0] for p in r[:3]) and any(p[2][1] for p in r[:3]): return [(p[0], p[1]) for p in r]
    return None

# ---------------------------------------------------------------- 14. Выровнять по образцу
@lesson('выровнять по образцу',
        'Один кусок — образец (его цвет всегда один и тот же). Все остальные куски сдвигаются по прямой так, '
        'чтобы встать с ним на одну линию: на ту же высоту или в тот же столбец. Форма и цвет кусков не меняются.')
def learn_align(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    common = set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0}
    out = []
    for ref in sorted(common):
        for axis in (0, 1):
            for edge in ('начало', 'конец'):
                def f(g, ref=ref, axis=axis, edge=edge):
                    ps = comps(g, 0, False, True); R = [p for p in ps if g[p[0]] == ref]
                    if len(R) != 1: return None
                    def lo(cells): return min(c[axis] for c in cells) if edge == 'начало' else max(c[axis] for c in cells)
                    t = lo(R[0]); r = np.zeros_like(g)
                    for cells in ps:
                        d = t - lo(cells)
                        for a, b in cells:
                            y, x = (a+d, b) if axis == 0 else (a, b+d)
                            if not (0 <= y < g.shape[0] and 0 <= x < g.shape[1]): return None
                            r[y, x] = g[a, b]
                    return r
                if fits(f, pairs): out.append((f'выровнять всё по куску цвета {ref} ({"по высоте" if axis == 0 else "по столбцу"}, {edge})', f))
    return out

@generator('выровнять по образцу')
def gen_align(rng):
    ref = int(rng.integers(1, 10)); axis = int(rng.integers(2))
    def one():
        H, W = int(rng.integers(6, 10)), int(rng.integers(9, 14)); n = int(rng.integers(2, 4)); w = 2
        if (n+1)*(w+1) > W: return None
        cs = [c for c in rng.permutation(range(1, 10)) if c != ref][:n] + [ref]; rng.shuffle(cs)
        x = np.zeros((H, W), int); y = x.copy(); h = int(rng.integers(1, 3)); top = int(rng.integers(0, H-h+1))
        for i, c in enumerate(cs):
            col = i*(w+1)+1; yy = top if c == ref else int(rng.integers(0, H-h+1))
            x[yy:yy+h, col:col+w] = c; y[top:top+h, col:col+w] = c
        if np.array_equal(x, y): return None
        return (x.T, y.T) if axis else (x, y)
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 15. Узор от метки
@lesson('узор от метки',
        'Каждая метка запускает повторяющийся узор в одну сторону до края: например «шаг вниз — две клетки по бокам, '
        'ещё шаг — снова сама метка» и так далее. Найди по примерам направление и один «кирпичик» узора с его шагом, '
        'и повторяй кирпичик от каждой метки.')
def learn_emit(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for p in (1, 2, 3):
            T = {}; ok = True
            for a, b in pairs:
                H, W = a.shape
                for y, x in zip(*np.nonzero(a)):
                    for k in range(1, p+1):
                        for s in (-1, 0, 1):
                            yy, xx = y + d[0]*k + (s if d[0] == 0 else 0), x + d[1]*k + (s if d[1] == 0 else 0)
                            if 0 <= yy < H and 0 <= xx < W:
                                v = 'метка' if b[yy, xx] == a[y, x] and b[yy, xx] != 0 else ('пусто' if b[yy, xx] == 0 else int(b[yy, xx]))
                                key = (k, s)
                                if T.get(key, v) != v: ok = False
                                T[key] = v
            if not ok or all(v == 'пусто' for v in T.values()): continue
            def f(g, d=d, p=p, T=T):
                H, W = g.shape; r = g.copy()
                for y, x in zip(*np.nonzero(g)):
                    step = 0
                    while True:
                        drew = False
                        for (k, s), v in T.items():
                            yy = y + d[0]*(step+k) + (s if d[0] == 0 else 0); xx = x + d[1]*(step+k) + (s if d[1] == 0 else 0)
                            if 0 <= yy < H and 0 <= xx < W:
                                drew = True
                                if v != 'пусто': r[yy, xx] = g[y, x] if v == 'метка' else v
                        if not drew: break
                        step += p
                return r
            if fits(f, pairs): return [(f'узор от каждой метки в сторону {d}, шаг {p}', f)]
    return []

@generator('узор от метки')
def gen_emit(rng):
    p = int(rng.integers(1, 3)); d = [(1, 0), (0, 1)][rng.integers(2)]
    T = {(k, s): ('метка' if rng.random() < .5 else 'пусто') for k in range(1, p+1) for s in (-1, 0, 1)}
    if all(v == 'пусто' for v in T.values()): T[(1, 0)] = 'метка'
    def one():
        H, W = int(rng.integers(6, 10)), int(rng.integers(6, 10)); x = np.zeros((H, W), int)
        xs = list(range(1, W-1, 3))[:int(rng.integers(1, 3))]
        for c0 in xs: x[0, c0] = rng.integers(1, 10)
        r = x.copy()
        for y, x0 in zip(*np.nonzero(x)):
            step = 0
            while step < H:
                for (k, s), v in T.items():
                    yy, xx = y + step + k, x0 + s
                    if 0 <= yy < H and 0 <= xx < W and v == 'метка': r[yy, xx] = x[y, x0]
                step += p
        return (x.T, r.T) if d == (0, 1) else (x, r)
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 16. Дорисовать симметрию
SYMS = {'поворот на 90°': lambda m: np.rot90(m, -1), 'поворот на 180°': lambda m: m[::-1, ::-1],
        'зеркало лево-право': lambda m: m[:, ::-1], 'зеркало верх-низ': lambda m: m[::-1, :], 'по диагонали': lambda m: m.T}

@lesson('дорисовать симметрию',
        'Фигура должна быть симметричной (зеркально или при повороте), но части не хватает. Найди центр фигуры, '
        'поверни или отрази её, и закрась те клетки, которые появились, но которых не было. Иногда дорисованное '
        'красят особым цветом — так видно, что достроено.')
def learn_symfill(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    ocols = sorted(set().union(*[set(np.unique(b[a != b]).tolist()) for a, b in pairs]) - {0})
    out = []
    for frame in ('вся картинка', 'рамка фигуры'):
        for sn, S in SYMS.items():
            for c in ocols + ['свой цвет']:
                def f(g, S=S, c=c, frame=frame):
                    ys, xs = np.nonzero(g)
                    if not ys.size: return None
                    if frame == 'вся картинка': y0, y1, x0, x1 = 0, g.shape[0]-1, 0, g.shape[1]-1
                    else: y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
                    sub = g[y0:y1+1, x0:x1+1]
                    if sub.shape[0] != sub.shape[1] and S in (SYMS['поворот на 90°'], SYMS['по диагонали']): return None
                    t = S(sub); r = g.copy(); R = r[y0:y1+1, x0:x1+1]
                    add = (t != 0) & (sub == 0)
                    if not add.any(): return None
                    R[add] = t[add] if c == 'свой цвет' else c
                    return r
                if fits(f, pairs): out.append((f'дорисовать до симметрии «{sn}» ({frame}), цвет: {c}', f)); return out
    return out

@generator('дорисовать симметрию')
def gen_symfill(rng):
    sn = rng.choice(list(SYMS)); c = int(rng.integers(1, 10)) if rng.random() < .5 else 'свой цвет'; S = SYMS[sn]
    def one():
        n = int(rng.integers(3, 6)); col = [k for k in range(1, 10) if k != c][int(rng.integers(8))]
        m = (rng.random((n, n)) < 0.5)
        full = m.copy()
        for _ in range(4): full = full | S(full)
        full = full | S(full)
        while not np.array_equal(full, S(full)): full = full | S(full)
        y_sub = np.where(full, col, 0)
        x_sub = y_sub.copy(); cut = (rng.random((n, n)) < 0.35) & full
        x_sub[cut] = 0
        t = S(x_sub); restore = (t != 0) & (x_sub == 0)
        if not restore.any() or not np.array_equal((x_sub != 0) | restore, full): return None
        if not x_sub[0].any() or not x_sub[-1].any() or not x_sub[:, 0].any() or not x_sub[:, -1].any(): return None
        y_sub2 = x_sub.copy(); y_sub2[restore] = col if c == 'свой цвет' else c
        H, W = n + int(rng.integers(2, 5)), n + int(rng.integers(2, 5)); oy, ox = int(rng.integers(0, H-n+1)), int(rng.integers(0, W-n+1))
        X = np.zeros((H, W), int); Y = X.copy(); X[oy:oy+n, ox:ox+n] = x_sub; Y[oy:oy+n, ox:ox+n] = y_sub2
        return X, Y
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 17. Заливка дыр
def holes(g):
    H, W = g.shape; out = []
    for cells in comps(np.where(g == 0, 1, 0), 0, False, True):
        if any(a in (0, H-1) or b in (0, W-1) for a, b in cells): continue
        ys = [c[0] for c in cells]; xs = [c[1] for c in cells]; h, w = max(ys)-min(ys)+1, max(xs)-min(xs)+1
        out.append((cells, {'любая': True, 'квадратная': h == w and h*w == len(cells),
                            'прямоугольная': h*w == len(cells), 'размер': len(cells)}))
    return out

def interiors(g):
    out = []
    ps = [p for p in comps(g, 0, False, True) if len(p) >= 9]
    sizes = sorted({len(p) for p in ps}, reverse=True)
    for p in ps:
        S = set(p); inner = [(a, b) for a, b in p if all((a+dy, b+dx) in S for dy, dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)))]
        if inner: out.append((inner, {'самый большой': len(p) == sizes[0], 'самый маленький': len(p) == sizes[-1], 'любая': True}))
    return out

@lesson('заливка дыр',
        'Ищи замкнутые места: пустоту, со всех сторон окружённую фигурой, или середину сплошного блока. Их заливают '
        'цветом. Иногда заливают не все: только квадратные дыры, только прямоугольные, или цвет зависит от размера '
        '(больший блок — один цвет, меньший — другой). Найди, от чего зависит заливка, по всем примерам.')
def learn_holes(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    out = []
    for kind, finder in (('пустоты', holes), ('середины блоков', interiors)):
        H0 = [finder(a) for a, _ in pairs]
        if not all(H0): continue
        for prop in H0[0][0][1]:
            table = {}; ok = True
            for (a, b), hs in zip(pairs, H0):
                for cells, pr in hs:
                    ys = {int(b[c]) for c in cells}
                    if len(ys) != 1: ok = False; break
                    y = ys.pop(); y = None if y == a[cells[0]] else y
                    if table.get(pr[prop], y) != y: ok = False; break
                    table[pr[prop]] = y
                if not ok: break
            if not ok or not any(v is not None for v in table.values()): continue
            def f(g, finder=finder, prop=prop, table=table):
                r = g.copy()
                for cells, pr in finder(g):
                    v = pr[prop]
                    if v not in table:
                        if isinstance(v, bool): continue
                        return None
                    if table[v] is not None:
                        for c in cells: r[c] = table[v]
                return r
            if fits(f, pairs): out.append((f'залить {kind} по признаку «{prop}»', f))
    return out

@generator('заливка дыр')
def gen_holes(rng):
    mode = rng.choice(['любая', 'квадратная', 'ранг']); t, t2 = (int(v) for v in rng.choice(range(1, 10), 2, replace=False))
    def one():
        H, W = int(rng.integers(9, 14)), int(rng.integers(9, 14)); x = np.zeros((H, W), int); y = x.copy()
        occ = np.zeros((H+2, W+2), bool); kinds = []; n = 0
        for _ in range(20):
            h, w = int(rng.integers(3, 6)), int(rng.integers(3, 6)); yy, xx = int(rng.integers(0, H-h+1)), int(rng.integers(0, W-w+1))
            if occ[yy:yy+h+2, xx:xx+w+2].any(): continue
            occ[yy+1:yy+h+1, xx+1:xx+w+1] = True; c = [k for k in range(1, 10) if k not in (t, t2)][int(rng.integers(7))]
            if mode == 'ранг':
                x[yy:yy+h, xx:xx+w] = c; y[yy:yy+h, xx:xx+w] = c; kinds.append((h*w, yy, xx, h, w)); n += 1
            else:
                x[yy:yy+h, xx:xx+w] = c; x[yy+1:yy+h-1, xx+1:xx+w-1] = 0; y[yy:yy+h, xx:xx+w] = x[yy:yy+h, xx:xx+w]
                sq = (h == w)
                if mode == 'любая' or sq: y[yy+1:yy+h-1, xx+1:xx+w-1] = t
                kinds.append(sq); n += 1
            if n >= 3: break
        if mode == 'ранг':
            if len(kinds) < 2 or len({k[0] for k in kinds}) != len(kinds): return None
            big = max(kinds)
            for k in kinds: y[k[1]+1:k[1]+k[3]-1, k[2]+1:k[2]+k[4]-1] = t if k == big else t2
        elif mode == 'квадратная' and len(set(kinds)) < 2: return None
        return (x, y) if n >= 2 else None
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 18. Ячейки сетки
def cells_grid(g):
    H, W = g.shape
    for s_ in set(np.unique(g).tolist()) - {0}:
        rows = [i for i in range(H) if np.all(g[i] == s_)]; cols = [j for j in range(W) if np.all(g[:, j] == s_)]
        if not rows and not cols: continue
        rc = [-1] + rows + [H]; cc = [-1] + cols + [W]
        R = [(a+1, b) for a, b in zip(rc, rc[1:]) if b-a > 1]; C = [(a+1, b) for a, b in zip(cc, cc[1:]) if b-a > 1]
        if len(R)*len(C) < 2: continue
        return s_, [[g[r0:r1, c0:c1] for c0, c1 in C] for r0, r1 in R]
    return None

def cell_feats(c, s_):
    m = (c != 0) & (c != s_); v, n = np.unique(c[m], return_counts=True)
    return {'сколько меток': int(m.sum()), 'есть ли метка': bool(m.any()),
            'главный цвет': int(v[np.argmax(n)]) if len(v) and list(n).count(n.max()) == 1 else (0 if not len(v) else None)}

@lesson('ячейки сетки',
        'Линии одного цвета делят картинку на ячейки (как окна или клетки таблицы). Ответ — маленькая картинка, где '
        'каждая ячейка стала одной клеткой. Что в ней — зависит от ячейки: сколько в ней меток, есть ли метка вообще, '
        'какой цвет в ней главный. Иногда ответ — сама особенная ячейка целиком.')
def learn_cells(pairs):
    G = [cells_grid(a) for a, _ in pairs]
    if not all(G): return []
    out = []
    if all(b.shape == (len(g[1]), len(g[1][0])) for g, (_, b) in zip(G, pairs)):
        for name in ('сколько меток', 'есть ли метка', 'главный цвет'):
            for mode in ('таблица', 'тот же цвет'):
                table = {}; ok = True
                for (s_, C), (_, b) in zip(G, pairs):
                    for i, row in enumerate(C):
                        for j, c in enumerate(row):
                            v = cell_feats(c, s_)[name]; y = int(b[i, j])
                            if v is None: ok = False; break
                            if mode == 'тот же цвет':
                                if name != 'главный цвет' or y != v: ok = False; break
                                continue
                            if table.get(v, y) != y: ok = False; break
                            table[v] = y
                        if not ok: break
                    if not ok: break
                if not ok: continue
                def f(g, name=name, table=table, mode=mode):
                    gc = cells_grid(g)
                    if not gc: return None
                    s_, C = gc; r = np.zeros((len(C), len(C[0])), np.int16)
                    for i, row in enumerate(C):
                        for j, c in enumerate(row):
                            v = cell_feats(c, s_)[name]
                            if v is None: return None
                            if mode == 'тот же цвет': r[i, j] = v
                            elif v in table: r[i, j] = table[v]
                            elif isinstance(v, int) and name == 'сколько меток':
                                r[i, j] = table.get(max((k for k in table if k <= v), default=None), 0) if False else 0
                            else: return None
                    return r
                if fits(f, pairs): out.append((f'каждая ячейка → клетка по признаку «{name}» ({mode})', f))
    def special_cell(g):
        gc = cells_grid(g)
        if not gc: return None
        flat = [c for row in gc[1] for c in row]
        if len({c.shape for c in flat}) != 1: return None
        u = [c for c in flat if sum(np.array_equal(c, d) for d in flat) == 1]
        return u[0] if len(u) == 1 else None
    if fits(special_cell, pairs): out.append(('вырезать ячейку, не похожую на остальные', special_cell))
    if all(a.shape == b.shape for a, b in pairs):
        for crit in ('больше всего меток', 'меньше всего меток'):
            for mode in ('цвет меток', 'постоянный'):
                def f(g, crit=crit, mode=mode):
                    gc = cells_grid(g)
                    if not gc: return None
                    s_, C = gc; H, W = g.shape
                    cnt = [[cell_feats(c, s_)['сколько меток'] for c in row] for row in C]
                    flat = [v for row in cnt for v in row]; best = max(flat) if crit.startswith('больше') else min(flat)
                    if best == 0: return None
                    r = np.where(g == s_, g, 0).astype(np.int16)
                    rows = [i for i in range(H) if np.all(g[i] == s_)]; cols = [j for j in range(W) if np.all(g[:, j] == s_)]
                    rc = [-1] + rows + [H]; cc = [-1] + cols + [W]
                    R = [(p+1, q) for p, q in zip(rc, rc[1:]) if q-p > 1]; Cc = [(p+1, q) for p, q in zip(cc, cc[1:]) if q-p > 1]
                    for i, (r0, r1) in enumerate(R):
                        for j, (c0, c1) in enumerate(Cc):
                            if cnt[i][j] == best:
                                v = cell_feats(C[i][j], s_)['главный цвет']
                                if not v: return None
                                r[r0:r1, c0:c1] = v
                    return r
                if fits(f, pairs): out.append((f'ячейка, где {crit}, закрашивается целиком, остальные очищаются', f)); break
    return out

@generator('ячейки сетки')
def gen_cells(rng):
    s_, m, c = (int(v) for v in rng.choice(range(1, 10), 3, replace=False)); k = int(rng.integers(1, 3))
    nr, nc, h, w = int(rng.integers(2, 4)), int(rng.integers(2, 4)), int(rng.integers(2, 4)), int(rng.integers(2, 4))
    def one():
        H, W = nr*h + nr-1, nc*w + nc-1; x = np.zeros((H, W), int); y = np.zeros((nr, nc), int)
        for i in range(nr-1): x[(i+1)*(h+1)-1] = s_
        for j in range(nc-1): x[:, (j+1)*(w+1)-1] = s_
        for i in range(nr):
            for j in range(nc):
                n = int(rng.integers(0, min(3, h*w)+1)); idx = rng.choice(h*w, n, replace=False)
                for q in idx: x[i*(h+1) + q // w, j*(w+1) + q % w] = m
                y[i, j] = c if n == k else 0
        return x, y
    for _ in range(50):
        r = [one() for _ in range(4)]
        if len({int(v) for _, yy in r[:3] for v in np.unique(yy)}) == 2: return r
    return None

# ---------------------------------------------------------------- 19. Замена фигуры шаблоном
def mask_of(cells):
    ys = [c[0] for c in cells]; xs = [c[1] for c in cells]; y0, x0 = min(ys), min(xs)
    m = np.zeros((max(ys)-y0+1, max(xs)-x0+1), bool)
    for a, b in cells: m[a-y0, b-x0] = True
    return m, y0, x0

@lesson('замена фигуры шаблоном',
        'Одинаковые фигуры одного вида заменяются другой картинкой того же места: например каждый квадрат становится '
        'крестиком. Выучи по примерам «какая фигура → во что превращается». Другой случай: в картинке есть один '
        'разноцветный образец, и каждый одноцветный блок его размера заменяется копией образца.')
def learn_replace(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    out = []
    table = {}; seen = {}; ok = True
    for a, b in pairs:
        for cells in comps(a, 0, True, True):
            m, y0, x0 = mask_of(cells); h, w = m.shape
            key = (int(a[cells[0]]), m.shape, m.tobytes()); patch = b[y0:y0+h, x0:x0+w].copy()
            if key in table and not np.array_equal(table[key], patch): ok = False; break
            table[key] = patch; seen[key] = seen.get(key, 0) + 1
        if not ok: break
    if ok:
        changed = {k for k, p in table.items() if not np.array_equal(p, np.where(np.frombuffer(k[2], bool).reshape(k[1]), k[0], 0))}
        # доказательство: каждое превращение видно хотя бы дважды
        if changed and all(seen[k] >= 2 for k in changed):
            chcol = {k[0] for k in changed} - {k[0] for k in table if k not in changed}
            def f(g, table=table, chcol=chcol):
                r = g.copy()
                for cells in comps(g, 0, True, True):
                    m, y0, x0 = mask_of(cells); key = (int(g[cells[0]]), m.shape, m.tobytes())
                    if key not in table:
                        if key[0] in chcol: return None   # незнакомая фигура знакомого цвета — не гадать
                        continue
                    h, w = m.shape; r[y0:y0+h, x0:x0+w] = np.where(table[key] != 0, table[key], r[y0:y0+h, x0:x0+w])
                    for c in cells:
                        if table[key][c[0]-y0, c[1]-x0] == 0: r[c] = 0
                return r
            if fits(f, pairs): out.append(('каждая знакомая фигура заменяется своей картинкой', f))
    for keep in (False, True):
        def f2(g, keep=keep):
            ps = comps(g, 0, True, False); multi = [p for p in ps if len({int(g[c]) for c in p}) > 1]
            if len(multi) != 1: return None
            m, y0, x0 = mask_of(multi[0]); h, w = m.shape; T = g[y0:y0+h, x0:x0+w].copy(); r = g.copy(); hit = False
            if not keep: r[y0:y0+h, x0:x0+w] = 0
            for p in ps:
                if p is multi[0]: continue
                pm, py, px = mask_of(p)
                if pm.shape == (h, w) and pm.all(): r[py:py+h, px:px+w] = T; hit = True
            return r if hit else None
        if fits(f2, pairs): out.append(('каждый блок размера образца заменяется копией образца' + (' (образец остаётся)' if keep else ' (образец убирается)'), f2))
    return out

@generator('замена фигуры шаблоном')
def gen_replace(rng):
    if rng.random() < .5:
        c = int(rng.integers(1, 10)); n = int(rng.integers(2, 4))
        src = rng.random((n, n)) < .6; src[0, 0] = True; src[-1, -1] = True
        dst = np.where(rng.random((n, n)) < .5, rng.integers(1, 10, (n, n)), 0); dst[n//2, n//2] = c
        def one():
            H, W = int(rng.integers(8, 13)), int(rng.integers(8, 13)); x = np.zeros((H, W), int); y = x.copy(); occ = np.zeros((H+2, W+2), bool); k = 0
            for _ in range(20):
                yy, xx = int(rng.integers(0, H-n+1)), int(rng.integers(0, W-n+1))
                if occ[yy:yy+n+2, xx:xx+n+2].any(): continue
                occ[yy+1:yy+n+1, xx+1:xx+n+1] = True
                if k % 2 == 0 or rng.random() < .5: x[yy:yy+n, xx:xx+n][src] = c; y[yy:yy+n, xx:xx+n] = dst
                else:
                    d = [q for q in range(1, 10) if q != c][int(rng.integers(8))]; x[yy:yy+n, xx:xx+n] = d; y[yy:yy+n, xx:xx+n] = d
                k += 1
                if k >= 3: break
            if len(comps(x, 0, True, True)) != k: return None
            return x, y
    else:
        m = int(rng.integers(1, 10)); h, w = int(rng.integers(2, 4)), int(rng.integers(2, 4))
        def one():
            H, W = int(rng.integers(9, 13)), int(rng.integers(9, 13)); x = np.zeros((H, W), int); occ = np.zeros((H+2, W+2), bool)
            T = rng.choice([q for q in range(1, 10) if q != m], (h, w))
            while len(np.unique(T)) < 2: T = rng.choice([q for q in range(1, 10) if q != m], (h, w))
            spots = []
            for _ in range(30):
                yy, xx = int(rng.integers(0, H-h+1)), int(rng.integers(0, W-w+1))
                if occ[yy:yy+h+2, xx:xx+w+2].any(): continue
                occ[yy+1:yy+h+1, xx+1:xx+w+1] = True; spots.append((yy, xx))
                if len(spots) >= 3: break
            if len(spots) < 2: return None
            (ty, tx), rest = spots[0], spots[1:]; x[ty:ty+h, tx:tx+w] = T; y = np.zeros_like(x)
            for yy, xx in rest: x[yy:yy+h, xx:xx+w] = m; y[yy:yy+h, xx:xx+w] = T
            return x, y
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 20. Лучи по цвету
DIRS8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def ray_from(g, cells, d, r):
    H, W = g.shape; score = [d[0]*a + d[1]*b for a, b in cells]; best = max(score)
    for (a, b), sc in zip(cells, score):
        if sc != best: continue
        y, x = a + d[0], b + d[1]
        while 0 <= y < H and 0 <= x < W and g[y, x] == 0:
            r[y, x] = g[a, b]; y += d[0]; x += d[1]

@lesson('лучи по цвету',
        'Каждая фигура пускает луч из своего крайнего угла или края до границы картинки, и направление зависит от '
        'цвета фигуры: например синие стреляют вверх-влево, красные вниз-вправо, а какой-то цвет не стреляет. '
        'Найди для каждого цвета его направление по примерам.')
def learn_raycolor(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    colors = sorted(set().union(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0})
    plan = {}
    for c in colors:
        good = []
        for d in [None] + DIRS8:
            ok = True
            for a, b in pairs:
                exp = (b == c) & (a == 0); r = a.copy()
                if d:
                    for cells in comps(a, 0, True, True):
                        if a[cells[0]] == c: ray_from(a, cells, d, r)
                if not np.array_equal((r == c) & (a == 0), exp): ok = False; break
            if ok: good.append(d)
        if not good: return []
        plan[c] = good[0]
    if all(v is None for v in plan.values()): return []
    def f(g, plan=plan):
        r = g.copy()
        for cells in comps(g, 0, True, True):
            c = int(g[cells[0]])
            if c not in plan: return None
            if plan[c]: ray_from(g, cells, plan[c], r)
        return r
    return [('лучи по цвету: ' + ', '.join(f'{c}→{d}' for c, d in plan.items() if d), f)] if fits(f, pairs) else []

@generator('лучи по цвету')
def gen_raycolor(rng):
    cs = [int(v) for v in rng.choice(range(1, 10), int(rng.integers(2, 4)), replace=False)]
    plan = {c: (DIRS8[int(rng.integers(8))] if i == 0 or rng.random() < .7 else None) for i, c in enumerate(cs)}
    def one():
        H, W = int(rng.integers(8, 13)), int(rng.integers(8, 13)); x = np.zeros((H, W), int); occ = np.zeros((H+2, W+2), bool)
        for c in cs:
            n = int(rng.integers(1, 3))
            for _ in range(20):
                yy, xx = int(rng.integers(2, H-n-1)), int(rng.integers(2, W-n-1))
                if occ[yy:yy+n+2, xx:xx+n+2].any(): continue
                occ[yy+1:yy+n+1, xx+1:xx+n+1] = True; x[yy:yy+n, xx:xx+n] = c; break
        y = x.copy(); hits = np.zeros(x.shape, int)
        for cells in comps(x, 0, True, True):
            d = plan[int(x[cells[0]])]
            if d:
                r = x.copy(); ray_from(x, cells, d, r); hits += (r != x); ray_from(x, cells, d, y)
        return (x, y) if hits.max() <= 1 else None   # лучи не пересекаются — пример понятный
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 21. Такая же фигура
@lesson('такая же фигура',
        'Есть фигура-образец (её цвет всегда один и тот же). Найди все другие фигуры точно такой же формы, '
        'какого бы цвета они ни были, и перекрась их — обычно в цвет образца или в особый цвет. '
        'Фигуры другой формы не трогай.')
def learn_sameshape(pairs):
    if not all(a.shape == b.shape for a, b in pairs): return []
    common = set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0}
    tcols = set().union(*[set(np.unique(b[a != b]).tolist()) for a, b in pairs]) - {0}
    out = []
    for ref in sorted(common):
        for t in sorted(tcols) + ['цвет образца']:
            def f(g, ref=ref, t=t):
                ps = comps(g, 0, True, True); R = [p for p in ps if g[p[0]] == ref]
                if not R: return None
                masks = {(m.shape, m.tobytes()) for m in (mask_of(p)[0] for p in R)}; r = g.copy(); hit = False
                for p in ps:
                    if g[p[0]] == ref: continue
                    m = mask_of(p)[0]
                    if (m.shape, m.tobytes()) in masks:
                        for c in p: r[c] = ref if t == 'цвет образца' else t
                        hit = True
                return r if hit else None
            if fits(f, pairs): out.append((f'фигуры той же формы, что образец цвета {ref}, перекрасить в {t}', f))
    return out

@generator('такая же фигура')
def gen_sameshape(rng):
    ref, t = (int(v) for v in rng.choice(range(1, 10), 2, replace=False)); same_col = bool(rng.integers(2))
    def one():
        n = 3; S = rng.random((n, n)) < .6; S[0, 0] = S[-1, -1] = True
        if len(comps(S.astype(int), 0, True, True)) != 1: return None
        H, W = int(rng.integers(9, 14)), int(rng.integers(9, 14)); x = np.zeros((H, W), int); occ = np.zeros((H+2, W+2), bool); y = None
        items = [('ref', S)] + [('same', S)] * int(rng.integers(1, 3)) + [('other', None)] * int(rng.integers(1, 3))
        y = np.zeros((H, W), int)
        for kind, M in items:
            for _ in range(30):
                yy, xx = int(rng.integers(0, H-n+1)), int(rng.integers(0, W-n+1))
                if occ[yy:yy+n+2, xx:xx+n+2].any(): continue
                occ[yy+1:yy+n+1, xx+1:xx+n+1] = True; break
            else: return None
            if kind == 'other':
                M = rng.random((n, n)) < .6; M[0, 0] = True
                if np.array_equal(M, S) or len(comps(M.astype(int), 0, True, True)) != 1: return None
            col = ref if kind == 'ref' else [q for q in range(1, 10) if q not in (ref, t)][int(rng.integers(7))]
            x[yy:yy+n, xx:xx+n][M] = col
            y[yy:yy+n, xx:xx+n][M] = (ref if same_col else t) if kind == 'same' else col
        return x, y
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 22. Постоянное место и помеченный кусок
@lesson('вырезать место',
        'Ответ — кусок входа. Иногда это всегда одно и то же место (например правый верхний угол того же размера), '
        'а иногда — тот кусок, к которому прилегает особая метка. Найди, какое место или какая метка указывает на ответ.')
def learn_cutplace(pairs):
    out = []
    if len({b.shape for _, b in pairs}) == 1:
        h, w = pairs[0][1].shape
        for corner in ('слева сверху', 'справа сверху', 'слева снизу', 'справа снизу'):
            for oy in range(0, 4):
                for ox in range(0, 4):
                    def f(g, corner=corner, oy=oy, ox=ox):
                        H, W = g.shape
                        y0 = oy if 'сверху' in corner else H - h - oy
                        x0 = ox if 'слева' in corner else W - w - ox
                        if y0 < 0 or x0 < 0 or y0 + h > H or x0 + w > W: return None
                        return g[y0:y0+h, x0:x0+w].copy()
                    if fits(f, pairs): out.append((f'вырезать место {h}×{w} {corner} (отступ {oy},{ox})', f)); return out
    cols = set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0}
    for m in sorted(cols):
        def f(g, m=m):
            ps = comps(np.where(g == m, 0, g), 0, True, False); M = set(map(tuple, np.argwhere(g == m)))
            if not M: return None
            hit = [p for p in ps if any(max(abs(a-c), abs(b-d)) <= 1 for a, b in p for c, d in M)]
            if len(hit) != 1: return None
            ys = [c[0] for c in hit[0]]; xs = [c[1] for c in hit[0]]
            sub = g[min(ys):max(ys)+1, min(xs):max(xs)+1].copy(); sub[sub == m] = 0
            return sub
        if fits(f, pairs): out.append((f'вырезать кусок, помеченный цветом {m}', f))
    return out

@generator('вырезать место')
def gen_cutplace(rng):
    m = int(rng.integers(1, 10))
    def one():
        H, W = int(rng.integers(8, 12)), int(rng.integers(8, 12)); x = np.zeros((H, W), int); occ = np.zeros((H+2, W+2), bool); subs = []
        for i in range(3):
            h, w = int(rng.integers(2, 4)), int(rng.integers(2, 4)); yy, xx = int(rng.integers(1, H-h)), int(rng.integers(1, W-w))
            if occ[yy-1:yy+h+3, xx-1:xx+w+3].any(): continue
            occ[yy+1:yy+h+1, xx+1:xx+w+1] = True; c = [q for q in range(1, 10) if q != m][int(rng.integers(8))]
            sh = rng.random((h, w)) < .7; sh[0, :] = True; sh[:, 0] = True
            x[yy:yy+h, xx:xx+w][sh] = c; subs.append((yy, xx, h, w))
        if len(subs) < 2: return None
        yy, xx, h, w = subs[0]; x[yy-1, xx] = m
        return x, np.where(True, x[yy:yy+h, xx:xx+w], 0)
    for _ in range(50):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r): return r
    return None

# ---------------------------------------------------------------- 23. Счётчик-полоска
@lesson('счётчик-полоска',
        'Ответ — полоска постоянной длины, в которой закрашено столько клеток, сколько во входе кусков определённого '
        'вида (определённого цвета, размера). Посчитай куски и закрась столько клеток подряд.')
def learn_counter(pairs):
    shp = {b.shape for _, b in pairs}
    if len(shp) != 1: return []
    shp = shp.pop()
    if 1 not in shp: return []
    L = max(shp); cs = set().union(*[set(np.unique(b).tolist()) for _, b in pairs]) - {0}
    if len(cs) != 1: return []
    c = cs.pop(); out = []
    for col in range(1, 10):
        for size in [None] + list(range(1, 10)):
            def f(g, col=col, size=size):
                n = sum(1 for p in comps(g, 0, False, True) if g[p[0]] == col and (size is None or len(p) == size))
                if n > L: return None
                r = np.zeros(L, np.int16); r[:n] = c
                return r.reshape(shp)
            if fits(f, pairs): out.append((f'полоска: столько клеток, сколько кусков цвета {col}' + (f' размера {size}' if size else ''), f)); return out
    return out

@generator('счётчик-полоска')
def gen_counter(rng):
    col, c = (int(v) for v in rng.choice(range(1, 10), 2, replace=False)); L = int(rng.integers(3, 7)); size = int(rng.integers(1, 5))
    def one():
        H, W = int(rng.integers(8, 12)), int(rng.integers(8, 12)); x = np.zeros((H, W), int); occ = np.zeros((H+2, W+2), bool); n = 0
        target = int(rng.integers(0, L+1))
        for i in range(30):
            want = n < target; cc = col if want else [q for q in range(1, 10) if q != col][int(rng.integers(8))]
            if not want and rng.random() < .5: continue
            hh = 1 if size < 3 else 2; ww = size // hh if size % hh == 0 else size
            if hh*ww != size: hh, ww = 1, size
            yy, xx = int(rng.integers(0, H-hh+1)), int(rng.integers(0, W-ww+1))
            if occ[yy:yy+hh+2, xx:xx+ww+2].any(): continue
            occ[yy+1:yy+hh+1, xx+1:xx+ww+1] = True; x[yy:yy+hh, xx:xx+ww] = cc; n += want
        if n != target: return None
        y = np.zeros((1, L), int); y[0, :n] = c
        return x, y
    for _ in range(100):
        r = [one() for _ in range(4)]
        if all(p is not None for p in r) and len({int(p[1].sum()) for p in r[:3]}) > 1: return r
    return None

# ---------------------------------------------------------------- 24. Середина
@lesson('оставить середину',
        'Всё стирается, кроме средней линии: среднего столбца или средней строки. Середина — это номер (размер − 1) / 2.')
def learn_middle(pairs):
    out = []
    for axis in (0, 1):
        def f(g, axis=axis):
            n = g.shape[axis]
            if n % 2 == 0: return None
            r = np.zeros_like(g)
            if axis == 0: r[n//2] = g[n//2]
            else: r[:, n//2] = g[:, n//2]
            return r
        if fits(f, pairs): out.append((f'оставить {"среднюю строку" if axis == 0 else "средний столбец"}', f))
    return out

@generator('оставить середину')
def gen_middle(rng):
    axis = int(rng.integers(2))
    def one():
        H, W = int(rng.integers(1, 5))*2+1, int(rng.integers(1, 5))*2+1
        x = np.where(rng.random((H, W)) < .5, rng.integers(1, 10, (H, W)), 0); y = np.zeros_like(x)
        if axis == 0: y[H//2] = x[H//2]
        else: y[:, W//2] = x[:, W//2]
        return x, y
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 25. Обрезать по рамке цвета
@lesson('обрезать по цвету',
        'Ответ — прямоугольник, в котором лежат все клетки одного цвета (иногда с запасом в одну клетку). '
        'Найди этот цвет по примерам и вырежи его прямоугольник.')
def learn_cropcolor(pairs):
    out = []
    cols = set.intersection(*[set(np.unique(a).tolist()) for a, _ in pairs]) - {0}
    for c in sorted(cols):
        for dy in (0, 1):
            for dx in (0, 1):
                def f(g, c=c, dy=dy, dx=dx):
                    ys, xs = np.nonzero(g == c)
                    if not ys.size: return None
                    y0, y1, x0, x1 = ys.min()-dy, ys.max()+dy, xs.min()-dx, xs.max()+dx
                    if y0 < 0 or x0 < 0 or y1 >= g.shape[0] or x1 >= g.shape[1]: return None
                    return g[y0:y1+1, x0:x1+1].copy()
                if fits(f, pairs): out.append((f'обрезать по клеткам цвета {c} (запас {dy},{dx})', f)); return out
    return out

@generator('обрезать по цвету')
def gen_cropcolor(rng):
    c = int(rng.integers(1, 10)); dy, dx = int(rng.integers(2)), int(rng.integers(2))
    def one():
        H, W = int(rng.integers(8, 13)), int(rng.integers(8, 13))
        x = np.where(rng.random((H, W)) < .3, rng.choice([q for q in range(1, 10) if q != c], (H, W)), 0)
        h, w = int(rng.integers(2, 5)), int(rng.integers(2, 5)); y0, x0 = int(rng.integers(1, H-h-1)), int(rng.integers(1, W-w-1))
        x[y0, x0] = c; x[y0+h-1, x0+w-1] = c
        if rng.random() < .5: x[y0+h-1, x0] = c
        return x, x[y0-dy:y0+h+dy, x0-dx:x0+w+dx].copy()
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- 26. Порядок цветов
@lesson('порядок цветов',
        'Ответ — строка или столбец из цветов входа, выписанных по порядку: слева направо или сверху вниз, '
        'каждый цвет один раз. Это как прочитать полосы картинки по очереди.')
def learn_colororder(pairs):
    def read(g, axis, rev):
        line = [int(v) for v in (g[0] if axis == 1 else g[:, 0]) if v]
        first = {}
        ys, xs = np.nonzero(g)
        for y, x in sorted(zip(ys, xs), key=lambda p: (p[1], p[0]) if axis == 1 else (p[0], p[1])):
            first.setdefault(int(g[y, x]), x if axis == 1 else y)
        cols = [c for c, _ in sorted(first.items(), key=lambda kv: kv[1])]
        return cols[::-1] if rev else cols
    out = []
    for rev in (False, True):
        for axis in (0, 1):
            for orient in ('строка', 'столбец'):
                def f(g, axis=axis, rev=rev, orient=orient):
                    cols = read(g, axis, rev)
                    if not cols: return None
                    r = np.array([cols], np.int16)
                    return r if orient == 'строка' else r.T
                if fits(f, pairs): return [(f'цвета по порядку {"слева направо" if axis == 1 else "сверху вниз"}{" (обратно)" if rev else ""} в {orient}', f)]
        def fa(g, rev=rev):
            # само: полосы стоят поперёк той оси, вдоль которой в первой строке/столбце больше разных цветов
            axis = 1 if len(set(g[0].tolist()) - {0}) >= len(set(g[:, 0].tolist()) - {0}) else 0
            cols = read(g, axis, rev)
            if not cols: return None
            r = np.array([cols], np.int16)
            return r if axis == 1 else r.T
        if fits(fa, pairs): return [('цвета полос по порядку (направление полос определяется само)', fa)]
    return out

@generator('порядок цветов')
def gen_colororder(rng):
    axis = int(rng.integers(2))
    def one():
        k = int(rng.integers(2, 5)); cs = rng.choice(range(1, 10), k, replace=False); H = int(rng.integers(5, 10))
        widths = rng.integers(1, 4, k); x = np.concatenate([np.full((H, int(w)), c) for c, w in zip(cs, widths)], axis=1)
        y = np.array([cs])
        return (x.T, y.T) if axis == 0 else (x, y)
    return [one() for _ in range(4)]

# ---------------------------------------------------------------- проверка и объединение
LOOKUP_LAST = ('признак → ответ',)

def learn_all(pairs, tests):
    """Все выученные методы: оставить только те, что верны на всех учебных парах и дают ответ на тесте.
    Порядок: сначала правила, которые ВЫЧИСЛЯЮТ ответ из картинки, в конце — таблицы, которые вспоминают
    уже виденный ответ (их легче принять по совпадению)."""
    res = []
    for L in sorted(LESSONS, key=lambda L: L['имя'] in LOOKUP_LAST):
        try: cands = L['learn'](pairs)
        except Exception: cands = []
        for n, f in cands:
            if fits(f, pairs) and all(safe(f, t) is not None for t in tests):
                res.append((n + f' (урок «{L["имя"]}»)', f))
    return res
