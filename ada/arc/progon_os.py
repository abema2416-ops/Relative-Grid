# Прогон осязания с записью после каждой задачи.
# python3 progon_os.py training|evaluation выход.jsonl часть всего [все|нерешённые]
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arc, importlib
osyazanie = importlib.import_module(os.environ.get('ADA_MOD', 'osyazanie'))
D, out, k, m = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); only = len(sys.argv) > 5 and sys.argv[5] == 'нерешённые'
dd = f'/home/claude/arcdata/arc1/data/{D}'; out += f'.{k}'
solved = {x['task'] for x in json.load(open(os.path.join(HERE, f'arc1_{D}_result.json'))) if x['решено_с_2']} if only else set()
done = {json.loads(l)['task'] for l in open(out)} if os.path.exists(out) else set()
for f in sorted(os.listdir(dd))[k::m]:
    if f in done or f in solved: continue
    t = json.load(open(os.path.join(dd, f))); P = [(arc.A(p['input']), arc.A(p['output'])) for p in t['train']]; T = [arc.A(p['input']) for p in t['test']]; t0 = time.time(); r = {'task': f}
    try: r['осязание'] = [(n, [q(x).tolist() for x in T], round(fe, 3)) for n, q, fe in osyazanie.learn(P, T, P=arc.P)[:4]]
    except Exception as e: r['осязание'] = []; r['ошибка'] = repr(e)
    r['время'] = round(time.time() - t0, 1)
    with open(out, 'a') as h: h.write(json.dumps(r, ensure_ascii=False) + '\n')
