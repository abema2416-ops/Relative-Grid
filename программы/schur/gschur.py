# АДА, логическое ядро v2: обобщённые числа Шура S(k; t0,…,t_{k-1}).
# S = наименьшее N, при котором любая k-раскраска 1..N даёт в каком-то цвете i решение
#   x1 + … + x_{t_i − 1} = x_{t_i} (повторы разрешены), все числа цвета i.
# Новое в ядре: «логика сумм» вместо перебора всех решений. Переменная r[j][s] = «s — сумма j чисел цвета i».
#   a_x ⇒ r[1][x];  r[j−1][s−x] ∧ a_x ⇒ r[j][s];  запрет: r[m][z] ∧ a_z.
# Это m·N² коротких правил вместо миллиардов длинных: решатель сам выводит, какие суммы достижимы.
import sys, time, multiprocessing as mp
from pysat.solvers import Cadical153
def build(N, ts):
    k = len(ts); nv = [0]
    def new(): nv[0] += 1; return nv[0]
    a = {(x, c): new() for x in range(1, N + 1) for c in range(k)}
    cl = []
    for x in range(1, N + 1):
        cl.append([a[x, c] for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k): cl.append([-a[x, c], -a[x, d]])
    for c, t in enumerate(ts):
        m = t - 1
        r = {(1, s): a[s, c] for s in range(1, N + 1)}
        for j in range(2, m + 1):
            for s in range(j, N + 1):
                v = new(); r[j, s] = v
                for x in range(1, s - (j - 1) + 1):
                    cl.append([-r[j - 1, s - x], -a[x, c], v])
        for z in range(m, N + 1): cl.append([-r[m, z], -a[z, c]])
    return a, cl
def colorable(N, ts):
    a, cl = build(N, ts); s = Cadical153(bootstrap_with=cl); ok = s.solve()
    col = None
    if ok:
        mod = set(l for l in s.get_model() if l > 0)
        col = [next(c for c in range(len(ts)) if a[x, c] in mod) for x in range(1, N + 1)]
    s.delete(); return ok, col, len(cl)
def check(col, ts):   # независимая проверка раскраски через прямой подсчёт сумм
    N = len(col)
    for c, t in enumerate(ts):
        A = [x for x in range(1, N + 1) if col[x - 1] == c]; reach = set(A)
        for _ in range(t - 2): reach = {s + x for s in reach for x in A if s + x <= N}
        if any(z in reach for z in A): return False
    return True
def job(N, ts, q): q.put(colorable(N, ts))
def timed(N, ts, lim):
    q = mp.Queue(); p = mp.Process(target=job, args=(N, ts, q)); t = time.time(); p.start(); p.join(lim)
    if p.is_alive(): p.terminate(); p.join(); return None, None, None, time.time() - t
    ok, col, ncl = q.get(); return ok, col, ncl, time.time() - t
def value(ts, guess, lim):
    """Проверяет S = guess: раскраска 1..guess−1 есть (сертификат), а 1..guess нет."""
    ok1, col, n1, t1 = timed(guess - 1, ts, lim)
    ok2, _, n2, t2 = timed(guess, ts, lim) if ok1 else (None, None, None, 0)
    cert = check(col, ts) if col else False
    return ok1, cert, ok2, t1, t2, n1
if __name__ == '__main__':
    lim = float(sys.argv[1]); cases = [tuple(map(int, c.split(','))) for c in sys.argv[2:]]
    for ts in cases:
        s, t, u = ts; g = s*t*u - t*u - u - 1 if s >= 4 else None
        ok1, cert, ok2, t1, t2, n1 = value(ts, g, lim)
        verdict = ('ПОДТВЕРЖДЕНО' if ok1 and cert and ok2 is False else 'ОПРОВЕРЖЕНИЕ? проверить' if ok1 and ok2 else
                   'нижняя граница ложна?!' if ok1 is False else 'не успел')
        print(f'S(3;{s},{t},{u}) =? {g}: 1..{g-1} раскрашивается: {ok1} (проверка {cert}, {t1:.0f} с); 1..{g}: {"нельзя" if ok2 is False else ok2} ({t2:.0f} с); правил {n1} → {verdict}', flush=True)
