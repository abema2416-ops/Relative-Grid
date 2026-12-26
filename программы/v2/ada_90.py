# Тета-90: ответы вида m = min(разных высот, 1+R) и m+1 (на 31 051 рельефе ℓ всегда m или m+1),
# плюс признаки Рамануджана–Тао; правило должно быть верно на ≥3 ширинах.
exec(open('ada_tao.py').read().split('\nseen = {}')[0])
_g = feats
def feats(h):
    F = _g(h); F['m'] = min(F['distinct'], (F['w'] > 1) + F['R']); F['dR'] = F['distinct'] - ((F['w'] > 1) + F['R'])
    return F
VAL_M = [('m', lambda F: F['m']), ('m+1', lambda F: F['m'] + 1)]
KEYS4 = KEYS3 + ['m', 'dR']
seen = {}
for f in sum(STAGES, []) + ['ex_7x3.txt', 'ex_3x11.txt', 'ex_4x8.txt']: seen.update(load(f))
ex = {h: l for h, l in load('ex_6x5.txt').items() if h not in seen}; hd, mx = hardest(ex)
for name, vals, keys in (('тета+РТ', VAL_CONST + VAL_FORM, KEYS3), ('тета-90', VAL_M + VAL_CONST + VAL_FORM, KEYS4)):
    rules = mine_w(seen, keys, FLAGS2, vals, 3, 3)
    got, wrong = run(rules, ex); hg, hw = run(rules, hd)
    print(f'{name:9s} правил {len(rules):2d} | 6×5: ответила {got}/{len(ex)} ({got/len(ex):.1%}), ошибок {len(wrong)} | трудные {hg}/{len(hd)} ({hg/len(hd):.0%}), ошибок {len(hw)}', flush=True)
    if wrong: print('   ', wrong[:3])
print('правила тета-90:'); [print('   если', nm, '→ ℓ =', vn) for nm, p, vn, vf in rules]
