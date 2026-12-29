# Физический мини-мир Ады: она ставит опыты, получает числа (с шумом приборов), сама выводит закон
# в виде формулы, проверяет его на болванке — на НОВЫХ опытах, которых не видела, — и только тогда
# записывает в тетрадь законов. Подсказок о виде закона нет: формулу она ищет перебором выражений
# (символьная регрессия) и выбирает самую короткую, которая объясняет данные (бритва Оккама).
import math, random, json, itertools, os, sys
import numpy as np

R = random.Random(7)
G = 9.81

# ---------- опыты: мир знает законы, Ада — нет ----------
def opyt_padenie(n=40):
    """Тело падает с высоты h0; меряем высоту в момент t."""
    rows = []
    for _ in range(n):
        h0 = R.uniform(20, 200); t = R.uniform(0, math.sqrt(2*h0/G)*0.95)
        rows.append({'h0': h0, 't': t, 'h': (h0 - G*t*t/2)*(1+R.gauss(0, 0.002))})
    return rows, 'h'

def opyt_mayatnik(n=40):
    """Маятник длины L; меряем период T (масса m не должна войти в закон)."""
    rows = []
    for _ in range(n):
        L = R.uniform(0.2, 5); m = R.uniform(0.1, 10)
        rows.append({'L': L, 'm': m, 'T': 2*math.pi*math.sqrt(L/G)*(1+R.gauss(0, 0.002))})
    return rows, 'T'

def opyt_pruzhina(n=40):
    """Пружина жёсткости k растянута на x; меряем силу F."""
    rows = []
    for _ in range(n):
        k = R.uniform(10, 500); x = R.uniform(0.01, 0.5)
        rows.append({'k': k, 'x': x, 'F': k*x*(1+R.gauss(0, 0.002))})
    return rows, 'F'

def opyt_planety(n=30):
    """Планета на орбите радиуса a; меряем период обращения T (закон Кеплера)."""
    rows = []
    for _ in range(n):
        a = R.uniform(0.3, 40); rows.append({'a': a, 'T': a**1.5*(1+R.gauss(0, 0.002))})
    return rows, 'T'

def opyt_tyagotenie(n=40):
    """Две массы m1, m2 на расстоянии r; меряем силу притяжения F (в своих единицах, G=1)."""
    rows = []
    for _ in range(n):
        m1 = R.uniform(1, 100); m2 = R.uniform(1, 100); r = R.uniform(1, 20)
        rows.append({'m1': m1, 'm2': m2, 'r': r, 'F': m1*m2/r**2*(1+R.gauss(0, 0.002))})
    return rows, 'F'

def opyt_kinetika(n=40):
    """Тело массы m со скоростью v; меряем его энергию E."""
    rows = []
    for _ in range(n):
        m = R.uniform(0.1, 50); v = R.uniform(0.5, 30)
        rows.append({'m': m, 'v': v, 'E': m*v*v/2*(1+R.gauss(0, 0.002))})
    return rows, 'E'

def opyt_brosok(n=40):
    """Камень брошен со скоростью v под углом a (в градусах); меряем дальность D."""
    rows = []
    for _ in range(n):
        v = R.uniform(2, 40); a = R.uniform(10, 80)
        rows.append({'v': v, 'a': a, 'D': v*v*math.sin(2*math.radians(a))/G*(1+R.gauss(0, 0.002))})
    return rows, 'D'

def opyt_shum(n=40):
    """Контроль: величина Q не зависит ни от чего — закона нет, Ада не должна его выдумать."""
    return [{'x': R.uniform(1, 10), 'y': R.uniform(1, 10), 'Q': R.uniform(1, 100)} for _ in range(n)], 'Q'

OPYTY = {'падение тела': opyt_padenie, 'маятник': opyt_mayatnik, 'пружина': opyt_pruzhina,
         'планеты': opyt_planety, 'тяготение': opyt_tyagotenie, 'энергия движения': opyt_kinetika, 'бросок под углом': opyt_brosok, 'контроль: закона нет': opyt_shum}

# ---------- поиск формулы ----------
def terms(vars_):
    """Кирпичи формулы: степени переменных, их произведения, функции угла."""
    T = {}
    for v in vars_:
        for p in (-2, -1, -0.5, 0.5, 1, 1.5, 2, 3):
            T[f'{v}^{p:g}' if p != 1 else v] = (lambda v, p: lambda D: D[v]**p)(v, p)
        T[f'sin(2·{v}°)'] = (lambda v: lambda D: np.sin(2*np.radians(D[v])))(v)
        T[f'sin({v}°)'] = (lambda v: lambda D: np.sin(np.radians(D[v])))(v)
    return T

def fit(cols, y):
    """Линейная комбинация кирпичей с константами (метод наименьших квадратов)."""
    A = np.column_stack(cols); c, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ c; err = float(np.sqrt(np.mean(((pred-y)/np.maximum(abs(y), 1e-9))**2)))
    return c, err

def derive(rows, target):
    vars_ = [k for k in rows[0] if k != target]
    D = {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0]}; y = D[target]
    T = terms(vars_); best = None
    # 1) произведения кирпичей: y = c · t1 · t2 · t3 (законы вида «степеней»)
    names = list(T)
    for k in (1, 2, 3):
        for combo in itertools.combinations(names, k):
            if len({n.split('^')[0].replace('sin(2·', '').replace('sin(', '').split('°')[0] for n in combo}) < k: continue
            col = np.ones_like(y)
            for n in combo: col = col * T[n](D)
            c, err = fit([col], y)
            cost = err + 0.002*k
            if best is None or cost < best[0]: best = (cost, err, (' × '.join(combo), [float(c[0])]), 'произведение')
    # 2) сумма: y = c0·u + c1·t  (законы вида «начальное значение минус…»)
    for a, b in itertools.combinations(names, 2):
        for extra in ([], ['1']):
            cols = [T[a](D), T[b](D)] + ([np.ones_like(y)] if extra else [])
            c, err = fit(cols, y)
            cost = err + 0.002*(2+len(extra)) + 0.001
            if cost < best[0]: best = (cost, err, (f'{a} + {b}' + (' + 1' if extra else ''), [float(x) for x in c]), 'сумма')
    return best

def pretty(best, target):
    cost, err, (form, c), kind = best
    if kind == 'произведение':
        return f'{target} = {c[0]:.4g} · {form}'
    parts = form.split(' + ')
    return f'{target} = ' + ' + '.join(f'{ci:.4g}·{p}' if p != '1' else f'{ci:.4g}' for ci, p in zip(c, parts))

def check_on_new(best, maker, target, n=30):
    """Болванка: закон проверяется на новых опытах, которых Ада не видела."""
    rows, _ = maker(n); vars_ = [k for k in rows[0] if k != target]
    D = {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0]}; y = D[target]; T = terms(vars_)
    _, _, (form, c), kind = best
    if kind == 'произведение':
        col = np.ones_like(y)
        for nm in form.split(' × '): col = col * T[nm](D)
        pred = c[0]*col
    else:
        parts = form.split(' + '); pred = sum((ci*(T[p](D) if p != '1' else 1) for ci, p in zip(c, parts)))
    return float(np.max(abs(pred-y)/np.maximum(abs(y), 1e-9)))

def main():
    out = {}; here = os.path.dirname(os.path.abspath(__file__))
    for name, maker in OPYTY.items():
        rows, target = maker()
        best = derive(rows, target)
        law = pretty(best, target)
        worst = check_on_new(best, maker, target)
        ok = worst < 0.02
        out[name] = {'закон': law, 'ошибка на своих опытах': round(best[1], 5), 'худшая ошибка на новых опытах': round(worst, 5), 'принят': ok}
        g_note = ''
        if name == 'падение тела': g_note = f' → отсюда g ≈ {-2*best[2][1][1]:.3f}'
        if name == 'маятник': g_note = f' → отсюда g ≈ {(2*math.pi/best[2][1][0])**2:.3f}'
        if name == 'бросок под углом': g_note = f' → отсюда g ≈ {1/best[2][1][0]:.3f}'
        out[name]['вывод'] = g_note
        print(f'{name:18s} → {law:45s} | новые опыты: ошибка ≤ {worst*100:.2f}% | {"ПРИНЯТ" if ok else "отклонён"}{g_note}', flush=True)
    json.dump(out, open(os.path.join(here, 'tetrad_zakonov.json'), 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
