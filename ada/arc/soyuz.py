# Союз умений: на каждом этаже можно выбрать любой ход — закон про предметы, ходока или свиток.
# Ход обязан что-то исправить и ничего не испортить. После него картина новая, и на ней ищется следующий ход.
# Последний этаж достраивает свиток, бригада ходоков, предметы или понятия.
import time
import numpy as np
import uroki, zrenie, vzglyad as V, osyazanie as O, duma, predmety as Pr, ponyatiya as Po, etazhi as E, programma as P

def objects(X, outs, ids, top=3):
    """Ходы «понятие о предмете → действие»."""
    tb = E.table(X, O.HOWS['одного цвета с углами'])
    if tb is None: return []
    return [(q, Y, 'предметы: ' + t, c) for q, Y, t, c in E.Step(tb, outs, tb.sets(ids, 2000)).laws(ids, top)]

def walkers(X, outs, ids, sec, top=3):
    """Ходы «один ходок прошёл свою часть»."""
    n = len(outs); WS = [P.World(a, b) for a, b in zip(X, outs)]; parts = P.pieces(WS, sec, 60); R = []; seen = set()
    for p, z in parts:
        k = z.tobytes()
        if k in seen: continue
        seen.add(k); R.append((3 * float(z.sum()) ** 0.5 * 1.2 - P.cost(p), p))
    R.sort(key=lambda q: -q[0]); out = []
    for q, p in R[:top]:
        try: Y = [P.together(w, [p]) for w in WS] + [P.together(P.World(x), [p]) for x in X[n:]]
        except P.Need: continue
        if all(y is not None for y in Y): out.append((q, Y, 'ходок: ' + P.say(p), P.cost(p)))
    return out

def masks(g):
    """Где красить: понятия Ады о клетках и их соседи."""
    m = dict(Po.base(g)); r = {k: v for k, v in m.items()}
    for k in list(m):
        if k[0] in ('пусто', 'предметы', 'цвет', 'самый частый цвет', 'самый редкий цвет'):
            for u in ('соседи по стороне', 'соседи вокруг', 'внутренность', 'внутренность (и углы)', 'рамка куска', 'самый большой кусок', 'самый маленький кусок', 'край', 'сердцевина', 'одинокие клетки', 'между по горизонтали', 'между по вертикали'):
                z = Po.UN[u](m[k], g)
                if z is not None: r[(u, k)] = z
    return r

def paints(X, outs, ids, top=3):
    """Ходы «эти клетки раскрась по свитку (или возьми цвет, который клетка видит)»."""
    n = len(outs); M = [masks(g) for g in X]; L = [P.scroll_layers(g, g.shape) for g in X]; w = duma.world_lens(duma.common(X)); W = [w(g) for g in X]
    if all(v is not None for v in W):
        for l, v in zip(L, W): l.update({k: q for k, q in v[1].items() if not k.startswith('#') and q.shape == v[0].shape})
    mk = sorted(set.intersection(*[set(m) for m in M]), key=str); lk = sorted(set.intersection(*[set(l) for l in L]))
    if not mk or not lk: return []
    cat = lambda D, k: np.concatenate([D[i][k].ravel() for i in range(n)]); g = np.concatenate([a.ravel() for a in X[:n]]); b = np.concatenate([a.ravel() for a in outs]); ex = np.concatenate([np.full(a.size, i) for i, a in enumerate(outs)])
    A = np.stack([cat(M, k) for k in mk]).astype(np.float32); C = np.stack([cat(L, k) for k in lk]); bad = ((C != b) & (C != g)).astype(np.float32); hurt = ((C != b) & (g == b)).astype(np.float32); fix = ((C == b) & (g != b)).astype(np.float32)
    H = A @ np.maximum(bad, hurt).T; F = A @ fix.T; cov = sum(((A * (ex == i)) @ fix.T > 0).astype(np.float32) for i in range(n)) / n
    cst = np.array([[0.8 + 1.2 * Po.size(k)] for k in mk]) + np.array([1.0 if l.startswith('свиток') else 1.5 for l in lk])[None]; S = np.where((H == 0) & (F > 0) & (cov >= min(1, 2 / n) - 1e-6), 3 * F ** 0.5 * (0.2 + cov) - cst, -1e9); out = []; seen = set()
    for q in np.argsort(-S, axis=None)[:60]:
        i, j = divmod(int(q), len(lk))
        if S[i, j] < -3: break
        Y = [np.where(M[t][mk[i]], L[t][lk[j]], X[t]).astype(np.int16) for t in range(len(X))]; k = b''.join(y.tobytes() for y in Y[:n])
        if k in seen: continue
        seen.add(k); out.append((float(S[i, j]), Y, f'краска: где «{Po.say(mk[i])}», возьми «{lk[j]}»', float(cst[i, j])))
        if len(out) >= top: break
    return out

def finish(X, outs, ids, known, cheap=False):
    """Последний этаж: [(вес, ответы, слова)]"""
    n = len(outs); Q = list(zip(X[:n], outs)); T = X[n:]; R = []
    def add(f):
        try: R.extend(f() or [])
        except duma.Enough: raise
        except Exception:
            if DEBUG: import traceback; traceback.print_exc()
    def crew(): 
        WS = [P.World(a, b) for a, b in Q]; r = []
        for t in P.search(WS, 1.2, 6)[:3]:
            try: o = [P.together(P.World(x), t) for x in T]
            except P.Need: continue
            if all(x is not None for x in o): r.append((2.0 ** -sum(P.cost(z) for z in t), o, 'ходок: ' + ' + '.join(map(P.say, t))))
        return r
    def things():
        tb = E.table(X, O.HOWS['одного цвета с углами']); return [] if tb is None else [(v, o, Pr.words(r)) for v, r, o in Pr.Plan(tb, outs, tb.sets(ids, 2000)).vote(ids, list(range(n, len(X))), sec=1)[:2]]
    def scroll():
        r = []
        for a, o, fe in P.scroll(Q, T)[:2]: r.append((2.0 ** -(4 - 2 * fe), o, a))
        return r
    def ideas():
        e = Po.concepts(Q, known, 0.8); f = Po.rule(Q, e, leaves=6) if e else None
        if not f or not all(uroki.eq(uroki.safe(f, a), b) for a, b in Q): return []
        o = [uroki.safe(f, x) for x in T]; return [] if any(x is None for x in o) else [(2.0 ** -(1.5 * f.leaves + sum(Po.size(z) for z in e)), o, f.words)]
    add(things); add(crew)
    if not cheap: add(ideas); add(scroll)
    return R

def climb(pairs, tests, known, sec=10, levels=3):
    t0 = time.time(); outs = [b for _, b in pairs]; n = len(pairs); ids = list(range(n)); beam = [(0.0, [a for a, _ in pairs] + list(tests), [], 0.0, '')]; done = []; seen = set()
    for lvl in range(levels):
        nxt = []
        for sc, X, w, c, kinds in beam:
            if time.time() - t0 > sec: break
            for kind, f in (('п', objects), ('х', lambda X, o, i: walkers(X, o, i, 1.2)), ('к', paints)):
                try: M = f(X, outs, ids)
                except duma.Enough: raise
                except Exception:
                    M = []
                    if DEBUG: import traceback; traceback.print_exc()
                for q, Y, t, cst in M:
                    k = b''.join(y.tobytes() for y in Y)
                    if k not in seen: seen.add(k); nxt.append((sc + q, Y, w + [t], c + cst, kinds + kind))
                if time.time() - t0 > sec: break
        if not nxt: break
        nxt.sort(key=lambda q: -q[0]); end = [q for q in nxt if E.wrong(q[1], outs) == 0]; go = []
        for q in nxt:                                                          # держать в уме разные роды ходов, а не один
            if E.wrong(q[1], outs) and sum(z[4] == q[4] for z in go) < 2: go.append(q)
        go = go[:5]
        for q in end: done.append((2.0 ** -q[3], q[1][n:], q[2]))
        for i, (sc, X, w, c, kinds) in enumerate(go):
            if time.time() - t0 > sec * 1.3: break
            for v, o, t in finish(X, outs, ids, known, cheap=i >= 2): done.append((v * 2.0 ** -c, o, w + [t]))
        if end: break
        beam = go[:3]
    box = {}
    for v, o, w in done: q = box.setdefault(b''.join(x.tobytes() for x in o), [0.0, o, w]); q[0] += v
    return sorted(box.values(), key=lambda q: -q[0])

def learn(pairs, tests, P_=None, P=None):
    if not all(a.shape == b.shape for a, b in pairs) or sum(a.size for a, _ in pairs) > 5000: return []
    known = Po.library(); R = []; n = len(pairs); s = zrenie.see(pairs, tests); Po.HM.clear()
    for nm, Q, T, back in ([('фон = пустота, ', s[0], s[1], zrenie.back)] if s else []) + [('', pairs, tests, lambda f: f)]:
        def go():
            v = climb(Q, T, known)
            if not v: return []
            fe = 0
            for i in range(n if n > 1 else 0): h = climb(Q[:i] + Q[i+1:], [Q[i][0]], known, 5); fe += bool(h) and uroki.eq(h[0][1][0], Q[i][1])
            return [(f'союз [{nm}этажей {len(w)}] (уверенность {fe/n:.2f}): {V.txt(" ⇒ ".join(w))}', o, fe / n) for v_, o, w in v[:2]]
        try: r = duma.alarm(60, go) or []
        except Exception:
            r = []
            if DEBUG: import traceback; traceback.print_exc()
        for a, o, fe in r:
            m = {t.tobytes() + bytes(t.shape): x for t, x in zip(T, o)}; R.append((a, back(lambda g, m=m: m.get(g.tobytes() + bytes(g.shape))), fe))
        if R: break
    return sorted(R, key=lambda q: -q[2])

DEBUG = False
