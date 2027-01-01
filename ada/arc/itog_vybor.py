# Итоговый выбор: быстрый ответ, если веры хватило на первых двух этажах; иначе полное раздумье и вторая попытка по опыту.
# python3 itog_vybor.py training|evaluation
import json, sys
import myslit, opyt_umeniy as op, vybor3, vybor2 as v
vybor3.MODS = vybor3.MODS + [m for m in ('obA', 'mrA', 'pgA', 'szA') if m not in vybor3.MODS]
D = sys.argv[1]; EN = [0.93, 0.9]
T = op.votes('training'); S = {f: op.sol('training', f) for f in T}; T2, S2 = op.fair2(); full = op.count({**T, **T2}, {**S, **S2}); TR = vybor3.table('training'); n0 = vybor3.learn(TR)
X = T if D == 'training' else op.votes(D); Y = S if D == 'training' else {f: op.sol(D, f) for f in X}; TX = TR if D == 'training' else vybor3.table(D); res = []; lv = {}
for f, V in X.items():
    E = full; n = n0
    if D == 'training':                                                        # задача не учится сама на себе
        E = {k: list(q) for k, q in full.items()}; n = vybor3.learn(TR, f)
        for k, (g, c) in op.count({f: V}, S).items(): E[k][0] -= g; E[k][1] -= c
    o, l, sec, b = op.run(V, E, EN + [2, 2]); a, C, _ = TX[f]
    if l < 2: way = myslit.NAMES[l]; x = o + [q for q in a if q not in o]; ans = x[:2]
    else: way = 'раздумье'; x = vybor3.second(a, C, n); ans = a[:1] + ([x] if x is not None else [])
    q = lv.setdefault(way, [0, 0, 0]); q[0] += 1; q[1] += ans[:1] == [Y[f]]; q[2] += Y[f] in ans; res.append({'task': f, 'решено_с_1': ans[:1] == [Y[f]], 'решено_с_2': Y[f] in ans, 'как думала': way})
print(D, 'с 1-й', sum(r['решено_с_1'] for r in res), 'с 2', sum(r['решено_с_2'] for r in res), '{как: [задач, верно с 1, верно с 2]}', lv); json.dump(res, open(v.R + f'{D}_result4.json', 'w'), ensure_ascii=False, indent=1)
old = {x['task'] for x in json.load(open(f'arc1_{D}_result.json')) if x['решено_с_2']}; N = {r['task'] for r in res if r['решено_с_2']}; print('было', len(old), 'новых', len(N - old), 'потеряно', sorted(old - N))
