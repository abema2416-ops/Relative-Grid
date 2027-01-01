# Ада решает, как думать: ответить сразу или подумать помедленнее.
# Опыт (opyt_umeniy.json, только учебные задачи): как часто каждое умение право при такой уверенности и сколько секунд оно стоит.
# Сначала спрашиваются дешёвые умения. Если собранных голосов хватает — ответ сразу. Если нет — этаж глубже: облики, миры, понятия, этажи.
# python3 myslit.py задачи.json(папка) — или from myslit import think
import importlib, json, os, time
import numpy as np
import arc, uroki, duma
HERE = os.path.dirname(os.path.abspath(__file__)); OPYT = os.path.join(HERE, 'opyt_umeniy.json')
#        умение, этаж (0 — рефлекс, 1 — внимание, 2 — раздумье, 3 — глубокое раздумье)
LEVELS = [('predmety', 0), ('ruka', 0), ('svyazi', 0), ('osyazanie', 1), ('duma', 1), ('vzglyad', 1), ('kuski', 1), ('soedinenie', 1), ('metody', 1), ('obliki', 2), ('programma', 2), ('instrukcii', 2), ('miry', 2), ('ponyatiya', 3), ('etazhi', 3), ('soyuz', 3)]
NAMES = ['рефлекс', 'внимание', 'раздумье', 'глубокое раздумье']; ENOUGH = [0.93, 0.9, 0.85, 2.0]
def bins(f): return '1' if f >= 0.995 else '≥0.6' if f >= 0.6 else '>0' if f > 0 else '0'
def experience(): return {tuple(k.split('|')): v for k, v in json.load(open(OPYT)).items()} if os.path.exists(OPYT) else {}

def ask(mod, pairs, tests, task):
    """Спросить умение: [(слова, ответы, уверенность)]"""
    if mod == 'metody': return [(n, [f(t) for t in tests], 1.0) for n, f in arc.solve(task, budget=6)[:2]]
    if mod == 'vzglyad': import vzglyad; r = vzglyad.learn_view(pairs, tests, P=arc.P)[:3]
    elif mod == 'kuski': import vzglyad; r = [(n, f, 1.0) for n, f in vzglyad.learn_pieces_vote(pairs, tests)[:2]]
    elif mod == 'ponyatiya':
        import ponyatiya as p; r = []
        for obj in (False, True):
            p.OBJ = obj; p.LIMIT = 2.5; r += [q[:3] for q in p.learn(pairs, tests, budget=25)[:2]]
            if any(q[2] == 1 for q in r): break
    else: r = importlib.import_module(mod).learn(pairs, tests)[:3]
    out = []
    for q in r:
        o = [uroki.safe(q[1], t) for t in tests]
        if all(x is not None and x.size and max(x.shape) <= 30 for x in o): out.append((q[0], o, q[2]))
    return out

def belief(votes, E):
    """Сложить голоса: разные умения, пришедшие к одному ответу, укрепляют друг друга."""
    box = {}
    for mod, i, (say, o, fe) in votes:
        g, n = E.get((mod, str(i), bins(fe)), (0, 0)); p = (g + 0.5) / (n + 4.0); k = b''.join(x.tobytes() + bytes(x.shape) for x in o); q = box.setdefault(k, {'не': 1.0, 'ответ': o, 'слова': say, 'лучший': 0, 'кто': {}})
        if p > q['кто'].get(mod, 0): q['не'] *= (1 - p) / (1 - q['кто'].get(mod, 0)); q['кто'][mod] = p
        if p > q['лучший']: q['лучший'] = p; q['слова'] = say
    return sorted(box.values(), key=lambda q: q['не'])

def think(task, E=None, log=None, cap=(20, 15, 20, 60), levels=4):
    E = experience() if E is None else E; pairs = [(arc.A(p['input']), arc.A(p['output'])) for p in task['train']]; tests = [arc.A(p['input']) for p in task['test']]; votes = []; t0 = time.time(); raw = []
    for lvl in range(levels):
        for mod, l in LEVELS:
            if l != lvl: continue
            t = time.time()
            try: r = duma.alarm(cap[lvl] if mod != 'etazhi' else 45, lambda: ask(mod, pairs, tests, task)) or []
            except Exception as e: r = []
            raw.append((mod, [(s, [x.tolist() for x in o], round(float(f), 3)) for s, o, f in r], round(time.time() - t, 1))); votes += [(mod, i, q) for i, q in enumerate(r)]
        B = belief(votes, E)
        if B and 1 - B[0]['не'] >= ENOUGH[lvl]: break
    B = belief(votes, E)
    if log is not None: log.update({'этаж': NAMES[lvl], 'секунд': round(time.time() - t0, 1), 'вера': round(1 - B[0]['не'], 3) if B else 0, 'слова': B[0]['слова'] if B else '', 'голоса': raw})
    if lvl >= 2 and B:                                                         # думала долго — проверь догадки здравым смыслом
        import zdravyi
        m = json.load(open(os.path.join(HERE, 'zdravyi.json'))); V = {}
        for mod, L, t in raw: V[mod] = ([(s, o, f) for s, o, f in L], t)
        return zdravyi.top(zdravyi.cands(V, E, task), tuple(np.array(m[k]) for k in ('w', 'mu', 'sd')))
    return [[x.tolist() for x in q['ответ']] for q in B[:2]]
