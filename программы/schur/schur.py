# АДА-Шур: раскраска 1..N в k цветов без a+b=c в одном цвете (a=b разрешено, как в S(k)).
# «Логика» = SAT: каждое условие — логическое правило, решатель сам выводит следствия.
# Подсказки-структуры (то, что АДА узнаёт по прошлым рекордам):
#   sym  — симметрия x и N+1−x одного цвета (рекорды Фредриксена–Свита симметричны)
#   order — порядок цветов: число 1 цвета 0, первое число нового цвета идёт по порядку (убирает перестановки цветов)
import sys, time
from pysat.solvers import Cadical153
def solve(N, k, sym=False, limit=60, extra=None):
    v = lambda x, c: (x - 1) * k + c + 1
    s = Cadical153()
    for x in range(1, N + 1):
        s.add_clause([v(x, c) for c in range(k)])
    for c in range(k):
        for a in range(1, N + 1):
            for b in range(a, N + 1 - a):
                s.add_clause([-v(a, c), -v(b, c), -v(a + b, c)])
    s.add_clause([v(1, 0)])
    if sym:
        for x in range(1, N // 2 + 1):
            for c in range(k):
                s.add_clause([-v(x, c), v(N + 1 - x, c)]); s.add_clause([v(x, c), -v(N + 1 - x, c)])
    if extra: [s.add_clause(cl) for cl in extra(v)]
    t = time.time(); import threading
    timer = threading.Timer(limit, s.interrupt); timer.start()
    r = s.solve_limited(expect_interrupt=True); timer.cancel()
    col = None
    if r:
        m = set(l for l in s.get_model() if l > 0)
        col = [next(c for c in range(k) if v(x, c) in m) for x in range(1, N + 1)]
    s.delete(); return r, col, time.time() - t
def check(col, k):
    N = len(col)
    for a in range(1, N + 1):
        for b in range(a, N + 1 - a):
            if col[a-1] == col[b-1] == col[a+b-1]: return False
    return True
if __name__ == '__main__':
    k, N, sym, lim = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] == 'sym', float(sys.argv[4])
    r, col, t = solve(N, k, sym, lim)
    print(f'k={k} N={N} {"сим" if sym else "без сим"}: {"НАЙДЕНО" if r else "нет" if r is False else "не успел"} за {t:.1f} с', 'проверка:' , check(col, k) if col else '-')
    if col: open(f'col_k{k}_N{N}.txt', 'w').write(' '.join(map(str, col)))
