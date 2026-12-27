# АДА-проверяльщик: ТОЧНЫЙ «скелет» (что одинаково во ВСЕХ раскрасках 1..N−1), без выборки: 3·N запросов к ядру.
import sys
exec(open('gschur.py').read().split("if __name__")[0])
from pysat.solvers import Cadical153
def backbone(n, ts):
    a, cl = build(n, ts); s = Cadical153(bootstrap_with=cl); assert s.solve()
    forced = {}
    for x in range(1, n + 1):
        can = [c for c in range(3) if s.solve(assumptions=[a[x, c]])]
        if len(can) == 1: forced[x] = 'ABC'[can[0]]
    return forced
def show(forced, n):
    return ''.join(forced.get(x, '·') for x in range(1, n + 1))
for ts in [tuple(map(int, x.split(','))) for x in sys.argv[1:]]:
    s, t, u = ts; N = s*t*u - t*u - u - 1; f = backbone(N - 1, ts)
    print(f'{ts} N−1={N-1}: закреплено {len(f)}\n   {show(f, N-1)}', flush=True)
