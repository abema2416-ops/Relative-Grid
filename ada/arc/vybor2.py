# Две попытки из догадок всех: методы, взгляд, куски, осязание, рука, дума, связи, соединение, совет мира, понятия, предметы и связи, понятия с предметами.
# python3 vybor2.py training|evaluation [порядок]
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
R = '/home/claude/runs/'

def load(pat): return {r['task']: r for p in glob.glob(R + pat) for r in map(json.loads, open(p))}

def base(D):
    """Старые догадки в порядке «по одному» (взгляд и куски — свежие, из кэша)."""
    p = R + f'fresh_{D}.jsonl'
    if not os.path.exists(p):
        import vybor
        with open(p + '.part', 'w') as h:
            for r in map(json.loads, open(R + ('tr' if D == 'training' else 'ev') + '.jsonl')):
                r['взгляд'], r['куски'] = vybor.fresh(json.load(open(f'/home/claude/arcdata/arc1/data/{D}/' + r['task']))); h.write(json.dumps(r, ensure_ascii=False) + '\n')
        os.rename(p + '.part', p)
    return load(f'fresh_{D}.jsonl')

def order(r, o, u, w, how):
    m = [x[1] for x in r['методы']]; v = [(x[1], x[2]) for x in r['взгляд']]; k = [x[1] for x in r['куски']]; N = [(x[1], x[2]) for q in (o, u, w) for x in q]
    v1 = [x for x, f in v if f == 1]; v0 = [x for x, f in v if f < 1]; n1 = [x for x, f in N if f == 1]; n0 = [x for x, f in sorted(N, key=lambda q: -q[1]) if f < 1]
    w1 = [x[1] for x in w if x[2] == 1]
    old1 = m[:1] + v1[:1] + k[:1]; old2 = m[1:] + v1[1:] + k[1:]
    if how == 'новое в конец': L = old1 + old2 + v0 + n1 + n0
    elif how == 'уверенное новое третьим': L = old1 + n1 + old2 + v0 + n0
    elif how == 'уверенное новое вторым': L = old1[:1] + n1[:1] + old1[1:] + n1[1:] + old2 + v0 + n0
    elif how == 'голоса уверенных':
        S = v1 + k[:1] + n1 + m[:2]; c = lambda x: -sum(x == y for y in S); U = []
        for x in old1 + n1 + old2:
            if x not in U: U.append(x)
        L = sorted(U, key=c) + sorted([x for x, _ in sorted(v + N, key=lambda q: -q[1])], key=lambda x: 0)
    elif how == 'голоса без думы, дума потом':
        S = v1 + k[:1] + [x[1] for q in (o, u) for x in q if x[2] == 1] + m[:2]; c = lambda x: -sum(x == y for y in S); U = []
        for x in old1 + n1 + old2:
            if x not in U: U.append(x)
        L = sorted(U, key=c) + [x for x, _ in sorted(v + N, key=lambda q: -q[1])]
    elif how == 'голоса, слабые методы ниже':
        S = v1 + k[:1] + n1 + m[:2]; c = lambda x: -sum(x == y for y in S); U = []
        for x in n1 + old1 + old2:
            if x not in U: U.append(x)
        L = sorted(U, key=c) + [x for x, _ in sorted(v + N, key=lambda q: -q[1])]
    elif how == 'неуверенные по силе': L = old1 + n1 + old2 + [x for x, f in sorted([q for q in v + N if q[1] < 1], key=lambda q: -q[1])]
    out = []
    for x in L:
        if x not in out: out.append(x)
    return out[:2]

HOW = ['новое в конец', 'уверенное новое третьим', 'уверенное новое вторым', 'голоса уверенных', 'голоса без думы, дума потом', 'голоса, слабые методы ниже', 'неуверенные по силе']
if __name__ == '__main__':
    D = sys.argv[1]; hows = sys.argv[2:3] or HOW; s = 'tr' if D == 'training' else 'ev'; B = base(D); O_ = load(f'osA_{s}.*'); U = load(f'ruA_{s}.*'); Du = load(f'duA_{s}.*'); Sv = load(f'svA_{s}.*'); So = load(f'soA_{s}.*'); Mi = load(f'miA_{s}.*'); Po = load(f'poA_{s}.*'); Pr = load(f'prA_{s}.*'); Pn = load(f'pnA_{s}.*')
    old = {x['task'] for x in json.load(open(os.path.join(HERE, f'arc1_{D}_result.json'))) if x['решено_с_2']}
    for h in hows:
        log = []
        for f, r in sorted(B.items()):
            S = [q['output'] for q in json.load(open(f'/home/claude/arcdata/arc1/data/{D}/' + f))['test']]; o, u, w, z, e, c, p, pr, pn = (q.get(f, {}).get('осязание', []) for q in (O_, U, Du, Sv, So, Mi, Po, Pr, Pn)); a = order(r, o, u, w + z + e + c + p + pr + pn, h)
            log.append({'task': f, 'решено_с_1': a[:1] == [S], 'решено_с_2': S in a, 'программы': [x[0] for x in r['методы']], 'взгляд': [x[0] for x in r['взгляд'][:1]], 'куски': [x[0] for x in r['куски'][:1]], 'осязание': [x[0] for x in o[:1]], 'рука': [x[0] for x in u[:1]], 'дума': [x[0] for x in w[:1]], 'связи': [x[0] for x in z[:1]], 'соединение': [x[0] for x in e[:1]], 'совет': [x[0] for x in c[:1]], 'понятия': [x[0] for x in p[:1]], 'предметы и связи': [x[0] for x in pr[:1]], 'понятия с предметами': [x[0] for x in pn[:1]]})
        n = {x['task'] for x in log if x['решено_с_2']}
        print(f"{D} [{h}]: осязание {len(O_)}, рука {len(U)}, дума {len(Du)}, связи {len(Sv)}, соединение {len(So)}, совет {len(Mi)}, понятия {len(Po)}, предметы и связи {len(Pr)}, вместе {len(Pn)}; с 1-й {sum(x['решено_с_1'] for x in log)}, с 2 {len(n)}/400; новых {len(n - old)}, потеряно {sorted(old - n)}")
    if len(hows) == 1: json.dump(log, open(R + f'{D}_result2.json', 'w'), ensure_ascii=False, indent=1)
