# КАЛИБРОВЩИК семьи АДА. Три жёсткие проверки и рассылка итогов.
#  1) Личность: отпечаток (SHA-256) каждого файла семьи сверяется с «паспортом». Если файл изменился,
#     калибровщик говорит какой, и подписывает новый паспорт только после того, как все проверки прошли.
#  2) Счёт: каждый ответ Ученика и Учителя пересчитывается ДРУГИМ кодом (свой вычислитель, свои эталоны)
#     на 40 членах — вдвое дальше, чем видели и проверяли они сами.
#  3) Логика: (а) не подогнан ли ответ — число свободных параметров меньше числа видимых чисел;
#     (б) согласие — если Ученик и Учитель решили одну задачу, их ответы дают одинаковые 40 членов;
#     (в) правило исходов: «доказано» только при двух независимых «да».
#  Итог — точность каждого члена семьи (калибровка) и письма: ядру, ученику, учителю, аудитору.
import hashlib, json, glob, os, sys, time
sys.argv = sys.argv[:1]
import obuchenie as O, uchitel_n2 as U
N = 40
def fib_like(c, init, n=N):
    a = list(init)
    while len(a) < n: a.append(sum(k * a[-1 - j] for j, k in enumerate(c)))
    return a
TRUTH = {   # эталоны, написанные заново, независимо от Ученика и Учителя
 'Фибоначчи': fib_like([1, 1], [0, 1]), 'Пелль': fib_like([2, 1], [0, 1]),
 'Фибоначчи + n': [x + i for i, x in enumerate(fib_like([1, 1], [0, 1]))],
 'Фибоначчи·2ⁿ': [x * 2**i for i, x in enumerate(fib_like([1, 1], [0, 1]))],
 'Пелль + 3ⁿ': [x + 3**i for i, x in enumerate(fib_like([2, 1], [0, 1]))],
 'n·2ⁿ+1': [i * 2**i + 1 for i in range(N)], '2ⁿ+3ⁿ+n': [2**i + 3**i + i for i in range(N)],
 'n³·2ⁿ': [i**3 * 2**i for i in range(N)], 'n⁴+n': [i**4 + i for i in range(N)], '(−1)ⁿ·n²': [(-1)**i * i * i for i in range(N)],
 'n mod 3': [i % 3 for i in range(N)], 'n·(n mod 2)': [i * (i % 2) for i in range(N)], '4ⁿ−n·2ⁿ': [4**i - i * 2**i for i in range(N)],
 'n⁶+5ⁿ·n (порядок 9)': [i**6 + 5**i * i for i in range(N)],
 'Трибоначчи·n': [x * i for i, x in enumerate(fib_like([1, 1, 1], [0, 0, 1]))],
 'квадраты': [i * i for i in range(N)], 'кубы': [i**3 for i in range(N)], 'факториал': [1] + [0] * (N - 1),
 'степени 3': [3**i for i in range(N)], 'Люка': fib_like([1, 1], [2, 1]), 'Трибоначчи': fib_like([1, 1, 1], [0, 0, 1]),
}
for i in range(1, N): TRUTH['факториал'][i] = TRUTH['факториал'][i - 1] * i
def my_eval(e, n, a):           # свой вычислитель, не из obuchenie
    if isinstance(e, str):
        if e == 'n': return n
        if e[0] == 'A': return a[n - int(e[1:])]
        return int(e)
    x, y = my_eval(e[1], n, a), my_eval(e[2], n, a)
    op = e[0]
    if op == '+': return x + y
    if op == '−': return x - y
    if op == '·': return x * y
    if op == '^': return x ** y
    if op == '÷': return x // y
    if op == 'mod': return x % y
    raise ValueError(op)
def run_formula(e, init, n=N):
    a = list(init)
    for k in range(len(a), n): a.append(my_eval(e, k, a))
    return a
def run_law(c, init, n=N):
    a = list(init)
    for k in range(len(a), n): a.append(sum(c[j] * a[k - 1 - j] for j in range(len(c))))
    return a
def leaves(e): return 1 if isinstance(e, str) else leaves(e[1]) + leaves(e[2])
# ---------- 1. личность ----------
def identity():
    files = sorted(glob.glob('*.py'))
    now = {f: hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in files}
    old = json.load(open('паспорт.json')) if os.path.exists('паспорт.json') else {}
    changed = [f for f in files if f in old and old[f] != now[f]]
    new = [f for f in files if f not in old]; gone = [f for f in old if f not in now]
    return now, {'изменились': changed, 'новые': new, 'пропали': gone, 'первый_паспорт': not old}
# ---------- 2 и 3. счёт и логика ----------
def check_teacher():
    rep = []
    for name, seq in U.TEST.items():
        if name not in TRUTH: continue
        res = None
        for seen in range(6, 14):
            r, _ = U.teach(seq, seen)
            if r: res = ('цепочка', r, seen); break
        if not res:
            for seen in range(6, len(seq) - 3):
                c = U.teach_any(seq, seen)
                if c: res = ('глубокий', c, seen); break
        if not res: rep.append({'задача': name, 'исход': 4}); continue
        kind, r, seen = res
        if kind == 'цепочка':
            e = r[0]; got = run_formula(e, TRUTH[name][:seen]); params = len(r[3]) - 1 + leaves(r[2])
        else:
            got = run_law(r, TRUTH[name][:seen]); params = len(r)
        rep.append({'задача': name, 'путь': kind, 'видел': seen, 'параметров': params,
                    'счёт_40': got == TRUTH[name], 'не_подгонка': params < seen,
                    'первая_ошибка': next((i for i in range(N) if got[i] != TRUTH[name][i]), None), 'ряд': got[:N]})
    return rep
def check_learner():
    O.SEEN = 6; lib = {}; letters = (f'Δ{i}' for i in range(1, 10000)); rep = []
    from collections import Counter
    for rnd, maxsize in enumerate((5, 5, 7), 1):
        trees = {}
        for name, seq in O.TASKS.items():
            e, _ = O.search(seq, lib, maxsize, ok=lambda e, seq=seq: O.holds(e, seq, lib))
            if e is not None: trees[name] = e
        cnt = Counter()
        for e in trees.values():
            for st in set(map(str, O.subtrees(e))): cnt[st] += 1
        for e in trees.values():
            for st in O.subtrees(e):
                if cnt[str(st)] >= 2 and O.size(st, lib) >= 3 and st not in lib.values(): lib[next(letters)] = st; cnt[str(st)] = 0
    def expand(e):
        if isinstance(e, str): return expand(lib[e]) if e in lib else e
        return (e[0], expand(e[1]), expand(e[2]))
    for name, e in trees.items():
        if name not in TRUTH: continue
        full = expand(e); got = run_formula(full, TRUTH[name][:O.SEEN])
        rep.append({'задача': name, 'формула': O.show(full), 'счёт_40': got == TRUTH[name],
                    'не_подгонка': leaves(full) < O.SEEN, 'ряд': got})
    return rep, {k: O.show(v) for k, v in lib.items()}
if __name__ == '__main__':
    t0 = time.time()
    passport, who = identity()
    T = check_teacher(); L, lib = check_learner()
    agree = []
    tmap = {r['задача']: r for r in T if 'ряд' in r}
    for r in L:
        if r['задача'] in tmap: agree.append({'задача': r['задача'], 'согласны': r['ряд'] == tmap[r['задача']]['ряд']})
    def score(rep):
        ok = [r for r in rep if r.get('счёт_40') and r.get('не_подгонка')]
        return len(ok), len([r for r in rep if 'счёт_40' in r])
    st, nt = score(T); sl, nl = score(L)
    bad_t = [r['задача'] for r in T if 'счёт_40' in r and not (r['счёт_40'] and r['не_подгонка'])]
    bad_l = [r['задача'] for r in L if not (r['счёт_40'] and r['не_подгонка'])]
    disagree = [a['задача'] for a in agree if not a['согласны']]
    all_ok = not bad_t and not bad_l and not disagree
    letters = {
     'ядру': {'точность_учителя': f'{st}/{nt}', 'точность_ученика': f'{sl}/{nl}', 'согласие': f'{len(agree)-len(disagree)}/{len(agree)}',
              'личность': who, 'паспорт_подписан': all_ok},
     'ученику': {'ошибки': bad_l, 'совет': 'понятия, давшие ошибку, убрать' if bad_l else 'все понятия прошли проверку на 40 членах',
                 'понятия': lib},
     'учителю': {'ошибки': bad_t, 'совет': {k: 'показывать на 2 числа больше' for k in bad_t} or 'все ответы прошли проверку на 40 членах'},
     'аудитору': {'исход_4': [r['задача'] for r in T if r.get('исход') == 4],
                  'да_и_да': [a['задача'] for a in agree if a['согласны']],
                  'правило': 'исход «доказано» только для задач из списка да_и_да (два независимых решения + пересчёт на 40 членах)'},
    }
    if all_ok: json.dump(passport, open('паспорт.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'письма': letters, 'учитель': [{k: v for k, v in r.items() if k != 'ряд'} for r in T],
               'ученик': [{k: v for k, v in r.items() if k != 'ряд'} for r in L]},
              open('калибровка.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(f'Калибровщик, {time.time()-t0:.1f} с\n')
    print('1. ЛИЧНОСТЬ:', 'первый паспорт' if who['первый_паспорт'] else f"изменились {who['изменились'] or 'нет'}, новые {who['новые'] or 'нет'}, пропали {who['пропали'] or 'нет'}")
    print(f'2. СЧЁТ на {N} членах другим кодом: Учитель {st}/{nt}, Ученик {sl}/{nl}')
    for r in T:
        if 'счёт_40' in r and not (r['счёт_40'] and r['не_подгонка']): print(f"   ✘ Учитель, {r['задача']}: счёт {r['счёт_40']}, без подгонки {r['не_подгонка']}, первая ошибка на члене {r['первая_ошибка']}")
    for r in L:
        if not (r['счёт_40'] and r['не_подгонка']): print(f"   ✘ Ученик, {r['задача']}: {r['формула']}")
    print(f'3. ЛОГИКА: согласие Ученика и Учителя {len(agree)-len(disagree)}/{len(agree)}' + (f', спорят: {disagree}' if disagree else ''))
    print('\nПИСЬМА:')
    for k, v in letters.items(): print(f'   {k}:', json.dumps({x: y for x, y in v.items() if x != 'понятия'}, ensure_ascii=False))
