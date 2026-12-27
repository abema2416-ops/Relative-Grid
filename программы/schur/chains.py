# «Логические цепочки» (идея автора: да/нет-связки как в SAT). Строим ЧЕЛОВЕЧЕСКОЕ дерево доказательства «нельзя»:
# ветвимся по цвету одного числа, дальше только простые следствия (распространение), пока не будет противоречия.
# Выбираем число для ветвления так, чтобы дерево было меньше. Печатаем дерево — это готовое доказательство случая.
import sys
exec(open('gschur.py').read().split("if __name__")[0])
from pysat.solvers import Cadical153
def tree(N, ts, maxdepth=int(__import__("os").environ.get("D","6"))):
    a, cl = build(N, ts); s = Cadical153(bootstrap_with=cl); X = range(1, N + 1)
    def prop(ass):
        ok, lits = s.propagate(assumptions=ass); return ok, set(lits)
    leaves = [0]
    def rec(ass, depth, path):
        ok, lits = prop(ass)
        if not ok: leaves[0] += 1; return [('×', path)]
        if depth == maxdepth: return None
        best = None
        for x in X:   # число, цвет которого ещё не известен, с наибольшим числом «тупиков» среди его цветов
            if any(a[x, c] in lits for c in range(3)): continue
            opts = [c for c in range(3) if -a[x, c] not in lits]
            dead = sum(not prop(ass + [a[x, c]])[0] for c in opts)
            key = (dead, -len(opts))
            if best is None or key > best[0]: best = (key, x, opts)
        if best is None: return None
        _, x, opts = best; out = []
        for c in opts:
            r = rec(ass + [a[x, c]], depth + 1, path + [f'{x}={"ABC"[c]}'])
            if r is None: return None
            out += r
        return out
    return rec([], 0, []), leaves[0]
for arg in sys.argv[1:]:
    ts = tuple(map(int, arg.split(','))); s_, t, u = ts; N = s_*t*u - t*u - u - 1
    tr, nl = tree(N, ts)
    if tr is None: print(f'{ts} N={N}: дерево глубины ≤6 не найдено'); continue
    print(f'{ts} N={N}: доказательство «нельзя» деревом из {nl} тупиков; ветки:')
    for _, p in tr[:12]: print('    если', ' и '.join(p), '→ противоречие')
