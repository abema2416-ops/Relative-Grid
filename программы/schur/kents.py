# АДА учится находить кентов-срезок. Учёба: раскраски Шура для 3 и 4 цветов (все/многие решения).
# Кандидаты: (a) зеркало c(x)=c(M−x); (b) «новый цвет впервые появляется в точке p» (порядок первых появлений).
# Кент годный, если с ним решение ещё находится. Перенос: 5 цветов, N=159/160 — со срезками и без.
import sys, time, multiprocessing as mp
from collections import Counter
from pysat.solvers import Cadical153
def base(N, k):
    v = lambda x, c: (x - 1) * k + c + 1; cl = []
    for x in range(1, N + 1):
        cl.append([v(x, c) for c in range(k)])
        for a in range(k):
            for b in range(a + 1, k): cl.append([-v(x, a), -v(x, b)])
    for a in range(1, N + 1):
        for b in range(a, N + 1 - a):
            for c in range(k): cl.append([-v(a, c), -v(b, c), -v(a + b, c)])
    # порядок цветов: цвет c может появиться только после цвета c−1 (убирает перестановки)
    for x in range(1, N + 1):
        for c in range(1, k): cl.append([-v(x, c)] + [v(y, c - 1) for y in range(1, x)])
    return v, cl
def mirror(v, N, k, M): return [[-v(x, c), v(M - x, c)] for x in range(1, N + 1) if 1 <= M - x <= N for c in range(k)]
def firsts(v, N, k, P): return [[v(p, c)] for c, p in enumerate(P)] + [[-v(x, c)] for c, p in enumerate(P) for x in range(1, p)]
def enum(N, k, limit):
    v, cl = base(N, k); s = Cadical153(bootstrap_with=cl); out = []
    while len(out) < limit and s.solve():
        m = set(l for l in s.get_model() if l > 0)
        col = tuple(next(c for c in range(k) if v(x, c) in m) for x in range(1, N + 1)); out.append(col)
        s.add_clause([-v(x, col[x - 1]) for x in range(1, N + 1)])
    return out
def learn(sols, N, k):
    mir = Counter(); fa = Counter()
    for col in sols:
        for M in range(N - 2, N + 4):
            if all(col[x - 1] == col[M - x - 1] for x in range(1, N + 1) if 1 <= M - x <= N): mir[M - N] += 1
        fa[tuple(col.index(c) + 1 for c in range(k))] += 1
    return mir, fa
def try_solve(N, k, extra, q):
    v, cl = base(N, k); cl += extra(v); s = Cadical153(bootstrap_with=cl); q.put(s.solve())
def timed(N, k, extra, lim):
    q = mp.Queue(); p = mp.Process(target=try_solve, args=(N, k, extra, q)); t = time.time(); p.start(); p.join(lim)
    if p.is_alive(): p.terminate(); p.join(); return 'не успел', time.time() - t
    return ('найдено' if q.get() else 'нет'), time.time() - t
if __name__ == '__main__':
    lim = float(sys.argv[1])
    print('== УЧЁБА: АДА смотрит на решения малых случаев')
    learned = {}
    for k, N in ((3, 13), (4, 43), (4, 44)):
        sols = enum(N, k, 3000); mir, fa = learn(sols, N, k)
        print(f'k={k} N={N}: решений {len(sols)}{"+" if len(sols)==3000 else " (все)"}; зеркало c(x)=c(N+d−x): ' +
              ', '.join(f'd={d}: {n}' for d, n in sorted(mir.items())) + f'; первые появления: {fa.most_common(3)}')
        learned[(k, N)] = (mir, fa)
    # закономерность первых появлений: p_c = S(c−1)+1 при максимальном N → проверяем
    print('\nгипотеза-кент: новый цвет c впервые появляется в S(c−1)+1, т.е. 1, 2, 5, 14, 45 (S(1..4)=1,4,13,44)')
    print('гипотеза-кент: зеркало с d=1 (c(x)=c(N+1−x)) бывает, но не на максимальном N (у 4 цветов: 43 — да, 44 — нет)')
    print('\n== ПЕРЕНОС на 5 цветов (S(5)=160, раскраска 1..160 существует)')
    F5 = [1, 2, 5, 14, 45]
    for N in (159, 160):
        for name, ex in (('без кентов', lambda v: []),
                         ('кент «первые появления»', lambda v, N=N: firsts(v, N, 5, F5)),
                         ('кент «зеркало d=1»', lambda v, N=N: mirror(v, N, 5, N + 1)),
                         ('оба кента', lambda v, N=N: firsts(v, N, 5, F5) + mirror(v, N, 5, N + 1))):
            r, t = timed(N, 5, ex, lim); print(f'  N={N}, {name:24s}: {r:9s} {t:6.1f} с', flush=True)
