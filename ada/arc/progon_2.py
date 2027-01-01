# Прогон умения на честном тренировочном наборе второй части (233 задачи, которых нет в первой).
# ADA_MOD=модуль python3 progon_2.py выход часть всего
import json, os, sys, time, importlib
import arc
M = importlib.import_module(os.environ['ADA_MOD']); out, k, m = sys.argv[1] + '.' + sys.argv[2], int(sys.argv[2]), int(sys.argv[3]); R = '/home/claude/arcdata/arc2/data/training/'
done = {json.loads(l)['task'] for l in open(out)} if os.path.exists(out) else set()
for f in json.load(open('/home/claude/runs/new2.json'))[k::m]:
    if f in done: continue
    t = json.load(open(R + f)); P = [(arc.A(p['input']), arc.A(p['output'])) for p in t['train']]; T = [arc.A(p['input']) for p in t['test']]; t0 = time.time(); r = {'task': f}
    try: r['осязание'] = [(n, [q(x).tolist() for x in T], round(fe, 3)) for n, q, fe in M.learn(P, T, P=arc.P)[:4]]
    except Exception as e: r['осязание'] = []; r['ошибка'] = repr(e)
    r['время'] = round(time.time() - t0, 1); open(out, 'a').write(json.dumps(r, ensure_ascii=False) + '\n')
