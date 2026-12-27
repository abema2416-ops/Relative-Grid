# ПОМОЩНИК (идея автора): придумывает НОВЫЕ понятия из того, что АДА уже нашла, даёт им новые буквы
# с номерами (Ψ₁, Ψ₂, …) и оставляет только те, что верны на ВСЕХ данных («да и да»: данные + охота на новых m).
# Материал: законы домино m×n, которые АДА нашла сама (по одному на каждую ширину).
import sys, itertools, math
sys.path.insert(0, '../domino')
exec(open('../domino/ada_domino.py').read().split("if __name__")[0])
LAWS = {}
sys.setrecursionlimit(100000)
for m in range(1, 11):
    learn = 16
    while True:
        seq = [tilings(m, n) for n in range(0, learn + 14)]; rec = bm(seq[:learn]); L = len(rec)
        if all(seq[i] == sum(rec[j] * seq[i-1-j] for j in range(L)) for i in range(L, len(seq))) or learn >= 256: break
        learn *= 2
    LAWS[m] = rec
    print(f'm={m}: порядок закона {len(rec)}', flush=True)
TRAIN = [m for m in LAWS if m <= 8]; HUNT = [m for m in LAWS if m > 8]
# Шаблоны понятий, которые помощник умеет составлять (это его «алфавит»; новые шаблоны можно дописывать)
order = lambda m: len(LAWS[m])
poly = lambda m: [1] + [-c for c in LAWS[m]]           # многочлен закона: x^L − c1 x^(L−1) − …
cands = []
for b, (fn, fname) in itertools.product((2, 3), ((math.floor, '⌊m/2⌋'), (math.ceil, '⌈m/2⌉'))):
    cands.append((f'порядок закона = {b}^{fname}', lambda m, b=b, fn=fn: order(m) == b ** fn(m / 2)))
cands.append(('порядок закона = m', lambda m: order(m) == m))
cands.append(('многочлен закона зеркальный (коэффициенты читаются одинаково с двух концов, со знаком)',
              lambda m: all(abs(p) == abs(q) for p, q in zip(poly(m), poly(m)[::-1]))))
cands.append(('при нечётном m закон только по чётным шагам (нечётные коэффициенты = 0)',
              lambda m: m % 2 == 0 or all(c == 0 for j, c in enumerate(LAWS[m]) if j % 2 == 0)))
cands.append(('все коэффициенты целые', lambda m: all(c.denominator == 1 for c in LAWS[m])))
cands.append(('последний коэффициент = ±1', lambda m: abs(LAWS[m][-1]) == 1))
print('\nПомощник проверяет понятия (учёба m ≤ 8, охота m = 9–10):')
names = iter(f'Ψ{chr(0x2080 + i)}' for i in range(1, 10)); found = []
for text, f in cands:
    tr = all(f(m) for m in TRAIN); hu = all(f(m) for m in HUNT)
    status = 'ПРИНЯТО' if tr and hu else ('убито охотой' if tr else 'неверно на учёбе')
    if status == 'ПРИНЯТО': nm = next(names); found.append((nm, text))
    else: nm = '  '
    print(f'  {nm} {status:16s} {text}')
print('\nНовые понятия АДА:'); [print(f'  {nm}: {t}') for nm, t in found]
