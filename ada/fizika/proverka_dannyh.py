# Проверка данных: Аде дают таблицу опыта, где часть строк испорчена, а часть столбцов лишняя.
# Она должна сказать: 1) какой закон, 2) что нужно, а что лишнее, 3) какие строки — порча, 4) каков обычный шум.
# Если закона нет — честно сказать «связи нет».
# Есть ли связь вообще, решает перемешивание: настоящий закон гораздо точнее лучшего «закона» в перемешанных данных.
# Приём: сравнивать не среднюю ошибку (её портит одна плохая строка), а серединную — медиану.
import itertools, json, math, os, random
import numpy as np

POW = (-2, -1, -0.5, 0.5, 1, 1.5, 2, 3); G = 9.81; HERE = os.path.dirname(os.path.abspath(__file__))

def bricks(D, vars_):
    out = []
    for v in vars_:
        x = D[v]
        if (x > 0).all():
            for p in POW: out.append((v, v if p == 1 else f'{v}^{p:g}', x ** p))
        for n, f in ((f'sin({v}°)', np.sin(np.radians(x))), (f'sin(2·{v}°)', np.sin(2*np.radians(x)))):
            if (abs(f) > 1e-6).all(): out.append((v, n, f))
    return out

def law(rows, target, most=3):
    """Лучший закон y = c · t1 · t2 · t3 по серединной ошибке. За каждую лишнюю величину — штраф."""
    D = {k: np.array([r[k] for r in rows], float) for k in rows[0]}; y = D[target]; B = bricks(D, [k for k in D if k != target]); best = None
    for k in range(1, most + 1):
        C = [c for c in itertools.combinations(range(len(B)), k) if len({B[i][0] for i in c}) == k]
        for s in range(0, len(C), 4000):
            P = np.ones((len(C[s:s+4000]), len(y)))
            for j, c in enumerate(zip(*C[s:s+4000])): P *= np.stack([B[i][2] for i in c])
            r = y / P; c0 = np.median(r, 1); e = np.median(abs(c0[:, None] * P / y - 1), 1); cost = e * (1 + 0.5 * (k - 1)) + 0.0005 * k; i = int(np.argmin(cost))
            if best is None or cost[i] < best[0]: best = (float(cost[i]), float(e[i]), float(c0[i]), [B[q][1] for q in C[s+i]], [B[q][0] for q in C[s+i]])
    return best

def value(L, D):
    r = np.full(len(next(iter(D.values()))), L[2])
    for n, v in zip(L[3], L[4]):
        x = D[v]; r = r * (np.sin(2*np.radians(x)) if n.startswith('sin(2') else np.sin(np.radians(x)) if n.startswith('sin') else x ** float(n.split('^')[1]) if '^' in n else x)
    return r

def check(rows, target):
    half = len(rows) // 2; L = law(rows[:half], target); D = {k: np.array([r[k] for r in rows], float) for k in rows[0]}
    err = abs(value(L, D) / D[target] - 1); new = float(np.median(err[half:]))        # вторая половина строк при выводе не использовалась
    # с чем сравнить? перемешать ответ между строками: связь исчезает, и всё, что «найдётся», — совпадение
    mix = random.Random(1); chance = 9.0
    for _ in range(3):
        z = [r[target] for r in rows[:half]]; mix.shuffle(z); chance = min(chance, law([dict(r, **{target: q}) for r, q in zip(rows[:half], z)], target)[1])
    if new > 0.5 * chance: return {'закон': None, 'вывод': f'связи нет: ошибка догадки {new*100:.0f}%, а в перемешанных данных {chance*100:.0f}%'}
    noise = max(1.4826 * float(np.median(err)), 1e-6); bad = [i for i, e in enumerate(err) if e > max(6 * noise, 0.02)]
    good = [i for i in range(len(rows)) if i not in bad]; c = float(np.mean(D[target][good] / (value(L, {k: v[good] for k, v in D.items()}) / L[2])))
    return {'закон': f'{target} = {c:.4g} · ' + ' · '.join(L[3]), 'нужно': L[4], 'лишнее': [k for k in rows[0] if k not in L[4] + [target]], 'порченые строки': bad, 'обычный шум, %': round(noise * 100, 2)}

# ---------------------------------------------------------------- столы опытов (правду знает только экзаменатор)
def table(R, make, target, extra, n=80, spoil=0.15, noise=0.005, small=0.2):
    rows = []; bad = set(R.sample(range(n), int(n * spoil)))
    for i in range(n):
        r = make(R); r[target] *= 1 + R.gauss(0, noise)
        for k in extra: r[k] = R.uniform(1, 50)
        if i in bad: r[target] *= R.choice([R.uniform(max(0.2, 1 - 3*small), 1 - small), R.uniform(1 + small, 1 + 5*small)])
        rows.append(r)
    return rows, bad

U = lambda R, a, b: R.uniform(a, b)
def m_pend(R): L = U(R, .2, 5); return {'L': L, 'T': 2*math.pi*math.sqrt(L/G)}
def m_ohm(R): V, r = U(R, 1, 220), U(R, 1, 1000); return {'U': V, 'Rz': r, 'I': V/r}
def m_gas(R): N, T, V = U(R, 1, 10), U(R, 200, 500), U(R, 1, 20); return {'N': N, 'Te': T, 'V': V, 'p': N*T/V}
def m_grav(R): a, b, r = U(R, 1, 10), U(R, 1, 10), U(R, 1, 5); return {'m1': a, 'm2': b, 'r': r, 'F': a*b/r**2}
def m_throw(R): v, a = U(R, 5, 30), U(R, 10, 80); return {'v': v, 'a': a, 'D': v*v*math.sin(math.radians(2*a))/G}
def m_none(R): return {'x': U(R, 1, 10), 'z': U(R, 1, 10), 'Q': U(R, 1, 100)}
STOLY = [('маятник', m_pend, 'T', ['масса', 'цвет', 'температура'], {'L'}), ('цепь', m_ohm, 'I', ['длина', 'цвет'], {'U', 'Rz'}), ('газ', m_gas, 'p', ['цвет'], {'N', 'Te', 'V'}),
         ('тяготение', m_grav, 'F', ['цвет'], {'m1', 'm2', 'r'}), ('бросок', m_throw, 'D', ['масса', 'цвет'], {'v', 'a'}), ('контроль: связи нет', m_none, 'Q', ['цвет'], None)]

def exam(tries=20, seed=5):
    R = random.Random(seed); out = []
    for name, mk, y, extra, need in STOLY:
        ok = 0; tp = fp = fn = 0; ex = None
        for _ in range(tries):
            rows, bad = table(R, mk, y, extra); r = check(rows, y)
            if need is None: ok += r['закон'] is None
            elif r['закон']:
                ok += set(r['нужно']) == need; b = set(r['порченые строки']); tp += len(b & bad); fp += len(b - bad); fn += len(bad - b)
            ex = ex or r
        s = {'стол': name, 'верно': f'{ok}/{tries}', 'порча найдена': f'{tp}/{tp+fn}' if need else '—', 'ложных обвинений': fp if need else '—', 'пример': ex}; out.append(s); print(s)
    return out

LEVELS = {'обычный': {}, 'порча 30%': dict(spoil=.3), 'порча 45%': dict(spoil=.45), 'шум 3%': dict(noise=.03), 'шум 10%': dict(noise=.1), 'шум 20%': dict(noise=.2), 'незаметная порча от 5%': dict(small=.05), 'мало строк (20)': dict(n=20), 'всё сразу: порча 30%, шум 3%, 30 строк': dict(spoil=.3, noise=.03, n=30)}

def hard(tries=20, seed=77):
    """Экзамен посложнее: где Ада начинает ошибаться."""
    out = []
    for lv, kw in LEVELS.items():
        R = random.Random(seed); ok = tot = tp = fp = fn = inv = 0
        for name, mk, y, extra, need in STOLY:
            for _ in range(tries):
                rows, bad = table(R, mk, y, extra, **kw); r = check(rows, y)
                if need is None: inv += r['закон'] is not None; continue
                tot += 1; good = bool(r['закон']) and set(r['нужно']) == need; ok += good
                if good: b = set(r['порченые строки']); tp += len(b & bad); fp += len(b - bad); fn += len(bad - b)
        s = {'уровень': lv, 'верно нужное и лишнее': f'{ok}/{tot}', 'порча найдена': f'{tp}/{tp+fn}', 'ложных обвинений': fp, 'выдуманных законов': f'{inv}/{tries}'}; out.append(s); print(s)
    return out

if __name__ == '__main__':
    json.dump({'обычный': exam(), 'сложный': hard()}, open(os.path.join(HERE, 'proverka_dannyh.json'), 'w'), ensure_ascii=False, indent=1)
