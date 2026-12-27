# ЗАКОНЫ ПРИРОДЫ для АДА: физика, химия, биология. Не перечень всех законов (это невозможно),
# а ПРАВИЛЬНО ПОДОБРАННЫЕ СЕМЕЙСТВА, из которых складывается большая часть учебных законов:
#  1) Степенной закон по РАЗМЕРНОСТЯМ: y = k·x1^p1·x2^p2·…; показатели подбираются так, чтобы сошлись
#     единицы (кг, м, с, А, К, моль) — это отсекает почти все неверные варианты ещё до счёта.
#  2) Сдвиг + степень: y = a + b·x^p (например, путь при старте с места и разгоне, длина при нагреве).
#  3) Экспонента: y = A·e^(b·x) и y = A·e^(b/x) (распад, рост бактерий, Аррениус).
#  4) Целые отношения: числа в пропорции 3:1, 9:3:3:1 … с проверкой хи-квадрат (генетика Менделя).
# Каждая задача: видимые измерения (по ним ищем) и скрытые (по ним Ядро проверяет). Ошибка до 3%.
import math, itertools, json, time
DIM = ['кг', 'м', 'с', 'А', 'К', 'моль']
def dims(**kw): return tuple(kw.get(d, 0) for d in DIM)
EXP = [x / 2 for x in range(-8, 9)]   # показатели −4 … 4 с шагом ½ (Стефан–Больцман: T⁴)
TOL = 0.03
def fit_k(rows, ps, names):
    ks = [r['y'] / math.prod(r[n]**p for n, p in zip(names, ps)) for r in rows]
    return sorted(ks)[len(ks) // 2]
def err(rows, f): return max(abs(f(r) - r['y']) / abs(r['y']) for r in rows)
def dim_law(task):
    names = list(task['переменные']); D = [task['переменные'][n] for n in names]; target = task['ответ_единицы']
    best = None
    for ps in itertools.product(EXP, repeat=len(names)):
        if any(abs(sum(p * d[i] for p, d in zip(ps, D)) - target[i]) > 1e-9 for i in range(len(DIM))): continue
        k = fit_k(task['видимые'], ps, names)
        f = lambda r, k=k, ps=ps: k * math.prod(r[n]**p for n, p in zip(names, ps))
        e = err(task['видимые'], f)
        if e < TOL and (best is None or sum(abs(p) for p in ps) < best[3]): best = ('размерности', f, f'y = {k:.4g}·' + '·'.join(f'{n}^{p:g}' for n, p in zip(names, ps) if p), sum(abs(p) for p in ps))
    return best
def shift_law(task):
    if len(task['переменные']) != 1: return None
    n = list(task['переменные'])[0]; rows = task['видимые']; best = None
    for p in [x / 2 for x in range(1, 7)]:
        xs = [r[n]**p for r in rows]; ys = [r['y'] for r in rows]; m = len(xs)
        mx, my = sum(xs) / m, sum(ys) / m; sxx = sum((x - mx)**2 for x in xs)
        if sxx == 0: continue
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx; a = my - b * mx
        f = lambda r, a=a, b=b, p=p: a + b * r[n]**p
        if err(rows, f) < TOL: return ('сдвиг+степень', f, f'y = {a:.4g} + {b:.4g}·{n}^{p:g}', 2)
    return best
def power_law(task):
    """Степень без единиц: y = k·x^p, p с шагом ¼ (в биологии законы часто «четвертные»: Клайбер, ¾)."""
    if len(task['переменные']) != 1: return None
    n = list(task['переменные'])[0]; rows = task['видимые']
    xs = [math.log(r[n]) for r in rows]; ys = [math.log(r['y']) for r in rows]; m = len(xs)
    mx, my = sum(xs) / m, sum(ys) / m; b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx)**2 for x in xs)
    p = round(b * 4) / 4; k = math.exp(my - p * mx)
    f = lambda r, k=k, p=p: k * r[n]**p
    return ('степень', f, f'y = {k:.4g}·{n}^{p:g}', 2) if err(rows, f) < TOL else None
def exp_law(task):
    if len(task['переменные']) != 1: return None
    n = list(task['переменные'])[0]; rows = task['видимые']
    for kind, g in (('e^(b·x)', lambda x: x), ('e^(b/x)', lambda x: 1 / x)):
        xs = [g(r[n]) for r in rows]; ys = [math.log(r['y']) for r in rows]; m = len(xs)
        mx, my = sum(xs) / m, sum(ys) / m; sxx = sum((x - mx)**2 for x in xs)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx; A = math.exp(my - b * mx)
        f = lambda r, A=A, b=b, g=g: A * math.exp(b * g(r[n]))
        if err(rows, f) < TOL: return ('экспонента', f, f'y = {A:.4g}·{kind.replace("b", f"{b:.4g}").replace("x", n)}', 2)
    return None
CRIT = {1: 3.84, 2: 5.99, 3: 7.81, 4: 9.49}
def ratio_law(task):
    c = task['счёт']; k = len(c); tot = sum(c); best = None
    for r in itertools.product(range(1, 10), repeat=k):
        if math.gcd(*r) != 1: continue
        exp_ = [tot * x / sum(r) for x in r]; chi = sum((o - e)**2 / e for o, e in zip(c, exp_))
        score = chi + sum(r) / 4          # хорошо объясняет И просто (одна простота без качества дала 6:2:2:1)
        if chi < CRIT[k - 1] and (best is None or score < best[1]): best = (r, score, chi)
    return best
def solve(task):
    if 'счёт' in task:
        r = ratio_law(task)
        return ('отношение', ':'.join(map(str, r[0])) + f'  (хи-квадрат {r[2]:.2f} < {CRIT[len(r[0]) - 1]}, отличие случайно)', True) if r else None
    for method in (dim_law, shift_law, exp_law, power_law):
        if method == dim_law and 'ответ_единицы' not in task: continue
        r = method(task)
        if r:
            ok = err(task['скрытые'], r[1]) < TOL   # Ядро: скрытые измерения
            return (r[0], r[2], ok)
    return None
g, G, R, kB = 9.81, 6.674e-11, 8.314, 1.380649e-23
def T(rows, f, keys):
    out = []
    for r in rows:
        d = dict(zip(keys, r)); d['y'] = f(d); out.append(d)
    return out
TASKS = [
 ('физика', 'маятник: период от длины (g дано)', {'переменные': {'L': dims(м=1), 'g': dims(м=1, с=-2)}, 'ответ_единицы': dims(с=1),
   'видимые': T([(0.25, g), (0.5, g), (1, g)], lambda d: 2 * math.pi * math.sqrt(d['L'] / d['g']), ['L', 'g']),
   'скрытые': T([(2, g), (4, 1.62)], lambda d: 2 * math.pi * math.sqrt(d['L'] / d['g']), ['L', 'g'])}),
 ('физика', 'всемирное тяготение: сила от масс и расстояния (G дано)', {'переменные': {'m1': dims(кг=1), 'm2': dims(кг=1), 'r': dims(м=1), 'G': dims(кг=-1, м=3, с=-2)},
   'ответ_единицы': dims(кг=1, м=1, с=-2),
   'видимые': T([(5.97e24, 70, 6.37e6, G), (7.35e22, 70, 1.74e6, G), (1.99e30, 5.97e24, 1.5e11, G), (5.97e24, 7.35e22, 3.84e8, G)], lambda d: d['G'] * d['m1'] * d['m2'] / d['r']**2, ['m1', 'm2', 'r', 'G']),
   'скрытые': T([(1.9e27, 1000, 7.0e7, G)], lambda d: d['G'] * d['m1'] * d['m2'] / d['r']**2, ['m1', 'm2', 'r', 'G'])}),
 ('физика', 'кинетическая энергия от массы и скорости', {'переменные': {'m': dims(кг=1), 'v': dims(м=1, с=-1)}, 'ответ_единицы': dims(кг=1, м=2, с=-2),
   'видимые': T([(1, 2), (2, 3), (70, 10)], lambda d: d['m'] * d['v']**2 / 2, ['m', 'v']), 'скрытые': T([(1500, 27)], lambda d: d['m'] * d['v']**2 / 2, ['m', 'v'])}),
 ('физика', 'закон Ома: напряжение от тока и сопротивления', {'переменные': {'I': dims(А=1), 'Rs': dims(кг=1, м=2, с=-3, А=-2)}, 'ответ_единицы': dims(кг=1, м=2, с=-3, А=-1),
   'видимые': T([(0.5, 10), (2, 4.7), (0.1, 220)], lambda d: d['I'] * d['Rs'], ['I', 'Rs']), 'скрытые': T([(3, 33)], lambda d: d['I'] * d['Rs'], ['I', 'Rs'])}),
 ('физика', 'путь при разгоне со стартом 5 м: s(t), a = 2 м/с²', {'переменные': {'t': dims(с=1)},
   'видимые': T([(0,), (1,), (2,), (3,)], lambda d: 5 + d['t']**2, ['t']), 'скрытые': T([(5,), (8,)], lambda d: 5 + d['t']**2, ['t'])}),
 ('физика', 'радиоактивный распад углерода-14: доля от времени (лет)', {'переменные': {'t': dims(с=1)},
   'видимые': T([(0,), (2000,), (5730,), (8000,)], lambda d: 0.5**(d['t'] / 5730), ['t']), 'скрытые': T([(11460,), (20000,)], lambda d: 0.5**(d['t'] / 5730), ['t'])}),
 ('химия', 'идеальный газ: давление от молей, температуры, объёма (R дано)', {'переменные': {'n': dims(моль=1), 'Tк': dims(К=1), 'V': dims(м=3), 'R': dims(кг=1, м=2, с=-2, К=-1, моль=-1)},
   'ответ_единицы': dims(кг=1, м=-1, с=-2),
   'видимые': T([(1, 273, 0.0224, R), (2, 300, 0.05, R), (0.5, 350, 0.01, R)], lambda d: d['n'] * d['R'] * d['Tк'] / d['V'], ['n', 'Tк', 'V', 'R']),
   'скрытые': T([(3, 400, 0.1, R)], lambda d: d['n'] * d['R'] * d['Tк'] / d['V'], ['n', 'Tк', 'V', 'R'])}),
 ('химия', 'Аррениус: скорость реакции от температуры (Ea = 50 кДж/моль)', {'переменные': {'Tк': dims(К=1)},
   'видимые': T([(280,), (300,), (320,)], lambda d: 1e9 * math.exp(-50000 / (R * d['Tк'])), ['Tк']), 'скрытые': T([(350,), (400,)], lambda d: 1e9 * math.exp(-50000 / (R * d['Tк'])), ['Tк'])}),
 ('биология', 'закон Клайбера: обмен веществ (Вт) от массы животного (кг)', {'переменные': {'M': dims(кг=1)},
   'видимые': T([(0.02,), (0.3,), (3,), (70,)], lambda d: 3.4 * d['M']**0.75, ['M']), 'скрытые': T([(600,), (4000,)], lambda d: 3.4 * d['M']**0.75, ['M'])}),
 ('биология', 'рост бактерий: число клеток от времени (мин), деление каждые 20 мин', {'переменные': {'t': dims(с=1)},
   'видимые': T([(0,), (20,), (40,), (60,)], lambda d: 1000 * 2**(d['t'] / 20), ['t']), 'скрытые': T([(120,), (200,)], lambda d: 1000 * 2**(d['t'] / 20), ['t'])}),
 ('биология', 'Мендель, настоящие данные: гладкие и морщинистые горошины', {'счёт': [5474, 1850]}),
 ('биология', 'Мендель, настоящие данные: два признака (4 вида горошин)', {'счёт': [315, 108, 101, 32]}),
 ('биология', 'Мендель, настоящие данные: жёлтые и зелёные', {'счёт': [6022, 2001]}),
]
if __name__ == '__main__':
    t0 = time.time(); ok = 0
    for area, name, task in TASKS:
        r = solve(task)
        if r and r[2]: ok += 1; print(f'✔ [{area}] {name}\n     {r[0]}: {r[1]}')
        elif r: print(f'✘ [{area}] {name}: закон найден, но Ядро не приняло (скрытые измерения не сошлись)')
        else: print(f'✘ [{area}] {name}: закона в этих семействах нет — исход 4')
    print(f'\nИтого {ok}/{len(TASKS)} за {time.time()-t0:.1f} с')
