# АДА на наборе разных задач. Для каждой: ядро L считает точные числа, АДА ищет закон, охота проверяет на членах,
# которых она не видела, ответ — в формате четырёх исходов. Новая способность этой версии: законы с
# коэффициентами-МНОГОЧЛЕНАМИ от n (голономные), а не только с числами — такие нужны, например, для чисел Каталана.
import sys, itertools, math, json
from fractions import Fraction
from functools import lru_cache
sys.setrecursionlimit(100000)
exec(open('../domino/ada_domino.py').read().split("if __name__")[0])     # bm(), tilings()
def holo(seq, order, deg, learn):
    """Ищет Σ_{i=0..order} P_i(n)·a(n+i) = 0, P_i степени ≤ deg, по первым learn членам (точные дроби)."""
    unk = (order + 1) * (deg + 1); rows = []
    for n in range(0, learn - order):
        rows.append([Fraction(n ** d * seq[n + i]) for i in range(order + 1) for d in range(deg + 1)])
    if len(rows) < unk + 4: return None
    # ядро матрицы: Гаусс
    M = [r[:] for r in rows]; piv = []; r = 0
    for c in range(unk):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]; inv = 1 / M[r][c]; M[r] = [x * inv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    free = [c for c in range(unk) if c not in piv]
    if not free: return None
    v = [Fraction(0)] * unk; v[free[0]] = Fraction(1)
    for i, c in enumerate(piv): v[c] = -M[i][free[0]]
    return v
def check_holo(v, seq, order, deg):
    return all(sum(v[i * (deg + 1) + d] * n ** d * seq[n + i] for i in range(order + 1) for d in range(deg + 1)) == 0
               for n in range(len(seq) - order))
def ada(name, seq, learn):
    # 1) закон с числами
    rec = bm(seq[:learn]); L = len(rec)
    if 2 * L + 4 <= learn and all(seq[i] == sum(rec[j] * seq[i-1-j] for j in range(L)) for i in range(L, len(seq))):
        return 2, f'закон с числами порядка {L}: ' + ', '.join(str(c) for c in rec[:6]) + ('…' if L > 6 else '')
    # 2) голономный закон (новая способность)
    for order in range(1, 4):
        for deg in range(0, 4):
            v = holo(seq, order, deg, learn)
            if v and check_holo(v, seq, order, deg):
                return 2, f'голономный закон: порядок {order}, многочлены степени {deg}'
    return 4, f'закона не нашла (числа до {len(seq)-1} точные)'
# ---------- ядра: точные последовательности ----------
def no_k_ones(k, N):           # двоичные строки длины n без k единиц подряд
    @lru_cache(None)
    def f(n, run): return 1 if n == 0 else f(n - 1, 0) + (f(n - 1, run + 1) if run + 1 < k else 0)
    return [f(n, 0) for n in range(N)]
def catalan(N): return [math.comb(2 * n, n) // (n + 1) for n in range(N)]
def motzkin(N):
    m = [1, 1]
    for n in range(2, N): m.append(m[-1] + sum(m[k] * m[n - 2 - k] for k in range(n - 1)))
    return m
def partitions(N):
    p = [1] + [0] * (N - 1)
    for k in range(1, N):
        for n in range(k, N): p[n] += p[n - k]
    return p
def derangements(N):
    d = [1, 0]
    for n in range(2, N): d.append((n - 1) * (d[-1] + d[-2]))
    return d
def indep_strip(m, N):         # независимые множества в полосе m×n (задача «жёстких квадратов»)
    ok = [s for s in range(1 << m) if s & (s << 1) == 0]
    @lru_cache(None)
    def f(n, prev): return 1 if n == 0 else sum(f(n - 1, s) for s in ok if s & prev == 0)
    return [f(n, 0) for n in range(N)]
def col3_strip(m, N):          # раскраски полосы m×n в 3 цвета, соседи разных цветов
    cols = [c for c in itertools.product(range(3), repeat=m) if all(c[i] != c[i+1] for i in range(m - 1))]
    @lru_cache(None)
    def f(n, prev): return 1 if n == 0 else sum(f(n - 1, c) for c in cols if prev is None or all(a != b for a, b in zip(c, prev)))
    return [f(n, None) for n in range(N)]
def bell(N):
    B = [1]; row = [1]
    for n in range(1, N):
        new = [row[-1]]
        for x in row: new.append(new[-1] + x)
        row = new; B.append(row[0])
    return B
TASKS = [('строки без 2 единиц подряд', no_k_ones(2, 40), 20), ('строки без 3 единиц подряд', no_k_ones(3, 40), 20),
         ('строки без 5 единиц подряд', no_k_ones(5, 40), 20), ('числа Каталана', catalan(40), 25), ('числа Моцкина', motzkin(40), 25),
         ('беспорядки (перестановки без неподвижных точек)', derangements(40), 25), ('разбиения числа p(n)', partitions(60), 40),
         ('числа Белла', bell(40), 30)]
TASKS += [(f'независимые множества в полосе {m}×n', indep_strip(m, 40), 24) for m in (1, 2, 3, 4, 5)]
TASKS += [(f'3-раскраски полосы {m}×n', col3_strip(m, 40), 24) for m in (1, 2, 3, 4)]
out = []
for name, seq, learn in TASKS:
    kind, txt = ada(name, seq, learn); out.append((name, kind, txt))
    print(f'{["","1 ДОКАЗАНО","2 НЕ ДОКАЗАНО","3 НЕТ РЕШЕНИЯ","4 НЕ НАЙДЕНО"][kind]:14s} | {name}: {txt}', flush=True)
json.dump(out, open('battery.json', 'w'), ensure_ascii=False, indent=1)
