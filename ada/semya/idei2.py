# ПОМОЩНИК-1, МНОГОЭТАЖНЫЙ. Идея = несколько ЭТАЖЕЙ преобразований + идея-фундамент.
#   Этажи: Δ разности, Σ суммы, √ корень, /n!, /2ⁿ, /3ⁿ, B биномиальное, ↕ чётные и нечётные места.
#   Пример: «возьми разности → извлеки корень → там Фибоначчи». До 3 этажей; сначала простые идеи.
# Помощник-1 ещё и ПРИДУМЫВАЕТ задачи сам («фантазия»): берёт кирпич и строит на нём случайные этажи наоборот.
# Связь между членами семьи — коротким письмом ЧЕТЫРЁХ видов: (номер, исход 1/2/3/4, одна строка).
#   1 — доказано (найденный ответ совпал с тайным ключом построения),  2 — найдено и проверено, но не доказано,
#   3 — у задачи нет решения (условие противоречит само себе),  4 — ничего не найдено, угадывать запрещено.
import sys, math, random, time, json, multiprocessing as mp
sys.argv = sys.argv[:1]
import idei as I
SEEN, N = 14, 30
BASES = [I.idea_explicit, I.idea_periodic, I.idea_binary, I.idea_misc, I.idea_linear, I.idea_holonomic]
def base_ideas(x):
    out = []
    for f in BASES:
        try: out += f(x)
        except Exception: pass
    return out
def divide(x, g):
    gs = [g(n) for n in range(len(x))]
    return [v // d for v, d in zip(x, gs)] if all(d and v % d == 0 for v, d in zip(x, gs)) else None
FLOORS = {   # имя: (вперёд x→y или None, как вернуть x(n) из y)
 'Δ': (lambda x: [x[i + 1] - x[i] for i in range(len(x) - 1)] if len(x) > 6 else None,
       lambda c, x: (lambda n: x[0] + sum(c(i) for i in range(n)))),
 'Σ': (lambda x: [sum(x[:i + 1]) for i in range(len(x))],
       lambda c, x: (lambda n: c(n) - (c(n - 1) if n else 0))),
 '√': (lambda x: [math.isqrt(v) for v in x] if all(v >= 0 and math.isqrt(v)**2 == v for v in x) else None,
       lambda c, x: (lambda n: c(n)**2)),
 '/n!': (lambda x: divide(x, math.factorial), lambda c, x: (lambda n: c(n) * math.factorial(n))),
 '/2ⁿ': (lambda x: divide(x, lambda n: 2**n), lambda c, x: (lambda n: c(n) * 2**n)),
 '/3ⁿ': (lambda x: divide(x, lambda n: 3**n), lambda c, x: (lambda n: c(n) * 3**n)),
 'B': (lambda x: [sum(math.comb(n, k) * (-1)**(n - k) * x[k] for k in range(n + 1)) for n in range(len(x))],
       lambda c, x: (lambda n: sum(math.comb(n, k) * c(k) for k in range(n + 1)))),
}
def solve(x, depth=3, _cache={}):
    """Возвращает список (этажи, текст, параметров, уравнений, продолжатель), сначала простые."""
    key = (tuple(x), depth)
    if key in _cache: return _cache[key]
    out = [((), t, p, q, c) for t, p, q, c in base_ideas(x)]
    if depth > 0 and not any(p < q for _, _, p, q, _ in out):
        for name, (fwd, back) in FLOORS.items():
            y = fwd(x)
            if not y or y == x or len(set(y)) < 2 and len(set(x)) < 2: continue
            for fl, t, p, q, c in solve(y, depth - 1)[:3]:
                out.append(((name,) + fl, t, p + 1, q, back(c, x)))
        if len(x) >= 10:   # этаж ↕: две задачи сразу
            E, O = solve(x[0::2], depth - 1), solve(x[1::2], depth - 1)
            if E and O:
                e, o = E[0], O[0]
                out.append(((f'↕[{"→".join(e[0]) or "·"} | {"→".join(o[0]) or "·"}]',), f'чётные: {e[1]}; нечётные: {o[1]}',
                            e[2] + o[2] + 1, min(e[3], o[3]), lambda n, ce=e[4], co=o[4]: ce(n // 2) if n % 2 == 0 else co(n // 2)))
    out.sort(key=lambda r: (r[2], len(r[0])))
    _cache[key] = out
    return out
def core(x_seen, truth):
    """Ядро: вменяема ли идея (объясняет видимое, не подгонка, целые числа, верное будущее)."""
    for fl, t, p, q, c in solve(list(x_seen)):
        if p >= q: continue
        try:
            vals = [c(n) for n in range(len(truth))]
        except Exception: continue
        if any(not isinstance(v, int) for v in vals): continue
        if vals == list(truth): return fl, t, p
    return None
# ---------- фантазия Помощника-1: придумать задачи ----------
BRICKS = {'n': lambda n: n, 'n²': lambda n: n * n, '2ⁿ': lambda n: 2**n, 'Фибоначчи': None, 'Каталан': lambda n: math.comb(2 * n, n) // (n + 1),
          'n!': math.factorial, 'период 1,2,0': lambda n: (1, 2, 0)[n % 3], 'единицы в двоичной': lambda n: bin(n).count('1'), '3ⁿ−1': lambda n: 3**n - 1}
FIB = [0, 1]
while len(FIB) < 80: FIB.append(FIB[-1] + FIB[-2])
UP = {'Σ': lambda y: [sum(y[:i + 1]) for i in range(len(y))], 'Δ⁻¹(с 1)': lambda y: [1] + [1 + sum(y[:i + 1]) for i in range(len(y) - 1)],
      '·2ⁿ': lambda y: [v * 2**n for n, v in enumerate(y)], '·n!': lambda y: [v * math.factorial(n) for n, v in enumerate(y)],
      '²': lambda y: [v * v for v in y], 'B⁻¹': lambda y: [sum(math.comb(n, k) * y[k] for k in range(n + 1)) for n in range(len(y))]}
def invent(k, seed=2026):
    rnd = random.Random(seed); tasks = []; seen = set()
    while len(tasks) < k:
        b = rnd.choice(list(BRICKS)); y = FIB[:N] if BRICKS[b] is None else [BRICKS[b](n) for n in range(N)]
        chain = [rnd.choice(list(UP)) for _ in range(rnd.randint(1, 3))]
        for u in chain: y = UP[u](y)
        if tuple(y) in seen or max(abs(v) for v in y) > 10**60: continue
        seen.add(tuple(y)); tasks.append((f'{b} ⇒ ' + ' ⇒ '.join(chain), y, (b, tuple(chain))))
    return tasks
# ---------- работник семьи: получает задачу, отвечает письмом четырёх видов ----------
def kontrol(claims):
    """Контролёр: ищет противоречие в самом условии. claims: список ('a', n, v) — «a(n) = v»,
    ('период', p) и ('растёт',) — «каждое число больше предыдущего»."""
    vals = {}
    for c in claims:
        if c[0] == 'a':
            if c[1] in vals and vals[c[1]] != c[2]: return f'место {c[1]} получает два числа: {vals[c[1]]} и {c[2]}'
            vals[c[1]] = c[2]
    kinds = {c[0]: c for c in claims}
    if 'период' in kinds and 'растёт' in kinds:
        p = kinds['период'][1]; return f'с периодом {p} будет a(0) = a({p}), а если ряд растёт, то a(0) < a({p}) — так не бывает'
    return None
def worker(job):
    tid, name, x, key = job
    if isinstance(x, dict):
        why = kontrol(x['условие'])
        if why: return (tid, 3, why)
        return (tid, 4, 'условие без чисел')
    r = core(x[:SEEN], x)
    if r is None: return (tid, 4, 'вменяемой идеи нет')
    fl, t, p = r
    return (tid, 2, f'{"→".join(fl) or "сразу"} | {t} | параметров {p}')
def audit(letter, key):
    tid, code, txt = letter
    if code == 2 and key and txt.startswith(tuple(['сразу'])) and key[1] == (): return (tid, 1, txt)
    return letter
if __name__ == '__main__':
    t0 = time.time()
    tasks = invent(60)
    jobs = [(i, nm, y, key) for i, (nm, y, key) in enumerate(tasks)]
    jobs += [(len(jobs), 'a(3)=5 и a(3)=7', {'условие': [('a', 1, 2), ('a', 3, 5), ('a', 3, 7)]}, None),
            (len(jobs) + 1, 'период 2, и растёт', {'условие': [('период', 2), ('растёт',)]}, None)]
    with mp.Pool(2) as pool: letters = pool.map(worker, jobs, chunksize=4)
    dt = time.time() - t0
    count = {1: 0, 2: 0, 3: 0, 4: 0}; names = {1: 'доказано', 2: 'найдено, не доказано', 3: 'нет решения', 4: 'не найдено'}
    log = []
    for (tid, name, x, key), (lt, code, txt) in zip(jobs, letters):
        # аудитор: исход 1 только если этажи ответа — точно обратные этажам тайного ключа
        if code == 2 and key:
            back = {'Σ': 'Δ', 'Δ⁻¹(с 1)': 'Δ', '·2ⁿ': '/2ⁿ', '·n!': '/n!', '²': '√', 'B⁻¹': 'B'}
            if tuple(back[u] for u in reversed(key[1])) == tuple(txt.split(' | ')[0].split('→')): code = 1
        count[code] += 1; log.append({'задача': name, 'исход': code, 'письмо': txt})
    print(f'Помощник-1 придумал {len(tasks)} задач + 2 задачи-ловушки; семья ответила за {dt:.1f} с на 2 ядрах ({len(jobs)/dt:.0f} задач/с)\n')
    for k in (1, 2, 3, 4): print(f'  исход {k} — {names[k]}: {count[k]}')
    print()
    for L in log[:12] + [l for l in log if l['исход'] in (3, 4)][:8]: print(f"  [{L['исход']}] {L['задача']}:  {L['письмо']}")
    json.dump(log, open('идеи2_итог.json', 'w'), ensure_ascii=False, indent=1)
