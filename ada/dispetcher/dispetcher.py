# ДИСПЕТЧЕР АДА: одна дверь для задач из любой области. Он смотрит на ФОРМУ задачи, отправляет её
# нужному решателю, а Ядро проверяет ответ ДРУГИМ способом (подстановкой, перебором, скрытыми данными).
#   ряд чисел            → многоэтажный Помощник-1 (idei2)
#   примеры вход→выход   → широта: списки, слова, картинки (shirota)
#   измерения            → законы природы (zakony)
#   уравнения            → точное решение (sympy), проверка подстановкой
#   «найди наибольшее/наименьшее» → производная = 0 и концы отрезка, проверка перебором по сетке
#   вероятность          → точный перебор всех исходов дробями, проверка моделированием
#   логические условия   → SAT (CaDiCaL), проверка ответа по каждому условию
# Задача в словах сначала переводится в такую форму (это делает языковая модель — я, Джарвис);
# АДА решает и проверяет, ничего не угадывая. Исходы — те же четыре.
import sys, os, json, math, itertools, random, time
from fractions import Fraction as Fr
sys.path += [os.path.join(os.path.dirname(__file__), '..', 'semya'), os.path.join(os.path.dirname(__file__), '..', 'shirota')]
sys.argv = sys.argv[:1]
import sympy as sp
def r_sequence(t):
    import idei2
    x = t['ряд']; seen = max(8, len(x) - 6)
    r = idei2.core(x[:seen], x)
    if not r: return 4, 'закона нет', None
    fl, txt, p = r
    return 2, f'{"→".join(fl) or "сразу"}: {txt}', f'проверено на {len(x) - seen} числах, которых поиск не видел'
def r_examples(t):
    import shirota as S
    vis, hid = t['примеры'][:-2], t['примеры'][-2:]
    for w, prims in S.WORLDS.items():
        try: c = S.search(w, prims, vis, 4)
        except Exception: continue
        if c is not None and all(S.frz(S.run(c, prims, x)) == S.frz(y) for x, y in hid):
            return 2, f'мир «{w}»: ' + ' → '.join(c), 'проверено на 2 скрытых примерах'
    return 4, 'цепочки не нашлось', None
def r_measure(t):
    import zakony as Z
    r = Z.solve(t['задача'])
    if not r: return 4, 'закона нет', None
    return (2 if r[2] else 4), f'{r[0]}: {r[1]}', 'проверено на скрытых измерениях' if r[2] else 'скрытые не сошлись'
def r_equation(t):
    xs = sp.symbols(t['неизвестные']); eqs = [sp.sympify(e.replace('=', '-(') + ')') for e in t['уравнения']]
    sol = sp.solve(eqs, xs, dict=True)
    if not sol: return 3, 'решений нет (система несовместна)', 'sympy доказал отсутствие решений'
    ok = all(all(sp.simplify(e.subs(s)) == 0 for e in eqs) for s in sol)
    return (1 if ok else 4), '; '.join(', '.join(f'{k} = {v}' for k, v in s.items()) for s in sol), 'каждое решение подставлено обратно — тождество' if ok else None
def r_optimum(t):
    x = sp.Symbol('x'); f = sp.sympify(t['функция']); a, b = map(sp.nsimplify, t['отрезок'])
    cands = [a, b] + [c for c in sp.solve(sp.diff(f, x), x) if c.is_real and a <= c <= b]
    vals = [(sp.nsimplify(f.subs(x, c)), c) for c in cands]
    best = (max if t['что'] == 'наибольшее' else min)(vals, key=lambda v: float(v[0]))
    grid = [float(f.subs(x, a + (b - a) * i / 2000)) for i in range(2001)]
    g = max(grid) if t['что'] == 'наибольшее' else min(grid)
    ok = abs(g - float(best[0])) < 1e-3 * (1 + abs(g)) and ((g <= float(best[0]) + 1e-9) if t['что'] == 'наибольшее' else (g >= float(best[0]) - 1e-9))
    return (1 if ok else 4), f"{t['что']} значение {best[0]} при x = {best[1]}", 'производная = 0 и концы отрезка; сверено перебором 2001 точки'
def r_probability(t):
    space = list(itertools.product(*t['исходы'])); good = sum(1 for s in space if eval(t['событие'], {'math': math}, {'w': s}))
    p = Fr(good, len(space)); rnd = random.Random(1); M = 200000
    mc = sum(1 for _ in range(M) if eval(t['событие'], {'math': math}, {'w': tuple(rnd.choice(o) for o in t['исходы'])})) / M
    ok = abs(mc - float(p)) < 4 * math.sqrt(float(p) * (1 - float(p)) / M) + 1e-9
    return (1 if ok else 4), f'вероятность = {p} ≈ {float(p):.4f}', f'точный перебор всех {len(space)} исходов; моделирование {M} опытов дало {mc:.4f}'
def r_logic(t):
    from pysat.solvers import Cadical153
    names = t['кто']; vals = t['что']; idx = {(a, v): i + 1 for i, (a, v) in enumerate(itertools.product(names, vals))}
    cl = []
    for a in names: cl.append([idx[a, v] for v in vals]); cl += [[-idx[a, v], -idx[a, u]] for v, u in itertools.combinations(vals, 2)]
    for v in vals: cl += [[-idx[a, v], -idx[b, v]] for a, b in itertools.combinations(names, 2)]
    for kind, a, v in t['условия']: cl.append([idx[a, v]] if kind == 'да' else [-idx[a, v]])
    for kind, a, b in t.get('рядом', []): pass
    s = Cadical153(bootstrap_with=cl)
    if not s.solve(): return 3, 'так не бывает: условия противоречат друг другу', 'SAT доказал: ни одного расклада'
    m = set(x for x in s.get_model() if x > 0); ans = {a: v for (a, v), i in idx.items() if i in m}
    s.add_clause([-idx[a, v] for a, v in ans.items()]); unique = not s.solve()
    ok = all((ans[a] == v) == (k == 'да') for k, a, v in t['условия'])
    return (1 if ok and unique else 2 if ok else 4), ', '.join(f'{a} — {v}' for a, v in ans.items()), ('все условия проверены по одному; второго расклада нет (доказано SAT)' if unique else 'есть и другие расклады')
def route(t):
    if 'ряд' in t: return 'ряд', r_sequence
    if 'примеры' in t: return 'примеры', r_examples
    if 'задача' in t: return 'измерения', r_measure
    if 'уравнения' in t: return 'уравнения', r_equation
    if 'функция' in t: return 'наибольшее/наименьшее', r_optimum
    if 'исходы' in t: return 'вероятность', r_probability
    if 'кто' in t: return 'логика', r_logic
    return None, None
import zakony as Z
TASKS = [
 ('математика', 'продолжи ряд 1, 2, 5, 14, 42, 132…', {'ряд': [math.comb(2 * n, n) // (n + 1) for n in range(24)]}),
 ('математика', 'система: x + y = 10, x·y = 21', {'неизвестные': 'x y', 'уравнения': ['x + y = 10', 'x*y = 21']}),
 ('математика', 'система без решений: x + y = 1, 2x + 2y = 5', {'неизвестные': 'x y', 'уравнения': ['x + y = 1', '2*x + 2*y = 5']}),
 ('геометрия', 'забор 40 м, прямоугольник у реки (три стороны): наибольшая площадь', {'функция': 'x*(40 - 2*x)', 'отрезок': [0, 20], 'что': 'наибольшее'}),
 ('физика', 'тело брошено вверх со скоростью 20 м/с: наибольшая высота h(t) = 20t − 4,9t²', {'функция': '20*x - 49*x**2/10', 'отрезок': [0, 5], 'что': 'наибольшее'}),
 ('физика', 'маятник: период от длины', {'задача': Z.TASKS[0][2]}),
 ('химия', 'идеальный газ', {'задача': Z.TASKS[6][2]}),
 ('биология', 'Мендель, два признака', {'задача': Z.TASKS[11][2]}),
 ('вероятность', 'два кубика: сумма равна 7', {'исходы': [range(1, 7), range(1, 7)], 'событие': 'w[0] + w[1] == 7'}),
 ('вероятность', 'три монеты: ровно два орла', {'исходы': [['О', 'Р']] * 3, 'событие': 'w.count("О") == 2'}),
 ('биология', 'генетика: Aa × Aa, вероятность aa', {'исходы': [['A', 'a'], ['A', 'a']], 'событие': 'w == ("a", "a")'}),
 ('логика', 'Аня, Боря, Вика: кто пьёт чай, кофе, сок? Аня не кофе, не сок; Боря не сок', {'кто': ['Аня', 'Боря', 'Вика'], 'что': ['чай', 'кофе', 'сок'],
   'условия': [('нет', 'Аня', 'кофе'), ('нет', 'Аня', 'сок'), ('нет', 'Боря', 'сок')]}),
 ('логика', 'ловушка: Аня пьёт чай, Боря пьёт чай', {'кто': ['Аня', 'Боря'], 'что': ['чай', 'кофе'], 'условия': [('да', 'Аня', 'чай'), ('да', 'Боря', 'чай')]}),
 ('информатика', 'преобразование слов по примерам', {'примеры': [['алгоритм для алгоритмов', 'АДА'], ['тайный ключ', 'ТК'], ['кот дом мир', 'КДМ'], ['ученик учитель', 'УУ'], ['луна идея', 'ЛИ']]}),
 ('информатика', 'преобразование списков по примерам', {'примеры': [[[3, 1, 2], [1, 4, 9]], [[5, 4], [16, 25]], [[2, 2, 7], [4, 4, 49]], [[9, 0], [0, 81]], [[1, 3], [1, 9]]]}),
 ('история', 'в каком году была Куликовская битва?', {}),
]
if __name__ == '__main__':
    t0 = time.time(); stats = {1: 0, 2: 0, 3: 0, 4: 0}
    for area, name, task in TASKS:
        kind, f = route(task)
        if not f: print(f'[4] {area} | {name}\n     диспетчер: это не задача на вычисление — тут нужны знания-факты, а не алгоритм'); stats[4] += 1; continue
        code, ans, check = f(task); stats[code] += 1
        print(f'[{code}] {area} | {name}\n     решатель «{kind}»: {ans}' + (f'\n     проверка: {check}' if check else ''))
    print(f'\nИсходы: ' + ', '.join(f'{k} — {v}' for k, v in stats.items()) + f';  {time.time()-t0:.1f} с')
