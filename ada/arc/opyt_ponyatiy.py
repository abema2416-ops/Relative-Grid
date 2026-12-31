# Опыт: какие придуманные понятия пригодились в разных УЧЕБНЫХ задачах. Они становятся словами (ponyatiya.json) и дальше стоят дешевле.
# python3 opyt_ponyatiy.py собрать часть всего выход | python3 opyt_ponyatiy.py слова выход*
import json, os, sys, time, glob
import arc, ponyatiya as p
D = '/home/claude/arcdata/arc1/data/training/'
if sys.argv[1] == 'собрать':
    k, m, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] + '.' + sys.argv[2]; done = {json.loads(l)['task'] for l in open(out)} if os.path.exists(out) else set()
    for f in sorted(os.listdir(D))[k::m]:
        if f in done: continue
        t = json.load(open(D + f)); P = [(arc.A(q['input']), arc.A(q['output'])) for q in t['train']]; T = [arc.A(q['input']) for q in t['test']]; r = {'task': f, 'E': []}
        try:
            p.learn.last = []; p.learn(P, T, budget=30); g = [q for q in p.learn.last if q[2] >= 0.6 and [q[1](x).tolist() for x in T] == [q['output'] for q in t['test']]]
            if g: r['E'] = [e for i, e in enumerate(g[0][3]) if p.say(e) in getattr(g[0][1], 'words', g[0][0]) or f'понятие {i+1}' in getattr(g[0][1], 'words', g[0][0])]; r['уверенность'] = g[0][2]
        except Exception as e: r['ошибка'] = repr(e)
        open(out, 'a').write(json.dumps(r, ensure_ascii=False) + '\n')
else:
    cnt = {}; n = 0
    def parts(e):
        yield e
        for x in e[1:]:
            if isinstance(x, tuple): yield from parts(x)
    for q in sys.argv[2:]:
        for l in open(q):
            E = [p.tup(e) for e in json.loads(l)['E']]; n += bool(E)
            for e in {x for e in E for x in parts(e)}:
                if p.size(e) > 1: cnt[e] = cnt.get(e, 0) + 1
    W = [e for e, c in sorted(cnt.items(), key=lambda q: -q[1]) if c >= 2]
    json.dump(W, open(p.LIB, 'w'), ensure_ascii=False, indent=0); print('задач с понятиями', n, 'разных понятий', len(cnt), 'стали словами', len(W))
    for e in W[:25]: print(cnt[e], p.say(e))
