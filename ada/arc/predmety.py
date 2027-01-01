# Ада придумывает понятия про ПРЕДМЕТЫ и связи между ними.
# «Такой же, как тот, только повёрнут», «единственный, у кого нет пары», «самый большой среди тех, кто касается красного».
# Понятие — множество предметов. Связь — кто кому кем приходится. Напарник — тот, на кого указывает связь: у него можно взять цвет, место, форму.
# Все картины (примеры и вопрос) лежат на одном столе; ответы известны только у примеров, поэтому понятие сразу видно и на вопросе.
# Голосуют все объяснения, верные на примерах; чем короче объяснение, тем громче голос.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, duma, sovet_mira as M

def turns(p): return [p, np.rot90(p, -1), p[::-1, ::-1], np.rot90(p), p[:, ::-1], p[::-1], p.T, p[::-1, ::-1].T]
TN = ['как есть', 'повернуть на 90', 'повернуть на 180', 'повернуть на 270', 'отразить лево-право', 'отразить верх-низ', 'по диагонали', 'по другой диагонали']
def key(p): return p.tobytes() + bytes(p.shape)

class Table:
    """Стол: предметы всех картин сразу, связи между ними, понятия о них."""
    def __init__(s, grids, how):
        s.g = grids; s.how = how; s.sc = [M.scan(g, how) for g in grids]; s.T = [t for q in s.sc for t in q.S.things]; s.N = len(s.T)
        s.at = np.array([i for i, q in enumerate(s.sc) for _ in q.S.things]); s.loc = [(i, j) for i, q in enumerate(s.sc) for j in range(len(q.S.things))]; s.first = np.cumsum([0] + [len(q.S.things) for q in s.sc]); s.col = np.array([t.col for t in s.T])
        s.same = s.at[:, None] == s.at[None]; np.fill_diagonal(s.same, False); s.rel()
    def rel(s):
        T = s.T; A = lambda f: np.array([f(t) for t in T]); eq = lambda v: v[:, None] == v[None]; n, h, w = A(lambda t: t.n), A(lambda t: t.h), A(lambda t: t.w); y0, y1, x0, x1 = (A(lambda t, k=k: getattr(t, k)) for k in ('y0', 'y1', 'x0', 'x1')); ids = {}
        num = lambda ks: np.array([ids.setdefault(k, len(ids)) for k in ks]); P = [(t.pic != 0) for t in T]; ex = num([key(p) for p in P]); tu = num([min(key(np.ascontiguousarray(q)) for q in turns(p)) for p in P]); full = num([b'f' + key(t.pic) for t in T])
        t8 = np.zeros((s.N, s.N), bool); ins = t8.copy(); near = t8.copy(); dist = np.full((s.N, s.N), 99.)
        for k, q in enumerate(s.sc):
            o = s.first[k]
            for i in range(len(q.S.things)):
                for j in q.S.touch[i]: t8[o+i, o+j] = True
                if q.S.inside[i] >= 0: ins[o+i, o+q.S.inside[i]] = True
            m = len(q.S.things)
            if m > 1: d = q.S.dist.astype(float).copy(); np.fill_diagonal(d, 99); dist[o:o+m, o:o+m] = d; near[o:o+m, o:o+m] = d == d.min(1)[:, None]
        R = {'того же цвета': eq(s.col), 'другого цвета': ~eq(s.col), 'точно такой же формы': eq(ex), 'такой же, может быть повёрнутый': eq(tu), 'такой же, но повёрнутый': eq(tu) & ~eq(ex), 'той же формы, но другого цвета': eq(tu) & ~eq(s.col), 'полная копия': eq(full),
             'того же числа клеток': eq(n), 'того же размаха': eq(h) & eq(w), 'касается его': t8, 'вокруг него': ins, 'внутри него': ins.T, 'ближайший': near,
             'в тех же строках': (y0[:, None] <= y1[None]) & (y0[None] <= y1[:, None]), 'в тех же столбцах': (x0[:, None] <= x1[None]) & (x0[None] <= x1[:, None]), 'больше него': n[None] > n[:, None], 'меньше него': n[None] < n[:, None],
             'левее': x1[None] < x0[:, None], 'правее': x0[None] > x1[:, None], 'выше': y1[None] < y0[:, None], 'ниже': y0[None] > y1[:, None], 'любой другой': np.ones((s.N, s.N), bool)}
        s.R = {k: v & s.same for k, v in R.items()}; s.attr = {'клеток': n, 'высота': h, 'ширина': w, 'верх': y0, 'лево': x0, 'дырок': np.array([s.sc[a].f[b].get('дырок', 0) for a, b in s.loc]), 'касаний': t8.sum(1), 'цветов': A(lambda t: t.nc), 'копий': eq(tu).astype(int)[:, :].__mul__(s.same).sum(1)}
    def sets(s, tr, most=6000):
        """Понятия: простые признаки → связи с ними → сочетания. Возвращает матрицу предметы×понятия, цену, слова."""
        F = [s.sc[a].f[b] for a, b in s.loc]; nm = [n for n in F[0] if all(n in f for f in F)]; B = []; C = []; W = []; seen = {}; intr = np.isin(s.at, tr)
        def add(z, c, w):
            k = z.tobytes()
            if k in seen or not z[intr].any(): return
            seen[k] = len(B); B.append(z); C.append(c); W.append(w)
        add(np.ones(s.N, bool), 0.3, 'любой')
        for n in nm:
            x = np.array([f[n] for f in F]); v = np.unique(x)
            for a in v:
                z = x == a
                if len(np.unique(s.at[z])) < 2 and len(s.sc) > 2: continue
                simple = set(v) <= {0, 1}; add(z, 1.0 if simple else 1.6, (n if a else 'не ' + n) if simple else f'{n} = {a}')
        k0 = len(B); S0 = np.array(B).T.astype(np.int32); tot = S0.sum(0)
        pick = [i for i in range(k0) if C[i] <= 1.6][:140]; S1 = S0[:, pick]
        for rn, R in s.R.items():
            Q = R.astype(np.int32) @ S1; cnt = R.sum(1)[:, None]
            for j, i in enumerate(pick):
                if rn == 'любой другой' and i == 0: continue
                t = '' if i == 0 else f' [{W[i]}]'
                add(Q[:, j] > 0, 1.0 + C[i], f'есть {rn}{t}'); add(Q[:, j] == 0, 1.3 + C[i], f'нет такого, кто {rn}{t}'); add(Q[:, j] == 1, 1.6 + C[i], f'ровно один {rn}{t}')
        for an, v in s.attr.items():                                          # самый-самый среди своих
            for i in pick[:70]:
                z = np.array(B[i]); hi = np.zeros(s.N, bool); lo = hi.copy(); md = hi.copy()
                for k in range(len(s.sc)):
                    q = z & (s.at == k)
                    if q.any(): hi |= q & (v == v[q].max()); lo |= q & (v == v[q].min())
                t = '' if i == 0 else f' среди [{W[i]}]'; add(hi, 1.2 + C[i], f'наибольшее «{an}»{t}'); add(lo, 1.2 + C[i], f'наименьшее «{an}»{t}')
        for k, q in enumerate([0]): pass
        L = np.argsort(C, kind='stable')[:most]; return np.array(B)[L].T, np.array(C)[L], [W[i] for i in L]

    def partners(s, B, C, W):
        """Напарники: связь + понятие → у кого перенять. Цвет, если он у всех напарников одинаков; номер, если напарник один."""
        I = [i for i in range(len(C)) if C[i] <= 1.01][:40] + [i for i in range(len(C)) if W[i].startswith('цвет = ')]; out = []; seen = set()
        for rn, R in s.R.items():
            for i in I:
                m = R & B[:, i][None]; c = m.sum(1); hi = np.where(m, s.col[None], 0).max(1); lo = np.where(m, s.col[None], 99).min(1); col = np.where((c > 0) & (hi == lo), hi, 0); who = np.where(c == 1, m.argmax(1), -1); k = col.tobytes() + who.tobytes()
                if k in seen or not (c > 0).any(): continue
                seen.add(k); out.append(('тот, кто ' + rn + ('' if C[i] < 1 else f' [{W[i]}]'), 1.5 + C[i], col, who))
        return out

def fit_pairs(pairs, tests, how, sec):
    G = [a for a, _ in pairs] + list(tests)
    if any(not 1 <= len(uroki.comps(g, 0, *how)) <= 32 for g in G): return None
    return Table(G, how)

# ================================================================ ДЕЙСТВИЯ С НАПАРНИКОМ
def joint(tb, prt):
    """Воображаемые действия, где участвует напарник."""
    S = [dict(tb.sc[a].shape[b]) for a, b in tb.loc]; cost = {}
    for d in S:
        for n in d: cost.setdefault(n, 0.0 if n == 'стоять' else 1.0 if n == 'исчезнуть' else 2.0)
    by_sample(tb, S, cost)
    use = sorted((p for p in prt if (p[3] >= 0).any()), key=lambda p: (p[1] > 1.9 and 'цвет = ' not in p[0], p[1]))[:90]
    for pn, pc, col, who in use:
        for i in range(tb.N):
            j = who[i]
            if j < 0: continue
            t, q = tb.T[i], tb.T[j]; sc = tb.sc[tb.at[i]].S; cy, cx = (q.y0+q.y1-t.y0-t.y1), (q.x0+q.x1-t.x0-t.x1)
            def act(n, r, c):
                if r is not None: n = f'{n}: {pn}'; S[i][n] = r; cost[n] = c + pc
            mv = lambda dy, dx: O.put(t.pic, t.y0+dy, t.x0+dx, sc)
            act('встать верхом вровень', mv(q.y0-t.y0, 0), 1.2); act('встать низом вровень', mv(q.y1-t.y1, 0), 1.2); act('встать левым краем вровень', mv(0, q.x0-t.x0), 1.2); act('встать правым краем вровень', mv(0, q.x1-t.x1), 1.2)
            if cy % 2 == 0 and cx % 2 == 0: act('встать по центру на', mv(cy//2, cx//2), 1.0)
            act('встать в угол на', mv(q.y0-t.y0, q.x0-t.x0), 1.2)
            if (q.y0-t.y0+q.y1-t.y1) % 2 == 0 and (q.x0-t.x0+q.x1-t.x1) % 2 == 0:
                p = np.where(q.pic != 0, t.col, 0); act('принять форму по центру, цвет свой', O.put(p, t.y0-(q.h-t.h)//2, t.x0-(q.w-t.w)//2, sc) if (q.h-t.h) % 2 == 0 and (q.w-t.w) % 2 == 0 else None, 1.5); act('стать копией по центру', O.put(q.pic, t.y0-(q.h-t.h)//2, t.x0-(q.w-t.w)//2, sc) if (q.h-t.h) % 2 == 0 and (q.w-t.w) % 2 == 0 else None, 1.5)
            act('стать копией от угла', O.put(q.pic, t.y0, t.x0, sc), 1.6)
    return S, cost

def rare_colours(tb):
    """Цвета, которые знают не все предметы: например, по легенде «этот цвет значит тот»."""
    names = {n for a, b in tb.loc for n in tb.sc[a].col[b] if n.startswith('по легенде')}
    return {n: (1.0, np.array([tb.sc[a].col[b].get(n, 0) for a, b in tb.loc])) for n in names}

def by_sample(tb, S, cost):
    """Достроиться по образцу: рядом есть предмет побольше, частью которого я выгляжу, — стать таким же целиком."""
    for k, q in enumerate(tb.sc):
        o = tb.first[k]; T = q.S.things
        for i, t in enumerate(T):
            best = {}
            for j, b in enumerate(T):
                if i == j or b.n <= t.n or b.nc < 2 or t.n * 400 < b.n: continue
                for m, p in enumerate(turns(b.pic)):
                    p = np.ascontiguousarray(p); H, W = p.shape
                    if H < t.h or W < t.w: continue
                    hit = [(y, x) for y in range(H-t.h+1) for x in range(W-t.w+1) if ((p[y:y+t.h, x:x+t.w] == t.pic) | (t.pic == 0)).all()]
                    if len(hit) != 1: continue
                    y, x = hit[0]; r = {}; O.clip(p, t.y0-y, t.x0-x, q.S, r)
                    for name, ok in (('достроиться по образцу', True), ('достроиться по образцу как есть', m == 0)):
                        if ok: best.setdefault(name, {})[tuple(sorted(r.items()))] = (b.n, r)
            for name, v in best.items():
                if len(v) == 1 or name.endswith('есть'): S[o+i][name] = max(v.values(), key=lambda z: z[0])[1]; cost[name] = 1.5
                else: S[o+i][name] = max(v.values(), key=lambda z: z[0])[1]; cost[name] = 2.0

class Plan:
    """Задача «что сделать с каждым предметом»."""
    def __init__(s, tb, outs, sets):
        s.tb, s.outs = tb, outs; s.B, s.C, s.W = sets; s.prt = tb.partners(*sets); s.S, s.cost = joint(tb, s.prt); N = tb.N
        cn = [n for n in tb.sc[0].col[0] if all(n in tb.sc[a].col[b] for a, b in tb.loc)]; s.src = {n: (0.5 if n.startswith('свой') else 1.5, np.array([tb.sc[a].col[b][n] for a, b in tb.loc])) for n in cn if not n.startswith('цвет ') or not n[5:].isdigit()}
        s.src.update(rare_colours(tb))
        for c in range(1, 10): s.src[f'цвет {c}'] = (1.0, np.full(N, c))
        for pn, pc, col, _ in s.prt: s.src['у: ' + pn] = (pc, col)
        s.need = [s.wants(i) if tb.at[i] < len(outs) else {} for i in range(N)]
    def wants(s, i):
        """Какие действия не спорят с ответом: (форма, что красим) → нужный цвет (0 — свои цвета)."""
        tb = s.tb; b = s.outs[tb.at[i]]; t = tb.T[i]; a, j = tb.loc[i]; g = tb.g[a]; r_ = {}
        for n, r in s.S[i].items():
            if not r:
                if n == 'исчезнуть' and any(b[c] != g[c] for c in t.cells): r_[(n, 'сам')] = (0, frozenset())
                continue
            v = [int(b[c]) for c in r]
            if 0 in v: continue
            if v == list(r.values()): r_[(n, 'сам')] = (0, frozenset(r)); 
            elif len(set(v)) == 1: r_[(n, 'весь')] = (v[0], frozenset(r))
            else:
                nw = {b[c] for c in r if c not in t.set}
                if len(nw) == 1 and all(b[c] == r[c] for c in r if c in t.set): r_[(n, 'новое')] = (int(nw.pop()), frozenset(r))
        st = s.S[i]['стоять']
        for pn, cells in tb.sc[a].ex[j].items():
            if not cells: continue
            v = {int(b[c]) for c in cells}
            if len(v) == 1 and 0 not in v:
                z = set(cells)
                w = v.pop()
                if all(b[c] == st[c] for c in st if c not in z): r_[('стоять', pn)] = (w, frozenset(st) | z)
                r_[('исчезнуть', pn)] = (w, frozenset(z))
        return r_
    def tables(s):
        if not hasattr(s, 'tab'):
            tb = s.tb; s.tab = {}; F = [tb.sc[a].f[b] for a, b in tb.loc]
            for n in F[0]:
                if all(n in f for f in F): s.tab[n] = np.array([f[n] for f in F])
            for n, v in tb.attr.items():
                s.tab[n] = v; up = np.zeros(tb.N, int); dn = up.copy()
                for k in range(len(tb.sc)):
                    q = tb.at == k; u = np.unique(v[q]); up[q] = np.searchsorted(u, v[q]); dn[q] = len(u) - 1 - up[q]
                s.tab['место по возрастанию: ' + n] = up; s.tab['место по убыванию: ' + n] = dn
            s.tab = {n: x for n, x in s.tab.items() if len(set(x)) > 1}
        return s.tab
    def draw(s, i, act):
        n, part, src = act; r = s.S[i].get(n)
        if r is None: return None
        if part == 'сам': return r
        c = int(s.src[src][1][i])
        if c == 0: return None
        if part == 'весь': return {k: c for k in r}
        if part == 'новое': t = s.tb.T[i]; return {k: (v if k in t.set else c) for k, v in r.items()}
        a, j = s.tb.loc[i]; q = dict(r)
        for k in s.tb.sc[a].ex[j].get(part, ()): q[k] = c
        return q
    def solve(s, ids, sec=6, top=40):
        """Найти короткие программы «понятие → действие» по примерам ids. [(цена, правила)]"""
        tb = s.tb; t0 = time.time(); obj = np.nonzero(np.isin(tb.at, ids))[0]; need = {i: dict(s.need[i]) for i in obj}
        for a in ids:                                                         # каждую клетку ответа кто-то обязан объяснить
            mine = [i for i in obj if tb.at[i] == a]; own = {}
            for i in mine:
                for c in set().union(*[z for _, z in need[i].values()]) if need[i] else (): own.setdefault(c, []).append(i)
            out = {(int(y), int(x)) for y, x in np.argwhere(s.outs[a] != 0)}
            if not out <= set(own): return []
            for i in mine:
                must = {c for c, q in own.items() if q == [i]}
                if must: need[i] = {k: v for k, v in need[i].items() if must <= v[1]}
        if any(not q for q in need.values()): return []
        acts = {}; ks = {k for q in need.values() for k in q}
        for k in ks:
            want = np.array([need[i].get(k, (-1, 0))[0] for i in obj])
            if k[1] == 'сам': acts[(k[0], k[1], None)] = (want == 0, s.cost[k[0]])
            else:
                for sn, (c, vec) in s.src.items():
                    z = (want > 0) & (want == vec[obj])
                    if z.any(): acts[(k[0], k[1], sn)] = (z, s.cost[k[0]] + c + (0.5 if k[1] != 'весь' else 0))
        for k in ks:                                                          # цвет по таблице: «у кого 3 клетки — красный, у кого 4 — синий»
            want = np.array([need[i].get(k, (-1, 0))[0] for i in obj])
            if k[1] == 'сам' or (want <= 0).any() or len(set(want)) < 2: continue
            for fn, x in s.tables().items():
                m = {}
                if all(m.setdefault(int(v), int(w)) == w for v, w in zip(x[obj], want)) and len(m) < len(obj):
                    sn = f'по таблице «{fn}»: {m}'; s.src[sn] = (1.5 + 0.8 * len(m), np.array([m.get(int(v), 0) for v in x])); acts[(k[0], k[1], sn)] = (np.ones(len(obj), bool), s.cost[k[0]] + s.src[sn][0])
        col = {}
        for a, (z, c) in sorted(acts.items(), key=lambda q: (q[1][1], str(q[0]))): col.setdefault(z.tobytes(), []).append((a, z, c))
        reps = [q[0] for q in col.values()]; reps.sort(key=lambda q: (-q[1].sum(), q[2])); reps = reps[:70]; B = s.B[obj]; res = []
        alt = lambda q: col[q[1].tobytes()][:3]
        def sep(pos, neg):
            """Понятия, где все pos внутри и ни одного neg."""
            k = np.nonzero(B[pos].all(0) & ~B[neg].any(0))[0]; r = [(s.C[i], s.B[:, i], s.W[i]) for i in k[:6]]
            if len(r) < 3:                                                     # вдвоём: «и», «но не»
                P = np.nonzero(B[pos].all(0))[0][:160]; X = B[neg][:, P].astype(np.int32); Y = X.T @ X; Z_ = np.argwhere(np.triu(Y == 0, 1)); 
                if len(Z_): c = s.C[P[Z_[:, 0]]] + s.C[P[Z_[:, 1]]] + 0.6; r += [(c[q], s.B[:, P[Z_[q, 0]]] & s.B[:, P[Z_[q, 1]]], f'{s.W[P[Z_[q, 0]]]} и {s.W[P[Z_[q, 1]]]}') for q in np.argsort(c)[:4]]
                Q = np.nonzero(~B[neg].any(0) & B[pos].any(0))[0][:160]; X = (~B[pos][:, Q]).astype(np.int32); Y = X.T @ X; Z_ = np.argwhere(np.triu(Y == 0, 1))
                if len(Z_): c = s.C[Q[Z_[:, 0]]] + s.C[Q[Z_[:, 1]]] + 0.9; r += [(c[q], s.B[:, Q[Z_[q, 0]]] | s.B[:, Q[Z_[q, 1]]], f'{s.W[Q[Z_[q, 0]]]} или {s.W[Q[Z_[q, 1]]]}') for q in np.argsort(c)[:3]]
            return sorted(r, key=lambda q: q[0])[:6]
        full = [q for q in reps if q[1].all()]
        for q in full:
            for a, _, c in alt(q): res.append((c, [(None, a, 'все')]))
        if not full:
            pr = sorted(((p[2] + q[2], i, j) for i, p in enumerate(reps) for j, q in enumerate(reps) if i < j and (p[1] | q[1]).all()), key=lambda q: q[0])[:60]
            for c0, i, j in pr:
                if time.time() - t0 > sec: break
                p, q = reps[i], reps[j]; only_p, only_q = np.nonzero(~q[1])[0], np.nonzero(~p[1])[0]
                for x, y, po, qo in ((p, q, only_p, only_q), (q, p, only_q, only_p)):
                    for cc, z, w in sep(po, qo):
                        for a, _, c1 in alt(x)[:2]:
                            for b, _, c2 in alt(y)[:2]: res.append((cc + c1 + c2, [(z, a, w), (None, b, 'остальные')]))
            if not res:
                R = reps[:26]; tr = []
                for i in range(len(R)):
                    for j in range(i+1, len(R)):
                        u = R[i][1] | R[j][1]
                        if (u & ~R[i][1]).any() and (u & ~R[j][1]).any():
                            for k in range(j+1, len(R)):
                                if (u | R[k][1]).all(): tr.append((R[i][2]+R[j][2]+R[k][2], (i, j, k)))
                for c0, t in sorted(tr)[:25]:
                    for o in ((0, 1, 2), (1, 0, 2), (2, 0, 1)):
                        if time.time() - t0 > sec: break
                        x, y, z3 = (R[t[q]] for q in o); rest = y[1] | z3[1]
                        for cc, m, w in sep(np.nonzero(~rest)[0], np.nonzero(~x[1])[0])[:2]:
                            left = ~m[obj]
                            for (u, v) in ((y, z3), (z3, y)):
                                for c2, m2, w2 in sep(np.nonzero(left & ~v[1])[0], np.nonzero(left & ~u[1])[0])[:2]: res.append((cc + c2 + c0, [(m, x[0], w), (m2, u[0], w2), (None, v[0], 'остальные')]))
        res.sort(key=lambda q: q[0]); return res[:top]
    def paint(s, k, rules):
        """Нарисовать ответ на картине k с пустого листа."""
        r = np.zeros_like(s.tb.g[k]); L = []
        for i in range(s.tb.first[k], s.tb.first[k+1]):
            a = next(a for m, a, _ in rules if m is None or m[i]); d = s.draw(i, a)
            if d is None: return None
            L.append((a[0] == 'стоять' and a[1] == 'сам', -len(d), i, d))
        for _, _, _, d in sorted(L, key=lambda q: q[:3]):
            for c, v in d.items(): r[c] = v
        return r
    def vote(s, ids, asks, **kw):
        """Проголосовать: картинки-ответы на вопросы asks. {ответы: [вес, правила]}"""
        box = {}; n = 0
        for c, rules in s.solve(ids, **kw):
            if not all(uroki.eq(s.paint(k, rules), s.outs[k]) for k in ids): continue
            o = [s.paint(k, rules) for k in asks]
            if any(x is None for x in o): continue
            k = b''.join(x.tobytes() for x in o); q = box.setdefault(k, [0.0, rules, o]); q[0] += 2.0 ** -c; n += 1
        return sorted(box.values(), key=lambda q: -q[0])

class Pick:
    """Задача «выбери предмет»: ответ — сам предмет (может быть повёрнутый) или его цвет."""
    def __init__(s, tb, outs, sets):
        s.tb, s.outs = tb, outs; s.B, s.C, s.W = sets; s.ways = {}; n = len(outs); cut = [tb.g[tb.at[i]][t.y0:t.y1+1, t.x0:t.x1+1] for i, t in enumerate(tb.T)]
        for j, tn in enumerate(TN):
            s.ways[('вырезать', tn)] = [turns(p)[j] for p in cut]
            if j == 0: s.ways[('вырезать один предмет', tn)] = [t.pic for t in tb.T]; s.ways[('нутро без рамки', tn)] = [p[1:-1, 1:-1] if min(p.shape) > 2 else None for p in cut]
        if len({b.shape for b in outs}) == 1:
            sh = outs[0].shape; s.ways[('закрасить цветом', 'весь лист')] = [np.full(sh, t.col, np.int16) for t in tb.T]
            m = outs[0] != 0
            if all(np.array_equal(b != 0, m) for b in outs) and not m.all(): s.ways[('закрасить цветом', 'тот же рисунок')] = [np.where(m, t.col, 0).astype(np.int16) for t in tb.T]
        s.ways = {k: v for k, v in s.ways.items() if all(any(v[i] is not None and uroki.eq(v[i], outs[a]) for i in range(tb.first[a], tb.first[a+1])) for a in range(n))}
    def vote(s, ids, asks, **kw):
        tb = s.tb; box = {}; cnt = np.stack([s.B[tb.first[k]:tb.first[k+1]].sum(0) for k in list(ids) + list(asks)]); one = np.nonzero((cnt == 1).all(0))[0]
        for w, pic in s.ways.items():
            good = np.zeros(tb.N, bool)
            for a in ids:
                for i in range(tb.first[a], tb.first[a+1]): good[i] = pic[i] is not None and uroki.eq(pic[i], s.outs[a])
            tr = np.isin(tb.at, ids); k = [i for i in one if not (s.B[:, i] & tr & ~good).any()][:60]
            for i in k:
                o = [pic[int(np.nonzero(s.B[:, i] & (tb.at == q))[0][0])] for q in asks]
                if any(x is None for x in o): continue
                z = b''.join(key(np.ascontiguousarray(x)) for x in o); e = box.setdefault(z, [0.0, (w, s.W[i]), o]); e[0] += 2.0 ** -(s.C[i] + (0 if w[1] == 'как есть' else 1))
        return sorted(box.values(), key=lambda q: -q[0])

def words(r):
    if isinstance(r, tuple): return f'{r[0][0]} ({r[0][1]}): предмет, у которого «{r[1]}»'
    return '; '.join(f'{w}: {a[0]}' + ('' if a[1] == 'сам' else f', {a[1]} — {a[2]}') for _, a, w in r)

def study(pairs, tests, name):
    R = []; n = len(pairs); same = all(a.shape == b.shape for a, b in pairs); outs = [b for _, b in pairs]
    if sum(a.size for a, _ in pairs) > 4500: return []
    for hn, how in O.HOWS.items():
        def go():
            tb = fit_pairs(pairs, tests, how, 6)
            if tb is None: return []
            sets = tb.sets(range(n)); res = []
            for P in ([Plan(tb, outs, sets)] if same else []) + [Pick(tb, outs, sets)]:
                if isinstance(P, Pick) and not P.ways: continue
                v = P.vote(list(range(n)), list(range(n, n + len(tests))))
                if not v: continue
                fe = 0
                for i in range(n if n > 1 else 0):
                    q = P.vote([j for j in range(n) if j != i], [i]); fe += bool(q) and uroki.eq(q[0][2][0], outs[i])
                W = sum(q[0] for q in v)
                for w, r, o in v[:2]: res.append((f'предметы и связи [{name}, {hn}] (уверенность {fe/n:.2f}, доля голосов {w/W:.2f}): {V.txt(words(r))}', dict((t.tobytes() + bytes(t.shape), x) for t, x in zip(tests, o)), fe / n, w / W, w))
            return res
        try: R += duma.alarm(25, go) or []
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    return R

def learn(pairs, tests, P=None, budget=90):
    R = []; t0 = time.time(); jobs = [('прямо', pairs, tests, lambda x: x)]
    if all(a.shape == b.shape for a, b in pairs):
        s = zrenie.see(pairs, tests)
        if s: jobs.append(('фон = пустота', s[0], s[1], zrenie.back))
        used = {int(c) for a, b in pairs for c in np.unique(np.concatenate([a.ravel(), b.ravel()]))} | {int(c) for t in tests for c in np.unique(t)}; free = [c for c in range(1, 10) if c not in used]
        if 0 in used and free:                                                 # пустота тоже предмет: области между линиями, комнаты, щели
            k = free[-1]; fill = lambda g: np.where(g == 0, k, g).astype(g.dtype); jobs.append((f'пустота тоже предмет (цвет {k})', [(fill(a), fill(b)) for a, b in pairs], [fill(t) for t in tests], lambda f: (lambda g: (lambda r: None if r is None else np.where(r == k, 0, r))(f(fill(g))))))
    for nm, Q, T, back in jobs:
        if time.time() - t0 > budget: break
        for a, d, fe, sh, w in study(Q, T, nm):
            look = {t.tobytes() + bytes(t.shape): x for t, x in zip(T, [d[q.tobytes() + bytes(q.shape)] for q in T])}; f = back(lambda g, look=look: look.get(g.tobytes() + bytes(g.shape))); R.append((a, f, fe, sh, w))
    R.sort(key=lambda q: (-q[2], -q[3] * min(1, q[4] * 50), -q[4])); box = {}
    for a, f, fe, sh, w in R:
        o = [uroki.safe(f, t) for t in tests]
        if any(x is None for x in o): continue
        box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a, f, fe if sh > 0.5 or fe < 1 else 0.99))
    return list(box.values())

DEBUG = False
