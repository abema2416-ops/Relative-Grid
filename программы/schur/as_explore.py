# Пара «генератор + АДА» на гипотезе Ахмеда–Шаала. Шаг 1: ВСЕ раскраски 1..N−1 (N = stu−tu−u−1) для малых случаев,
# чтобы генератор увидел их устройство (полный перебор — выборка не однобокая).
import sys
exec(open('gschur.py').read().split("if __name__")[0])
from pysat.solvers import Cadical153
def all_cols(N, ts, cap=2000):
    a, cl = build(N, ts); s = Cadical153(bootstrap_with=cl); out = []
    while len(out) < cap and s.solve():
        m = set(l for l in s.get_model() if l > 0)
        col = tuple(next(c for c in range(3) if a[x, c] in m) for x in range(1, N + 1)); out.append(col)
        s.add_clause([-a[x, col[x-1]] for x in range(1, N + 1)])
    return out
def runs(col):
    r = []; 
    for i, c in enumerate(col, 1):
        if r and r[-1][0] == 'ABC'[c]: r[-1][2] = i
        else: r.append(['ABC'[c], i, i])
    return ' '.join(f'{c}[{a}..{b}]' for c, a, b in r)
for ts in [tuple(map(int, x.split(','))) for x in sys.argv[1:]]:
    s, t, u = ts; N = s*t*u - t*u - u - 1; cols = all_cols(N - 1, ts)
    print(f'S(3;{s},{t},{u}): N={N}; раскрасок 1..{N-1}: {len(cols)}{"+" if len(cols)==2000 else " (все)"}')
    for c in cols[:4]: print('   ', runs(c))
