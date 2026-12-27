# АДА учится кентам «общая часть» и «частота» на 5 цветах: учёба на лёгком N, проверка — ускоряет ли на трудном N.
import sys, time, json
from collections import Counter
exec(open('kents.py').read().split("if __name__")[0])
NL, NS, LIM = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); TARGETS = list(map(int, sys.argv[4:]))
t = time.time(); sols = enum(NL, 5, NS); print(f'учёба: 5 цветов, N={NL}, решений {len(sols)} за {time.time()-t:.0f} с', flush=True)
cnt = [Counter(s[x] for s in sols) for x in range(NL)]
def kent(th):   # числа, у которых один цвет в доле ≥ th решений
    return {x + 1: c.most_common(1)[0][0] for x, c in enumerate(cnt) if c.most_common(1)[0][1] / len(sols) >= th}
for th in (1.0, 0.95, 0.9, 0.8):
    k = kent(th); print(f'  кент «цвет закреплён в ≥{th:.0%} решений»: {len(k)} чисел из {NL}; первые: {sorted(k.items())[:12]}', flush=True)
mir = Counter()
for s in sols:
    for M in range(NL - 5, NL + 6):
        if all(s[x-1] == s[M-x-1] for x in range(1, NL+1) if 1 <= M-x <= NL): mir[M] += 1
print('  зеркала среди решений:', dict(mir) or 'нет', flush=True)
fix = lambda K: (lambda v, N: [[v(x, c)] for x, c in K.items() if x <= N])
variants = [('без кентов', {})] + [(f'≥{th:.0%}', kent(th)) for th in (1.0, 0.95, 0.9, 0.8)]
res = {}
for N in TARGETS:
    for name, K in variants:
        r, tt = timed(N, 5, lambda v, K=K, N=N: fix(K)(v, N), LIM)
        res[f'{N} {name}'] = (r, round(tt, 1)); print(f'проверка N={N}, {name:10s}: {r:9s} {tt:6.1f} с', flush=True)
json.dump(res, open('learnk.json', 'w'), ensure_ascii=False, indent=1)
