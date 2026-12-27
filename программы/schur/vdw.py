# Калибровка АДА на ван дер Вардене: w(2;3,t) = наименьшее n, при котором любая 2-раскраска 1..n
# даёт 3-прогрессию цвета 0 или t-прогрессию цвета 1.  SAT: раскраска 1..n существует ⇔ n < w.
import sys, time
from pysat.solvers import Cadical153
def sat(n, t):
    s = Cadical153()
    for a in range(1, n + 1):
        for d in range(1, (n - a) // 2 + 1): s.add_clause([a, a + d, a + 2 * d])        # не все три в цвете 0 (x=ложь)
        for d in range(1, (n - a) // (t - 1) + 1 if t > 1 else 1): s.add_clause([-(a + i * d) for i in range(t)])
    r = s.solve(); s.delete(); return r
known = {3: 9, 4: 18, 5: 22, 6: 32, 7: 46, 8: 58, 9: 77, 10: 97, 11: 114, 12: 135}
for t in range(3, int(sys.argv[1]) + 1):
    t0 = time.time(); n = known.get(t - 1, 2 * t)
    while sat(n, t): n += 1
    print(f't={t}: w = {n}  (известно {known.get(t, "?")}) {"✓" if known.get(t) == n else ""}  {time.time()-t0:.1f} с', flush=True)
