# Опыт Ады: собрать общие данные о своих умениях и проверить, когда хватает быстрого ответа.
# python3 opyt_umeniy.py собрать | python3 opyt_umeniy.py проверить training|evaluation
import json, os, sys, glob
import numpy as np
import myslit, vybor2 as v, vybor3
HERE = os.path.dirname(os.path.abspath(__file__)); R = '/home/claude/runs/'; D1 = '/home/claude/arcdata/arc1/data/'
FILES = {'predmety': ['prA'], 'ruka': ['ruA'], 'svyazi': ['svA'], 'osyazanie': ['osA'], 'duma': ['duA'], 'soedinenie': ['soA'], 'obliki': ['obA'], 'miry': ['mrA'], 'programma': ['pgA'], 'soyuz': ['szA'], 'ponyatiya': ['poA', 'pnA'], 'etazhi': ['etM']}
COST = {'предмет': 0}
def votes(D):
    """Сохранённые голоса всех умений: задача → {умение: ([(слова, ответы, уверенность)], секунды)}."""
    s = 'tr' if D == 'training' else 'ev'; T = {}
    for f, r in v.base(D).items():
        T[f] = {'metody': ([(x[0], x[1], 1.0) for x in r['методы'][:2]], 7.0), 'vzglyad': ([tuple(x[:3]) for x in r['взгляд'][:3]], 2.0), 'kuski': ([(x[0], x[1], 1.0) for x in r['куски'][:2]], 0.5)}
    for m, L in FILES.items():
        for p in L:
            for f, r in v.load(f'{p}_{s}.?').items():
                q = T[f].setdefault(m, ([], 0.0)); T[f][m] = (q[0] + [tuple(x[:3]) for x in r['осязание'][:3]], q[1] + r['время'])
    return T
def sol(D, f): return [q['output'] for q in json.load(open(D1 + D + '/' + f))['test']]

def count(T, S, skip=()):
    E = {}
    for f, V in T.items():
        if f in skip: continue
        for m, (L, _) in V.items():
            for i, (_, o, fe) in enumerate(L):
                q = E.setdefault((m, str(i), myslit.bins(fe)), [0, 0]); q[1] += 1; q[0] += o == S[f]
    return E

def run(V, E, enough=None):
    """Как бы Ада думала: этаж за этажом, пока веры не хватит."""
    enough = enough or myslit.ENOUGH; W = []; sec = 0
    for lvl in range(4):
        for m, l in myslit.LEVELS:
            if l == lvl and m in V: L, t = V[m]; sec += t; W += [(m, i, (s, [np.array(x, np.int16) for x in o], fe)) for i, (s, o, fe) in enumerate(L)]
        B = myslit.belief(W, E)
        if B and 1 - B[0]['не'] >= enough[lvl]: break
    return [[x.tolist() for x in q['ответ']] for q in B[:2]], lvl, sec, (1 - B[0]['не'] if B else 0)

def fair2():
    """Опыт на честном тренировочном наборе второй части."""
    T, S = {}, {}
    for p in glob.glob(R + 'z_*.?'):
        m = os.path.basename(p)[2:-2]
        for l in open(p):
            r = json.loads(l); f = '2:' + r['task']; S[f] = S.get(f) or [q['output'] for q in json.load(open('/home/claude/arcdata/arc2/data/training/' + r['task']))['test']]; T.setdefault(f, {})[m] = ([tuple(x[:3]) for x in r['осязание'][:3]], r['время'])
    return T, S

if __name__ == '__main__':
    T = votes('training'); S = {f: sol('training', f) for f in T}; T2, S2 = fair2(); full = count({**T, **T2}, {**S, **S2})
    if sys.argv[1] == 'собрать':
        json.dump({'|'.join(k): q for k, q in sorted(full.items())}, open(myslit.OPYT, 'w'), ensure_ascii=False, indent=0)
        for k, (g, n) in sorted(full.items(), key=lambda q: -q[1][0] / q[1][1])[:12]: print(k, f'{g}/{n}')
    else:
        D = sys.argv[2]; X = T if D == 'training' else votes(D); Y = S if D == 'training' else {f: sol(D, f) for f in X}; res = {}
        for en in ([.93, .9, .85, 2], [2, 2, 2, 2]) + (([.97, .95, .9, 2], [.9, .85, .8, 2]) if D == 'training' else ()):
            a1 = a2 = 0; lv = [[0, 0] for _ in range(4)]; tm = 0; ok = set()
            for f, V in X.items():
                E = full
                if D == 'training':                                            # задача не учится сама на себе
                    E = {k: list(q) for k, q in full.items()}
                    for k, (g, n) in count({f: V}, S).items(): E[k][0] -= g; E[k][1] -= n
                o, l, sec, _ = run(V, E, en); a1 += o[:1] == [Y[f]]; a2 += Y[f] in o; lv[l][0] += 1; lv[l][1] += Y[f] in o; tm += sec
                if Y[f] in o: ok.add(f)
            print(D, en, 'с 1-й', a1, 'с 2', a2, 'по этажам [задач, верно]', lv, 'сек на задачу', round(tm / len(X), 1)); res[str(en)] = sorted(ok)
        json.dump(res, open(R + f'mysl_{D}.json', 'w'))
