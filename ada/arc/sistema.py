# Единая система: цепочка из N идей подряд, связанная одной мерой — «насколько ближе к ответу».
# Лучевой поиск: на каждом шаге каждая цепочка пробует все идеи и примитивы, и остаются только K цепочек,
# которые ближе всего подвели ВСЕ учебные пары к ответу. Каждый шаг использует результат прошлого.
# Принимается только цепочка, совпавшая со всеми учебными парами точно.
import time
import numpy as np
from arc import P as GP, safe, learn_colormap, apply_map
import poligon as PG

def nobj(g):
    try:
        from arc import objects, bg_color
        return len(objects(g, bg_color(g), True))
    except Exception: return 0

def dist(outs, pairs):
    """Мера «ближе к ответу» из нескольких признаков: форма, набор цветов, число объектов, клетки.
    Шаг ценен, даже если клетки ещё не совпали, но он угадал размер, палитру или число объектов —
    это «узнала что-то полезное»."""
    s = 0.0
    for o, (_, b) in zip(outs, pairs):
        if o is None: return 9.0
        shape_miss = 0.0 if o.shape == b.shape else 1.0 + (abs(o.shape[0]-b.shape[0]) + abs(o.shape[1]-b.shape[1])) / (b.shape[0]+b.shape[1])
        A_, B_ = set(np.unique(o).tolist()), set(np.unique(b).tolist())
        col = 1 - len(A_ & B_) / len(A_ | B_)
        no, nb = nobj(o), nobj(b)
        obj = abs(no - nb) / max(1, nb, no)
        cell = float((o != b).mean()) if o.shape == b.shape else 1.0
        s += 0.4*shape_miss + 0.2*col + 0.1*obj + 0.3*cell
    return s / len(pairs)

_LAWS = {}
def ops_for(pairs_now, pairs):
    """Набор шагов: примитивы сетки + идеи помощника, подобранные к текущему состоянию."""
    import biblioteka as BL
    ops = BL.macro_ops(BL.LIB) + [(n, f) for n, f in BL.BRICKS.items() if n != 'id']
    O = PG.observe([(a, b) for a, (_, b) in zip(pairs_now, pairs)]) if all(a is not None for a in pairs_now) else {'same_shape': False}
    P2 = [(a, b) for a, (_, b) in zip(pairs_now, pairs)]
    for idea in PG.IDEAS:
        if idea in PG.SAME and not O['same_shape']: continue
        try: ops += idea(P2)
        except Exception: pass
    import detektor_arc as DA
    key = id(pairs)
    if _LAWS.get('k') != key: _LAWS['k'] = key; _LAWS['L'] = DA.detect(pairs)
    return DA.order_by_laws(_LAWS['L'], BL.ordered(BL.LIB, ops))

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
                nxt.append((newp, outs, d))
            if len(found) >= 2 or time.time()-t0 > budget: break
        if found or not nxt or time.time()-t0 > budget: break
        nxt.sort(key=lambda x: (x[2], len(x[0])))
        # лучшие K по мере + разведка: по одной лучшей цепочке на каждый ещё не взятый первый шаг
        beam = nxt[:K]; firsts = {b[0][-1][0] for b in beam}
        for c in nxt[K:]:
            if len(beam) >= K + 4: break
            if c[0][-1][0] not in firsts: beam.append(c); firsts.add(c[0][-1][0])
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
