# Исправление по уроку: решения должны быть РАЗНЫМИ. Разнообразная выборка: каждый раз случайно закрепляем 3 числа
# в случайные цвета (если так нельзя — пропуск). Кент = числа с одинаковым цветом во всех решениях, только в начале 1..P.
import sys, time, random, json
from collections import Counter
exec(open('kents.py').read().split("if __name__")[0])
NL, NS, LIM = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); TARGETS = list(map(int, sys.argv[4:]))
from pysat.solvers import Glucose4
v, cl = base(NL, 5); s = Glucose4(bootstrap_with=cl); rng = random.Random(1); sols = set(); tries = 0; t = time.time()
while len(sols) < NS and tries < NS * 6:
    tries += 1; ass = [v(x, rng.randrange(5)) for x in rng.sample(range(10, NL + 1), 3)]
    s.conf_budget(20000)
    if s.solve_limited(assumptions=ass) is True:
        m = set(l for l in s.get_model() if l > 0); sols.add(tuple(next(c for c in range(5) if v(x, c) in m) for x in range(1, NL + 1)))
sols = list(sols); print(f'учёба: N={NL}, разных решений {len(sols)} (попыток {tries}) за {time.time()-t:.0f} с', flush=True)
cnt = [Counter(sv[x] for sv in sols) for x in range(NL)]
fixed = {x + 1: c.most_common(1)[0][0] for x, c in enumerate(cnt) if c.most_common(1)[0][1] == len(sols)}
print(f'  общая часть: у {len(fixed)} чисел цвет одинаков во всех решениях: {sorted(fixed)[:30]}', flush=True)
pre = 0
while pre + 1 in fixed: pre += 1
print(f'  сплошное общее начало: 1..{pre}', flush=True)
fix = lambda K: (lambda v, N: [[v(x, c)] for x, c in K.items() if x <= N])
variants = [('без кентов', {})] + [(f'начало 1..{P}', {x: fixed[x] for x in range(1, P + 1)}) for P in sorted({pre, max(pre//2,1)}) if P > 0] + [('вся общая часть', fixed)]
for N in TARGETS:
    for name, K in variants:
        r, tt = timed(N, 5, lambda v, K=K, N=N: fix(K)(v, N), LIM); print(f'проверка N={N}, {name:16s}: {r:9s} {tt:6.1f} с', flush=True)
