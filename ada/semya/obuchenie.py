# Новый член семьи — УЧЕНИК (как DreamCoder): учится по НЕСКОЛЬКИМ примерам и строит язык понятий слоями.
#  • дано только 8 первых чисел задачи; ученик ищет короткую программу a(n) = выражение(n, a(n−1), a(n−2), a(n−3));
#  • проверка (АДА): программа должна предсказать следующие 8 чисел, которых ученик не видел;
#  • «абстракция»: куски, повторяющиеся в разных решённых задачах, становятся НОВЫМИ понятиями с буквами (Δ1, Δ2, …),
#    и в следующем круге ученик думает уже ими — понятия строятся из понятий (многоуровнево);
#  • «глубже» = следующий круг ищет более длинные мысли, опираясь на выученные понятия.
import itertools, math, time, json
from collections import Counter
TRUE = {   # задачи: истинные последовательности (ученик видит только первые 8 чисел)
 'квадраты': lambda n: n*n, 'квадраты+1': lambda n: n*n+1, 'кубы': lambda n: n**3, 'треугольные': lambda n: n*(n+1)//2,
 'тетраэдральные': lambda n: n*(n+1)*(n+2)//6, 'степени 2': lambda n: 2**n, 'степени 2 минус 1': lambda n: 2**n-1,
 'степени 3': lambda n: 3**n, 'n·2ⁿ': lambda n: n*2**n, '2ⁿ+n': lambda n: 2**n+n, 'факториал': math.factorial,
 'суммы квадратов': lambda n: n*(n+1)*(2*n+1)//6, '(n+1)²': lambda n: (n+1)**2, 'чётные': lambda n: 2*n, 'нечётные': lambda n: 2*n+1,
}
def rec_seq(f, init, N):
    a = list(init)
    while len(a) < N: a.append(f(a))
    return a
REC = {'Фибоначчи': ([0, 1], lambda a: a[-1] + a[-2]), 'Люка': ([2, 1], lambda a: a[-1] + a[-2]), 'Пелль': ([0, 1], lambda a: 2*a[-1] + a[-2]),
       'Якобсталь': ([0, 1], lambda a: a[-1] + 2*a[-2]), 'Трибоначчи': ([0, 0, 1], lambda a: a[-1] + a[-2] + a[-3]),
       'Падован': ([1, 1, 1], lambda a: a[-2] + a[-3]), 'Фибоначчи+1': ([1, 2], lambda a: a[-1] + a[-2] + 1),
       'удвоение+1': ([1], lambda a: 2*a[-1] + 1), 'утроение−1': ([1], lambda a: 3*a[-1] - 1),
       'Пелль–Люка': ([2, 2], lambda a: 2*a[-1] + a[-2]), 'Трибоначчи-2': ([1, 1, 1], lambda a: a[-1] + a[-2] + a[-3]),
       'Пелль+1': ([1, 3], lambda a: 2*a[-1] + a[-2] + 1)}
TASKS = {k: [f(n) for n in range(16)] for k, f in TRUE.items()}
TASKS.update({k: rec_seq(f, i, 16) for k, (i, f) in REC.items()})
import sys
SEEN = int(sys.argv[1]) if len(sys.argv) > 1 else 8
START = 3                       # видит 8 чисел; формулу подбирает по точкам n = 3..7
BASE = [('n', 0), ('A1', 0), ('A2', 0), ('A3', 0), ('1', 0), ('2', 0), ('3', 0)]
OPS = {'+': lambda x, y: x + y, '−': lambda x, y: x - y, '·': lambda x, y: x * y,
       '^': lambda x, y: x ** y if 0 <= y <= 12 and abs(x) <= 10**6 else None}
def leaf_vals(name, seq, pts):
    if name == 'n': return tuple(pts)
    if name[0] == 'A': k = int(name[1]); return tuple(seq[p - k] for p in pts)
    return tuple(int(name) for _ in pts)
def evaluate(expr, n, a, lib):
    if isinstance(expr, str):
        if expr == 'n': return n
        if expr[0] == 'A': return a[n - int(expr[1])]
        if expr in lib: return evaluate(lib[expr], n, a, lib)
        return int(expr)
    op, x, y = expr; vx = evaluate(x, n, a, lib); vy = evaluate(y, n, a, lib)
    return None if vx is None or vy is None else OPS[op](vx, vy)
def size(e, lib):
    return 1 if isinstance(e, str) else 1 + size(e[1], lib) + size(e[2], lib)
def search(seq, lib, maxsize, ok=lambda e: True):
    """Перебор снизу вверх с отсевом одинаковых по значениям выражений; возвращает самое короткое, совпавшее на точках."""
    pts = list(range(START, SEEN)); target = tuple(seq[p] for p in pts); tried = 0
    by_size = {1: {}}
    for name, _ in BASE + [(k, 0) for k in lib]:
        try: v = tuple(evaluate(name, p, seq, lib) for p in pts)
        except Exception: continue
        if None in v: continue
        tried += 1
        if v not in by_size[1]: by_size[1][v] = name
        if v == target and ok(name): return name, tried
    seen = set(by_size[1])
    for s in range(3, maxsize + 1, 2):
        by_size[s] = {}
        for ls in range(1, s - 1, 2):
            rs = s - 1 - ls
            if rs not in by_size: continue
            for vx, ex in list(by_size[ls].items()):
                for vy, ey in list(by_size[rs].items()):
                    for op, f in OPS.items():
                        tried += 1
                        try: v = tuple(f(a, b) for a, b in zip(vx, vy))
                        except Exception: continue
                        if None in v or v in seen: continue
                        e = (op, ex, ey)
                        if v == target:
                            if ok(e): return e, tried
                            continue          # совпало на видимых, но АДА отвергла на невиданных — ищем дальше
                        seen.add(v); by_size[s][v] = e
    return None, tried
def holds(e, seq, lib):     # АДА-проверка: выражение предсказывает НЕВИДАННЫЕ числа (генерируем вперёд от увиденных)
    a = seq[:SEEN]
    for n in range(SEEN, len(seq)):
        v = evaluate(e, n, a, lib)
        if v != seq[n]: return False
        a.append(v)
    return True
def show(e):
    return e if isinstance(e, str) else f'({show(e[1])} {e[0]} {show(e[2])})'
def subtrees(e):
    if isinstance(e, str): return []
    return [e] + subtrees(e[1]) + subtrees(e[2])
if __name__ == '__main__':
    lib = {}; letters = (f'Δ{i}' for i in range(1, 10000)); log = []
    for rnd, maxsize in enumerate((5, 5, 7), 1):
        t0 = time.time(); solved = {}; work = 0
        for name, seq in TASKS.items():
            e, tried = search(seq, lib, maxsize, ok=lambda e, seq=seq: holds(e, seq, lib)); work += tried
            if e is not None: solved[name] = e
        print(f'\nКруг {rnd} (мысль до {maxsize} знаков, понятий в языке: {len(lib)}): решено {len(solved)}/{len(TASKS)}, '
              f'перебрано {work} вариантов, {time.time()-t0:.1f} с')
        for k, e in solved.items(): print(f'   {k}: a(n) = {show(e)}')
        log.append({'круг': rnd, 'решено': len(solved), 'перебор': work, 'понятий': len(lib)})
        # абстракция: куски размером ≥3, встречающиеся в ≥2 решениях, — в язык под новыми буквами
        cnt = Counter()
        for e in solved.values():
            for st in set(map(str, subtrees(e))): cnt[st] += 1
        added = 0
        for e in solved.values():
            for st in subtrees(e):
                if cnt[str(st)] >= 2 and size(st, lib) >= 3 and st not in lib.values():
                    nm = next(letters); lib[nm] = st; added += 1; cnt[str(st)] = 0
                    print(f'   новое понятие {nm} = {show(st)}' + ('  ← собрано из понятий ' + ', '.join(x for x in str(st).replace("'", ' ').split() if x.startswith('Δ')) if 'Δ' in str(st) else ''))
        if not added: print('   новых понятий нет')
    json.dump(log, open('обучение.json', 'w'), ensure_ascii=False, indent=1)
