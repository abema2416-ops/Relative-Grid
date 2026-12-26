# Тета-90 + «дерево чистых листьев»: решает, ℓ = m или m+1. Лист отвечает, только если на учёбе
# в нём 0 исключений, ≥20 фигур и ≥3 разных ширины; иначе молчит (перебор).
exec(open('ada_90.py').read().split('\nseen = {}')[0])
import numpy as np
from sklearn.tree import DecisionTreeClassifier
_q = feats
def feats(h):
    F = _q(h); A = sorted(set(h)); B = [x for x in A if x > 1]
    F['prodin'] = sum(1 for a in B for b in B for c in B if a <= b and a * b == c)        # высота = произведение двух других
    F['eqadj'] = sum(a == b for a, b in zip(h, h[1:]))
    F['jumps'] = sum(abs(a - b) > 1 for a, b in zip(h, h[1:]))
    F['Rnomax'] = R(tuple(x for x in h if x != max(h))) if len(A) > 1 else 0
    F['first_max'] = h.index(max(h)); F['min_pos_edge'] = int(h[0] == min(h) or h[-1] == min(h))
    F['diffgcd'] = math.gcd(*[abs(a - b) for a, b in zip(h, h[1:])]) if len(h) > 1 else 0
    return F
NUM = KEYS4 + FLAGS2 + ['prodin', 'eqadj', 'jumps', 'Rnomax', 'first_max', 'min_pos_edge', 'diffgcd']
seen = {}
for f in sum(STAGES, []) + ['ex_7x3.txt', 'ex_3x11.txt', 'ex_4x8.txt']: seen.update(load(f))
ex = {h: l for h, l in load('ex_6x5.txt').items() if h not in seen}; hd, mx = hardest(ex)
rules = mine_w(seen, KEYS4, FLAGS2, VAL_M + VAL_CONST + VAL_FORM, 3, 3)
Hs = list(seen); FS = [feats(h) for h in Hs]; X = np.array([[F[k] for k in NUM] for F in FS], float)
y = np.array([seen[h] - F['m'] for h, F in zip(Hs, FS)]); W = np.array([len(h) for h in Hs])
print('классы ℓ−m на учёбе:', dict(zip(*np.unique(y, return_counts=True))))
tree = DecisionTreeClassifier(min_samples_leaf=20, random_state=0).fit(X, y)
leaf = tree.apply(X); good = {}
for lf in set(leaf):
    idx = leaf == lf
    if len(set(y[idx])) == 1 and len(set(W[idx])) >= 3: good[lf] = int(y[idx][0])
print('чистых листьев (≥3 ширины):', len(good), 'из', len(set(leaf)))
def ada(h):
    F = feats(h)
    for nm, p, vn, vf in rules:
        if p(F): return vf(F)
    lf = tree.apply(np.array([[F[k] for k in NUM]], float))[0]
    if lf in good: return F['m'] + good[lf]
    return None
for name, D in (('все 6×5', ex), (f'самые трудные ℓ={mx}', hd)):
    a = {h: ada(h) for h in D}; got = sum(v is not None for v in a.values()); bad = [(h, a[h], D[h]) for h in D if a[h] is not None and a[h] != D[h]]
    print(f'{name:18s}: ответила {got}/{len(D)} ({got/len(D):.1%}), ошибок {len(bad)}', bad[:3])
