# Доверие: Ада учится на учебных задачах, какой своей части когда верить.
# Каждая догадка несёт «голос» = log(шанс, что она верна) своей разновидности; голоса за один ответ складываются
# (не полностью: части Ады похожи друг на друга). Проверка — на спрятанных пятых долях учебных задач.
import json, math, os, sys
from vybor2 import base, load
HERE = os.path.dirname(os.path.abspath(__file__)); R = '/home/claude/runs/'
MODS = ['os', 'ru', 'du', 'sv', 'so']; NAMES = dict(zip(MODS, ['осязание', 'рука', 'дума', 'связи', 'соединение']))

def kind(src, n, rank, fe):
    w = n.split(' ')[0].rstrip(':')
    if src in ('методы',): w = 'урок' if 'урок «' in n else 'основы' if n.split(' ')[0].rstrip(':') in ('перекраска', 'дорисовка', 'движение', 'клетки') else 'цепь' if '→' in n else 'прочее'
    if src == 'куски': k = int(n.rsplit('объяснений: ', 1)[1][:-1]); w = 'много' if k >= 5 else 'мало'
    if ' → числа' in n: w += '+числа'
    elif 'взгляд на куски' in n and src != 'куски': w += '+куски'
    elif 'осязание [' in n and src == 'so': w += '+осязание'
    b = 'да' if fe == 1 else 'нет' if fe == 0 else 'полу' if fe >= 0.5 else 'мало'
    return (src, w, min(rank, 2), b), (src, min(rank, 2), b), (src, b)

def tasks(D):
    B = base(D); s = 'tr' if D == 'training' else 'ev'; X = {m: load(f'{m}A_{s}.*') for m in MODS}; out = {}
    for f, r in sorted(B.items()):
        S = [q['output'] for q in json.load(open(f'/home/claude/arcdata/arc1/data/{D}/' + f))['test']]; g = []
        for i, x in enumerate(r['методы']): g.append((kind('методы', x[0], i, 1), x[1], x[0]))
        for i, x in enumerate(r['взгляд']): g.append((kind('взгляд', x[0], i, x[2]), x[1], x[0]))
        for i, x in enumerate(r['куски']): g.append((kind('куски', x[0], i, 1), x[1], x[0]))
        for m in MODS:
            for i, x in enumerate(X[m].get(f, {}).get('осязание', [])): g.append((kind(m, x[0], i, x[2]), x[1], x[0]))
        out[f] = (g, S)
    return out

def learn_trust(T):
    """Как часто права каждая разновидность (мало случаев → ближе к более общей)."""
    c = {}
    for g, S in T:
        for ks, o, _ in g:
            for k in ks: q = c.setdefault(k, [0, 0]); q[0] += 1; q[1] += o == S
    def p(ks):
        r = 0.3
        for k in reversed(ks): n, y = c.get(k, (0, 0)); r = (y + 4 * r) / (n + 4)
        return min(max(r, 0.01), 0.99)
    return p

def rank(g, p, damp):
    box = {}
    for ks, o, n in g: box.setdefault(json.dumps(o), []).append((p(ks), n))
    def score(v):
        v = sorted((q for q, _ in v), reverse=True); return sum(math.log(q / (1 - q)) * (1 if i == 0 else damp if q > 0.5 else 0) for i, q in enumerate(v))
    return [(json.loads(k), max(v)[1]) for k, v in sorted(box.items(), key=lambda kv: -score(kv[1]))]

def score(T, p, damp):
    a = b = 0
    for g, S in T:
        r = [o for o, _ in rank(g, p, damp)[:2]]; a += r[:1] == [S]; b += S in r
    return a, b

if __name__ == '__main__':
    TR = tasks('training'); K = sorted(TR); print('верный ответ есть хоть где-то:', sum(any(o == S for _, o, _ in g) for g, S in TR.values()))
    best = None
    for damp in (0, 0.2, 0.4, 0.7, 1):
        a = b = 0
        for i in range(5):
            p = learn_trust([TR[k] for j, k in enumerate(K) if j % 5 != i]); x, y = score([TR[k] for j, k in enumerate(K) if j % 5 == i], p, damp); a += x; b += y
        print(f'сложение голосов {damp}: на спрятанных долях с 1-й {a}, с 2 {b}')
        if best is None or (b, a) > best[:2]: best = (b, a, damp)
    p = learn_trust(TR.values()); print('выбрано', best[2])
    if len(sys.argv) > 1:
        for D in ('training', 'evaluation'):
            T = TR if D == 'training' else tasks(D); log = []
            for f, (g, S) in sorted(T.items()):
                r = rank(g, p, best[2]); log.append({'task': f, 'решено_с_1': [o for o, _ in r[:1]] == [S], 'решено_с_2': S in [o for o, _ in r[:2]], 'программы': [n for _, n in r[:2]]})
            old = {x['task'] for x in json.load(open(os.path.join(HERE, f'arc1_{D}_result.json'))) if x['решено_с_2']}; n = {x['task'] for x in log if x['решено_с_2']}
            print(D, 'с 1-й', sum(x['решено_с_1'] for x in log), 'с 2', len(n), 'новых', len(n - old), 'потеряно', sorted(old - n)); json.dump(log, open(R + f'{D}_result3.json', 'w'), ensure_ascii=False, indent=1)
