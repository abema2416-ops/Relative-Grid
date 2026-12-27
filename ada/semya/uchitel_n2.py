# УЧИТЕЛЬ НА n ШАГОВ, РАСШИРЕННЫЙ. Больше возможностей:
#  • шаги: вычесть k·предыдущее (k от −4 до 4) ИЛИ сразу два предыдущих: a·a(n−1) + b·a(n−2) (a, b от −3 до 3)
#    — так ловятся «иррациональные» законы вроде Фибоначчи и Пелля;
#  • кирпичи остатка: n, числа 0…4 и −1; действия + − · ^ и новые: целое деление ÷ и остаток mod;
#  • поиск остатка по «отпечатку» (таблица значений) — мгновенно, а не перебором;
#  • глубина: суммарный порядок шагов до 8, сначала короткие цепочки; видимые числа добавляются сами, по одному.
import sys, time, json, itertools
sys.argv = sys.argv[:1]
import obuchenie as O
O.OPS['÷'] = lambda x, y: x // y if y != 0 and x % y == 0 else None
O.OPS['mod'] = lambda x, y: x % y if y > 0 else None
STEPS = [(k,) for k in range(-4, 5) if k] + [(a, b) for a in range(-3, 4) for b in range(-3, 4) if b and not (a == 0 and b == 1)]
LEAVES = ['n', '0', '1', '2', '3', '4', '-1']
NMAX = 16
def ev(e, n):
    if isinstance(e, str): return n if e == 'n' else int(e)
    x, y = ev(e[1], n), ev(e[2], n)
    return None if x is None or y is None else O.OPS[e[0]](x, y)
def build_expl():
    lvl = {1: LEAVES[:]}; table = {}
    for s in (3, 5):
        lvl[s] = []; seen = set()
        for ls in range(1, s - 1, 2):
            for x in lvl[ls]:
                for y in lvl[s - 1 - ls]:
                    for op in O.OPS:
                        e = (op, x, y)
                        try: v = tuple(ev(e, n) for n in range(NMAX))
                        except Exception: continue
                        if None in v or v in seen: continue
                        seen.add(v); lvl[s].append(e)
    return [e for s in (1, 3, 5) for e in lvl[s]]
EXPL = build_expl()
VALS = []
for e in EXPL:
    try: VALS.append((e, tuple(ev(e, n) for n in range(NMAX))))
    except Exception: pass
_finger = {}
def fit(r, pts):
    key = (pts[0], pts[-1])
    if key not in _finger:
        d = {}
        for e, v in VALS:
            if None not in v[pts[0]:pts[-1] + 1]: d.setdefault(v[pts[0]:pts[-1] + 1], e)
        _finger[key] = d
    return _finger[key].get(tuple(r[p] for p in pts))
def poly(steps):   # перемножаем (1 − a E − b E²) …
    c = [1]
    for st in steps:
        f = [1] + [-x for x in st]
        out = [0] * (len(c) + len(f) - 1)
        for i, x in enumerate(c):
            for j, y in enumerate(f): out[i + j] += x * y
        c = out
    return c
def apply(c, seq, seen):
    d = len(c) - 1
    return [None] * d + [sum(c[j] * seq[i - j] for j in range(d + 1)) for i in range(d, seen)]
def build(c, R):
    e = None if R == '0' else R
    for j in range(1, len(c)):
        if c[j] == 0: continue
        t = f'A{j}' if c[j] == -1 else ('·', f'A{j}', str(-c[j]))
        e = t if e is None else ('+', e, t)
    return e if e is not None else '0'
def teach(seq, seen, maxorder=3):
    tried = 0
    for order in range(0, maxorder + 1):
        if seen - order < 3: return None, tried
        combos = [()] if order == 0 else []
        if order:
            for m in range(1, order + 1):
                for cs in itertools.combinations_with_replacement(range(len(STEPS)), m):
                    if sum(len(STEPS[i]) for i in cs) == order: combos.append(tuple(STEPS[i] for i in cs))
        for steps in combos:
            tried += 1
            c = poly(steps)
            if len(c) - 1 > 9: continue
            r = apply(c, seq, seen); R = fit(r, list(range(len(c) - 1, seen)))
            if R is None: continue
            # письмо калибровщика: параметров должно быть меньше, чем видимых чисел (иначе это подгонка)
            nl = lambda x: 1 if isinstance(x, str) else nl(x[1]) + nl(x[2])
            if len(c) - 1 + nl(R) >= seen: continue
            e = build(c, R); O.SEEN = seen
            try:
                if O.holds(e, seq, {}): return (e, steps, R, c), tried
            except Exception: pass
    return None, tried
from fractions import Fraction as Fr
def bm(x):
    """Берлекэмп–Мэсси над дробями: самый короткий закон a(n) = c1·a(n−1)+…+cd·a(n−d) — шагов сколько угодно."""
    x = [Fr(v) for v in x]; C, B = [Fr(1)], [Fr(1)]; L, m, b = 0, 1, Fr(1)
    for i in range(len(x)):
        d = x[i] + sum(C[j] * x[i - j] for j in range(1, L + 1))
        if d == 0: m += 1; continue
        T = C[:]; coef = d / b; C = C + [Fr(0)] * (len(B) + m - len(C))
        for j in range(len(B)): C[j + m] -= coef * B[j]
        if 2 * L <= i: L, B, b, m = i + 1 - L, T, d, 1
        else: m += 1
    return [-c for c in C[1:L + 1]]
def teach_any(seq, seen):
    """Глубокий путь: закон любого порядка d (нужно ≥ 2d+2 видимых чисел), проверка на невиданных."""
    c = bm(seq[:seen]); d = len(c)
    if 2 * d + 2 > seen or any(x.denominator != 1 for x in c): return None
    a = list(seq[:seen])
    for n in range(seen, len(seq)): a.append(sum(int(c[j]) * a[n - 1 - j] for j in range(d)))
    return [int(v) for v in c] if a == list(seq) else None
F = lambda f, i, N=20: O.rec_seq(f, i, N)
TEST = {
 'Фибоначчи': F(lambda a: a[-1] + a[-2], [0, 1]), 'Пелль': F(lambda a: 2 * a[-1] + a[-2], [0, 1]),
 'Фибоначчи + n': [x + n for n, x in enumerate(F(lambda a: a[-1] + a[-2], [0, 1]))],
 'Фибоначчи·2ⁿ': [x * 2**n for n, x in enumerate(F(lambda a: a[-1] + a[-2], [0, 1]))],
 'Пелль + 3ⁿ': [x + 3**n for n, x in enumerate(F(lambda a: 2 * a[-1] + a[-2], [0, 1]))],
 'n·2ⁿ+1': [n * 2**n + 1 for n in range(20)], '2ⁿ+3ⁿ+n': [2**n + 3**n + n for n in range(20)],
 'n³·2ⁿ': [n**3 * 2**n for n in range(20)], 'n⁴+n': [n**4 + n for n in range(20)], '(−1)ⁿ·n²': [(-1)**n * n * n for n in range(20)],
 'n mod 3': [n % 3 for n in range(20)], 'n·(n mod 2)': [n * (n % 2) for n in range(20)],
 '4ⁿ−n·2ⁿ': [4**n - n * 2**n for n in range(20)],
 'n⁶+5ⁿ·n (порядок 9)': [n**6 + 5**n * n for n in range(30)], 'Трибоначчи·n': [x * n for n, x in enumerate(F(lambda a: a[-1] + a[-2] + a[-3], [0, 0, 1], 30))],
 'Каталан (не линейный — честная проверка)': [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796, 58786, 208012, 742900, 2674440, 9694845, 35357670, 129644790, 477638700, 1767263190],
}
if __name__ == '__main__':
    print(f'Шагов-заготовок: {len(STEPS)}, кирпичей остатка: {len(EXPL)}, действий: {len(O.OPS)}\n')
    out = {}; T0 = time.time()
    for name, seq in TEST.items():
        t0 = time.time(); res = None; tried = 0
        for seen in range(6, 14):
            res, t = teach(seq, seen); tried += t
            if res: break
        if not res:
            for seen in range(6, len(seq) - 3):
                cc = teach_any(seq, seen)
                if cc:
                    law = ' + '.join(f'{k}·a(n−{j+1})' for j, k in enumerate(cc) if k)
                    print(f'✔ {name}: глубокий путь, {len(cc)} шагов: a(n) = {law}; видел {seen}, проверено на {len(seq)-seen} невиданных ({time.time()-t0:.1f} с)')
                    out[name] = {'шагов': len(cc), 'закон': cc, 'видел': seen}; break
            else:
                print(f'✘ {name}: не решил ни коротким, ни глубоким путём — угадывать запрещено'); out[name] = None
            continue
        if res:
            e, steps, R, c = res
            st = ' · '.join(f'(вычти {s[0]}·пред.)' if len(s) == 1 else f'(вычти {s[0]}·пред. и {s[1]}·предпред.)' for s in steps) or 'без шагов'
            print(f'✔ {name}: {st}; остаток = {O.show(R)}; видел {seen}, проверено на {len(seq)-seen} невиданных ({time.time()-t0:.1f} с)')
            out[name] = {'шаги': steps, 'остаток': O.show(R), 'видел': seen, 'формула': O.show(e)}
    print(f'\nИтого {sum(v is not None for v in out.values())}/{len(TEST)} за {time.time()-T0:.0f} с')
    json.dump(out, open('учитель_n2.json', 'w'), ensure_ascii=False, indent=1, default=str)
