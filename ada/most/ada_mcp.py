# Мост: Ада как инструмент для домашней нейросети (LM Studio, протокол MCP, обмен через stdin/stdout).
# Нейросеть понимает слова, Ада считает точно. Нужен только Python, без библиотек и без интернета.
# python ada_mcp.py папка_для_работы [--kod]      --kod разрешает запуск программ на Python
import ast, itertools, json, math, operator, os, subprocess, sys
from fractions import Fraction as Fr

NO = 'Не доказано, нет доказательства, нет ответа'
# ================================================================ точный счёт
def is_prime(n):
    n = int(n)
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    if n >= 3317044064679887385961981: raise ValueError('число слишком большое: строгая проверка на простоту у меня до 3·10^24')
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41):                   # для таких чисел этих оснований достаточно строго
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def factor(n):
    n = int(n); f = {}
    if n < 1 or n > 10 ** 30: raise ValueError('разлагаю целые от 1 до 10^30')
    def rho(m):
        if m % 2 == 0: return 2
        for c in range(1, 50):
            x = y = 2; d = 1; k = 0
            while d == 1:
                x = (x * x + c) % m; y = (y * y + c) % m; y = (y * y + c) % m; d = math.gcd(abs(x - y), m); k += 1
                if k > 3_000_000: raise ValueError('не успеваю разложить')
            if d != m: return d
        raise ValueError('не разложила')
    def go(m):
        if m == 1: return
        if is_prime(m): f[m] = f.get(m, 0) + 1; return
        d = rho(m); go(d); go(m // d)
    go(n); return f
def root(x):
    x = Fr(x) if isinstance(x, (int, Fr)) else x
    if isinstance(x, Fr) and x >= 0:
        a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
        if a * a == x.numerator and b * b == x.denominator: return Fr(a, b)
    return math.sqrt(x)
def whole(x, top):
    if Fr(x).denominator != 1 or not 0 <= x <= top: raise ValueError(f'нужно целое от 0 до {top}')
    return int(x)
FN = {'sqrt': root, 'abs': abs, 'gcd': lambda *a: math.gcd(*map(int, a)), 'lcm': lambda *a: math.lcm(*map(int, a)), 'factorial': lambda n: math.factorial(whole(n, 3000)), 'comb': lambda n, k: math.comb(whole(n, 5000), whole(k, 5000)), 'perm': lambda n, k: math.perm(whole(n, 3000), whole(k, 3000)),
      'min': min, 'max': max, 'sum': lambda *a: sum(a), 'floor': math.floor, 'ceil': math.ceil, 'round': round, 'is_prime': is_prime, 'factor': lambda n: ' · '.join(f'{p}^{k}' if k > 1 else str(p) for p, k in sorted(factor(n).items())) or '1',
      'sin': math.sin, 'cos': math.cos, 'tan': math.tan, 'asin': math.asin, 'acos': math.acos, 'atan': math.atan, 'exp': math.exp, 'ln': math.log, 'log': lambda x, b=math.e: math.log(x, b), 'log10': math.log10, 'log2': math.log2, 'radians': math.radians, 'degrees': math.degrees}
BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
CMP = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}
def power(a, b):
    if isinstance(b, Fr) and b.denominator == 1: b = int(b)
    if isinstance(b, int) and isinstance(a, (int, Fr)):
        if abs(b) * max(1, math.log2(abs(Fr(a).numerator) + 1), math.log2(Fr(a).denominator + 1)) > 60000: raise ValueError('ответ слишком длинный')
        return Fr(a) ** b
    if b == Fr(1, 2): return root(a)
    r = float(a) ** float(b)
    if isinstance(r, complex): raise ValueError('получается комплексное число')
    return r
def calc(text, names=None):
    """Безопасный счёт: разбирается только арифметика, чужой код не выполняется."""
    names = {'pi': math.pi, 'e': math.e, **(names or {})}; text = text.replace('^', '**').replace('×', '*').replace('·', '*').replace('÷', '/').replace('−', '-').replace(',', ',')
    if len(text) > 3000: raise ValueError('слишком длинная запись')
    def go(n):
        if isinstance(n, ast.Expression): return go(n.body)
        if isinstance(n, ast.Constant):
            if isinstance(n.value, bool): return n.value
            if isinstance(n.value, int): return Fr(n.value)
            if isinstance(n.value, float): return Fr(ast.get_source_segment(text, n) or repr(n.value))
        if isinstance(n, ast.Name):
            if n.id in names: return names[n.id]
            raise ValueError(f'не знаю, что такое «{n.id}»')
        if isinstance(n, ast.UnaryOp): v = go(n.operand); return -v if isinstance(n.op, ast.USub) else (not v) if isinstance(n.op, ast.Not) else v
        if isinstance(n, ast.BinOp):
            a, b = go(n.left), go(n.right)
            if isinstance(n.op, ast.Pow): return power(a, b)
            if isinstance(n.op, ast.Div):
                if b == 0: raise ValueError('на ноль делить нельзя')
                return a / b
            if type(n.op) in BIN: return BIN[type(n.op)](a, b)
        if isinstance(n, ast.Compare):
            a = go(n.left)
            for o, c in zip(n.ops, n.comparators):
                b = go(c)
                if type(o) not in CMP: raise ValueError('непонятное сравнение')
                if not CMP[type(o)](a, b): return False
                a = b
            return True
        if isinstance(n, ast.BoolOp): v = [go(x) for x in n.values]; return all(v) if isinstance(n.op, ast.And) else any(v)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FN and not n.keywords: return FN[n.func.id](*[go(x) for x in n.args])
        raise ValueError('умею только числа, + - * / // % **, скобки, сравнения и функции: ' + ', '.join(FN))
    return go(ast.parse(text.strip(), mode='eval'))
def show(x):
    if isinstance(x, bool): return 'верно' if x else 'неверно'
    if isinstance(x, (str, int)): return str(x)
    if isinstance(x, Fr): return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator} (≈ {float(x):.12g})'
    return f'≈ {x:.15g}'
def t_calc(выражение): r = calc(выражение); return f'{выражение} = {show(r)}' + ('. Точно.' if not isinstance(r, float) else '. Приближённо: число не выражается дробью.')

# ================================================================ закон ряда
def seq_laws(x):
    """Законы от простого к сложному: [(сила закона — сколько чисел он тратит на себя, слова, функция продолжения)]"""
    n = len(x); R = []
    for p in range(1, min(8, n // 2) + 1):
        if all(x[i] == x[i-p] for i in range(p, n)): R.append((p, f'повторяется с периодом {p}' if p > 1 else 'все числа одинаковые', lambda i, p=p: x[i % p])); break
    d = list(x); rows = [d]
    while len(rows[-1]) > 1 and len(set(rows[-1])) > 1: a = rows[-1]; rows.append([q - p for p, q in zip(a, a[1:])])
    k = len(rows) - 1
    if len(set(rows[-1])) == 1 and k >= 1:
        def poly(i, rows=rows): 
            s, c = Fr(0), Fr(1)
            for j, r in enumerate(rows): s += r[0] * c; c = c * (i - j) / (j + 1)
            return s
        R.append((k + 1, f'прибавляется одно и то же: {show(rows[1][0])}' if k == 1 else f'многочлен степени {k}: постоянны разности уровня {k}, они равны {show(rows[-1][0])}', poly))
    for L in range(1, 5):                                                       # x(n) = a1·x(n−1) + … + aL·x(n−L) + c
        for extra in (0, 1):
            m = L + extra
            if n - L < m: continue
            A = [[x[i-j] for j in range(1, L+1)] + [Fr(1)] * extra + [x[i]] for i in range(L, n)]; s = gauss(A, m)
            if s is None or len(s) != m: continue
            def rec(i, s=s, L=L, extra=extra):
                y = list(x)
                while len(y) <= i: y.append(sum(s[j] * y[-1-j] for j in range(L)) + (s[L] if extra else 0))
                return y[i]
            R.append((L + m, 'каждое число = ' + ' + '.join(([f'{show(s[j])} · ' if s[j] != 1 else ''][0]) + ('предыдущее' if j == 0 else f'{j+1}-е назад') for j in range(L) if s[j] != 0) + (f' + {show(s[L])}' if extra and s[L] else ''), rec)); break
    for nm, f in (('квадраты', lambda i, a: Fr(i + a) ** 2), ('кубы', lambda i, a: Fr(i + a) ** 3), ('факториалы', lambda i, a: Fr(math.factorial(i + a)))):
        for a in range(0, 12):
            if all(f(i, a) == x[i] for i in range(n)): R.append((1, f'{nm}, начиная с {a}', lambda i, f=f, a=a: f(i, a))); break
    if all(v.denominator == 1 and 1 < v < 10 ** 6 for v in x) and all(is_prime(v) for v in x):
        def nextp(i):
            y = list(x)
            while len(y) <= i:
                q = y[-1] + 1
                while not is_prime(q): q += 1
                y.append(q)
            return y[i]
        if all(nextp0(x[i-1]) == x[i] for i in range(1, n)): R.append((1, 'простые числа подряд', nextp))
    if n >= 6:                                                                 # два ряда через один
        a, b = seq_laws(x[::2]), seq_laws(x[1::2])
        if a and b and a[0][0] < len(x[::2]) and b[0][0] < len(x[1::2]): R.append((a[0][0] + b[0][0] + 1, f'два ряда через один: первый — {a[0][1]}; второй — {b[0][1]}', lambda i, a=a[0][2], b=b[0][2]: a(i // 2) if i % 2 == 0 else b(i // 2)))
    return sorted(R, key=lambda q: q[0])
def nextp0(v):
    q = v + 1
    while not is_prime(q): q += 1
    return q
def gauss(A, m):
    """Точное решение системы; None — противоречие; короче m — решений много."""
    A = [list(map(Fr, r)) for r in A]; r = 0; piv = []
    for c in range(m):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None: continue
        A[r], A[p] = A[p], A[r]; A[r] = [v / A[r][c] for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0: k = A[i][c]; A[i] = [u - k * v for u, v in zip(A[i], A[r])]
        piv.append(c); r += 1
    if any(all(v == 0 for v in q[:m]) and q[m] != 0 for q in A): return None
    return [A[i][m] for i in range(m)] if len(piv) == m else [0] * len(piv)
def t_seq(числа, сколько=3):
    x = [Fr(str(v)) for v in числа]; n = len(x); k = min(max(int(сколько), 1), 50)
    if n < 4: return 'Мало данных: нужно хотя бы 4 числа, иначе подходит что угодно.'
    for s, w, f in seq_laws(x):
        spare = n - s
        if spare < 1: continue
        head = f'Закон: {w}. Дальше: ' + ', '.join(show(f(i)) for i in range(n, n + k)) + '. '
        return head + (f'Ответ найден и проверен: закон держится на {spare} числах сверх тех, из которых выведен.' if spare >= 2 else 'Вероятно, но не доказано: лишнее число для проверки только одно. Дайте ряд подлиннее.') + ' Бесконечное продолжение ряда по нескольким числам доказать нельзя, это самый простой закон.'
    return NO + ': простого закона в этом ряду не нашла.'

# ================================================================ закон таблицы
def lsq(A, y):
    m = len(A[0]); M = [[sum(r[i] * r[j] for r in A) for j in range(m)] + [sum(r[i] * v for r, v in zip(A, y))] for i in range(m)]
    for c in range(m):
        p = max(range(c, m), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-12: return None
        M[c], M[p] = M[p], M[c]
        for i in range(m):
            if i != c: k = M[i][c] / M[c][c]; M[i] = [u - k * v for u, v in zip(M[i], M[c])]
    return [M[i][m] / M[i][i] for i in range(m)]
def t_table(столбцы, искомое):
    D = {k: [float(v) for v in L] for k, L in столбцы.items()}; y = D.pop(искомое); n = len(y); best = []
    if any(len(v) != n for v in D.values()): return 'Данные с ошибкой: столбцы разной длины.'
    if n < 4: return 'Мало данных: нужно хотя бы 4 строки.'
    tr = [i for i in range(n) if i % 3 != 2]; te = [i for i in range(n) if i % 3 == 2] or [n - 1]; names = [k for k in D if len(set(D[k])) > 1]
    def judge(f): 
        try: return max(abs(f(i) - y[i]) / max(abs(y[i]), 1e-9 * max(map(abs, y)) or 1e-9) for i in range(n)), max(abs(f(i) - y[i]) / max(abs(y[i]), 1e-9) for i in te)
        except (ValueError, OverflowError, ZeroDivisionError): return 9, 9
    for r in range(1, min(4, len(names)) + 1):
        for S in itertools.combinations(names, r):
            if len(tr) > r and all(y[i] > 0 for i in range(n)) and all(D[s][i] > 0 for s in S for i in range(n)):        # степенной закон
                c = lsq([[1] + [math.log(D[s][i]) for s in S] for i in tr], [math.log(y[i]) for i in tr])
                if c:
                    p = [round(v * 4) / 4 for v in c[1:]]; k = math.exp(sum(math.log(y[i]) - sum(q * math.log(D[s][i]) for q, s in zip(p, S)) for i in tr) / len(tr))
                    if all(p): best.append((judge(lambda i: k * math.prod(D[s][i] ** q for s, q in zip(S, p))), r, f'{искомое} = {k:.5g} · ' + ' · '.join(s + (f'^{q:g}' if q != 1 else '') for s, q in zip(S, p)), S))
            if len(tr) > r + 1:                                                  # сумма
                c = lsq([[1] + [D[s][i] for s in S] for i in tr], [y[i] for i in tr])
                if c and all(abs(v) > 1e-9 for v in c[1:]): best.append((judge(lambda i: c[0] + sum(a * D[s][i] for a, s in zip(c[1:], S))), r + 0.5, f'{искомое} = {c[0]:.5g}' + ''.join(f' {"+" if a > 0 else "−"} {abs(a):.5g}·{s}' for a, s in zip(c[1:], S)), S))
            if r == 1 and len(tr) > 2:
                s = S[0]
                for q in (0.5, 1.5, 2, 3, -1, -2):
                    if q != int(q) and min(D[s]) < 0 or q < 0 and 0 in D[s]: continue
                    c = lsq([[1, D[s][i] ** q] for i in tr], [y[i] for i in tr])
                    if c: best.append((judge(lambda i, q=q, c=c: c[0] + c[1] * D[s][i] ** q), 1.6, f'{искомое} = {c[0]:.5g} + {c[1]:.5g}·{s}^{q:g}', S))
                if min(y) > 0:
                    c = lsq([[1, D[s][i]] for i in tr], [math.log(y[i]) for i in tr])
                    if c: best.append((judge(lambda i, c=c: math.exp(c[0] + c[1] * D[s][i])), 1.6, f'{искомое} = {math.exp(c[0]):.5g} · e^({c[1]:.5g}·{s})', S))
    ok = sorted([b for b in best if b[0][0] < 0.03], key=lambda b: (b[1] + 20 * b[0][0]))
    if not ok: return NO + ': ни степенной закон, ни сумма, ни экспонента не сошлись с ошибкой меньше 3%.'
    (a, h), _, w, S = ok[0]; no = [k for k in D if k not in S]
    return f'Закон: {w}. Ошибка до {a*100:.2f}%, на спрятанных строках до {h*100:.2f}%.' + (f' Не нужны: {", ".join(no)}.' if no else '') + ' Это закон, который согласуется с данными, а не доказательство.'

# ================================================================ уравнения и логика
def t_solve(уравнения):
    import re
    E = [e.replace('^', '**') for e in уравнения]; V = sorted({v for e in E for v in re.findall(r'[A-Za-zА-Яа-яёЁ_]\w*', e)} - set(FN) - {'pi', 'e'})
    if not V: return 'Нет неизвестных.'
    F = []
    for e in E:
        if e.count('=') != 1: return f'В уравнении «{e}» должен быть один знак «=».'
        l, r = e.split('='); F.append(lambda d, l=l, r=r: calc(l, d) - calc(r, d))
    zero = {v: Fr(0) for v in V}; lin = True; A = []
    try:
        for f in F:
            c = f(zero); row = [f({**zero, v: Fr(1)}) - c for v in V]
            for t in ([Fr(3 + 2 * i, 1 + i) for i in range(len(V))], [Fr(-5 - 7 * i, 3) for i in range(len(V))], [Fr(11 * i + 2) for i in range(len(V))]): lin &= f(dict(zip(V, t))) == c + sum(a * b for a, b in zip(row, t))
            A.append(row + [-c])
    except (ValueError, TypeError, ZeroDivisionError): lin = False
    if lin:
        s = gauss(A, len(V))
        if s is None: return 'Решения нет. Доказано: уравнения противоречат друг другу.'
        if len(s) < len(V): return 'Решений бесконечно много: уравнений не хватает, чтобы найти всё однозначно.'
        return 'Ответ: ' + ', '.join(f'{v} = {show(a)}' for v, a in zip(V, s)) + '. Доказано: решение системы точное и единственное.'
    if len(V) > 1 or len(F) > 1: return NO + ': нелинейные системы решать не умею. Можно выразить одно неизвестное через другое и дать мне одно уравнение.'
    f = F[0]; v = V[0]
    def g(t):
        try: r = f({v: t}); return float(r)
        except (ValueError, ZeroDivisionError, OverflowError, TypeError): return None
    R = set()
    for q in range(1, 13):
        for p in range(-200, 201):
            if math.gcd(p, q) == 1 or p == 0:
                try:
                    if f({v: Fr(p, q)}) == 0: R.add(Fr(p, q))
                except (ValueError, ZeroDivisionError, OverflowError, TypeError): pass
    G = sorted({i / 50 for i in range(-5000, 5001)} | {s * 10 ** (k / 40) for k in range(-160, 361) for s in (-1, 1)}); W = [(t, g(t)) for t in G]; num = []
    for (a, u), (b, w) in zip(W, W[1:]):
        if u is None or w is None or u * w >= 0: continue
        for _ in range(200):
            m = (a + b) / 2; z = g(m)
            if z is None: break
            if u * z <= 0: b = m
            else: a, u = m, z
        if z is not None and abs(z) < 1e-6 * (1 + abs(w)): num.append((a + b) / 2)
    num = [t for t in num if all(abs(t - float(r)) > 1e-7 * (1 + abs(t)) for r in R)]
    if not R and not num: return NO + ': действительных корней не нашла. Это не доказывает, что их нет.'
    return 'Корни: ' + ', '.join([f'{v} = {show(r)} (точный, подстановкой проверен)' for r in sorted(R)] + [f'{v} ≈ {t:.12g}' for t in num]) + '. Что других корней нет, не доказано.'
def t_logic(утверждения):
    import re
    def tr(s):
        for a, b in (('<=>', ' == '), ('=>', ' <= '), ('↔', ' == '), ('→', ' <= '), ('¬', ' not '), ('∧', ' and '), ('∨', ' or ')): s = s.replace(a, b)
        for a, b in ((r'\bне\b', 'not'), (r'\bили\b', 'or'), (r'\bи\b', 'and')): s = re.sub(a, b, s)
        return s
    def check(n):
        for z in ast.walk(n):
            if not isinstance(z, (ast.Expression, ast.BoolOp, ast.UnaryOp, ast.Not, ast.And, ast.Or, ast.Name, ast.Load, ast.Compare, ast.Eq, ast.NotEq, ast.LtE, ast.Constant)): raise ValueError('в логике можно: имена, not, and, or, => , <=> и скобки')
    T = [ast.parse(tr(s).strip(), mode='eval') for s in утверждения]
    for t in T: check(t)
    V = sorted({z.id for t in T for z in ast.walk(t) if isinstance(z, ast.Name)})
    if len(V) > 18: return 'Слишком много неизвестных: перебираю до 18.'
    def ev(n, d):
        if isinstance(n, ast.Expression): return ev(n.body, d)
        if isinstance(n, ast.Name): return d[n.id]
        if isinstance(n, ast.Constant): return bool(n.value)
        if isinstance(n, ast.UnaryOp): return not ev(n.operand, d)
        if isinstance(n, ast.BoolOp): q = [ev(x, d) for x in n.values]; return all(q) if isinstance(n.op, ast.And) else any(q)
        if len(n.ops) > 1: raise ValueError('поставьте скобки: в одном утверждении две стрелки подряд')
        a, b = ev(n.left, d), ev(n.comparators[0], d); o = n.ops[0]; return (not a) or b if isinstance(o, ast.LtE) else a == b if isinstance(o, ast.Eq) else a != b
    S = [d for c in itertools.product((False, True), repeat=len(V)) for d in [dict(zip(V, c))] if all(ev(t, d) for t in T)]
    if not S: return f'Решения нет. Доказано: перебраны все {2 ** len(V)} случаев, утверждения противоречат друг другу.'
    word = lambda b: 'правда' if b else 'ложь'; must = [v for v in V if len({d[v] for d in S}) == 1]
    return f'Доказано полным перебором. Подходящих случаев: {len(S)} из {2 ** len(V)}. ' + ('Наверняка: ' + ', '.join(f'{v} — {word(S[0][v])}' for v in must) + '. ' if must else 'Наверняка ничего сказать нельзя. ') + ('Остальное может быть и так и так: ' + ', '.join(v for v in V if v not in must) + '.' if len(must) < len(V) else '')

# ================================================================ папка и программы
WORK = os.path.realpath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rabota'))); CODE = '--kod' in sys.argv
def inside(p):
    q = os.path.realpath(os.path.join(WORK, p))
    if q != WORK and not q.startswith(WORK + os.sep): raise ValueError('мне можно работать только в своей папке')
    return q
def t_list(папка='.'):
    d = inside(папка); R = []
    for n in sorted(os.listdir(d))[:300]: q = os.path.join(d, n); R.append(n + ('/' if os.path.isdir(q) else f'  ({os.path.getsize(q)} байт)'))
    return '\n'.join(R) or 'Папка пустая.'
def t_read(файл):
    with open(inside(файл), encoding='utf-8', errors='replace') as h: s = h.read(60001)
    return s[:60000] + ('\n… (файл длиннее, показано начало)' if len(s) > 60000 else '')
def t_write(файл, текст):
    q = inside(файл); old = ''
    if q == WORK: raise ValueError('нужно имя файла')
    os.makedirs(os.path.dirname(q), exist_ok=True)
    if os.path.exists(q):                                                      # прежнее не пропадает
        k = 1
        while os.path.exists(f'{q}.old{k}'): k += 1
        os.replace(q, f'{q}.old{k}'); old = f' Прежний вариант сохранён как {os.path.basename(q)}.old{k}.'
    with open(q, 'w', encoding='utf-8') as h: h.write(текст)
    return f'Записано: {файл}.{old}'
def t_run(файл, вход=''):
    q = inside(файл)
    if not q.endswith('.py') or not os.path.isfile(q): raise ValueError('запускаю только файлы .py из своей папки')
    try: r = subprocess.run([sys.executable, '-X', 'utf8', q], cwd=WORK, input=вход, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    except subprocess.TimeoutExpired: return 'Программа работала дольше 60 секунд, остановила.'
    return (f'Код завершения {r.returncode}.\n' + (r.stdout[-8000:] or '(ничего не напечатано)') + ('\nОшибки:\n' + r.stderr[-4000:] if r.stderr else ''))

# ================================================================ протокол
S = lambda d: {'type': 'string', 'description': d}
def tool(name, f, text, props, need): return name, (f, {'name': name, 'description': text, 'inputSchema': {'type': 'object', 'properties': props, 'required': need}})
TOOLS = dict([
 tool('ada_calc', t_calc, 'Ада считает ТОЧНО. Используй для ЛЮБОЙ арифметики вместо счёта в уме: дроби, большие числа, степени, корни, проценты, простые числа. Функции: ' + ', '.join(FN), {'выражение': S('например 17/3 + 2**50, factor(360360), is_prime(97), sqrt(2)')}, ['выражение']),
 tool('ada_sequence', t_seq, 'Ада находит закон числового ряда и продолжает его. Честно говорит, если закона нет.', {'числа': {'type': 'array', 'items': {'type': 'number'}, 'description': 'ряд чисел по порядку, не меньше 4'}, 'сколько': {'type': 'integer', 'description': 'сколько следующих чисел дать, по умолчанию 3'}}, ['числа']),
 tool('ada_table', t_table, 'Ада находит формулу по таблице измерений (физика, химия и так далее) и говорит, какие величины не влияют.', {'столбцы': {'type': 'object', 'description': 'имя величины → список чисел, все списки одной длины', 'additionalProperties': {'type': 'array', 'items': {'type': 'number'}}}, 'искомое': S('имя столбца, который надо выразить через остальные')}, ['столбцы', 'искомое']),
 tool('ada_solve', t_solve, 'Ада решает уравнения: системы линейных точно, одно любое уравнение с одним неизвестным — корни. Умножение писать знаком *.', {'уравнения': {'type': 'array', 'items': {'type': 'string'}, 'description': 'например ["2*x + y = 5", "x - y = 1"]'}}, ['уравнения']),
 tool('ada_logic', t_logic, 'Ада решает логические задачи полным перебором и говорит, что следует наверняка.', {'утверждения': {'type': 'array', 'items': {'type': 'string'}, 'description': 'например ["A => B", "not B or C", "A"]'}}, ['утверждения']),
 tool('files_list', t_list, 'Показать файлы в рабочей папке.', {'папка': S('вложенная папка или пусто')}, []),
 tool('files_read', t_read, 'Прочитать текстовый файл из рабочей папки.', {'файл': S('имя файла')}, ['файл']),
 tool('files_write', t_write, 'Записать текстовый файл или программу в рабочую папку. Старый вариант сохраняется.', {'файл': S('имя файла'), 'текст': S('полное содержимое')}, ['файл', 'текст'])]
 + ([tool('python_run', t_run, 'Запустить программу .py из рабочей папки и получить то, что она напечатала (до 60 секунд).', {'файл': S('имя файла .py'), 'вход': S('что подать программе на вход, можно пусто')}, ['файл'])] if CODE else []))
def answer(m):
    k, p = m.get('method'), m.get('params') or {}
    if k == 'initialize': return {'protocolVersion': p.get('protocolVersion', '2025-06-18'), 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'ada', 'version': '1.0'}}
    if k == 'ping': return {}
    if k == 'tools/list': return {'tools': [d for _, d in TOOLS.values()]}
    if k == 'tools/call':
        if p.get('name') not in TOOLS: raise KeyError('нет такого инструмента')
        try: t, bad = TOOLS[p['name']][0](**(p.get('arguments') or {})), False
        except RecursionError: t, bad = 'Слишком сложная запись.', True
        except Exception as e: t, bad = f'Ошибка: {e}', True
        return {'content': [{'type': 'text', 'text': t}], 'isError': bad}
    raise KeyError('не знаю такой команды')
def main():
    os.makedirs(WORK, exist_ok=True)
    if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
    for l in sys.stdin.buffer:
        if not l.strip(): continue
        try: m = json.loads(l)
        except ValueError: continue
        if 'id' not in m: continue
        try: r = {'result': answer(m)}
        except KeyError as e: r = {'error': {'code': -32601, 'message': str(e)}}
        sys.stdout.buffer.write(json.dumps({'jsonrpc': '2.0', 'id': m['id'], **r}, ensure_ascii=False).encode() + b'\n'); sys.stdout.buffer.flush()
if __name__ == '__main__': main()
