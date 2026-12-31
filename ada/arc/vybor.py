# Кому верить первым: собрать догадки всех методов в две попытки.
# python3 vybor.py training|evaluation прогон.jsonl [порядок]
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vzglyad

def order(r, how):
    v1 = [o for _, o, f in r['взгляд'] if f == 1]; v0 = [o for _, o, f in r['взгляд'] if f < 1]
    k = [o for _, o, _ in r['куски']]; m = [o for _, o in r['методы']]
    if how == 'методы первыми': L = m + k + v1 + v0
    elif how == 'взгляд первым': L = v1[:1] + k[:1] + m + v1[1:] + k[1:] + v0
    elif how == 'куски, взгляд, методы': L = k[:1] + v1[:1] + m + v1[1:] + k[1:] + v0
    elif how == 'по одному': L = m[:1] + v1[:1] + k[:1] + m[1:] + v1[1:] + k[1:] + v0
    elif how == 'взгляд, метод': L = v1[:1] + m[:1] + k[:1] + m[1:] + v1[1:] + k[1:] + v0
    out = []
    for o in L:
        if o not in out: out.append(o)
    return out[:2]

HOW = ['методы первыми', 'взгляд первым', 'куски, взгляд, методы', 'по одному', 'взгляд, метод']

def fresh(task):
    """Взгляд и куски считаются заново (секунды), методы берутся из прогона."""
    import arc
    P = [(arc.A(p['input']), arc.A(p['output'])) for p in task['train']]; T = [arc.A(p['input']) for p in task['test']]
    return ([(n, [f(t).tolist() for t in T], fe) for n, f, fe in vzglyad.learn_view(P, T, P=arc.P)[:4]],
            [(n, [f(t).tolist() for t in T], 1) for n, f in vzglyad.learn_pieces_vote(P, T)[:3]])

if __name__ == '__main__':
    D, runs = sys.argv[1], sys.argv[2]; dd = f'/home/claude/arcdata/arc1/data/{D}'; hows = sys.argv[3:4] or HOW
    old = {x['task'] for x in json.load(open(os.path.join(HERE, f'arc1_{D}_result.json'))) if x['решено_с_2']}
    R = [json.loads(l) for l in open(runs)]; S = {}; log = {h: [] for h in hows}
    for r in R:
        t = json.load(open(os.path.join(dd, r['task']))); S = [p['output'] for p in t['test']]
        r['взгляд'], r['куски'] = fresh(t)
        for h in hows:
            a = order(r, h); log[h].append({'task': r['task'], 'решено_с_1': a[:1] == [S], 'решено_с_2': S in a,
                                           'программы': [n for n, *_ in r['методы']] , 'взгляд': [n for n, *_ in r['взгляд'][:1]], 'куски': [n for n, *_ in r['куски'][:1]],
                                           'методы_решили': S in [o for _, o in r['методы']][:2]})
    for h in hows:
        n = {x['task'] for x in log[h] if x['решено_с_2']}; seen = {x['task'] for x in log[h]}
        print(f"{D} [{h}]: задач {len(log[h])}, с 1-й {sum(x['решено_с_1'] for x in log[h])}, с 2 {len(n)}; только старые методы {sum(x['методы_решили'] for x in log[h])}; потеряно из решённых раньше {sorted((old & seen) - n)}")
    if len(hows) == 1: json.dump(log[hows[0]], open(f'/home/claude/runs/{D}_result.json', 'w'), ensure_ascii=False, indent=1)
