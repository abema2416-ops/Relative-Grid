# Единая система: цепочка из N идей подряд, связанная одной мерой — «насколько ближе к ответу».
# Лучевой поиск: на каждом шаге каждая цепочка пробует все идеи и примитивы, и остаются только K цепочек,
# которые ближе всего подвели ВСЕ учебные пары к ответу. Каждый шаг использует результат прошлого.
# Принимается только цепочка, совпавшая со всеми учебными парами точно.
import time
import numpy as np
from arc import P as GP, safe, learn_colormap, apply_map
import poligon as PG

def dist(outs, pairs):
    s = 0.0
    for o, (_, b) in zip(outs, pairs):
        if o is None: return 9.0
        if o.shape != b.shape:
            s += 1.0 + (abs(o.shape[0]-b.shape[0]) + abs(o.shape[1]-b.shape[1])) / (b.shape[0]+b.shape[1])
        else:
            s += float((o != b).mean())
    return s / len(pairs)

def ops_for(pairs_now, pairs):
    """Набор шагов: примитивы сетки + идеи помощника, подобранные к текущему состоянию."""
    ops = [(n, GP[n]) for n in GP if n != 'id']
    O = PG.observe([(a, b) for a, (_, b) in zip(pairs_now, pairs)]) if all(a is not None for a in pairs_now) else {'same_shape': False}
    P2 = [(a, b) for a, (_, b) in zip(pairs_now, pairs)]
    for idea in PG.IDEAS:
        if idea in PG.SAME and not O['same_shape']: continue
        try: ops += idea(P2)
        except Exception: pass
    return ops

def sistema(pairs, tests, N=4, K=6, budget=6.0):
    t0 = time.time()
    beam = [([], [a for a, _ in pairs], dist([a for a, _ in pairs], pairs))]
    seen = set(); found = []
    for depth in range(N):
        nxt = []
        for prog, cur, d0 in beam:
            for name, f in ops_for(cur, pairs):
                if time.time()-t0 > budget: break
                outs = [safe(f, a) if a is not None else None for a in cur]
                if any(o is None for o in outs): continue
                key = tuple(o.tobytes() + bytes(o.shape) for o in outs)
                if key in seen: continue
                seen.add(key)
                d = dist(outs, pairs)
                newp = prog + [(name, f)]
                if d == 0: found.append(newp); continue
                # шаг + карта цветов как завершение
                if all(o.shape == b.shape for o, (_, b) in zip(outs, pairs)):
                    M = learn_colormap([(o, b) for o, (_, b) in zip(outs, pairs)])
                    if M and any(k != v for k, v in M.items()):
                        found.append(newp + [('карта цветов', (lambda M: lambda g: apply_map(g, M))(M))]); continue
                if d < d0 + 1e-9 or depth == 0: nxt.append((newp, outs, d))
            if len(found) >= 2 or time.time()-t0 > budget: break
        if found or not nxt or time.time()-t0 > budget: break
        nxt.sort(key=lambda x: (x[2], len(x[0])))
        beam = nxt[:K]
    res = []
    for prog in found:
        def run(g, prog=prog):
            for _, f in prog:
                g = safe(f, g)
                if g is None: return None
            return g
        if all(run(t) is not None for t in tests):
            res.append((' → '.join(n for n, _ in prog) + f' (единая система, {len(prog)} шаг.)', run))
        if len(res) == 2: break
    return res
