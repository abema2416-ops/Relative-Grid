# Тета + «кирпичи» Рамануджана и Тао: делители (τ, σ, Ω — арифметика Рамануджана),
# суммы и произведения множеств высот (аддитивная комбинаторика Тао: |A+A|, |A·A|, удвоение).
exec(open('ada_versions3.py').read().split('\nseen = {}')[0])
import math
def Om(n):
    c, d = 0, 2
    while n > 1:
        while n % d == 0: n //= d; c += 1
        d += 1
    return c
tau = lambda n: sum(n % d == 0 for d in range(1, n + 1))
_f = feats
def feats(h):
    F = _f(h); A = sorted(set(h)); B = [x for x in A if x > 1]
    F['Omax'] = max(Om(x) for x in h); F['Osum'] = sum(Om(x) for x in A)
    F['taumax'] = max(tau(x) for x in h)
    F['sumset'] = len({a + b for a in A for b in A}); F['prodset'] = len({a * b for a in A for b in A})
    F['pdbl'] = round(F['prodset'] / len(A), 1) if A else 0      # удвоение по умножению
    F['inside'] = sum(1 for a in B for b in B if a < b and b % a == 0)   # пары «одна высота делит другую»
    return F
KEYS3 = KEYS2 + ['Omax', 'Osum', 'taumax', 'sumset', 'prodset', 'inside']
seen = {}
for f in sum(STAGES, []) + ['ex_7x3.txt', 'ex_3x11.txt', 'ex_4x8.txt']: seen.update(load(f))
ex = {h: l for h, l in load('ex_6x5.txt').items() if h not in seen}; hd, mx = hardest(ex)
for name, keys in (('тета (как было)', KEYS2), ('тета + Рамануджан и Тао', KEYS3)):
    rules = mine_w(seen, keys, FLAGS2, VAL_CONST + VAL_FORM, 3, 3)
    got, wrong = run(rules, ex); hg, hw = run(rules, hd)
    print(f'{name:26s} правил {len(rules):2d} | 6×5: ответила {got}/{len(ex)} ({got/len(ex):.1%}), ошибок {len(wrong)} | трудные {hg}/{len(hd)}, ошибок {len(hw)}', flush=True)
    new = [nm for nm, p, vn, vf in rules if any(k in nm for k in ['Om', 'tau', 'sumset', 'prodset', 'inside'])]
    for nm, p, vn, vf in rules:
        if nm in new: print('    новое правило: если', nm, '→ ℓ =', vn)
