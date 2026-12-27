# ПОМОЩНИК-1 (генератор идей) и ЯДРО (проверка на вменяемость).
# Помощник видит первые SEEN чисел и выдаёт МНОГО идей разных видов. Ядро принимает идею, только если она:
#   1) объясняет все видимые числа;  2) не подгонка: свободных параметров меньше, чем уравнений, которые её проверяют;
#   3) даёт только целые числа, без деления на ноль;  4) верно предсказывает числа, которых никто не видел.
# Из принятых идей выбирается самая простая (меньше всего параметров). Угадывать запрещено: нет вменяемой идеи — исход 4.
import sys, time, json, math
from fractions import Fraction as Fr
sys.argv = sys.argv[:1]
import obuchenie as O, uchitel_n2 as U
SEEN, N = 12, 30
def nullspace(rows, ncols):
    M = [r[:] for r in rows]; piv = []; r = 0
    for c in range(ncols):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]; inv = 1 / M[r][c]; M[r] = [x * inv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0: f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    free = [c for c in range(ncols) if c not in piv]
    if not free: return None
    v = [Fr(0)] * ncols; v[free[0]] = Fr(1)
    for i, c in enumerate(piv): v[c] = -M[i][free[0]]
    return v
# ---------- виды идей: каждая возвращает (описание, число параметров, число проверяющих уравнений, продолжатель) ----------
def idea_explicit(x):
    pts = list(range(0, len(x))); R = U.fit(list(x) + [None] * (U.NMAX - len(x)), pts) if len(x) <= U.NMAX else None
    if R is None: return []
    return [(f'формула a(n) = {O.show(R)}', U.nl(R) if hasattr(U, 'nl') else leaves(R), len(x), lambda n, R=R: U.ev(R, n))]
def leaves(e): return 1 if isinstance(e, str) else leaves(e[1]) + leaves(e[2])
def idea_linear(x):
    c = U.bm(x)
    if not c or any(v.denominator != 1 for v in c): return []
    c = [int(v) for v in c]; d = len(c)
    def cont(n, c=c, base=list(x)):
        a = base[:]
        while len(a) <= n: a.append(sum(c[j] * a[-1 - j] for j in range(d)))
        return a[n]
    return [(f'линейный закон из {d} шагов: ' + ' + '.join(f'{k}·a(n−{j+1})' for j, k in enumerate(c) if k), d, len(x) - d, cont)]
def idea_holonomic(x):
    out = []
    for r in (1, 2):
        for deg in (0, 1, 2):
            ncols = (r + 1) * (deg + 1); rows = []
            for n in range(r, len(x)):
                rows.append([Fr(x[n - i] * n**k) for i in range(r + 1) for k in range(deg + 1)])
            if len(rows) < ncols + 2: continue
            v = nullspace(rows, ncols)
            if v is None: continue
            P = [v[i * (deg + 1):(i + 1) * (deg + 1)] for i in range(r + 1)]
            if all(c == 0 for c in P[0]): continue
            def cont(n, P=P, r=r, base=list(x)):
                a = base[:]
                while len(a) <= n:
                    m = len(a); p0 = sum(c * m**k for k, c in enumerate(P[0]))
                    if p0 == 0: return None
                    val = -sum(sum(c * m**k for k, c in enumerate(P[i])) * a[m - i] for i in range(1, r + 1)) / p0
                    if val.denominator != 1: return None
                    a.append(int(val))
                return a[n]
            txt = ' + '.join('(' + '+'.join(f'{c}·n^{k}' for k, c in enumerate(P[i]) if c) + f')·a(n−{i})' for i in range(r + 1) if any(P[i])) + ' = 0'
            out.append((f'закон с множителями от n (порядок {r}, степень {deg}): {txt}', ncols - 1, len(rows), cont))
            break
    return out
def idea_periodic(x):
    for p in range(1, 7):
        if all(x[i] == x[i - p] for i in range(p, len(x))):
            return [(f'период {p}: {x[:p]}', p, len(x) - p, lambda n, p=p, b=list(x[:p]): b[n % p])]
    return []
BIN = {'число единиц в двоичной записи n': lambda n: bin(n).count('1'), 'чётность числа единиц n (Туэ–Морс)': lambda n: bin(n).count('1') % 2,
       'сколько раз n+1 делится на 2': lambda n: ((n + 1) & -(n + 1)).bit_length() - 1, 'длина двоичной записи n': lambda n: n.bit_length(),
       'является ли n степенью двойки': lambda n: int(n > 0 and n & (n - 1) == 0), 'наибольший нечётный делитель n+1': lambda n: (n + 1) // ((n + 1) & -(n + 1))}
def idea_binary(x):
    out = []
    for name, f in BIN.items():
        for k in (1, 2, -1):
            for m in (0, 1, -1):
                if all(x[n] == k * f(n) + m for n in range(len(x))):
                    out.append((f'{k}·[{name}] + {m}', 2, len(x), lambda n, f=f, k=k, m=m: k * f(n) + m)); break
    return out
def idea_misc(x):
    out = []
    for name, f in {'n!': math.factorial, '(2n)!/(n!)²': lambda n: math.comb(2 * n, n), 'простое ли n': lambda n: int(n > 1 and all(n % d for d in range(2, int(n**.5) + 1)))}.items():
        for m in (0, 1, -1):
            if all(x[n] == f(n) + m for n in range(len(x))): out.append((f'{name} + {m}', 1, len(x), lambda n, f=f, m=m: f(n) + m))
    return out
BASIC = [idea_explicit, idea_periodic, idea_binary, idea_misc, idea_linear, idea_holonomic]
def ideas(x, depth=2):
    """Помощник-1: все идеи, включая идеи ПРО преобразованный ряд (разности, квадратный корень, чётные/нечётные места)."""
    out = []
    for f in BASIC:
        try: out += f(x)
        except Exception: pass
    if depth == 0: return out
    d = [x[i] - x[i - 1] for i in range(1, len(x))]       # разности → сумма
    for t, p, q, c in ideas(d, depth - 1):
        out.append((f'разности: [{t}] и сложить', p + 1, q, lambda n, c=c, a0=x[0]: a0 + sum(c(i) for i in range(n)) if n else a0))
    if all(v >= 0 and math.isqrt(v)**2 == v for v in x):  # квадрат
        s = [math.isqrt(v) for v in x]
        for t, p, q, c in ideas(s, depth - 1):
            out.append((f'квадрат от: [{t}]', p, q, lambda n, c=c: None if c(n) is None else c(n)**2))
    if len(x) >= 10:                                      # перемежающиеся
        ev, od = x[0::2], x[1::2]
        IE, IO = ideas(ev, depth - 1), ideas(od, depth - 1)
        if IE and IO:
            (te, pe, qe, ce), (to, po, qo, co) = min(IE, key=lambda i: i[1]), min(IO, key=lambda i: i[1])
            out.append((f'чётные места: [{te}], нечётные: [{to}]', pe + po, min(qe, qo), lambda n, ce=ce, co=co: ce(n // 2) if n % 2 == 0 else co(n // 2)))
    return out
def core(x_seen, truth):
    """Ядро: проверка на вменяемость."""
    acc, rej = [], {'подгонка': 0, 'не целые / деление на 0': 0, 'ошибка на невиданных': 0, 'не объясняет видимые': 0}
    for t, p, q, c in ideas(x_seen):
        if p >= q: rej['подгонка'] += 1; continue
        try: vis = [c(n) for n in range(len(x_seen))]; pred = [c(n) for n in range(len(x_seen), len(truth))]
        except Exception: rej['не целые / деление на 0'] += 1; continue
        if None in vis or None in pred or any(not isinstance(v, int) for v in vis + pred): rej['не целые / деление на 0'] += 1; continue
        if vis != list(x_seen): rej['не объясняет видимые'] += 1; continue
        if pred != list(truth[len(x_seen):]): rej['ошибка на невиданных'] += 1; continue
        acc.append((p, t))
    acc.sort(key=lambda a: a[0])
    return acc, rej
def seq(f, n=N): return [f(i) for i in range(n)]
def rec(c, init, n=N):
    a = list(init)
    while len(a) < n: a.append(sum(k * a[-1 - j] for j, k in enumerate(c)))
    return a
def bell(n):
    row, out = [1], [1]
    for _ in range(n - 1):
        new = [row[-1]]
        for v in row: new.append(new[-1] + v)
        row = new; out.append(row[0])
    return out
def partitions(n):
    p = [1] + [0] * n
    for k in range(1, n + 1):
        for i in range(k, n + 1): p[i] += p[i - k]
    return p[:n]
def motzkin(n):
    m = [1, 1]
    for k in range(2, n): m.append(((2 * k + 1) * m[-1] + (3 * k - 3) * m[-2]) // (k + 2))
    return m
def derange(n):
    d = [1, 0]
    for k in range(2, n): d.append((k - 1) * (d[-1] + d[-2]))
    return d
def collatz(n):
    out = []
    for k in range(1, n + 1):
        s, m = 0, k
        while m != 1: m = m // 2 if m % 2 == 0 else 3 * m + 1; s += 1
        out.append(s)
    return out
FIB = rec([1, 1], [0, 1])
TESTS = {
 'Каталан': seq(lambda n: math.comb(2 * n, n) // (n + 1)), 'Моцкин': motzkin(N), 'беспорядки (derangements)': derange(N),
 'центральные биномиальные': seq(lambda n: math.comb(2 * n, n)), 'двойной факториал (2n−1)!!': [math.prod(range(1, 2 * n, 2)) for n in range(N)],
 'факториал + 1': seq(lambda n: math.factorial(n) + 1), 'Фибоначчи в квадрате': [f * f for f in FIB],
 'Туэ–Морс': seq(lambda n: bin(n).count('1') % 2), 'линейка (ruler)': seq(lambda n: ((n + 1) & -(n + 1)).bit_length() - 1),
 'число единиц в двоичной записи': seq(lambda n: bin(n).count('1')), '2ⁿ mod 7': seq(lambda n: pow(2, n, 7)),
 'n и n² через одно': [n // 2 if n % 2 == 0 else (n // 2)**2 for n in range(N)], 'суммы Фибоначчи': [sum(FIB[:n + 1]) for n in range(N)],
 'Бонус: n·n! (через разности)': seq(lambda n: n * math.factorial(n)),
 'Белл (честно трудный)': bell(N), 'разбиения p(n) (честно трудный)': partitions(N), 'простые ли (0/1)': seq(lambda n: int(n > 1 and all(n % d for d in range(2, int(n**.5) + 1)))),
 'шаги Коллатца (честно трудный)': collatz(N),
}
if __name__ == '__main__':
    t0 = time.time(); res = {}
    tot_ideas = 0
    for name, truth in TESTS.items():
        n_ideas = len(ideas(truth[:SEEN])); tot_ideas += n_ideas
        acc, rej = core(truth[:SEEN], truth)
        if acc:
            print(f'✔ {name}: {acc[0][1]}  [параметров {acc[0][0]}; идей {n_ideas}, вменяемых {len(acc)}]')
            res[name] = {'идея': acc[0][1], 'параметров': acc[0][0], 'идей': n_ideas, 'вменяемых': len(acc), 'отвергнуто': rej}
        else:
            print(f'✘ {name}: вменяемой идеи нет — исход 4  [идей {n_ideas}; отвергнуто: ' + ', '.join(f'{k} {v}' for k, v in rej.items() if v) + ']')
            res[name] = {'исход': 4, 'идей': n_ideas, 'отвергнуто': rej}
    ok = sum('идея' in v for v in res.values())
    print(f'\nПомощник-1 выдал {tot_ideas} идей, ядро приняло решения для {ok}/{len(TESTS)} задач; видно {SEEN} чисел, проверка на {N - SEEN} невиданных; {time.time()-t0:.1f} с')
    json.dump(res, open('идеи_и_ядро.json', 'w'), ensure_ascii=False, indent=1)
