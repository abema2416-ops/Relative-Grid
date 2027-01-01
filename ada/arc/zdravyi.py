# Здравый смысл при выборе ответа.
# Примеры подчиняются общим законам (сколько цветов, сколько предметов, что меняется, есть ли симметрия). Догадка, которая их нарушает, подозрительна.
# Веса: насколько верить умению, согласию умений и нарушенным законам — учатся только на учебных задачах.
import json, sys
import numpy as np
from scipy import ndimage as nd
import myslit, opyt_umeniy as op

def facts(a, b):
    """Факты об одной паре вход→ответ; закон задачи — факт, одинаковый во всех примерах."""
    A, B = set(np.unique(a).tolist()), set(np.unique(b).tolist()); same = a.shape == b.shape; f = {}
    f['новые цвета'] = tuple(sorted(B - A)); f['пропали цвета'] = tuple(sorted(A - B)); f['нет новых цветов'] = not (B - A); f['цветов в ответе'] = len(B); f['цвета ответа'] = tuple(sorted(B)); f['все цвета остались'] = not (A - B)
    f['размер тот же'] = same; f['высота ответа'] = b.shape[0]; f['ширина ответа'] = b.shape[1]; f['ответ квадратный'] = b.shape[0] == b.shape[1]; f['отношение высот'] = b.shape[0] / a.shape[0]; f['отношение ширин'] = b.shape[1] / a.shape[1]
    f['слева-справа симметричен'] = np.array_equal(b, b[:, ::-1]); f['сверху-снизу симметричен'] = np.array_equal(b, b[::-1]); f['диагональ симметрична'] = b.shape[0] == b.shape[1] and np.array_equal(b, b.T)
    n8 = lambda g: nd.label(g != 0, np.ones((3, 3)))[1]; f['предметов столько же'] = n8(a) == n8(b); f['предметов в ответе'] = n8(b)
    f['клеток столько же'] = int((a != 0).sum()) == int((b != 0).sum()); cnt = lambda g: np.bincount(g.ravel(), minlength=10); f['цвета сохраняют число клеток'] = np.array_equal(cnt(a), cnt(b)); f['набор чисел клеток тот же'] = sorted(cnt(a)) == sorted(cnt(b))
    mono = lambda g: sum(nd.label(g == c)[1] for c in np.unique(g) if c); f['одноцветных кусков столько же'] = mono(a) == mono(b)
    if same:
        d = a != b; f['меняются только цвета'] = tuple(sorted(set(a[d].tolist()))); f['становятся только'] = tuple(sorted(set(b[d].tolist()))); f['меняется только пустота'] = set(a[d].tolist()) <= {0}; f['только исчезают'] = set(b[d].tolist()) <= {0}; f['край не меняется'] = not (d[0].any() or d[-1].any() or d[:, 0].any() or d[:, -1].any()); f['что-то меняется'] = bool(d.any())
        for c in A & B: f[f'цвет {c} стоит на месте'] = np.array_equal(a == c, b == c); f[f'цвет {c} не пропадает'] = bool((b[a == c] == c).all())
    else:
        f['ответ — кусок входа'] = any(np.array_equal(a[y:y+b.shape[0], x:x+b.shape[1]], b) for y in range(a.shape[0]-b.shape[0]+1) for x in range(a.shape[1]-b.shape[1]+1)) if b.shape[0] <= a.shape[0] and b.shape[1] <= a.shape[1] else False
    return f

def broken(pairs, tests, outs):
    """Сколько законов задачи нарушает догадка: (число нарушенных, доля)."""
    F = [facts(a, b) for a, b in pairs]; law = {k: v for k, v in F[0].items() if all(k in f and f[k] == v for f in F)}; bad = tot = 0
    for t, o in zip(tests, outs):
        g = facts(t, o)
        for k, v in law.items():
            if k in g: tot += 1; bad += g[k] != v
    return bad, bad / max(tot, 1), not any(t.shape == o.shape and np.array_equal(t, o) for t, o in zip(tests, outs))

def cands(V, E, task, hint=()):
    """Все догадки задачи с приметами."""
    W = [(m, i, (s, [np.array(x, np.int16) for x in o], fe)) for m, (L, _) in V.items() for i, (s, o, fe) in enumerate(L)]; B = myslit.belief(W, E); P = [(np.array(p['input'], np.int16), np.array(p['output'], np.int16)) for p in task['train']]; T = [np.array(p['input'], np.int16) for p in task['test']]; R = []
    who = {}
    for m, i, (s, o, fe) in W: k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = who.setdefault(k, [set(), 0.0, 0]); q[0].add(m); q[1] = max(q[1], fe); q[2] += i == 0
    for r, b in enumerate(B[:12]):
        k = b''.join(x.tobytes() + bytes(x.shape) for x in b['ответ']); m, fe, top = who[k]; p = min(max(1 - b['не'], 1e-3), 1 - 1e-3); nb, sh, moved = broken(P, T, b['ответ'])
        R.append(([1.0, np.log(p / (1 - p)), len(m), fe, top, nb, sh, float(moved), float(r == 0)] + [float([x.tolist() for x in b['ответ']] == h) for h in (tuple(hint) + (None, None))[:2]], [x.tolist() for x in b['ответ']]))
    return R

def fit(X, y, g, steps=400, lam=0.3):
    """Выбор внутри задачи: вес догадки = экспонента от примет (мягкий максимум по догадкам одной задачи)."""
    w = np.zeros(X.shape[1]); mu, sd = X.mean(0), X.std(0) + 1e-9; mu[0], sd[0] = 0, 1; Z = (X - mu) / sd; n = g.max() + 1
    for _ in range(steps):
        s = Z @ w; s = s - np.array([s[g == i].max() for i in range(n)])[g]; e = np.exp(s); p = e / np.bincount(g, e, n)[g]; ey = e * y; q = ey / np.maximum(np.bincount(g, ey, n)[g], 1e-12); w += 0.5 * (Z.T @ (q - p) / n - lam * w / n)
    return w, mu, sd

def hints(D, TR, f, n0=None):
    """Что посоветовал прежний выбор по опыту: первая и вторая попытка."""
    import vybor3
    a, C, _ = D[f]; n = vybor3.learn(TR, f) if n0 is None else n0; return (a[0] if a else None, vybor3.second(a, C, n))

def pack(data, S, L):
    X = []; y = []; g = []; k = 0
    for f in L:
        R = data[f]
        if R and any(o == S[f] for _, o in R): X += [x for x, _ in R]; y += [o == S[f] for _, o in R]; g += [k] * len(R); k += 1
    return np.array(X), np.array(y, float), np.array(g)
def top(R, m): w, mu, sd = m; return [o for _, o in sorted(R, key=lambda q: -float(((np.array(q[0]) - mu) / sd) @ w))[:2]]

if __name__ == '__main__':                                                     # python3 zdravyi.py training | evaluation
    import vybor3, vybor2 as v
    vybor3.MODS = vybor3.MODS + [m for m in ('obA', 'mrA', 'pgA', 'szA') if m not in vybor3.MODS]
    T = op.votes('training'); S = {f: op.sol('training', f) for f in T}; T2, S2 = op.fair2(); full = op.count({**T, **T2}, {**S, **S2}); TR = vybor3.table('training'); J = lambda D, f: json.load(open(op.D1 + D + '/' + f)); data = {}
    for f, V in T.items():
        E = {k: list(q) for k, q in full.items()}
        for k, (g, n) in op.count({f: V}, S).items(): E[k][0] -= g; E[k][1] -= n
        data[f] = cands(V, E, J('training', f), hints(TR, TR, f))
    F = sorted(data); m = fit(*pack(data, S, F)); json.dump({'w': m[0].tolist(), 'mu': m[1].tolist(), 'sd': m[2].tolist()}, open('zdravyi.json', 'w')); D = sys.argv[1]
    if D == 'training':
        pred = {}
        for k in range(10):
            mk = fit(*pack(data, S, [f for i, f in enumerate(F) if i % 10 != k]))
            for i, f in enumerate(F):
                if i % 10 == k: pred[f] = top(data[f], mk)
        Y = S; X = data
    else: TD = vybor3.table(D); n0 = vybor3.learn(TR); VD = op.votes(D); X = {f: cands(V, full, J(D, f), hints(TD, TR, f, n0)) for f, V in VD.items()}; Y = {f: op.sol(D, f) for f in X}; pred = {f: top(R, m) for f, R in X.items()}
    print(D, 'верный ответ среди догадок', sum(any(o == Y[f] for _, o in R) for f, R in X.items()), '| с 1-й', sum(pred[f][:1] == [Y[f]] for f in pred), 'с 2', sum(Y[f] in pred[f] for f in pred)); print(dict(zip(['1', 'вера', 'умений', 'уверенность', 'первых мест', 'нарушено', 'доля', 'изменилось', 'первый', 'опыт 1', 'опыт 2'], [round(float(x), 2) for x in m[0]])))
    old = {x['task'] for x in json.load(open(f'arc1_{D}_result.json')) if x['решено_с_2']}; N = {f for f in pred if Y[f] in pred[f]}; print('было', len(old), 'новых', len(N - old), 'потеряно', sorted(old - N)); json.dump([{'task': f, 'решено_с_1': pred[f][:1] == [Y[f]], 'решено_с_2': Y[f] in pred[f]} for f in sorted(pred)], open(v.R + f'{D}_result5.json', 'w'))
