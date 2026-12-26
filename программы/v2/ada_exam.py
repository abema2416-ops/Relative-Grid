import sys
# Тета-90 + лес из чистых листьев: много деревьев на разных наборах признаков; ответ даётся,
# если хотя бы один чистый лист (0 исключений, ≥20 фигур, ≥3 ширин) уверен и ни один не спорит.
src=open('ada_tree.py').read().split("tree = DecisionTreeClassifier")[0]
src=src.replace("'ex_4x8.txt']", "'ex_4x8.txt','ex_6x5.txt']").replace("load('ex_6x5.txt')", "load(EXAM)")
EXAM=sys.argv[3]
exec(src)
import random as _r
trees = []
for s in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60):
    rr = _r.Random(s); cols = sorted(rr.sample(range(len(NUM)), rr.randint(6, len(NUM))))
    t = DecisionTreeClassifier(min_samples_leaf=int(sys.argv[2]) if len(sys.argv) > 2 else 20, random_state=s, max_features=None).fit(X[:, cols], y)
    lf = t.apply(X[:, cols]); good = {}
    for v in set(lf):
        idx = lf == v
        if len(set(y[idx])) == 1 and len(set(W[idx])) >= 3: good[v] = int(y[idx][0])
    trees.append((t, cols, good))
print('деревьев', len(trees), 'чистых листьев всего', sum(len(g) for _, _, g in trees))
def ada(h):
    F = feats(h)
    for nm, p, vn, vf in rules:
        if p(F): return vf(F)
    x = np.array([[F[k] for k in NUM]], float); votes = set()
    for t, cols, good in trees:
        v = t.apply(x[:, cols])[0]
        if v in good: votes.add(good[v])
    return F['m'] + votes.pop() if len(votes) == 1 else None
if len(sys.argv)>4 and sys.argv[4]=='rules':
    trees=[]
for name, D in (('все '+EXAM, ex), (f'самые трудные ℓ={mx}', hd)):
    a = {h: ada(h) for h in D}; got = sum(v is not None for v in a.values()); bad = [(h, a[h], D[h]) for h in D if a[h] is not None and a[h] != D[h]]
    print(f'{name:18s}: ответила {got}/{len(D)} ({got/len(D):.1%}), ошибок {len(bad)}', bad[:3], flush=True)
