import sys, time, threading
from pysat.solvers import Cadical153
def run(n, N, K=6, six160=True, lim=60):
    f = lambda x: min(x, N - x) if x < N else x
    v = lambda x, c: (f(x) - 1) * K + c + 1
    s = Cadical153(); top = max(f(x) for x in range(1, n + 1))
    for p in range(1, top + 1):
        s.add_clause([(p - 1) * K + c + 1 for c in range(K)])
        for a in range(K):
            for b in range(a + 1, K): s.add_clause([-((p-1)*K+a+1), -((p-1)*K+b+1)])
    for x in range(1, n + 1):
        for y in range(x, n + 1 - x):
            for c in range(K): s.add_clause([-v(x, c), -v(y, c), -v(x + y, c)])
    s.add_clause([v(1, 0)])
    if six160:
        for c in range(K): s.add_clause([v(x, c) for x in range(1, 161)])
    t = time.time(); tm = threading.Timer(lim, s.interrupt); tm.start(); r = s.solve_limited(expect_interrupt=True); tm.cancel()
    return {True: 'есть', False: 'НЕТ (доказано)', None: 'не успел'}[r], round(time.time() - t, 1)
for n, N, s6 in [(538, 539, True), (539, 540, False), (539, 541, True), (539, 542, True), (539, 543, True)]:
    print(f'n={n}, зеркало c(x)=c({N}−x), все цвета в 1..160={s6}:', *run(n, N, six160=s6, lim=float(sys.argv[1])), flush=True)
