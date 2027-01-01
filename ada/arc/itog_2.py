# Вторая часть (ARC-AGI-2, проверочные): две попытки по вере во все сохранённые голоса. Опыт — только из учебных задач.
import json, glob, os, collections
import numpy as np
import myslit, zdravyi
R = '/home/claude/runs/'; M = {'poB': 'ponyatiya', 'pnB': 'ponyatiya', 'prB': 'predmety', 'etB': 'etazhi', 'obB': 'obliki', 'mrB': 'miry', 'pgB': 'programma', 'szB': 'soyuz'}; E = myslit.experience(); T = collections.defaultdict(list)
for p, m in M.items():
    for q in glob.glob(R + p + '_ev.?'):
        for l in open(q):
            r = json.loads(l)
            for i, x in enumerate(r['осязание'][:3]): T[r['task']].append((m, i, (x[0], [np.array(o, np.int16) for o in x[1]], x[2])))
ok = []; n = 0; ok2 = []; m = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zdravyi.json'))); W = tuple(np.array(m[k]) for k in ('w', 'mu', 'sd'))
for f in sorted(os.listdir('/home/claude/arcdata/arc2/data/evaluation')):
    S = [q['output'] for q in json.load(open('/home/claude/arcdata/arc2/data/evaluation/' + f))['test']]; B = myslit.belief(T[f], E)[:2]; n += bool(B)
    if S in [[o.tolist() for o in b['ответ']] for b in B]: ok.append(f[:8])
    V = {}
    for a, i, x in T[f]: V.setdefault(a, ([], 0))[0].append((x[0], [o.tolist() for o in x[1]], x[2]))
    R_ = zdravyi.cands(V, E, json.load(open('/home/claude/arcdata/arc2/data/evaluation/' + f)))
    if S in zdravyi.top(R_, W): ok2.append(f[:8])
print('со здравым смыслом', len(ok2), ok2)
print('верно с двух попыток', len(ok), 'из 120:', ok, '; с догадкой', n)
