# Вторая попытка по опыту: первая — как раньше (vybor2), вторая — та догадка, чей источник на учебных задачах чаще оказывался прав, когда первая ошибалась.
# Опыт берётся только из УЧЕБНЫХ задач; при счёте на самих учебных задача из своего опыта исключается.
# python3 vybor3.py training|evaluation
import json, os, sys
import vybor2 as v
HERE = os.path.dirname(os.path.abspath(__file__)); MODS = ['osA', 'ruA', 'duA', 'svA', 'soA', 'miA', 'poA', 'prA', 'pnA', 'etM']
def bins(f): return '1' if f == 1 else '≥0.6' if f >= 0.6 else '>0' if f > 0 else '0'

def table(D):
    s = 'tr' if D == 'training' else 'ev'; B = v.base(D); L = {m: v.load(f'{m}_{s}.*') for m in MODS}; out = {}
    for f, r in sorted(B.items()):
        S = [q['output'] for q in json.load(open(f'/home/claude/arcdata/arc1/data/{D}/' + f))['test']]; q = {m: L[m].get(f, {}).get('осязание', []) for m in MODS}
        a = v.order(r, q['osA'], q['ruA'], sum((q[m] for m in MODS[2:]), []), 'голоса уверенных'); C = []
        for m in MODS:
            for i, x in enumerate(q[m][:2]): C.append(((m, i, bins(x[2])), x[1]))
        for i, x in enumerate(r['взгляд'][:2]): C.append((('взгляд', i, bins(x[2])), x[1]))
        for n in ('методы', 'куски'):
            for i, x in enumerate(r[n][:3]): C.append(((n, i, ''), x[1]))
        out[f] = (a, C, S)
    return out

def learn(T, skip=None):
    """Как часто источник прав, когда первая попытка неверна."""
    n = {}; 
    for f, (a, C, S) in T.items():
        if f == skip or a[:1] == [S]: continue
        for k, x in C:
            if a and x == a[0]: continue
            q = n.setdefault(k, [0, 0]); q[0] += 1; q[1] += x == S
    return n

def second(a, C, n):
    w = []
    for k, x in C:
        if a and x == a[0]: continue
        t, g = n.get(k, (0, 0)); p = (g + 0.3) / (t + 6.0)
        e = next((q for q in w if q[1] == x), None)
        if e: e[0] = 1 - (1 - e[0]) * (1 - p)                                  # несколько источников за одно — крепче
        else: w.append([p, x])
    return max(w, key=lambda q: q[0])[1] if w else None

if __name__ == '__main__':
    D = sys.argv[1]; TR = table('training'); T = TR if D == 'training' else table(D); n0 = learn(TR); res = []; old = set()
    for f, (a, C, S) in T.items():
        x = second(a, C, learn(TR, f) if D == 'training' else n0); b = a[:1] + ([x] if x is not None else []); res.append({'task': f, 'решено_с_1': b[:1] == [S], 'решено_с_2': S in b}); old |= {f} if S in a else set()
    N = {r['task'] for r in res if r['решено_с_2']}; print(D, 'с 1-й', sum(r['решено_с_1'] for r in res), 'с 2', len(N), 'раньше', len(old), 'новые', sorted(N - old), 'ушли', sorted(old - N))
    json.dump(res, open(v.R + f'{D}_result3.json', 'w'), ensure_ascii=False, indent=1)
