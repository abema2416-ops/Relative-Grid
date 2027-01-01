# Этажи для предметов.
# Закон первого этажа не обязан объяснять всё: он должен приблизить картину к ответу и ничего не испортить.
# Применили закон — получили новую картину. На ней заново видны предметы, связи и понятия, и ищется следующий закон.
# Последний этаж достраивает либо правило про предметы, либо правило про клетки.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, duma, predmety as Pr, ponyatiya as Po

LIM = 45                                                                       # сколько предметов держать в голове на одной картине
class Step(Pr.Plan):
    """Один этаж: все воображаемые действия всех предметов и сколько каждое исправляет."""
    def __init__(s, tb, outs, sets):
        s.tb, s.outs = tb, outs; s.B, s.C, s.W = sets; s.prt = tb.partners(*sets); s.S, s.cost = Pr.joint(tb, s.prt); N = tb.N
        if STAMPS: s.stamps()
        cn = [n for n in tb.sc[0].col[0] if all(n in tb.sc[a].col[b] for a, b in tb.loc)]; s.src = {n: (0.5 if n.startswith('свой') else 1.5, np.array([tb.sc[a].col[b][n] for a, b in tb.loc])) for n in cn if not n.startswith('цвет ') or not n[5:].isdigit()}
        s.src.update(Pr.rare_colours(tb))
        for c in range(1, 10): s.src[f'цвет {c}'] = (1.0, np.full(N, c))
        for pn, pc, col, _ in s.prt: s.src['у: ' + pn] = (pc, col)
        s.gain = {}                                                            # (форма, часть) → польза и нужный цвет для каждого предмета
        for i in range(N):
            if tb.at[i] < len(outs): s.try_all(i)
    def stamps(s, far=9, keep=14):
        """Придумать действия самой: что вокруг разных предметов меняется одинаково — то и есть новый штамп."""
        tb = s.tb; D = []; tr = [i for i in range(tb.N) if tb.at[i] < len(s.outs)][:60]
        diff = [[(int(y), int(x), int(b[y, x])) for y, x in np.argwhere(a != b)] for a, b in zip(tb.g, s.outs)]
        for an, pos in (('угла', lambda t: (t.y0, t.x0)), ('середины', lambda t: (t.y0+t.y1, t.x0+t.x1)), ('нижнего угла', lambda t: (t.y1, t.x1))):
            k = 2 if an == 'середины' else 1; E = {}
            for i in tr:
                t = tb.T[i]; py, px = pos(t); E[i] = frozenset((y*k-py, x*k-px, 'свой' if v == t.col else v) for y, x, v in diff[tb.at[i]] if t.y0-far <= y <= t.y1+far and t.x0-far <= x <= t.x1+far)
            box = {}
            for u, i in enumerate(tr):
                for j in tr[u+1:]:
                    z = E[i] & E[j]
                    if z and len(z) <= 60: box[z] = box.get(z, 0) + 1
            for z, c in sorted(box.items(), key=lambda q: -(q[1] ** 0.5) * len(q[0]))[:keep]: D.append((an, k, pos, z))
        for m, (an, k, pos, z) in enumerate(D):
            word = ', '.join(f'({a},{b})→{v}' for a, b, v in sorted(z, key=str)[:4]) + ('…' if len(z) > 4 else ''); n = f'свой штамп от {an} [{word}]'
            if n in s.cost: n += f' №{m}'
            s.cost[n] = 1.5 + 0.25 * min(len(z), 12)
            for i in range(tb.N):
                t = tb.T[i]; py, px = pos(t); g = tb.g[tb.at[i]]; r = dict(s.S[i]['стоять']); ok = True
                for a, b, v in z:
                    y, x = a+py, b+px
                    if y % k or x % k: ok = False; break
                    y //= k; x //= k
                    if 0 <= y < g.shape[0] and 0 <= x < g.shape[1]: r[(y, x)] = t.col if v == 'свой' else v
                if ok: s.S[i][n] = r
    def try_all(s, i):
        tb = s.tb; a, j = tb.loc[i]; g, b = tb.g[a], s.outs[a]; t = tb.T[i]; was = {c: g[c] != b[c] for c in t.cells}; w0 = sum(was.values()); clr = sum(b[c] != 0 for c in t.cells)
        def note(k, r, want=0):
            """Убрать предмет, нарисовать r: (исправлено, испорчено)."""
            fix = bad = 0
            for c in t.cells:
                if c not in r:
                    now = b[c] != 0
                    if was[c] and not now: fix += 1
                    elif now and not was[c]: bad += 1
            for c, v in r.items():
                v = v if want == 0 else want; o = g[c] != b[c]; n = v != b[c]
                if o and not n: fix += 1
                elif n and not o: bad += 1
            q = s.gain.setdefault(k, {}); q[i] = (fix, bad, want)
        for n, r in s.S[i].items():
            if n != 'стоять': note((n, 'сам'), r)
            if r:
                z = [int(b[c]) for c in r if b[c]]
                if z:
                    m = max(set(z), key=z.count); note((n, 'весь'), r, m)
                    nw = {c: v for c, v in r.items() if c not in t.set}
                    if nw and len(nw) < len(r):
                        z = [int(b[c]) for c in nw if b[c]]
                        if z: m = max(set(z), key=z.count); note((n, 'новое'), {**r, **{c: m for c in nw}}); s.gain[(n, 'новое')][i] = s.gain[(n, 'новое')][i][:2] + (m,)
        st = s.S[i]['стоять']
        for pn, cells in tb.sc[a].ex[j].items():
            z = [int(b[c]) for c in cells if b[c]]
            if z: m = max(set(z), key=z.count); note(('стоять', pn), {**st, **{c: m for c in cells}}); s.gain[('стоять', pn)][i] = s.gain[('стоять', pn)][i][:2] + (m,)
    def laws(s, ids, top=5):
        """Лучшие законы этажа: понятие → действие, что исправляет и не портит."""
        obj = np.nonzero(np.isin(s.tb.at, ids))[0]; pos = {int(i): k for k, i in enumerate(obj)}; B = s.B[obj].astype(np.float32); ex = np.stack([s.tb.at[obj] == a for a in ids]).astype(np.float32); R = []
        for (n, part), q in s.gain.items():
            G = np.zeros(len(obj), np.float32); H = np.ones(len(obj), np.float32); W = np.full(len(obj), -1)
            for i, (f, b, w) in q.items():
                if i in pos: k = pos[i]; G[k] = f; H[k] = b; W[k] = w
            if not ((G > 0) & (H == 0)).any(): continue
            for sn, (c, vec) in ([(None, (0, None))] if part == 'сам' else s.src.items()):
                bad = (H > 0) if sn is None else (H > 0) | (vec[obj] != W)
                if not ((G > 0) & ~bad).any(): continue
                ok = (bad.astype(np.float32) @ B) == 0; tot = np.where(bad, 0, G) @ B; cov = ((ex * np.where(bad, 0, G > 0)[None]) @ B > 0).mean(0); cst = s.C + s.cost[n] + c + (0.5 if part not in ('сам', 'весь') else 0); sc = np.where(ok, (tot ** 0.5) * (0.2 + cov) * 3 - cst, -1e9)
                for m in np.argsort(-sc)[:2]:
                    if sc[m] > -3: R.append((float(sc[m]), float(tot[m]), m, (n, part, sn), float(cst[m])))
        R.sort(key=lambda q: -q[0]); out = []; seen = set()
        for sc, tot, m, a, c in R:
            X = s.apply(m, a)
            if X is None: continue
            k = b''.join(X[i].tobytes() for i in ids)
            if k in seen: continue
            seen.add(k); out.append((sc, X, f'{s.W[m]}: {a[0]}' + ('' if a[1] == 'сам' else f', {a[1]} — {a[2]}'), c))
            if len(out) >= top: break
        return out
    def apply(s, m, a):
        out = []
        for k, g in enumerate(s.tb.g):
            r = g.copy(); D = []
            for i in range(s.tb.first[k], s.tb.first[k+1]):
                if s.B[i, m]:
                    d = s.draw(i, a)
                    if d is None:
                        if k < len(s.outs): return None
                        continue
                    D.append((i, d))
            for i, _ in D:
                for c in s.tb.T[i].cells: r[c] = 0
            for _, d in D:
                for c, v in d.items(): r[c] = v
            out.append(r)
        return out

def table(G, how):
    return Pr.Table(G, how) if all(1 <= len(uroki.comps(g, 0, *how)) <= LIM for g in G) else None

def wrong(X, outs): return sum(int((x != b).sum()) for x, b in zip(X, outs))

def climb(pairs, tests, known, sec=9, levels=3, cells=True):
    """Подниматься по этажам. [(вес, ответы, слова, этажей)]"""
    t0 = time.time(); outs = [b for _, b in pairs]; n = len(pairs); ids = list(range(n)); beam = [(0.0, [a for a, _ in pairs] + list(tests), [], 0.0)]; done = []; seen = set()
    for lvl in range(levels):
        nxt = []
        for sc, G, w, c in beam:
            if time.time() - t0 > sec: break
            for hn in (('одного цвета с углами', 'пёстрые с углами') if lvl == 0 else ('одного цвета с углами',)):
                tb = table(G, O.HOWS[hn])
                if tb is None: continue
                S = Step(tb, outs, tb.sets(ids, 2500))
                for q, X, t, cst in S.laws(ids):
                    k = b''.join(x.tobytes() for x in X)
                    if k in seen: continue
                    seen.add(k); nxt.append((sc + q, X, w + [t], c + cst))
                if time.time() - t0 > sec: break
        if not nxt: break
        nxt.sort(key=lambda q: -q[0]); end = [q for q in nxt if wrong(q[1], outs) == 0]; go = [q for q in nxt if wrong(q[1], outs) > 0][:4]
        for q in end: done.append((2.0 ** -q[3], q[1][n:], q[2], len(q[2])))
        for i, (sc, X, w, c) in enumerate(go):                                 # последний этаж
            if time.time() - t0 > sec * 1.5: break
            Q = list(zip(X[:n], outs))
            for hn in ('одного цвета с углами', 'пёстрые с углами'):
                tb = table(X, O.HOWS[hn])
                if tb is None: continue
                for v, r, o in Pr.Plan(tb, outs, tb.sets(ids, 2500)).vote(ids, list(range(n, len(X))), sec=1.5)[:2]: done.append((v * 2.0 ** -c, o, w + [Pr.words(r)], len(w) + 1))
            if cells and i < 2 and sum(b.size for b in outs) < 5000:
                E = Po.concepts(Q, known, 1.2); f = Po.rule(Q, E, leaves=7) if E else None
                if f and all(uroki.eq(uroki.safe(f, a), b) for a, b in Q):
                    o = [uroki.safe(f, x) for x in X[n:]]
                    if all(x is not None for x in o): done.append((2.0 ** -(c + 1.5 * f.leaves + sum(Po.size(e) for e in E)), o, w + [f.words], len(w) + 1))
        if end: break
        beam = go[:3]
    box = {}
    for v, o, w, k in done:
        z = b''.join(x.tobytes() for x in o); q = box.setdefault(z, [0.0, o, w, k]); q[0] += v
    return sorted(box.values(), key=lambda q: -q[0])

def learn(pairs, tests, P=None):
    """Сначала простые действия; свои штампы придумывать, только если простых не хватило."""
    global STAMPS
    STAMPS = False; R = attempt(pairs, tests)
    if any(q[2] > 0 for q in R): return R
    STAMPS = True; old = {repr([uroki.safe(f, t) for t in tests]) for _, f, _ in R}
    try: N = [q for q in attempt(pairs, tests) if repr([uroki.safe(q[1], t) for t in tests]) not in old]
    finally: STAMPS = False
    return sorted(R + N, key=lambda q: -q[2])

def attempt(pairs, tests):
    if not all(a.shape == b.shape for a, b in pairs) or sum(a.size for a, _ in pairs) > 7000: return []
    known = Po.library(); R = []; n = len(pairs); jobs = [('прямо', pairs, tests, lambda x: x)]; s = zrenie.see(pairs, tests); Po.HM.clear()
    if s: jobs.append(('фон = пустота', s[0], s[1], zrenie.back))
    for nm, Q, T, back in jobs:
        def go():
            v = climb(Q, T, known)
            if not v: return []
            fe = 0
            for i in range(n if n > 1 else 0):
                h = climb(Q[:i] + Q[i+1:], [Q[i][0]], known, 5); fe += bool(h) and uroki.eq(h[0][1][0], Q[i][1])
            W = sum(q[0] for q in v); return [(f'этажи предметов [{nm}] (уверенность {fe/n:.2f}, этажей {k}, доля {w_/W:.2f}): {V.txt(" ⇒ ".join(w))}', o, fe / n, w_ / W) for w_, o, w, k in v[:2]]
        try: r = duma.alarm(60, go) or []
        except Exception:
            r = []
            if DEBUG: import traceback; traceback.print_exc()
        for a, o, fe, sh in r:
            look = {t.tobytes() + bytes(t.shape): x for t, x in zip(T, o)}; R.append((a, back(lambda g, look=look: look.get(g.tobytes() + bytes(g.shape))), fe, sh))
        if any(q[2] == 1 for q in R): break
    R.sort(key=lambda q: (-q[2], -q[3])); box = {}
    for a, f, fe, sh in R:
        o = [uroki.safe(f, t) for t in tests]
        if all(x is not None for x in o): box.setdefault(b''.join(x.tobytes() + bytes(x.shape) for x in o), (a, f, fe))
    return list(box.values())

DEBUG = False; STAMPS = False
