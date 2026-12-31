# Совет Ады по замыслу хозяина: визор → идеатор → детектив → мир-болванка → голосование.
# Визор сканирует всё. Идеатор бросает маленькие теории: каждая объясняет только ЧАСТЬ ответа, но нигде не врёт.
# Детектив подбирает наборы теорий, которые вместе объясняют всё. Каждый набор — мир со своими законами.
# Мир-болванка вначале пуст; законы записываются в него и запускаются. Совет выбирает самый правдоподобный мир.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, duma, svyazi, soedinenie as Z

# ================================================================ ВИЗОР
class Scan:
    """Полный скан: предметы, что они чувствуют, легенда, особые метки."""
    def __init__(s, g, how):
        s.S = O.Scene(g, how); s.g = g; s.leg = legend(g); s.role = svyazi.roles(g) or {}; T = s.S.things
        v, k = np.unique(g[g != 0], return_counts=True); s.mark = int(v[k == 1][0]) if (k == 1).sum() == 1 else 0
        s.shape = [O.shapes(s.S, i) for i in range(len(T))]; s.col = [s.colors(i) for i in range(len(T))]; s.ex = [O.extras(s.S, i) for i in range(len(T))]; s.f = [s.feel(i) for i in range(len(T))]
    def colors(s, i):
        c = O.colors(s.S, i); t = s.S.things[i]
        for n, m in s.leg.items():
            if t.col in m: c['по легенде ' + n] = m[t.col]
        if s.mark: c['цвет единственной точки'] = s.mark
        for n in ('цвет предмета с дыркой', 'цвет единственной формы', '1-й цвет по числу клеток', '2-й цвет по числу клеток', '3-й цвет по числу клеток'):
            if s.role.get(n): c[n] = s.role[n]
        g = s.g
        for n, q in (('угол сверху-слева', g[0, 0]), ('угол сверху-справа', g[0, -1]), ('угол снизу-слева', g[-1, 0]), ('угол снизу-справа', g[-1, -1])):
            if q: c['цвет клетки: ' + n] = int(q)
        return c
    def feel(s, i):
        f = O.feel(s.S, i); t = s.S.things[i]; T = s.S.things
        f['цвета единственной точки'] = int(t.col == s.mark); f['есть в легенде'] = int(any(t.col in m for m in s.leg.values())); f['такой же размер у другого'] = int(sum(q.n == t.n for q in T) > 1)
        f['форма есть в другом цвете'] = int(any(q.shape == t.shape and q.col != t.col for q in T)); f['симметричен полностью'] = int(np.array_equal(t.pic, t.pic[:, ::-1]) and np.array_equal(t.pic, t.pic[::-1]))
        n = sum(1 for j in range(len(T)) if s.S.inside[j] == i); f['сколько внутри'] = min(n, 5); f['видит свой цвет по прямой'] = int(any(j >= 0 and T[j].col == t.col for _, j in s.S.free[i][:4]))
        for n, w in (('рядом нет никого', not s.S.touch[i]), ('касается того же цвета', any(T[j].col == t.col for j in s.S.touch[i]))): f[n] = int(w)
        return f

def legend(g):
    """Легенда: пары соседних клеток разного цвета, стоящие отдельно, — «этот цвет значит тот»."""
    lr, ud = {}, {}
    for p in uroki.comps(g, 0, True, False):
        ys, xs = zip(*p); h, w = max(ys)-min(ys)+1, max(xs)-min(xs)+1
        if len(p) != h*w or min(h, w) > 2 or len(p) > 20: continue
        q = g[min(ys):max(ys)+1, min(xs):max(xs)+1]
        if w == 2 and all(a != b for a, b in q): lr.update({int(a): int(b) for a, b in q})
        if h == 2 and all(a != b for a, b in q.T): ud.update({int(a): int(b) for a, b in q.T})
    r = {}
    for n, m in (('слева→справа', lr), ('сверху→снизу', ud)):
        if m: r[n] = m; r[n[::-1] if False else 'обратно ' + n] = {b: a for a, b in m.items()}; r['обмен ' + n] = {**m, **{b: a for a, b in m.items()}}
    return r

SM = {}
def scan(g, how):
    k = (g.tobytes(), g.shape, how)
    if k not in SM:
        if len(SM) > 80: SM.clear()
        SM[k] = Scan(g, how)
    return SM[k]

# ================================================================ ИДЕАТОР
def deeds(s, b):
    """Что можно сделать с каждым предметом так, чтобы ни одна клетка не противоречила ответу."""
    out = []
    for i, t in enumerate(s.S.things):
        co, ex, sh = s.col[i], s.ex[i], s.shape[i]; ok = {}
        def test(a, r):
            if r is None: return
            for k, v in r.items():
                if b[k] != v: return
            if not r and all(b[c] == s.g[c] for c in t.cells): return
            ok[a] = r if r else {c: 0 for c in t.cells if b[c] == 0} if all(b[c] == 0 for c in t.cells) else None
            if ok[a] is None: del ok[a]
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
                    if c == b[nw[0]]: test((n, 'новое', cn), O.paint(s.S, i, r, 'новое', cn, co, ex))
        for pn, cells in ex.items():
            if cells:
                for cn, c in co.items():
                    if c == b[cells[0]]: test(('стоять', pn, cn), O.paint(s.S, i, sh['стоять'], pn, cn, co, ex))
        out.append(ok)
    return out

class ThingRule:
    """Закон про предметы: если предмет такой — делай так."""
    def __init__(s, how, cond, act, base): s.how, s.cond, s.act, s.base = how, cond, act, base; s.cost = len(cond) + O.SIMPLE(act) * 0.5
    def paint(s, g, lens=None):
        q = scan(g, s.how); r = {}
        for i, t in enumerate(q.S.things):
            if not all(q.f[i].get(n) == v for n, v in s.cond): continue
            sh = q.shape[i].get(s.act[0])
            if s.act[0] == 'исчезнуть': p = {c: 0 for c in t.cells}
            else:
                p = O.paint(q.S, i, sh, s.act[1], s.act[2], q.col[i], q.ex[i])
            if p is None: continue
            r.update(p)
        return r
    def __str__(s): return ('все предметы' if not s.cond else 'предмет, у которого ' + ' и '.join(f'«{n}» = {v}' for n, v in s.cond)) + ': ' + O.say(('действие', s.act))

class CellRule:
    """Закон про клетки: где такой признак — там такой цвет."""
    def __init__(s, cond, src): s.cond, s.src = cond, src; s.cost = len(cond) + (0.6 if isinstance(src, str) else 1.0)
    def paint(s, g, lens):
        v = lens(g)
        if v is None: return {}
        _, C, Q = v; m = None
        for n, a in s.cond:
            q = C.get(n, Q.get(n))
            if q is None: return {}
            m = (q == a) if m is None else m & (q == a)
        c = C.get(s.src) if isinstance(s.src, str) else np.full(m.shape, s.src, np.int16)
        if c is None: return {}
        return {(int(y), int(x)): int(c[y, x]) for y, x in np.argwhere(m) if c[y, x] >= 0}
    def __str__(s): return 'где ' + ' и '.join(f'«{n}» = {v}' for n, v in s.cond) + (f': взять «{s.src}»' if isinstance(s.src, str) else f': цвет {s.src}')

class World:
    """Мир-болванка: холст и записанные в него законы."""
    def __init__(s, base, rules, lens): s.base, s.rules, s.lens = base, rules, lens; s.fights = 0
    def run(s, g):
        r = g.copy() if s.base == 'вход' else np.zeros_like(g); done = {}; s.fights = 0
        for q in s.rules:
            for k, v in q.paint(g, s.lens).items():
                if k in done:
                    s.fights += done[k] != v; continue
                done[k] = v; r[k] = v
        return r
    def __str__(s): return ('пустой мир' if s.base != 'вход' else 'мир = вход') + ', законы: ' + ' | '.join(map(str, s.rules))

# ================================================================ ДЕТЕКТИВ
class Case:
    """Дело: все улики (пиксели примеров) и все теории идеатора по ним."""
    def __init__(s, pairs, lens, base):
        s.P, s.lens, s.base = pairs, lens, base; s.off = np.cumsum([0] + [b.size for _, b in pairs]); s.y = np.concatenate([b.ravel() for _, b in pairs])
        s.start = np.concatenate([(a if base == 'вход' else np.zeros_like(a)).ravel() for a, _ in pairs]); s.need = s.start != s.y; s.W = [b.shape[1] for _, b in pairs]
        s.ex = np.concatenate([np.full(b.size, i) for i, (_, b) in enumerate(pairs)]); s.obj = []; s.cells()
        for hn, how in O.HOWS.items():
            Q = [scan(a, how) if len(uroki.comps(a, 0, *how)) <= 30 else None for a, _ in pairs]
            if any(q is None or not q.S.things for q in Q): continue
            D = [deeds(q, b) for q, (_, b) in zip(Q, pairs)]; F = [f for q in Q for f in q.f]; E = np.array([i for i, q in enumerate(Q) for _ in q.f]); D = [d for q in D for d in q]
            names = [n for n in F[0] if all(n in f for f in F)]; acts = sorted({a for d in D for a in d}, key=str)
            sel = {}                                                          # одинаковые по составу условия — одна группа теорий
            for n in names:
                x = np.array([f[n] for f in F])
                for v in np.unique(x): sel.setdefault((x == v).tobytes(), []).append((n, int(v)))
            keys = list(sel); M = np.array([np.frombuffer(k, bool) for k in keys]); K = np.array([[a in d for a in acts] for d in D], np.float32) if acts else np.zeros((len(D), 0), np.float32)
            s.obj.append((how, E, D, acts, [sel[k] for k in keys], M, K))
    def cells(s):
        V_ = [s.lens(a) for a, _ in s.P]; cn = [n for n in V_[0][1] if all(n in v[1] for v in V_)]; qn = [n for n in V_[0][2] if all(n in v[2] for v in V_)]
        C = np.concatenate([np.stack([v[1][n].ravel() for n in cn], 1) for v in V_]); Q = np.concatenate([np.stack([v[2][n].ravel() for n in qn], 1) for v in V_]); X = np.concatenate([C, Q], 1); nm = cn + qn
        s.cond = [(nm[j], int(v)) for j in range(X.shape[1]) for v in np.unique(X[:, j])]; s.B = np.stack([X[:, j] == v for j in range(X.shape[1]) for v in np.unique(X[:, j])], 1)
        s.src = list(range(10)) + cn; s.K = np.concatenate([np.stack([s.y == c for c in range(10)], 1), C == s.y[:, None]], 1); s.KV = C
    def flat(s, e, r): return [s.off[e] + y * s.W[e] + x for y, x in r]
    def ideas(s, ids, most=400):
        """Все теории, верные на примерах ids. [(закон, что рисует)]"""
        out = []; row = np.isin(s.ex, ids); need = s.need & row
        for how, E, D, acts, names, M, K in s.obj:
            if not acts: continue
            o = np.isin(E, ids); M_ = M[:, o].astype(np.float32); K_ = K[o]; bad = M_ @ (1 - K_); ok = (bad == 0) & (M_.sum(1) > 0)[:, None]; cand = []
            for a in np.nonzero(K_.any(0))[0]:
                if K_[:, a].all(): cand.append(([()], np.ones(len(E), bool), a)); continue
                S = sorted(np.nonzero(ok[:, a])[0], key=lambda i: -M_[i].sum())[:4]
                for i in S: cand.append(([(q,) for q in names[i]], M[i], a))
                if len(S) == 0 or M_[S[0]].sum() < K_[:, a].sum():               # два условия вместе
                    part = np.nonzero((M_ @ K_[:, a] > 1))[0]
                    if len(part) > 90: part = part[np.argsort(-(M_[part] @ K_[:, a]))[:90]]
                    J = M_[part]; G = J @ (J * (1 - K_[:, a])).T; N = J @ (J * K_[:, a]).T; best = sorted(((N[i, j], i, j) for i, j in zip(*np.nonzero((G == 0) & (N > 1))) if i < j), key=lambda q: -q[0])[:3]
                    for n, i, j in best: cand.append(([(names[part[i]][0], names[part[j]][0])], M[part[i]] & M[part[j]], a))
            for conds, m, a in cand:
                z = np.zeros(len(s.y), bool)
                for t in np.nonzero(m & o)[0]: z[s.flat(E[t], D[t][acts[a]])] = True
                if (z & need).any(): out.append(([ThingRule(how, c, acts[a], s.base) for c in conds[:6]], z))
        Bf = s.B[row].astype(np.float32); Kf = s.K[row].astype(np.float32); ny = Bf.sum(0); ok = (Bf.T @ Kf == ny[:, None]) & (ny > 0)[:, None]; gain = Bf.T @ need[row].astype(np.float32); seen = set(); lst = []
        for i in np.argsort(-gain):
            if gain[i] == 0 or len(lst) > most: break
            js = np.nonzero(ok[i])[0]
            if not len(js): continue
            z = s.B[:, i] & row; k = z.tobytes()
            if k in seen: continue
            seen.add(k); js = sorted(js, key=lambda j: (j < 10, j)); lst.append(([CellRule((s.cond[i],), s.src[j]) for j in js[:4]], z))
        # два условия: для самых многообещающих мест
        good = [i for i in np.argsort(-gain)[:70] if gain[i] > 0]; pure = Bf.T @ need[row].astype(np.float32) / np.maximum(ny, 1); more = [i for i in np.argsort(-pure)[:70] if gain[i] > 0]; idx = sorted(set(good + more))
        for j in range(Kf.shape[1]):
            G = Bf[:, idx]; X = (G * (1 - Kf[:, j:j+1])).T @ G; N = (G * need[row][:, None]).T @ G; np.fill_diagonal(N, 0); H = np.where((X == 0) & (N > 0), N, 0)
            for q in np.argsort(-H.ravel())[:3]:
                a, b = divmod(int(q), len(idx))
                if H[a, b] < 2 or a == b: continue
                z = s.B[:, idx[a]] & s.B[:, idx[b]] & row; k = z.tobytes()
                if k in seen: continue
                seen.add(k); lst.append(([CellRule((s.cond[idx[a]], s.cond[idx[b]]), s.src[j])], z))
        return out + lst
    def solve(s, ids, ideas, seed, part=0):
        """Подобрать набор законов, который вместе объясняет всё. Разные зёрна — разные детективы."""
        rng = np.random.default_rng(seed); row = np.isin(s.ex, ids); left = s.need & row; rules = []; Zm = np.array([z for _, z in ideas]) if ideas else np.zeros((0, len(s.y)), bool)
        if not len(ideas): return None
        cost = np.array([min(r.cost for r in q) for q, _ in ideas]); noise = np.exp(rng.normal(0, 0.35, len(ideas))) if seed else 1; thing = np.array([isinstance(q[0], ThingRule) for q, _ in ideas])
        ey = np.array([[s.ex == i] for i in ids])[:, 0]
        while left.any():
            L = Zm[:, left]; c = L.sum(1).astype(float)
            if c.max() == 0 or len(rules) >= 7:
                return World(s.base, rules, s.lens) if part and rules and left.sum() <= (1 - part) * (s.need & row).sum() else None
            sup = np.array([(Zm[:, left & e].any(1)) if (left & e).any() else np.ones(len(Zm), bool) for e in ey]).mean(0)   # во скольких примерах закон работает
            sc = c ** 0.7 * (0.15 + sup) * noise / (1 + 0.6 * cost) * np.where(thing, 1.25, 1); i = int(np.argmax(np.where(c > 0, sc, -1)))
            opt = ideas[i][0]; rules.append(opt[0] if not seed else opt[int(rng.integers(len(opt)))]); left &= ~Zm[i]
        return World(s.base, rules, s.lens)

# ================================================================ СОВЕТ
def council(pairs, tests, lens, name, sec=30, seeds=9):
    t0 = time.time(); n = len(pairs); res = []
    if sum(b.size for _, b in pairs) > 3200: return []
    for base in ('вход', 'пусто'):
        if time.time() - t0 > sec: break
        c = Case(pairs, lens, base); all_ = list(range(n)); I = c.ideas(all_); box = {}
        for sd in range(seeds):
            w = c.solve(all_, I, sd)
            if w is None or not all(uroki.eq(w.run(a), b) for a, b in pairs): continue
            o = []; fights = 0
            for t in tests: o.append(uroki.safe(w.run, t)); fights += w.fights
            if any(x is None for x in o): continue
            k = b''.join(x.tobytes() for x in o); e = box.setdefault(k, [0.0, w, o]); e[0] += 1 / (1 + sum(r.cost for r in w.rules)) / (1 + fights); 
            if len(w.rules) < len(e[1].rules): e[1] = w
        if not box: continue
        fe = 0
        for i in range(n if n > 1 else 0):                                    # честность: спрятать пример и построить мир заново
            ids = [j for j in all_ if j != i]; J = c.ideas(ids, 200); v = {}
            for sd in range(4):
                w = c.solve(ids, J, sd)
                if w is None: continue
                q = uroki.safe(w.run, pairs[i][0])
                if q is not None: k = q.tobytes(); v[k] = v.get(k, 0) + 1 / (1 + sum(r.cost for r in w.rules)) / (1 + w.fights)
            fe += bool(v) and max(v, key=v.get) == pairs[i][1].tobytes()
        res += [(e[0], fe / n, e[1]) for e in box.values()]
    res.sort(key=lambda q: (-q[1], -q[0])); return [(f'совет мира [{name}] (уверенность {fe:.2f}, законов {len(w.rules)}): {V.txt(str(w))}', w.run, fe) for _, fe, w in res[:4]]

def eyes(L):
    """Глаза клетки через линзу, с памятью."""
    mem = {}
    def f(g):
        k = g.tobytes() + bytes(g.shape)
        if k not in mem: mem[k] = V.seen_through(L, g)
        return mem[k]
    return f

def learn(pairs, tests, P=None):
    R = []; same = all(a.shape == b.shape for a, b in pairs); t0 = time.time()
    def attempt(f, sec):
        try: R.extend(duma.alarm(sec, f))
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    jobs = []
    if same:
        s = zrenie.see(pairs, tests)
        if s: jobs.append(('фон = пустота', s[0], s[1], zrenie.back))
        jobs.append(('прямо', pairs, tests, lambda f: f))
    S = duma.alarm(35, lambda: Z.studio(pairs, tests, 18, 5, 200)) or []; B = [b for _, b in pairs]; n = len(pairs)
    fit = sorted((q for q in S if q[0] and all(x.shape == b.shape for x, b in zip(q[1], B))), key=lambda q: (sum(duma.far(x, b) for x, b in zip(q[1], B)), len(q[0])))
    for p, X in fit[:2 if same else 5]:                                       # мир можно начать и с промежуточной картины
        h = Z.comp(p); jobs.append((Z.show(p), [(x, b) for x, b in zip(X, B)], X[n:], lambda f, h=h: (lambda g: (lambda r: None if r is None else f(r))(h(g)))))
    for nm, Q, T, wrap in jobs:
        if time.time() - t0 > 150 or sum(q[2] == 1 for q in R) >= 2: break
        def go():
            L = eyes(duma.world_lens([q for q in duma.common([a for a, _ in Q] + list(T))])); return [(a, wrap(f), fe) for a, f, fe in council(Q, T, L, nm)]
        attempt(go, 45)
    box = {}
    for a, f, fe in R:
        o = duma.alarm(12, lambda: [uroki.safe(f, t) for t in tests])
        if not o or any(x is None for x in o): continue
        k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, [0, a, f, fe]); q[0] += 1
        if fe > q[3]: q[1:] = [a, f, fe]
    return [(a, f, fe) for c, a, f, fe in sorted(box.values(), key=lambda q: (-q[3], -q[0]))]

DEBUG = False
