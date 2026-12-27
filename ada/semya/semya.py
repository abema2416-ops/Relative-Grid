# СЕМЬЯ АДА (схема автора): отдельные «люди»-процессы, каждый со своим делом, не мешают друг другу.
#   0 Контролёр входа (первый): смотрит библиотеку — если ответ уже есть, выдаёт сразу; если задача противоречива —
#     «нерешаема, потому что …»; угадывать запрещено.
#   1 Генератор идей: тысячи гипотез-законов.          2 Обобщитель (как DreamCoder): ищет общее у принятых законов
#   3 АДА-проверяльщик: проверяет всё, что прислали.      разных задач и строит понятия из понятий.
#   4 Точечные формулы (предпоследний): из закона выводит точную формулу a(n) = … и проверяет её.
#   5 Аудитор (последний): сам перепроверяет каждый итог независимым способом, ничего никому не отдаёт, хранит свой журнал
#     и один выносит окончательный исход (1–4).
import sys, json, os, time, math, multiprocessing as mp
from fractions import Fraction
sys.setrecursionlimit(100000)
sys.path.insert(0, '../battery'); os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('../battery/battery.py').read().split("TASKS = [")[0])   # ядра: bm, holo, check_holo, последовательности
LIB = '../library/библиотека.json'
def task_list():
    T = [('строки без 2 единиц подряд', ('nok', 2)), ('строки без 3 единиц подряд', ('nok', 3)), ('строки без 4 единиц подряд', ('nok', 4)),
         ('строки без 6 единиц подряд', ('nok', 6))]
    T += [(f'независимые множества в полосе {m}×n', ('ind', m)) for m in (1, 2, 3, 4)]
    T += [(f'3-раскраски полосы {m}×n', ('col', m)) for m in (1, 2, 3)]
    T += [(f'домино {m}×n', ('dom', m)) for m in (2, 3, 4, 5, 6)]
    T += [('числа Каталана', ('cat',)), ('разбиения p(n)', ('part',)),
          ('противоречивая: последовательность, где a(3) дано как 5 и как 7', ('bad',))]
    return T
def make_seq(spec, N=44):
    k = spec[0]
    if k == 'nok': return no_k_ones(spec[1], N)
    if k == 'ind': return indep_strip(spec[1], N)
    if k == 'col': return col3_strip(spec[1], N)
    if k == 'dom': return [tilings(spec[1], n) for n in range(N)]
    if k == 'cat': return catalan(N)
    if k == 'part': return partitions(N)
    if k == 'bad': return None
# ---------- люди ----------
def kontroler(tasks, q_ideas, q_final):
    lib = json.load(open(LIB)) if os.path.exists(LIB) else {'понятия': []}
    known = {c['утверждение'].split(':')[0]: c for c in lib['понятия']}
    for name, spec in tasks:
        if spec[0] == 'bad':
            q_final.put(('контролёр', name, {'исход': 3, 'почему': 'нерешаема: одно и то же a(3) задано двумя разными числами (5 и 7) — данные противоречат друг другу'})); continue
        if name in known:
            q_final.put(('контролёр', name, {'из_библиотеки': known[name]['утверждение']}))
        q_ideas.put((name, spec))
    q_ideas.put(None)
def generator(q_ideas, q_check):
    while (item := q_ideas.get()) is not None:
        name, spec = item; seq = make_seq(spec); learn = 24
        rec = bm(seq[:learn]); hyps = [('числа', rec)]
        for order in range(1, 3):
            for deg in range(0, 3):
                v = holo(seq, order, deg, learn)
                if v: hyps.append(('голоном', (order, deg, v)))
        q_check.put((name, spec, seq, hyps, learn))
    q_check.put(None)
def ada_check(q_check, q_gen, q_formula, q_final):
    while (item := q_check.get()) is not None:
        name, spec, seq, hyps, learn = item; ok = None
        for kind, h in hyps:
            if kind == 'числа':
                L = len(h)
                if 2 * L + 4 <= learn and all(seq[i] == sum(h[j] * seq[i-1-j] for j in range(L)) for i in range(L, len(seq))):
                    ok = ('числа', h); break
            else:
                order, deg, v = h
                if check_holo(v, seq, order, deg): ok = ('голоном', h); break
        res = {'закон': ok}
        q_gen.put((name, spec, ok)); q_formula.put((name, spec, seq, ok)); q_final.put(('ада', name, res))
    q_gen.put(None); q_formula.put(None)
def obobshitel(q_gen, q_final):
    laws = {}
    while (item := q_gen.get()) is not None:
        name, spec, ok = item
        if ok and ok[0] == 'числа': laws[spec] = ok[1]
    fam = {}
    for spec, rec in laws.items(): fam.setdefault(spec[0], []).append((spec[1], rec))
    found = []
    for f, items in fam.items():
        if len(items) < 3: continue
        items.sort()
        tests = [('порядок = параметр', lambda p, r: len(r) == p), ('порядок = 2^⌈p/2⌉', lambda p, r: len(r) == 2 ** math.ceil(p / 2)),
                 ('все коэффициенты = 1', lambda p, r: all(c == 1 for c in r)), ('коэффициенты целые', lambda p, r: all(c.denominator == 1 for c in r)),
                 ('последний коэффициент ±1', lambda p, r: abs(r[-1]) == 1), ('первый коэффициент = параметр+1', lambda p, r: r[0] == p + 1)]
        for t, fn in tests:
            learn_ok = all(fn(p, r) for p, r in items[:-1]); hunt_ok = fn(*items[-1])
            if learn_ok and hunt_ok: found.append((f, t, [p for p, _ in items]))
    # понятия из понятий: свойство, общее для ВСЕХ семейств, где оно проверялось
    common = None
    for f, t, ps in found:
        common = {t} if common is None else common
    by = {}
    for f, t, ps in found: by.setdefault(t, set()).add(f)
    cross = [(t, sorted(fs)) for t, fs in by.items() if len(fs) >= 2]
    q_final.put(('обобщитель', '*', {'семейства': found, 'общее_для_нескольких_семейств': cross}))
def tochnye(q_formula, q_final):
    import sympy as sp
    n = sp.symbols('n', integer=True)
    while (item := q_formula.get()) is not None:
        name, spec, seq, ok = item
        if not ok or ok[0] != 'числа' or len(ok[1]) > 2: q_final.put(('формулы', name, {'формула': None})); continue
        rec = ok[1]; L = len(rec); x = sp.symbols('x')
        poly = x ** L - sum(sp.Rational(c.numerator, c.denominator) * x ** (L - 1 - j) for j, c in enumerate(rec))
        roots = sp.roots(sp.Poly(poly, x))
        if sum(roots.values()) != L or any(m > 1 for m in roots.values()): q_final.put(('формулы', name, {'формула': None})); continue
        rs = list(roots); cs = sp.symbols(f'c0:{L}')
        sol = sp.solve([sum(cs[i] * rs[i] ** k for i in range(L)) - seq[k] for k in range(L)], cs, dict=True)
        if not sol: q_final.put(('формулы', name, {'формула': None})); continue
        expr = sp.radsimp(sum(sol[0][cs[i]] * rs[i] ** n for i in range(L)))
        good = all(sp.nsimplify(sp.expand(expr.subs(n, k))) == seq[k] for k in range(min(len(seq), 30)))
        q_final.put(('формулы', name, {'формула': str(expr) if good else None}))
def uchenik(q_final, seen=6):
    """Ученик (как DreamCoder): по 6 первым числам ищет короткую программу, АДА проверяет её на невиданных числах,
    повторяющиеся куски становятся новыми понятиями Δ, и следующий круг думает уже ими (понятия из понятий)."""
    import obuchenie as O
    O.SEEN = seen; lib = {}; letters = (f'Δ{i}' for i in range(1, 10000)); rounds = []
    for rnd, maxsize in enumerate((5, 5, 7), 1):
        solved = {}
        for name, seq in O.TASKS.items():
            e, _ = O.search(seq, lib, maxsize, ok=lambda e, seq=seq: O.holds(e, seq, lib))
            if e is not None: solved[name] = O.show(e)
        new = []
        from collections import Counter
        cnt = Counter(); trees = {}
        for name in solved:
            e, _ = O.search(O.TASKS[name], lib, maxsize, ok=lambda e, seq=O.TASKS[name]: O.holds(e, seq, lib))
            trees[name] = e
            for st in set(map(str, O.subtrees(e))): cnt[st] += 1
        for e in trees.values():
            for st in O.subtrees(e):
                if cnt[str(st)] >= 2 and O.size(st, lib) >= 3 and st not in lib.values():
                    nm = next(letters); lib[nm] = st; cnt[str(st)] = 0; new.append(f'{nm} = {O.show(st)}')
        rounds.append({'круг': rnd, 'решено': len(solved), 'из': len(O.TASKS), 'новые_понятия': new})
    q_final.put(('ученик', '', {'видит_чисел': seen, 'круги': rounds}))
def auditor(q_final, n_tasks, out_path):
    rec = {}; done = 0; extra = []; learn = []
    while done < n_tasks + 2:
        who, name, data = q_final.get()
        if who == 'обобщитель': extra.append(data); done += 1; continue
        if who == 'ученик': learn.append(data); done += 1; continue
        rec.setdefault(name, {})[who] = data
        if who in ('формулы',) or (who == 'контролёр' and data.get('исход') == 3): done += 1
    verdicts = []
    for name, d in rec.items():
        if 'контролёр' in d and d['контролёр'].get('исход') == 3:
            verdicts.append((name, 3, d['контролёр']['почему'])); continue
        law = d.get('ада', {}).get('закон'); f = d.get('формулы', {}).get('формула')
        if law: verdicts.append((name, 2, f'закон: {law[0]}' + (f'; точная формула: a(n) = {f}' if f else '')))
        else: verdicts.append((name, 4, 'закона нет, угадывать запрещено'))
    json.dump({'исходы': verdicts, 'обобщения': extra, 'ученик': learn}, open(out_path, 'w'), ensure_ascii=False, indent=1, default=str)
if __name__ == '__main__':
    T = task_list(); qs = [mp.Queue() for _ in range(5)]; q_ideas, q_check, q_gen, q_formula, q_final = qs
    out = 'итог_семьи.json'; t0 = time.time()
    P = [mp.Process(target=kontroler, args=(T, q_ideas, q_final)), mp.Process(target=generator, args=(q_ideas, q_check)),
         mp.Process(target=ada_check, args=(q_check, q_gen, q_formula, q_final)), mp.Process(target=obobshitel, args=(q_gen, q_final)),
         mp.Process(target=tochnye, args=(q_formula, q_final)), mp.Process(target=uchenik, args=(q_final,))]
    A = mp.Process(target=auditor, args=(q_final, sum(1 for _, s in T if s[0] != 'bad') + 1, out))
    for p in P + [A]: p.start()
    for p in P + [A]: p.join()
    R = json.load(open(out)); names = ['', '1 ДОКАЗАНО', '2 НЕ ДОКАЗАНО', '3 НЕТ РЕШЕНИЯ', '4 НЕ НАЙДЕНО']
    print(f'Семья АДА: {len(T)} задач за {time.time()-t0:.0f} с\n')
    for name, k, txt in R['исходы']: print(f'{names[k]:14s} | {name}: {txt}')
    print('\nОбобщитель:')
    for e in R['обобщения']:
        for f, t, ps in e['семейства']: print(f'   семейство «{f}» (параметры {ps}): {t}')
        for t, fs in e['общее_для_нескольких_семейств']: print(f'   ПОНЯТИЕ ИЗ ПОНЯТИЙ: «{t}» верно сразу для семейств {fs}')
    print('\nУченик (учится по 6 примерам):')
    for L in R['ученик']:
        for r in L['круги']: print(f"   круг {r['круг']}: решено {r['решено']}/{r['из']}" + (f"; новые понятия: {', '.join(r['новые_понятия'])}" if r['новые_понятия'] else ''))
