# Метод «да и да»: утверждение принимается, только если ДВА независимых пути оба говорят «да».
#   путь 1: ядро v2 (логика сумм) + CaDiCaL;  путь 2: другая кодировка (все решения уравнений перечислены явно,
#   где это по силам) + другой решатель (Glucose 4). Если путь 2 не по силам — помечаем «да (один путь)».
import sys, itertools
exec(open('gschur.py').read().split("if __name__")[0])
from pysat.solvers import Cadical153, Glucose4
def naive(N, ts, cap=4_000_000):
    k = len(ts); a = lambda x, c: (x - 1) * k + c + 1; cl = []
    for x in range(1, N + 1):
        cl.append([a(x, c) for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k): cl.append([-a(x, c), -a(x, d)])
    for c, t in enumerate(ts):
        m = t - 1
        def rec(start, acc):
            if len(cl) > cap: raise OverflowError
            if len(acc) == m:
                z = sum(acc)
                if z <= N: cl.append(sorted({-a(v, c) for v in acc + [z]}))
                return
            for v in range(start, N + 1):
                if sum(acc) + v * (m - len(acc)) > N: break
                rec(v, acc + [v])
        rec(1, [])
    return a, cl
def lemma_unsat(N, ts, x, col):
    """«В любой раскраске 1..N число x цвета col» ⇔ формула ∧ (x не цвета col) невыполнима."""
    a1, c1 = build(N, ts); s1 = Cadical153(bootstrap_with=c1); r1 = not s1.solve(assumptions=[-a1[x, col]])
    try:
        a2, c2 = naive(N, ts); s2 = Glucose4(bootstrap_with=c2); r2 = not s2.solve(assumptions=[-a2(x, col)])
    except OverflowError:   # явная кодировка не по силам → хотя бы другой решатель на кодировке сумм
        s2 = Glucose4(bootstrap_with=c1); r2 = ('glucose', not s2.solve(assumptions=[-a1[x, col]]))
    return r1, r2
if __name__ == '__main__':
    LIM = int(sys.argv[1]); tot = both = one = bad = 0
    for s in range(4, 12):
        for t in range(s + 1, 20):
            for u in range(t + 1, 40):
                N = s*t*u - t*u - u - 1
                if N > LIM: continue
                p = (s - 1) * (t - 1)
                for x in list(range(1, s - 1)) + list(range(p, p + s - 2)):   # Леммы 1 и 3: цвет A (индекс 0)
                    r1, r2 = lemma_unsat(N - 1, (s, t, u), x, 0); tot += 1
                    if r1 and r2 is True: both += 1
                    elif r1 and isinstance(r2, tuple) and r2[1]: one += 1
                    else: bad += 1; print('НЕСОГЛАСИЕ', (s, t, u), x, r1, r2)
                print(f'({s},{t},{u}) проверено', flush=True)
    print(f'\nутверждений {tot}: «да и да» {both}, «да и да» через другой решатель (та же кодировка) {one}, расхождений {bad}')
