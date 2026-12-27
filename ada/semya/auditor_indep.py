# Независимый аудитор (последний «человек» семьи): ничего не берёт у ядер семьи, сам заново считает первые члены
# ГРУБОЙ СИЛОЙ (прямой перебор всех объектов — совсем другой способ, чем у ядер), и проверяет, что закон, найденный
# семьёй, их предсказывает. Для домино — ещё и по формуле Кастелейна. Только после этого исход становится окончательным.
import itertools, json, math
from fractions import Fraction
R = json.load(open('итог_семьи.json'))
def brute(name, n):
    if name.startswith('строки без'):
        k = int(name.split()[2]); return sum('1' * k not in ''.join(s) for s in itertools.product('01', repeat=n))
    if name.startswith('независимые множества в полосе'):
        m = int(name.split()[-1].split('×')[0]); cells = [(i, j) for i in range(m) for j in range(n)]; c = 0
        for S in itertools.product((0, 1), repeat=len(cells)):
            on = {cells[i] for i, v in enumerate(S) if v}
            c += all((i + 1, j) not in on and (i, j + 1) not in on for i, j in on)
        return c
    if name.startswith('3-раскраски полосы'):
        m = int(name.split()[-1].split('×')[0]); cells = [(i, j) for i in range(m) for j in range(n)]; c = 0
        for S in itertools.product(range(3), repeat=len(cells)):
            col = dict(zip(cells, S)); c += all(col[(i, j)] != col.get((i + 1, j), -1) and col[(i, j)] != col.get((i, j + 1), -1) for i, j in cells)
        return c
    if name.startswith('домино'):
        m = int(name.split()[1].split('×')[0]); p = 1.0
        for j in range(1, math.ceil(m / 2) + 1):
            for k in range(1, math.ceil(n / 2) + 1): p *= 4 * math.cos(math.pi * j / (m + 1)) ** 2 + 4 * math.cos(math.pi * k / (n + 1)) ** 2
        return round(p) if n else 1
    if name == 'числа Каталана':   # прямой подсчёт правильных скобочных последовательностей
        return sum(all(sum(1 if ch == '(' else -1 for ch in s[:i + 1]) >= 0 for i in range(2 * n)) and s.count('(') == n
                   for s in itertools.product('()', repeat=2 * n))
    return None
LIMIT = {'строки': 14, 'независимые': 3, '3-раскраски': 3, 'домино': 12, 'числа Каталана': 8}
src = open('semya.py').read().split("TASKS = [")[0] if False else None
exec(open('../battery/battery.py').read().split("TASKS = [")[0])
exec(open('semya.py').read().split("# ---------- люди ----------")[0].split("LIB = ")[1].split('\n', 1)[1])
out = []
for name, kind, txt in R['исходы']:
    if kind != 2: out.append((name, kind, txt, 'аудит: не требуется' if kind != 2 else '')); continue
    spec = dict(task_list())[name]; seq = make_seq(spec, 30)
    lim = next(v for k, v in LIMIT.items() if name.startswith(k))
    # глубина перебора: сколько членов посилам
    ns = range(0, lim + 1) if not name.startswith(('независимые', '3-раскраски')) else range(0, max(1, 12 // int(name.split()[-1].split('×')[0])) + 1)
    bad = [n for n in ns if brute(name, n) != seq[n]]
    out.append((name, kind if not bad else 0, txt, f'аудит грубой силой n=0..{max(ns)}: ' + ('совпало' if not bad else f'РАСХОЖДЕНИЕ при n={bad}')))
    print(f'{"✔" if not bad else "✘"} {name}: {out[-1][3]}', flush=True)
json.dump(out, open('аудит.json', 'w'), ensure_ascii=False, indent=1)
