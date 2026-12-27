# Попытка S(6) ≥ 539: палиндром c(x) = c(540−x) (как у рекордов 537 и 538), 6 цветов, сумма-свобода на 1..539.
# Своё отличие: порядок цветов + требование, чтобы 1..160 использовали все 6 цветов (по данным авторов,
# 5 цветов на 1..160 дают максимум 535–536).
import sys, time, threading
from pysat.solvers import Cadical153
n, N, K = 539, 540, 6
f = lambda x: min(x, N - x)
v = lambda x, c: (f(x) - 1) * K + c + 1
s = Cadical153()
for x in range(1, N // 2 + 1):
    s.add_clause([v(x, c) for c in range(K)])
    for a in range(K):
        for b in range(a + 1, K): s.add_clause([-v(x, a), -v(x, b)])
for x in range(1, n + 1):
    for y in range(x, n + 1 - x):
        for c in range(K): s.add_clause([-v(x, c), -v(y, c), -v(x + y, c)])
s.add_clause([v(1, 0)])
for c in range(K): s.add_clause([v(x, c) for x in range(1, 161)])   # все 6 цветов уже в 1..160
lim = float(sys.argv[1]); t = time.time()
tm = threading.Timer(lim, s.interrupt); tm.start(); r = s.solve_limited(expect_interrupt=True); tm.cancel()
print('S(6)≥539 палиндром:', {True: 'НАЙДЕНО!!!', False: 'нет такого палиндрома (доказано)', None: 'не успел'}[r], f'{time.time()-t:.0f} с', flush=True)
if r:
    m = set(l for l in s.get_model() if l > 0)
    col = [next(c for c in range(K) if v(x, c) in m) for x in range(1, n + 1)]
    ok = all(not (col[a-1] == col[b-1] == col[a+b-1]) for a in range(1, n+1) for b in range(a, n+1-a))
    print('проверка:', ok); open('S6_539.txt', 'w').write(''.join(str(c + 1) for c in col))
