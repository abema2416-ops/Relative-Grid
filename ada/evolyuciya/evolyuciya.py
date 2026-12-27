# ЭВОЛЮЦИЯ СЕМЬИ АДА (мысль Зафарова Мухаммада): скрестить всё и устроить гонку на ТОЧНОСТЬ, ЯСНОСТЬ и
# ПРОДУКТИВНОСТЬ каждого хода и всей цепочки. Особь = «геном» — настройки всех членов семьи:
#   ряды: сколько чисел смотреть, сколько этажей; примеры: длина мысли, изобретать ли этажи;
#   логика: брать ли изобретённые Ж-кирпичи, сколько времени; законы: допустимая погрешность.
# Счёт особи: верный ответ +10, НЕВЕРНЫЙ −20 (угадывать хуже, чем честное «не знаю» = 0),
#   ясность: +1·(короткий ответ), продуктивность: −время. Скрещивание: каждый ген от одного из родителей.
# Учится на одних задачах, а экзамен — на других, которых не видела ни одна особь.
import sys, os, time, random, math, json, itertools
B = os.path.dirname(os.path.abspath(__file__))
for d in ('semya', 'shirota', 'dispetcher', 'odno'): sys.path.append(os.path.join(B, '..', d))
sys.argv = sys.argv[:1]
import idei2, shirota as SH, zakony as Z, odno as OD, registrator2 as R2, dispetcher as DP
GENES = {'ряд_видит': [8, 10, 12, 14], 'ряд_этажи': [0, 1, 2, 3], 'примеры_мысль': [2, 3, 4], 'примеры_этажи': [0, 1],
         'логика_Ж': [0, 1], 'логика_время': [0.1, 0.3, 1.0], 'закон_погрешность': [0.01, 0.03, 0.06]}
def rnd_genome(r): return {g: r.choice(v) for g, v in GENES.items()}
# ---------------- задачи ----------------
def seq_tasks(seed, k):
    return [(nm, y) for nm, y, key in idei2.invent(k, seed)]
CLASSIC = [('Моцкин', [1, 1, 2, 4, 9, 21, 51, 127, 323, 835, 2188, 5798, 15511, 41835, 113634, 310572, 853467, 2356779, 6536382, 18199284, 50852019, 142547559, 400763223, 1129760415, 3192727797, 9043402501, 25669818476, 73007772802, 208023278209, 593742784829]),
           ('Каталан·2ⁿ', [math.comb(2 * n, n) // (n + 1) * 2**n for n in range(30)]),
           ('беспорядки + n', [x + n for n, x in enumerate([1, 0] + [0] * 28)]),
           ('Белл (честно трудный)', [1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975, 678570, 4213597, 27644437, 190899322, 1382958545, 10480142147, 82864869804, 682076806159, 5832742205057, 51724158235372, 474869816156751, 4506715738447323, 44152005855084346, 445958869294805289, 4638590332229999353, 49631246523618756274, 545717047936059989389, 6160539404599934652455, 71339801938860275191172])]
d = [1, 0]
for k in range(2, 30): d.append((k - 1) * (d[-1] + d[-2]))
CLASSIC[2] = ('беспорядки + n', [x + n for n, x in enumerate(d)])
def ex_tasks(seed, k):
    b = SH.Board(); prims = {w: dict(p) for w, p in SH.WORLDS.items()}; SH.helper_invent(b, prims, random.Random(seed), k); return b.q
def logic_tasks(seed, k):
    r = random.Random(seed); full, x = OD.tables(4); G = [lambda a, b: a & b, lambda a, b: a | b, lambda a, b: a ^ b]; out = []
    while len(out) < k:
        t = r.choice(x)
        for _ in range(r.randint(3, 6)): t = r.choice(G)(t, r.choice(x)) if r.random() < .8 else ~t
        t &= full
        if t not in (0, full) and t not in [o[1] for o in out]: out.append((f'схема {len(out)+1}', t))
    return out
g = 9.81
LAW_TRAIN = [t[2] for t in Z.TASKS if 'счёт' not in t[2]]
def law(vars_, target, f, vis, hid):
    keys = list(vars_); return {'переменные': vars_, 'ответ_единицы': target, 'видимые': Z.T(vis, f, keys), 'скрытые': Z.T(hid, f, keys)}
D = Z.dims; σ = 5.67e-8; kC = 8.99e9
LAW_TEST = [
 ('Стефан–Больцман: излучение от температуры', law({'Tк': D(К=1), 'σ': D(кг=1, с=-3, К=-4)}, D(кг=1, с=-3), lambda d: d['σ'] * d['Tк']**4, [(300, σ), (600, σ), (1000, σ)], [(5800, σ)])),
 ('центростремительная сила', law({'m': D(кг=1), 'v': D(м=1, с=-1), 'r': D(м=1)}, D(кг=1, м=1, с=-2), lambda d: d['m'] * d['v']**2 / d['r'], [(1, 2, 1), (2, 3, 4), (70, 10, 50)], [(1000, 20, 100)])),
 ('энергия пружины', law({'k': D(кг=1, с=-2), 'x': D(м=1)}, D(кг=1, м=2, с=-2), lambda d: d['k'] * d['x']**2 / 2, [(100, 0.1), (200, 0.05), (50, 0.3)], [(1000, 0.02)])),
 ('Кулон с зарядами', law({'q1': D(А=1, с=1), 'q2': D(А=1, с=1), 'r': D(м=1), 'k': D(кг=1, м=3, с=-4, А=-2)}, D(кг=1, м=1, с=-2), lambda d: d['k'] * d['q1'] * d['q2'] / d['r']**2,
   [(1e-6, 2e-6, 0.1, kC), (3e-6, 1e-6, 0.2, kC), (5e-6, 5e-6, 0.5, kC), (1e-6, 1e-6, 1, kC)], [(2e-6, 4e-6, 0.3, kC)])),
 ('пружинный маятник: период', law({'m': D(кг=1), 'k': D(кг=1, с=-2)}, D(с=1), lambda d: 2 * math.pi * math.sqrt(d['m'] / d['k']), [(1, 100), (0.5, 50), (2, 10)], [(4, 400)])),
 ('волна на струне: скорость', law({'F': D(кг=1, м=1, с=-2), 'μ': D(кг=1, м=-1)}, D(м=1, с=-1), lambda d: math.sqrt(d['F'] / d['μ']), [(100, 0.01), (50, 0.002), (200, 0.05)], [(80, 0.005)])),
]
TEXT_TEST = [('чешский', 'Jana má o 6 jablek více než Petr. Dohromady Jana a Petr mají 20 jablek. Kolik jablek má Jana?', 13),
             ('итальянский', 'Giulia ha 3 volte più libri di Marco. Insieme Giulia e Marco hanno 32 libri. Quanti libri ha Marco?', 8),
             ('португальский', 'Ana tem 5 canetas a mais que João. Juntos, Ana e João têm 25 canetas. Quantas canetas tem João?', 10),
             ('шведский', 'Erik har 2 gånger fler bollar än Lars. Tillsammans har Erik och Lars 18 bollar. Hur många bollar har Lars?', 6)]
OTHER_TEST = [('вероятность: три кубика, сумма 10', {'исходы': [range(1, 7)] * 3, 'событие': 'sum(w) == 10'}, '1/8'),
              ('уравнения: x+y+z=6, x−y=1, y−z=1', {'неизвестные': 'x y z', 'уравнения': ['x + y + z = 6', 'x - y = 1', 'y - z = 1']}, 'x = 3, y = 2, z = 1'),
              ('логика: 4 человека и 4 города', {'кто': ['Аня', 'Боря', 'Вика', 'Гоша'], 'что': ['Ташкент', 'Самарканд', 'Бухара', 'Хива'],
                 'условия': [('нет', 'Аня', 'Ташкент'), ('нет', 'Аня', 'Самарканд'), ('нет', 'Аня', 'Хива'), ('нет', 'Боря', 'Ташкент'), ('нет', 'Боря', 'Бухара'), ('да', 'Вика', 'Хива')]}, 'Аня — Бухара')]
# ---------------- решатели под геном ----------------
LIB_OPS = None
def lib_ops():
    global LIB_OPS
    if LIB_OPS is None:
        import io, contextlib
        NAND = ('NAND', 2, lambda a, b: ~(a & b), 1); ops = [NAND]; by = {'NAND': NAND[2]}
        full2, (a2, b2) = OD.tables(2)
        for k, tt in enumerate([~a2, a2 & b2, a2 | b2, a2 ^ b2, ~(a2 ^ b2), ~a2 | b2, ~(a2 | b2)], 1):
            e, c, ex = OD.search(tt & full2, ops, 2, 12, 30); f = OD.as_op(e, by); by[f'Ж{k}'] = f
            ops.append((f'Ж{k}', 1 if 'x1' not in OD.show(e) else 2, f, 1))
        LIB_OPS = ops
    return LIB_OPS
CACHE = {}
def section(name, key, fn):
    k = (name, key)
    if k not in CACHE: CACHE[k] = fn()
    return CACHE[k]
def run_seq(G, tasks):
    def go():
        res = []
        for nm, y in tasks:
            t0 = time.time(); seen = G['ряд_видит']; r = None
            for fl, t, p, q, c in idei2.solve(list(y[:seen]), G['ряд_этажи']):
                if p >= q: continue
                try: vals = [c(n) for n in range(len(y))]
                except Exception: continue
                if all(isinstance(v, int) for v in vals[:seen]) and vals[:seen] == list(y[:seen]): r = (vals == list(y), len(t)); break
            res.append((r, time.time() - t0))
        return res
    return section('ряд', (G['ряд_видит'], G['ряд_этажи'], id(tasks)), go)
def run_ex(G, qs):
    def go():
        prims = {w: dict(p) for w, p in SH.WORLDS.items()}; core = SH.Core(prims); res = {}; ans = {}
        for q in qs:
            t0 = time.time(); c = SH.search(q['мир'], prims[q['мир']], q['видимые'], G['примеры_мысль'])
            res[q['id']] = [c, time.time() - t0]
            if c is not None: ans[q['id']] = c
        if G['примеры_этажи']:
            b = SH.Board(); b.q = qs; b.ans = {k: {'кто': 'x', 'цепочка': v} for k, v in ans.items() if core.ok(qs[k], v)}
            SH.invent_floors(b, prims, core)
            for q in qs:
                if res[q['id']][0] is None:
                    t0 = time.time(); c = SH.search(q['мир'], prims[q['мир']], q['видимые'], G['примеры_мысль']); res[q['id']] = [c, res[q['id']][1] + time.time() - t0]
        return [((core.ok(q, res[q['id']][0]), len(res[q['id']][0])) if res[q['id']][0] is not None else None, res[q['id']][1]) for q in qs]
    return section('примеры', (G['примеры_мысль'], G['примеры_этажи'], id(qs)), go)
def run_logic(G, tasks):
    def go():
        ops = lib_ops() if G['логика_Ж'] else [('NAND', 2, lambda a, b: ~(a & b), 1)]; res = []
        for nm, tt in tasks:
            t0 = time.time(); e, c, ex = OD.search(tt, ops, 4, 40, G['логика_время'])
            res.append(((True, c) if e is not None else None, time.time() - t0))
        return res
    return section('логика', (G['логика_Ж'], G['логика_время'], id(tasks)), go)
def run_law(G, tasks):
    def go():
        res = []
        for task in tasks:
            t0 = time.time(); Z.TOL = G['закон_погрешность']
            r = Z.solve(task)
            res.append(((r[2], len(r[1])) if r else None, time.time() - t0))
        return res
    return section('законы', (G['закон_погрешность'], id(tasks)), go)
def fitness(G, battery):
    score, detail = 0.0, {}
    for nm, runner, tasks in battery:
        rs = runner(G, tasks); ok = sum(1 for r, t in rs if r and r[0]); bad = sum(1 for r, t in rs if r and not r[0])
        clar = sum(1 / (1 + r[1] / 30) for r, t in rs if r and r[0]); tm = sum(t for r, t in rs)
        score += 10 * ok - 20 * bad + clar - 2 * tm; detail[nm] = (ok, bad, len(rs), round(tm, 2))
    return score, detail
if __name__ == '__main__':
    T0 = time.time(); r = random.Random(2027)
    Z.err.__defaults__ if hasattr(Z.err, '__defaults__') else None
    TRAIN = [('ряды', run_seq, seq_tasks(1, 25)), ('примеры', run_ex, ex_tasks(5, 30)), ('логика', run_logic, logic_tasks(3, 8)), ('законы', run_law, LAW_TRAIN)]
    TEST = [('ряды', run_seq, seq_tasks(99, 25) + CLASSIC), ('примеры', run_ex, ex_tasks(777, 30)), ('логика', run_logic, logic_tasks(55, 8)), ('законы', run_law, [t for _, t in LAW_TEST])]
    default = {'ряд_видит': 14, 'ряд_этажи': 3, 'примеры_мысль': 2, 'примеры_этажи': 0, 'логика_Ж': 0, 'логика_время': 0.3, 'закон_погрешность': 0.03}
    pop = [default] + [rnd_genome(r) for _ in range(7)]; hist = []
    for gen in range(6):
        scored = sorted(((fitness(Gm, TRAIN)[0], i, Gm) for i, Gm in enumerate(pop)), key=lambda x: -x[0])
        hist.append(round(scored[0][0], 1)); print(f'поколение {gen}: лучший счёт {scored[0][0]:.1f}  {scored[0][2]}')
        elite = [g for _, _, g in scored[:3]]; kids = []
        while len(kids) < 5:
            a, b = r.sample(elite, 2); kid = {k: (a if r.random() < .5 else b)[k] for k in GENES}
            if r.random() < .5: m = r.choice(list(GENES)); kid[m] = r.choice(GENES[m])
            kids.append(kid)
        pop = elite + kids
    best = max(pop, key=lambda Gm: fitness(Gm, TRAIN)[0])
    print(f'\nЭКЗАМЕН на НЕВИДАННЫХ задачах (вклад: верно / НЕВЕРНО / всего / секунд):')
    for label, Gm in (('до эволюции', default), ('после эволюции', best)):
        s, dt = fitness(Gm, TEST); print(f'   {label}: счёт {s:.1f}; ' + '; '.join(f'{k} {v[0]}/{v1}/{v[2]} ({v[3]} с)' for k, v in dt.items() for v1 in [v[1]]))
    print('\nТекст на языках, которых не было (Регистратор-2):')
    tok = 0
    for lang, t, a in TEXT_TEST:
        code, ans, _ = R2.register(t); ok = ans.split(':')[1].strip().startswith(str(a)) if ':' in ans else False; tok += ok
        print(f'   {"✔" if ok else "✘"} {lang}: {ans.split(" — ")[0]}  (верно {a})')
    print('\nДругие разделы через Диспетчера:')
    for nm, t, a in OTHER_TEST:
        kind, f = DP.route(t); code, ans, chk = f(t); print(f'   [{code}] {nm}: {ans}' + ('  ✔' if a in ans else '  ✘'))
    json.dump({'лучший_геном': best, 'история': hist}, open('эволюция.json', 'w'), ensure_ascii=False, indent=1)
    print(f'\nВсего {time.time()-T0:.0f} с')
